import logging

from sqlalchemy.orm import Session

from app.repositories import alert_repository
from app.schemas import AlertEventCreate
from app.services.ingestion.connectors.registry import get_connector
from app.services.ingestion.types import ImportSummary
from app.services.risk_scoring import score_alert


logger = logging.getLogger(__name__)


def parse_csv_content(source_system: str, content: bytes) -> tuple[list[AlertEventCreate], ImportSummary]:
    connector = get_connector(source_system, connector_type="csv")
    return connector.load_alerts(content=content)


def import_csv_file(db: Session, *, source_system: str, file_name: str, content: bytes) -> ImportSummary:
    parsed_alerts, summary = parse_csv_content(source_system, content)
    summary.file_name = file_name

    for alert in parsed_alerts:
        if alert_repository.alert_exists(db, source_system=alert.source_system, source_alert_id=alert.source_alert_id):
            summary.skipped += 1
            summary.skipped_duplicates += 1
            continue

        score = score_alert(db, alert)
        alert.risk_level = score.risk_level
        alert.risk_reasoning = score.reasoning
        alert_repository.create_alert(db, alert)
        summary.imported += 1

    logger.info(
        "CSV import completed for %s (%s): total_rows=%s imported=%s skipped=%s failed=%s",
        summary.source_system,
        summary.file_name,
        summary.total_rows,
        summary.imported,
        summary.skipped,
        summary.failed,
    )
    return summary
