from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import Base, get_db
from app.main import app
from app.models import AlertEventStatus, RiskLevel, SeverityLevel
from app.repositories import alert_repository
from app.schemas import AlertEventCreate


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    db = testing_session()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(session):
    def override_db():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_db] = override_db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def create_alert(
    session,
    *,
    source_system: str,
    source_alert_id: str,
    timestamp: datetime,
    user_email: str,
    user_name: str = "Demo User",
    team_name: str = "Finance",
    channel: str = "Email",
    asset_name: str = "report.csv",
    data_type_detected: str = "personal_data",
    severity_source: SeverityLevel = SeverityLevel.medium,
    severity_normalized: SeverityLevel = SeverityLevel.medium,
    description: str = "Demo alert",
    status: AlertEventStatus = AlertEventStatus.open,
    risk_level: RiskLevel = RiskLevel.medium,
    risk_reasoning: str = "Demo reasoning",
    assignee: str = "",
    notes: str = "",
):
    return alert_repository.create_alert(
        session,
        AlertEventCreate(
            source_system=source_system,
            source_alert_id=source_alert_id,
            timestamp=timestamp,
            user_email=user_email,
            user_name=user_name,
            team_name=team_name,
            channel=channel,
            asset_name=asset_name,
            data_type_detected=data_type_detected,
            severity_source=severity_source,
            severity_normalized=severity_normalized,
            description=description,
            raw_payload_json="{}",
            status=status,
            risk_level=risk_level,
            risk_reasoning=risk_reasoning,
            assignee=assignee,
            notes=notes,
        ),
    )
