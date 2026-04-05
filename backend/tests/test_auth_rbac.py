from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import get_db
from app.main import app
from app.models import Base, AlertEventStatus, RiskLevel, SeverityLevel
from app.repositories import alert_repository
from app.schemas import AlertEventCreate


def build_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    return testing_session()


def seed_alert(session):
    return alert_repository.create_alert(
        session,
        AlertEventCreate(
            source_system="strac",
            source_alert_id="auth-1",
            timestamp=datetime(2026, 4, 3, 10, 0, 0),
            user_email="person@example.com",
            user_name="Person Example",
            team_name="Finance",
            channel="Slack",
            asset_name="quarterly.csv",
            data_type_detected="PAN",
            severity_source=SeverityLevel.high,
            severity_normalized=SeverityLevel.high,
            description="Auth test alert",
            raw_payload_json="{}",
            status=AlertEventStatus.open,
            risk_level=RiskLevel.high,
            risk_reasoning="High severity test",
            assignee="",
            notes="",
        ),
    )


def test_readonly_user_cannot_patch_alert() -> None:
    session = build_session()
    alert = seed_alert(session)

    def override_db():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_db] = override_db
    try:
        client = TestClient(app)
        response = client.patch(
            f"/api/alerts/{alert.id}",
            json={"status": "closed"},
            headers={"X-Mock-User-Role": "readonly_audit"},
        )

        assert response.status_code == 403
        assert response.json()["detail"] == "This action requires analyst or manager access"
    finally:
        app.dependency_overrides.clear()
        session.close()


def test_analyst_user_can_patch_alert() -> None:
    session = build_session()
    alert = seed_alert(session)

    def override_db():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_db] = override_db
    try:
        client = TestClient(app)
        response = client.patch(
            f"/api/alerts/{alert.id}",
            json={"status": "reviewing", "assignee": "analyst@example.com"},
            headers={"X-Mock-User-Role": "analyst"},
        )

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "reviewing"
        assert body["assignee"] == "analyst@example.com"
    finally:
        app.dependency_overrides.clear()
        session.close()


def test_manager_only_placeholder_is_protected() -> None:
    client = TestClient(app)

    analyst_response = client.get("/api/admin/auth-placeholder", headers={"X-Mock-User-Role": "analyst"})
    manager_response = client.get("/api/admin/auth-placeholder", headers={"X-Mock-User-Role": "manager"})

    assert analyst_response.status_code == 403
    assert manager_response.status_code == 200
    assert manager_response.json()["area"] == "auth_integration"


def test_readonly_user_cannot_create_case() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/cases",
        json={"title": "Readonly test case", "summary": "Should fail"},
        headers={"X-Mock-User-Role": "readonly_audit"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "This action requires analyst or manager access"


def test_current_user_endpoint_reflects_mock_headers() -> None:
    client = TestClient(app)
    response = client.get(
        "/api/auth/me",
        headers={
            "X-Mock-User-Email": "audit@example.com",
            "X-Mock-User-Name": "Audit Reviewer",
            "X-Mock-User-Role": "readonly_audit",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "audit@example.com"
    assert body["role"] == "readonly_audit"
    assert body["permissions"]["can_write"] is False
