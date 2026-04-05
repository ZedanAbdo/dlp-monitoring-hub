from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Base, AlertEventStatus, CaseStatus, RiskLevel, SeverityLevel
from app.repositories import alert_repository
from app.schemas import AlertCaseLinkRequest, AlertEventCreate, CaseCreate
from app.services import case_service


def build_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    return testing_session()


def build_alert(source_alert_id: str, user_email: str) -> AlertEventCreate:
    return AlertEventCreate(
        source_system="strac",
        source_alert_id=source_alert_id,
        timestamp=datetime(2026, 4, 3, 10, 0, 0),
        user_email=user_email,
        user_name="Analyst",
        team_name="Finance",
        channel="Email",
        asset_name="report.csv",
        data_type_detected="personal_data",
        severity_source=SeverityLevel.medium,
        severity_normalized=SeverityLevel.medium,
        description="Linked alert",
        raw_payload_json="{}",
        status=AlertEventStatus.open,
        risk_level=RiskLevel.medium,
        risk_reasoning="Reasoning",
        assignee="",
        notes="",
    )


def test_create_case_with_alert_ids_links_alerts() -> None:
    session = build_session()
    try:
        first = alert_repository.create_alert(session, build_alert("a-1", "one@example.com"))
        second = alert_repository.create_alert(session, build_alert("a-2", "two@example.com"))

        created = case_service.create_case(
            session,
            CaseCreate(
                title="Related alerts",
                summary="Manual grouping",
                status=CaseStatus.open,
                risk_level=RiskLevel.high,
                assignee="analyst@example.com",
                alert_ids=[first.id, second.id],
            ),
        )

        assert created.title == "Related alerts"
        assert len(created.linked_alerts) == 2
        assert {item.id for item in created.linked_alerts} == {first.id, second.id}
    finally:
        session.close()


def test_link_alerts_to_existing_case_ignores_duplicate_links() -> None:
    session = build_session()
    try:
        alert = alert_repository.create_alert(session, build_alert("a-1", "one@example.com"))
        case = case_service.create_case(
            session,
            CaseCreate(
                title="Existing case",
                summary="Summary",
                status=CaseStatus.open,
                risk_level=RiskLevel.medium,
                assignee="",
                alert_ids=[alert.id],
            ),
        )

        updated = case_service.link_alerts_to_case(
            session,
            case.id,
            AlertCaseLinkRequest(alert_ids=[alert.id]),
        )

        assert len(updated.linked_alerts) == 1
        assert updated.linked_alerts[0].id == alert.id
    finally:
        session.close()
