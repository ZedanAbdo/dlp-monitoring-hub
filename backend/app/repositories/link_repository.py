from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AlertCaseLink


def link_exists(db: Session, *, alert_id: int, case_id: int) -> bool:
    existing = db.scalar(
        select(AlertCaseLink).where(
            AlertCaseLink.alert_id == alert_id,
            AlertCaseLink.case_id == case_id,
        )
    )
    return existing is not None


def create_links(db: Session, *, case_id: int, alert_ids: list[int]) -> int:
    created = 0
    for alert_id in alert_ids:
        if link_exists(db, alert_id=alert_id, case_id=case_id):
            continue
        db.add(AlertCaseLink(alert_id=alert_id, case_id=case_id))
        created += 1

    db.commit()
    return created
