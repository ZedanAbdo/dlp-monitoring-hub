import json
from pathlib import Path

from app.models import AlertEventStatus, RiskLevel, SeverityLevel
from app.services.ingestion.parsers.purview import parse_purview_csv
from app.services.ingestion.parsers.strac import parse_strac_csv
from app.services.ingestion.parsers.trustifi import parse_trustifi_csv
from app.services.ingestion.service import parse_csv_content
from app.services.ingestion.utils import read_csv_rows


FIXTURES = Path(__file__).resolve().parents[1] / "sample_data"


def _first_row(file_name: str) -> tuple[int, dict[str, str]]:
    rows = read_csv_rows((FIXTURES / file_name).read_bytes())
    return rows[0]


def test_parse_strac_csv_maps_expected_fields() -> None:
    row_number, row = _first_row("strac_alerts_sample.csv")
    result = parse_strac_csv(row_number, row)

    assert result.error is None
    assert result.alert is not None
    assert result.alert.source_system == "strac"
    assert result.alert.source_alert_id == "str-1001"
    assert result.alert.user_email == "sarah.chen@example.com"
    assert result.alert.channel == "Slack"
    assert result.alert.asset_name == "q2-forecast.xlsx"
    assert result.alert.data_type_detected == "credit_card_number"
    assert result.alert.severity_normalized == SeverityLevel.high
    assert result.alert.status == AlertEventStatus.reviewing
    assert result.alert.risk_level == RiskLevel.medium
    assert "Pending rules-based scoring" in result.alert.risk_reasoning
    assert json.loads(result.alert.raw_payload_json)["alert_id"] == "str-1001"


def test_parse_purview_csv_maps_expected_fields() -> None:
    row_number, row = _first_row("purview_alerts_sample.csv")
    result = parse_purview_csv(row_number, row)

    assert result.error is None
    assert result.alert is not None
    assert result.alert.source_system == "purview"
    assert result.alert.source_alert_id == "pvw-2001"
    assert result.alert.team_name == "Legal"
    assert result.alert.channel == "Exchange Online"
    assert result.alert.asset_name == "nda-draft.docx"
    assert result.alert.data_type_detected == "confidential_document"
    assert result.alert.severity_normalized == SeverityLevel.medium


def test_parse_trustifi_csv_maps_expected_fields() -> None:
    row_number, row = _first_row("trustifi_alerts_sample.csv")
    result = parse_trustifi_csv(row_number, row)

    assert result.error is None
    assert result.alert is not None
    assert result.alert.source_system == "trustifi"
    assert result.alert.source_alert_id == "trf-3001"
    assert result.alert.user_name == "Maya Ali"
    assert result.alert.channel == "Email"
    assert result.alert.asset_name == "pricing-sheet.pdf"
    assert result.alert.data_type_detected == "confidential_document"
    assert result.alert.status == AlertEventStatus.open


def test_parser_handles_missing_identifier_gracefully() -> None:
    result = parse_strac_csv(
        2,
        {
            "timestamp": "2026-04-01T09:15:00Z",
            "user_email": "missing@example.com",
            "severity": "medium",
        },
    )

    assert result.alert is None
    assert result.error == "Missing source alert identifier"


def test_parse_csv_content_collects_failures_for_missing_id() -> None:
    content = (
        "alert_id,timestamp,user_email,severity,status\n"
        "str-5001,2026-04-01T09:15:00Z,one@example.com,high,open\n"
        ",2026-04-01T10:15:00Z,two@example.com,medium,open\n"
    ).encode("utf-8")

    alerts, summary = parse_csv_content("strac", content)

    assert len(alerts) == 1
    assert summary.total_rows == 2
    assert summary.failed == 1
    assert summary.skipped_missing_id == 1
    assert summary.errors[0].startswith("Row 3:")
