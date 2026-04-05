import csv
import io
from datetime import date, datetime, time, timedelta

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import AlertEvent, AlertEventStatus, Case
from app.schemas import ReportCountItem, WeeklyReportResponse, WeeklyTrendComparison


def _period_bounds(start: date, end: date) -> tuple[datetime, datetime]:
    if start > end:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="start must be on or before end")
    start_at = datetime.combine(start, time.min)
    end_at = datetime.combine(end + timedelta(days=1), time.min)
    return start_at, end_at


def _count_rows(db: Session, query) -> list[ReportCountItem]:
    items: list[ReportCountItem] = []
    for label, count in db.execute(query).all():
        normalized_label = label.value if hasattr(label, "value") else str(label)
        items.append(ReportCountItem(label=normalized_label, count=count or 0))
    return items


def build_weekly_report(db: Session, *, start: date, end: date) -> WeeklyReportResponse:
    start_at, end_at = _period_bounds(start, end)
    previous_start = start - timedelta(days=(end - start).days + 1)
    previous_end = start - timedelta(days=1)
    previous_start_at, previous_end_at = _period_bounds(previous_start, previous_end)

    total_alerts = db.scalar(select(func.count(AlertEvent.id)).where(AlertEvent.timestamp >= start_at, AlertEvent.timestamp < end_at)) or 0
    previous_total_alerts = (
        db.scalar(select(func.count(AlertEvent.id)).where(AlertEvent.timestamp >= previous_start_at, AlertEvent.timestamp < previous_end_at))
        or 0
    )

    alerts_by_source = _count_rows(
        db,
        select(AlertEvent.source_system, func.count(AlertEvent.id))
        .where(AlertEvent.timestamp >= start_at, AlertEvent.timestamp < end_at)
        .group_by(AlertEvent.source_system)
        .order_by(func.count(AlertEvent.id).desc(), AlertEvent.source_system.asc()),
    )
    alerts_by_status = _count_rows(
        db,
        select(AlertEvent.status, func.count(AlertEvent.id))
        .where(AlertEvent.timestamp >= start_at, AlertEvent.timestamp < end_at)
        .group_by(AlertEvent.status)
        .order_by(func.count(AlertEvent.id).desc(), AlertEvent.status.asc()),
    )
    alerts_by_risk_level = _count_rows(
        db,
        select(AlertEvent.risk_level, func.count(AlertEvent.id))
        .where(AlertEvent.timestamp >= start_at, AlertEvent.timestamp < end_at)
        .group_by(AlertEvent.risk_level)
        .order_by(func.count(AlertEvent.id).desc(), AlertEvent.risk_level.asc()),
    )
    top_users = _count_rows(
        db,
        select(AlertEvent.user_email, func.count(AlertEvent.id))
        .where(AlertEvent.timestamp >= start_at, AlertEvent.timestamp < end_at)
        .group_by(AlertEvent.user_email)
        .order_by(func.count(AlertEvent.id).desc(), AlertEvent.user_email.asc())
        .limit(5),
    )
    top_teams = _count_rows(
        db,
        select(AlertEvent.team_name, func.count(AlertEvent.id))
        .where(AlertEvent.timestamp >= start_at, AlertEvent.timestamp < end_at, AlertEvent.team_name != "")
        .group_by(AlertEvent.team_name)
        .order_by(func.count(AlertEvent.id).desc(), AlertEvent.team_name.asc())
        .limit(5),
    )

    false_positive_count = (
        db.scalar(
            select(func.count(AlertEvent.id)).where(
                AlertEvent.timestamp >= start_at,
                AlertEvent.timestamp < end_at,
                AlertEvent.status == AlertEventStatus.false_positive,
            )
        )
        or 0
    )
    escalated_count = (
        db.scalar(
            select(func.count(AlertEvent.id)).where(
                AlertEvent.timestamp >= start_at,
                AlertEvent.timestamp < end_at,
                AlertEvent.status == AlertEventStatus.escalated,
            )
        )
        or 0
    )
    cases_created = (
        db.scalar(select(func.count(Case.id)).where(Case.created_at >= start_at, Case.created_at < end_at)) or 0
    )

    trend_comparison = WeeklyTrendComparison(
        previous_period_start=previous_start,
        previous_period_end=previous_end,
        current_total_alerts=total_alerts,
        previous_total_alerts=previous_total_alerts,
        delta_alerts=total_alerts - previous_total_alerts,
    )

    return WeeklyReportResponse(
        start_date=start,
        end_date=end,
        total_alerts_ingested=total_alerts,
        alerts_by_source=alerts_by_source,
        alerts_by_status=alerts_by_status,
        alerts_by_risk_level=alerts_by_risk_level,
        top_users=top_users,
        top_teams=top_teams,
        false_positive_count=false_positive_count,
        escalated_count=escalated_count,
        cases_created=cases_created,
        trend_comparison=trend_comparison,
    )


def render_weekly_report_csv(report: WeeklyReportResponse) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)

    writer.writerow(["metric", "label", "count"])
    writer.writerow(["total_alerts_ingested", "", report.total_alerts_ingested])
    writer.writerow(["false_positive_count", "", report.false_positive_count])
    writer.writerow(["escalated_count", "", report.escalated_count])
    writer.writerow(["cases_created", "", report.cases_created])
    if report.trend_comparison:
        writer.writerow(["trend_previous_total_alerts", "", report.trend_comparison.previous_total_alerts])
        writer.writerow(["trend_delta_alerts", "", report.trend_comparison.delta_alerts])

    for item in report.alerts_by_source:
        writer.writerow(["alerts_by_source", item.label, item.count])
    for item in report.alerts_by_status:
        writer.writerow(["alerts_by_status", item.label, item.count])
    for item in report.alerts_by_risk_level:
        writer.writerow(["alerts_by_risk_level", item.label, item.count])
    for item in report.top_users:
        writer.writerow(["top_users", item.label, item.count])
    for item in report.top_teams:
        writer.writerow(["top_teams", item.label, item.count])

    return buffer.getvalue()
