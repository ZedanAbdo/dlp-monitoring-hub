import csv
import io
import json
from datetime import datetime

from app.models import AlertEventStatus, RiskLevel, SeverityLevel


def read_csv_rows(content: bytes) -> list[tuple[int, dict[str, str]]]:
    decoded = content.decode("utf-8-sig").strip()
    if not decoded:
        raise ValueError("CSV file is empty")

    reader = csv.DictReader(io.StringIO(decoded))
    if not reader.fieldnames:
        raise ValueError("CSV file is missing a header row")
    return [(row_number, row) for row_number, row in enumerate(reader, start=2)]


def value_from_row(row: dict[str, str], *keys: str, default: str = "") -> str:
    for key in keys:
        value = row.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return default


def parse_timestamp(value: str) -> datetime:
    cleaned = value.strip()
    if not cleaned:
        return datetime.utcnow()

    normalized = cleaned.replace("Z", "+00:00")
    for candidate in (normalized, normalized.replace("/", "-")):
        try:
            return datetime.fromisoformat(candidate)
        except ValueError:
            continue

    for fmt in ("%Y-%m-%d %H:%M:%S", "%m/%d/%Y %H:%M", "%Y-%m-%d", "%m/%d/%Y %H:%M:%S"):
        try:
            return datetime.strptime(cleaned, fmt)
        except ValueError:
            continue

    return datetime.utcnow()


def normalize_status(value: str) -> AlertEventStatus:
    normalized = value.strip().lower().replace(" ", "_")
    legacy_aliases = {
        "new": AlertEventStatus.open,
        "in_review": AlertEventStatus.reviewing,
        "resolved": AlertEventStatus.closed,
    }
    allowed = {item.value for item in AlertEventStatus}
    if normalized in allowed:
        return AlertEventStatus(normalized)
    if normalized in legacy_aliases:
        return legacy_aliases[normalized]
    return AlertEventStatus.open


def normalize_severity(value: str) -> SeverityLevel:
    normalized = value.strip().lower()
    aliases = {
        "info": SeverityLevel.informational,
        "informational": SeverityLevel.informational,
        "low": SeverityLevel.low,
        "medium": SeverityLevel.medium,
        "moderate": SeverityLevel.medium,
        "high": SeverityLevel.high,
        "critical": SeverityLevel.critical,
    }
    return aliases.get(normalized, SeverityLevel.unknown)


def normalize_risk(value: str, severity: SeverityLevel) -> RiskLevel:
    normalized = value.strip().lower()
    allowed = {item.value for item in RiskLevel}
    if normalized in allowed:
        return RiskLevel(normalized)

    severity_map = {
        SeverityLevel.critical: RiskLevel.critical,
        SeverityLevel.high: RiskLevel.high,
        SeverityLevel.medium: RiskLevel.medium,
        SeverityLevel.low: RiskLevel.low,
        SeverityLevel.informational: RiskLevel.low,
    }
    return severity_map.get(severity, RiskLevel.medium)


def raw_payload_json(row: dict[str, str]) -> str:
    return json.dumps(row)
