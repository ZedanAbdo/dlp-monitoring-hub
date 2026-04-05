from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import AlertCaseLink, AlertEvent
from app.schemas import AlertEventCreate, AlertEventUpdate, AlertFilters, AlertSortField, SortOrder


SORT_COLUMN_MAP = {
    AlertSortField.timestamp: AlertEvent.timestamp,
    AlertSortField.created_at: AlertEvent.created_at,
    AlertSortField.updated_at: AlertEvent.updated_at,
    AlertSortField.severity_normalized: AlertEvent.severity_normalized,
    AlertSortField.risk_level: AlertEvent.risk_level,
    AlertSortField.status: AlertEvent.status,
    AlertSortField.source_system: AlertEvent.source_system,
}


def _apply_alert_filters(query, filters: AlertFilters):
    if filters.source_system:
        query = query.where(AlertEvent.source_system == filters.source_system)
    if filters.severity_normalized:
        query = query.where(AlertEvent.severity_normalized == filters.severity_normalized)
    if filters.risk_level:
        query = query.where(AlertEvent.risk_level == filters.risk_level)
    if filters.status:
        query = query.where(AlertEvent.status == filters.status)
    if filters.user_email:
        query = query.where(AlertEvent.user_email.ilike(f"%{filters.user_email}%"))
    if filters.start_date:
        query = query.where(AlertEvent.timestamp >= filters.start_date)
    if filters.end_date:
        query = query.where(AlertEvent.timestamp <= filters.end_date)
    return query


def list_alerts(
    db: Session,
    *,
    filters: AlertFilters,
    page: int,
    page_size: int,
    sort_by: AlertSortField,
    sort_order: SortOrder,
) -> tuple[list[AlertEvent], int]:
    base_query = _apply_alert_filters(select(AlertEvent), filters)
    count_query = _apply_alert_filters(select(func.count(AlertEvent.id)), filters)

    sort_column = SORT_COLUMN_MAP[sort_by]
    order_clause = sort_column.asc() if sort_order == SortOrder.asc else sort_column.desc()

    query = base_query.order_by(order_clause, AlertEvent.id.desc()).offset((page - 1) * page_size).limit(page_size)
    items = list(db.scalars(query).all())
    total = db.scalar(count_query) or 0
    return items, total


def get_alert_by_id(db: Session, alert_id: int) -> AlertEvent | None:
    return db.scalar(
        select(AlertEvent)
        .options(selectinload(AlertEvent.case_links).selectinload(AlertCaseLink.case))
        .where(AlertEvent.id == alert_id)
    )


def get_alerts_by_ids(db: Session, alert_ids: list[int]) -> list[AlertEvent]:
    if not alert_ids:
        return []
    return list(db.scalars(select(AlertEvent).where(AlertEvent.id.in_(alert_ids))).all())


def get_alert_by_source_id(db: Session, *, source_system: str, source_alert_id: str) -> AlertEvent | None:
    return db.scalar(
        select(AlertEvent).where(
            AlertEvent.source_system == source_system,
            AlertEvent.source_alert_id == source_alert_id,
        )
    )


def alert_exists(db: Session, *, source_system: str, source_alert_id: str) -> bool:
    return get_alert_by_source_id(db, source_system=source_system, source_alert_id=source_alert_id) is not None


def create_alert(db: Session, payload: AlertEventCreate) -> AlertEvent:
    alert = AlertEvent(**payload.model_dump())
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def update_alert(db: Session, alert: AlertEvent, payload: AlertEventUpdate) -> AlertEvent:
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(alert, field, value)
    alert.updated_at = datetime.utcnow()
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def count_alerts_in_range(db: Session, *, start_date: datetime | None = None, end_date: datetime | None = None) -> int:
    query = select(func.count(AlertEvent.id))
    if start_date:
        query = query.where(AlertEvent.timestamp >= start_date)
    if end_date:
        query = query.where(AlertEvent.timestamp <= end_date)
    return db.scalar(query) or 0


def count_recent_alerts_for_user(
    db: Session,
    *,
    user_email: str,
    start_date: datetime,
    end_date: datetime,
) -> int:
    return (
        db.scalar(
            select(func.count(AlertEvent.id)).where(
                AlertEvent.user_email == user_email,
                AlertEvent.timestamp >= start_date,
                AlertEvent.timestamp <= end_date,
            )
        )
        or 0
    )


def list_recent_source_systems_for_user(
    db: Session,
    *,
    user_email: str,
    start_date: datetime,
    end_date: datetime,
) -> set[str]:
    rows = db.execute(
        select(AlertEvent.source_system).where(
            AlertEvent.user_email == user_email,
            AlertEvent.timestamp >= start_date,
            AlertEvent.timestamp <= end_date,
        )
    ).all()
    return {row[0] for row in rows}
