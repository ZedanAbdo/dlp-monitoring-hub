from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Base, AlertEventStatus, RiskLevel, SeverityLevel
from app.repositories import alert_repository
from app.schemas import AlertEventCreate, AlertEventUpdate
from app.services.ingestion.utils import normalize_status


def build_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    return testing_session()


def build_alert() -> AlertEventCreate:
    return AlertEventCreate(
        source_system="strac",
        source_alert_id="triage-1",
        timestamp=datetime(2026, 4, 3, 10, 0, 0),
        user_email="owner@example.com",
        user_name="Owner",
        team_name="Finance",
        channel="Email",
        asset_name="report.csv",
        data_type_detected="personal_data",
        severity_source=SeverityLevel.medium,
        severity_normalized=SeverityLevel.medium,
        description="Initial alert",
        raw_payload_json="{}",
        status=AlertEventStatus.open,
        risk_level=RiskLevel.medium,
        risk_reasoning="Initial reasoning",
        assignee="",
        notes="",
    )


def test_normalize_status_maps_legacy_values() -> None:
    assert normalize_status("new") == AlertEventStatus.open
    assert normalize_status("in_review") == AlertEventStatus.reviewing
    assert normalize_status("resolved") == AlertEventStatus.closed


def test_update_alert_refreshes_updated_at() -> None:
    session = build_session()
    try:
        created = alert_repository.create_alert(session, build_alert())
        previous_updated_at = created.updated_at
        created.updated_at = previous_updated_at - timedelta(minutes=5)
        session.add(created)
        session.commit()
        session.refresh(created)

        updated = alert_repository.update_alert(
            session,
            created,
            AlertEventUpdate(status=AlertEventStatus.reviewing, assignee="analyst@example.com"),
        )

        assert updated.status == AlertEventStatus.reviewing
        assert updated.assignee == "analyst@example.com"
        assert updated.updated_at >= previous_updated_at
    finally:
        session.close()
