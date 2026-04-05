from datetime import date, datetime, timedelta

from app.models import AlertEventStatus, Case, CaseStatus, RiskLevel, SeverityLevel
from tests.conftest import create_alert


def test_weekly_report_returns_expected_json_shape(client, session) -> None:
    create_alert(
        session,
        source_system="strac",
        source_alert_id="rep-1",
        timestamp=datetime(2026, 4, 3, 10, 0, 0),
        user_email="ava.mitchell@fictional.example",
        team_name="Finance",
        status=AlertEventStatus.escalated,
        risk_level=RiskLevel.critical,
        severity_normalized=SeverityLevel.critical,
    )
    create_alert(
        session,
        source_system="purview",
        source_alert_id="rep-2",
        timestamp=datetime(2026, 4, 2, 10, 0, 0),
        user_email="ava.mitchell@fictional.example",
        team_name="Finance",
        status=AlertEventStatus.false_positive,
        risk_level=RiskLevel.low,
        severity_normalized=SeverityLevel.low,
    )
    create_alert(
        session,
        source_system="trustifi",
        source_alert_id="rep-old",
        timestamp=datetime(2026, 3, 25, 10, 0, 0),
        user_email="old.user@fictional.example",
        team_name="Legal",
    )

    case = Case(
        title="Reporting case",
        status=CaseStatus.open,
        risk_level=RiskLevel.high,
        assignee="analyst@fictional.example",
        summary="Created during report window",
    )
    case.created_at = datetime(2026, 4, 3, 12, 0, 0)
    case.updated_at = case.created_at
    session.add(case)
    session.commit()

    response = client.get("/api/reports/weekly", params={"start": "2026-04-01", "end": "2026-04-07"})

    assert response.status_code == 200
    body = response.json()
    assert body["total_alerts_ingested"] == 2
    assert body["false_positive_count"] == 1
    assert body["escalated_count"] == 1
    assert body["cases_created"] == 1
    assert body["alerts_by_source"][0]["label"] in {"strac", "purview"}
    assert body["top_users"][0]["label"] == "ava.mitchell@fictional.example"
    assert body["trend_comparison"]["previous_period_start"] == "2026-03-25"


def test_weekly_report_supports_csv_export(client, session) -> None:
    create_alert(
        session,
        source_system="strac",
        source_alert_id="rep-csv-1",
        timestamp=datetime(2026, 4, 3, 10, 0, 0),
        user_email="csv.user@fictional.example",
    )

    response = client.get("/api/reports/weekly", params={"start": "2026-04-01", "end": "2026-04-07", "format": "csv"})

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "metric,label,count" in response.text
    assert "total_alerts_ingested,,1" in response.text


def test_weekly_report_rejects_invalid_date_range(client) -> None:
    response = client.get("/api/reports/weekly", params={"start": "2026-04-08", "end": "2026-04-07"})

    assert response.status_code == 400
    assert response.json()["detail"] == "start must be on or before end"
