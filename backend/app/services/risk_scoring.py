from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy.orm import Session

from app.models import RiskLevel, SeverityLevel
from app.repositories import alert_repository
from app.schemas import AlertEventCreate


@dataclass(slots=True)
class RiskScoreResult:
    risk_level: RiskLevel
    reasoning: str
    points: int


# These keywords are intentionally simple and auditable so analysts can edit them safely.
PAN_KEYWORDS = ("pan", "credit_card", "credit card", "cardholder", "payment card", "pci")
REGULATED_DATA_KEYWORDS = (
    "ssn",
    "social_security",
    "social security",
    "passport",
    "bank_account",
    "iban",
    "phi",
    "hipaa",
    "confidential_document",
    "personal_data",
    "regulated",
)
EXTERNAL_SHARING_KEYWORDS = (
    "external",
    "public",
    "public channel",
    "shared externally",
    "outside the company",
    "guest",
    "anyone with the link",
)

SEVERITY_POINTS = {
    SeverityLevel.informational: 0,
    SeverityLevel.low: 1,
    SeverityLevel.medium: 2,
    SeverityLevel.high: 3,
    SeverityLevel.critical: 4,
    SeverityLevel.unknown: 1,
}


def _contains_any(value: str, keywords: tuple[str, ...]) -> bool:
    normalized = value.lower()
    return any(keyword in normalized for keyword in keywords)


def _points_to_risk_level(points: int) -> RiskLevel:
    if points >= 7:
        return RiskLevel.critical
    if points >= 5:
        return RiskLevel.high
    if points >= 3:
        return RiskLevel.medium
    return RiskLevel.low


def score_alert(db: Session, alert: AlertEventCreate) -> RiskScoreResult:
    points = 0
    reasons: list[str] = []

    data_type = (alert.data_type_detected or "").lower()
    channel = (alert.channel or "").lower()
    description = (alert.description or "").lower()
    combined_sharing_text = f"{channel} {description}".strip()

    if _contains_any(data_type, PAN_KEYWORDS):
        points += 4
        reasons.append("Detected PAN or payment-card data.")
    elif _contains_any(data_type, REGULATED_DATA_KEYWORDS):
        points += 3
        reasons.append("Detected regulated or sensitive data.")

    severity_points = SEVERITY_POINTS.get(alert.severity_source, 1)
    if severity_points > 0:
        points += severity_points
        reasons.append(f"Source severity contributed {severity_points} point(s) ({alert.severity_source.value}).")

    if _contains_any(combined_sharing_text, EXTERNAL_SHARING_KEYWORDS):
        points += 2
        reasons.append("External or public sharing indicators were found in the channel or description.")

    recent_period_start = alert.timestamp - timedelta(days=7)
    recent_alert_count = alert_repository.count_recent_alerts_for_user(
        db,
        user_email=alert.user_email,
        start_date=recent_period_start,
        end_date=alert.timestamp,
    )
    if recent_alert_count >= 4:
        points += 3
        reasons.append("User has 4 or more prior alerts in the last 7 days.")
    elif recent_alert_count >= 2:
        points += 2
        reasons.append("User has repeated alerts in the last 7 days.")

    cross_source_start = alert.timestamp - timedelta(hours=24)
    recent_sources = alert_repository.list_recent_source_systems_for_user(
        db,
        user_email=alert.user_email,
        start_date=cross_source_start,
        end_date=alert.timestamp,
    )
    other_sources = {source for source in recent_sources if source != alert.source_system}
    if other_sources:
        points += 2
        reasons.append(
            "User has alerts from multiple sources within 24 hours "
            f"({', '.join(sorted(other_sources | {alert.source_system}))})."
        )

    if not reasons:
        reasons.append("No elevated risk signals were matched by the current rules.")

    risk_level = _points_to_risk_level(points)
    reasoning = f"Assigned {risk_level.value} risk ({points} points). " + " ".join(reasons)
    return RiskScoreResult(risk_level=risk_level, reasoning=reasoning, points=points)
