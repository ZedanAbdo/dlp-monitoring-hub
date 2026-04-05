from app.models import RiskLevel
from app.schemas import AlertEventCreate
from app.services.ingestion.types import ParsedRowResult
from app.services.ingestion.utils import (
    normalize_severity,
    normalize_status,
    parse_timestamp,
    raw_payload_json,
    value_from_row,
)


def parse_strac_csv(row_number: int, row: dict[str, str]) -> ParsedRowResult:
    # Strac-specific column mapping happens here.
    source_alert_id = value_from_row(row, "alert_id", "id", "event_id")
    if not source_alert_id:
        return ParsedRowResult(row_number=row_number, error="Missing source alert identifier")

    severity = normalize_severity(value_from_row(row, "severity", "alert_severity", default="medium"))
    alert = AlertEventCreate(
        source_system="strac",
        source_alert_id=source_alert_id,
        timestamp=parse_timestamp(value_from_row(row, "timestamp", "created_at", "date")),
        user_email=value_from_row(row, "user_email", "user", "actor", default="unknown"),
        user_name=value_from_row(row, "user_name", "display_name", "name"),
        team_name=value_from_row(row, "team_name", "team", "department"),
        channel=value_from_row(row, "destination", "channel", "workspace"),
        asset_name=value_from_row(row, "file_name", "resource", "asset_name"),
        data_type_detected=value_from_row(row, "policy_name", "data_type", "rule", "classification"),
        severity_source=severity,
        severity_normalized=severity if severity.value != "unknown" else normalize_severity("medium"),
        description=value_from_row(row, "description", "alert_name", "summary"),
        raw_payload_json=raw_payload_json(row),
        status=normalize_status(value_from_row(row, "status")),
        risk_level=RiskLevel.medium,
        risk_reasoning="Pending rules-based scoring during import.",
        assignee="",
        notes="",
    )
    return ParsedRowResult(row_number=row_number, alert=alert)
