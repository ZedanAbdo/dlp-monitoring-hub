from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.models import Base, RiskLevel, SeverityLevel
from app.repositories import alert_repository
from app.schemas import AlertEventCreate
from app.services.ingestion.service import import_csv_file
from app.services.risk_scoring import score_alert


def build_session() -> Session:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    return testing_session()


def build_alert(**overrides) -> AlertEventCreate:
    payload = {
        "source_system": "strac",
        "source_alert_id": "alert-1",
        "timestamp": datetime(2026, 4, 3, 10, 0, 0),
        "user_email": "analyst@example.com",
        "user_name": "Analyst User",
        "team_name": "Finance",
        "channel": "Email",
        "asset_name": "report.csv",
        "data_type_detected": "personal_data",
        "severity_source": SeverityLevel.medium,
        "severity_normalized": SeverityLevel.medium,
        "description": "Outbound file detected.",
        "raw_payload_json": "{}",
        "status": "open",
        "risk_level": RiskLevel.medium,
        "risk_reasoning": "",
        "assignee": "",
        "notes": "",
    }
    payload.update(overrides)
    return AlertEventCreate(**payload)


def test_score_alert_marks_pan_with_external_sharing_as_critical() -> None:
    session = build_session()
    try:
        alert = build_alert(
            data_type_detected="pan",
            severity_source=SeverityLevel.high,
            channel="Public Slack channel",
            description="Shared externally in a public channel.",
        )

        result = score_alert(session, alert)

        assert result.risk_level == RiskLevel.critical
        assert "PAN" in result.reasoning or "payment-card" in result.reasoning
        assert "External or public sharing indicators" in result.reasoning
    finally:
        session.close()


def test_score_alert_increases_risk_for_repeated_alerts_same_user() -> None:
    session = build_session()
    try:
        base_time = datetime(2026, 4, 3, 10, 0, 0)
        for index in range(3):
            existing = build_alert(
                source_alert_id=f"existing-{index}",
                timestamp=base_time - timedelta(days=1, hours=index),
                severity_source=SeverityLevel.low,
                data_type_detected="personal_data",
            )
            alert_repository.create_alert(session, existing)

        incoming = build_alert(
            source_alert_id="incoming-1",
            timestamp=base_time,
            severity_source=SeverityLevel.medium,
            data_type_detected="personal_data",
        )

        result = score_alert(session, incoming)

        assert result.risk_level in {RiskLevel.high, RiskLevel.critical}
        assert "repeated alerts" in result.reasoning.lower()
    finally:
        session.close()


def test_score_alert_detects_multiple_sources_within_24_hours() -> None:
    session = build_session()
    try:
        existing = build_alert(
            source_system="purview",
            source_alert_id="pv-1",
            timestamp=datetime(2026, 4, 3, 2, 0, 0),
            severity_source=SeverityLevel.medium,
            user_email="shared.user@example.com",
        )
        alert_repository.create_alert(session, existing)

        incoming = build_alert(
            source_system="trustifi",
            source_alert_id="tr-2",
            timestamp=datetime(2026, 4, 3, 12, 0, 0),
            user_email="shared.user@example.com",
            severity_source=SeverityLevel.medium,
        )

        result = score_alert(session, incoming)

        assert result.risk_level in {RiskLevel.high, RiskLevel.critical}
        assert "multiple sources within 24 hours" in result.reasoning.lower()
    finally:
        session.close()


def test_score_alert_stays_low_when_no_elevated_signals_match() -> None:
    session = build_session()
    try:
        alert = build_alert(
            data_type_detected="generic_policy",
            severity_source=SeverityLevel.informational,
            channel="Internal email",
            description="Routine internal policy match.",
        )

        result = score_alert(session, alert)

        assert result.risk_level == RiskLevel.low
        assert "no elevated risk signals" in result.reasoning.lower()
    finally:
        session.close()


def test_import_csv_file_persists_scored_risk_level_and_reasoning() -> None:
    session = build_session()
    try:
        content = (
            "alert_id,timestamp,user_email,user_name,team_name,destination,file_name,policy_name,severity,status,description\n"
            "str-9001,2026-04-03T10:00:00Z,sarah.chen@example.com,Sarah Chen,Finance,Public Slack,q2-forecast.xlsx,pan,high,open,Shared externally in a public channel\n"
        ).encode("utf-8")

        summary = import_csv_file(
            session,
            source_system="strac",
            file_name="strac.csv",
            content=content,
        )

        stored = alert_repository.get_alert_by_source_id(
            session,
            source_system="strac",
            source_alert_id="str-9001",
        )

        assert summary.imported == 1
        assert stored is not None
        assert stored.risk_level == RiskLevel.critical
        assert stored.risk_reasoning
        assert "Assigned critical risk" in stored.risk_reasoning
    finally:
        session.close()
