from collections import defaultdict
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import AlertEvent, AlertEventStatus, Case, CaseStatus, RiskLevel, SeverityLevel
from app.schemas import DashboardSummaryResponse, DashboardTrendPoint, DashboardTrendsResponse


def get_dashboard_summary(db: Session) -> DashboardSummaryResponse:
    total_alerts = db.scalar(select(func.count(AlertEvent.id))) or 0
    open_alerts = (
        db.scalar(
            select(func.count(AlertEvent.id)).where(
                AlertEvent.status.not_in([AlertEventStatus.closed, AlertEventStatus.false_positive])
            )
        )
        or 0
    )
    high_risk_alerts = (
        db.scalar(select(func.count(AlertEvent.id)).where(AlertEvent.risk_level.in_([RiskLevel.high, RiskLevel.critical])))
        or 0
    )
    critical_alerts = db.scalar(select(func.count(AlertEvent.id)).where(AlertEvent.risk_level == RiskLevel.critical)) or 0
    unassigned_alerts = db.scalar(select(func.count(AlertEvent.id)).where(AlertEvent.assignee == "")) or 0
    total_cases = db.scalar(select(func.count(Case.id))) or 0
    open_cases = db.scalar(select(func.count(Case.id)).where(Case.status != CaseStatus.closed)) or 0

    alerts_by_source_rows = db.execute(
        select(AlertEvent.source_system, func.count(AlertEvent.id))
        .group_by(AlertEvent.source_system)
        .order_by(func.count(AlertEvent.id).desc(), AlertEvent.source_system.asc())
    ).all()
    alerts_by_status_rows = db.execute(
        select(AlertEvent.status, func.count(AlertEvent.id))
        .group_by(AlertEvent.status)
        .order_by(func.count(AlertEvent.id).desc(), AlertEvent.status.asc())
    ).all()

    return DashboardSummaryResponse(
        total_alerts=total_alerts,
        open_alerts=open_alerts,
        high_risk_alerts=high_risk_alerts,
        critical_alerts=critical_alerts,
        unassigned_alerts=unassigned_alerts,
        total_cases=total_cases,
        open_cases=open_cases,
        alerts_by_source={source: count for source, count in alerts_by_source_rows},
        alerts_by_status={status.value: count for status, count in alerts_by_status_rows},
    )


def get_dashboard_trends(db: Session, *, days: int) -> DashboardTrendsResponse:
    start_date = datetime.utcnow().date() - timedelta(days=days - 1)
    rows = db.execute(
        select(
            func.date(AlertEvent.timestamp).label("day"),
            AlertEvent.source_system,
            func.count(AlertEvent.id).label("count"),
        )
        .where(AlertEvent.timestamp >= datetime.combine(start_date, datetime.min.time()))
        .group_by(func.date(AlertEvent.timestamp), AlertEvent.source_system)
        .order_by(func.date(AlertEvent.timestamp).asc(), AlertEvent.source_system.asc())
    ).all()

    grouped: dict[datetime.date, dict[str, int]] = defaultdict(dict)
    for day, source_system, count in rows:
        grouped[datetime.fromisoformat(day).date()][source_system] = count

    points: list[DashboardTrendPoint] = []
    for offset in range(days):
        day = start_date + timedelta(days=offset)
        by_source = grouped.get(day, {})
        points.append(
            DashboardTrendPoint(
                date=day,
                total_alerts=sum(by_source.values()),
                by_source=by_source,
            )
        )

    return DashboardTrendsResponse(days=days, points=points)
