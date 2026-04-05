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


def parse_trustifi_csv(row_number: int, row: dict[str, str]) -> ParsedRowResult:
    # Trustifi-specific column mapping happens here.
    source_alert_id = value_from_row(row, "event_id", "id", "alert_id")
    if not source_alert_id:
        return ParsedRowResult(row_number=row_number, error="Missing source alert identifier")

    severity = normalize_severity(value_from_row(row, "level", "severity", default="medium"))
    alert = AlertEventCreate(
        source_system="trustifi",
        source_alert_id=source_alert_id,
        timestamp=parse_timestamp(value_from_row(row, "date", "timestamp", "created_at")),
        user_email=value_from_row(row, "actor", "user_email", "user", default="unknown"),
        user_name=value_from_row(row, "name", "user_name", "display_name"),
        team_name=value_from_row(row, "team", "department", "team_name"),
        channel=value_from_row(row, "channel", "destination"),
        asset_name=value_from_row(row, "resource", "file_name", "asset_name"),
        data_type_detected=value_from_row(row, "policy", "rule", "data_type"),
        severity_source=severity,
        severity_normalized=severity if severity.value != "unknown" else normalize_severity("medium"),
        description=value_from_row(row, "summary", "description"),
        raw_payload_json=raw_payload_json(row),
        status=normalize_status(value_from_row(row, "status")),
        risk_level=RiskLevel.medium,
        risk_reasoning="Pending rules-based scoring during import.",
        assignee="",
        notes="",
    )
    return ParsedRowResult(row_number=row_number, alert=alert)
