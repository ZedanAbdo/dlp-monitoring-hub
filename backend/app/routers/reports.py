from datetime import date

from fastapi import APIRouter, Depends, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas import ReportFormat, WeeklyReportResponse
from app.services.reporting import build_weekly_report, render_weekly_report_csv

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get(
    "/weekly",
    response_model=WeeklyReportResponse,
    summary="Get weekly operational report",
    description="Return weekly operational reporting for a specific explicit date range. Add format=csv for CSV export.",
)
def get_weekly_report(
    start: date = Query(..., description="Inclusive report start date in YYYY-MM-DD format."),
    end: date = Query(..., description="Inclusive report end date in YYYY-MM-DD format."),
    format: ReportFormat = Query(default=ReportFormat.json),
    db: Session = Depends(get_db),
) -> WeeklyReportResponse | PlainTextResponse:
    report = build_weekly_report(db, start=start, end=end)
    if format == ReportFormat.csv:
        filename = f"weekly-report-{start.isoformat()}-{end.isoformat()}.csv"
        return PlainTextResponse(
            content=render_weekly_report_csv(report),
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    return report
