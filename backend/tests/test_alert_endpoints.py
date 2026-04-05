from datetime import datetime, timedelta
from pathlib import Path

from app.models import AlertEvent, AlertEventStatus, RiskLevel, SeverityLevel
from tests.conftest import create_alert


FIXTURES = Path(__file__).resolve().parents[1] / "sample_data"
WRITE_HEADERS = {"X-Mock-User-Role": "analyst"}


def test_import_csv_endpoint_creates_and_skips_duplicates(client, session) -> None:
    content = (FIXTURES / "strac_alerts_sample.csv").read_bytes()

    first_response = client.post(
        "/api/alerts/import-csv",
        data={"source_system": "strac"},
        files={"file": ("strac_alerts_sample.csv", content, "text/csv")},
        headers=WRITE_HEADERS,
    )
    second_response = client.post(
        "/api/alerts/import-csv",
        data={"source_system": "strac"},
        files={"file": ("strac_alerts_sample.csv", content, "text/csv")},
        headers=WRITE_HEADERS,
    )

    assert first_response.status_code == 200
    assert first_response.json()["imported"] == 2
    assert second_response.status_code == 200
    assert second_response.json()["skipped_duplicates"] == 2
    assert session.query(AlertEvent).count() == 2


def test_import_csv_endpoint_returns_bad_request_for_empty_file(client) -> None:
    response = client.post(
        "/api/alerts/import-csv",
        data={"source_system": "strac"},
        files={"file": ("empty.csv", b"", "text/csv")},
        headers=WRITE_HEADERS,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "CSV file is empty"


def test_alert_filtering_supports_source_status_risk_user_and_date_range(client, session) -> None:
    create_alert(
        session,
        source_system="strac",
        source_alert_id="flt-1",
        timestamp=datetime(2026, 4, 2, 10, 0, 0),
        user_email="analyst.one@fictional.example",
        status=AlertEventStatus.reviewing,
        risk_level=RiskLevel.high,
        severity_normalized=SeverityLevel.high,
    )
    create_alert(
        session,
        source_system="purview",
        source_alert_id="flt-2",
        timestamp=datetime(2026, 4, 1, 10, 0, 0),
        user_email="analyst.two@fictional.example",
        status=AlertEventStatus.closed,
        risk_level=RiskLevel.low,
        severity_normalized=SeverityLevel.low,
    )

    response = client.get(
        "/api/alerts",
        params={
            "source_system": "strac",
            "status": "reviewing",
            "risk_level": "high",
            "user_email": "analyst.one",
            "start_date": "2026-04-02T00:00:00",
            "end_date": "2026-04-03T00:00:00",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["source_alert_id"] == "flt-1"


def test_patch_alert_updates_triage_fields_and_updated_at(client, session) -> None:
    alert = create_alert(
        session,
        source_system="trustifi",
        source_alert_id="patch-1",
        timestamp=datetime(2026, 4, 3, 9, 0, 0),
        user_email="patch.user@fictional.example",
    )
    previous_updated_at = alert.updated_at
    alert.updated_at = previous_updated_at - timedelta(minutes=5)
    session.add(alert)
    session.commit()
    session.refresh(alert)

    response = client.patch(
        f"/api/alerts/{alert.id}",
        json={
            "status": "escalated",
            "risk_level": "critical",
            "assignee": " casey.analyst@fictional.example ",
            "notes": "Escalated after analyst review",
        },
        headers=WRITE_HEADERS,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "escalated"
    assert body["risk_level"] == "critical"
    assert body["assignee"] == "casey.analyst@fictional.example"
    assert body["notes"] == "Escalated after analyst review"
    assert body["updated_at"] >= previous_updated_at.isoformat()


def test_patch_alert_rejects_empty_payload(client, session) -> None:
    alert = create_alert(
        session,
        source_system="strac",
        source_alert_id="patch-empty",
        timestamp=datetime(2026, 4, 3, 9, 0, 0),
        user_email="patch.empty@fictional.example",
    )

    response = client.patch(f"/api/alerts/{alert.id}", json={}, headers=WRITE_HEADERS)

    assert response.status_code == 400
    assert response.json()["detail"] == "At least one field must be provided"
