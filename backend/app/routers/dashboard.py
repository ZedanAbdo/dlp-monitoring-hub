from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas import DashboardSummaryResponse, DashboardTrendsResponse
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get(
    "/summary",
    response_model=DashboardSummaryResponse,
    summary="Get dashboard summary",
    description="Return top-level metrics for alerts and cases.",
)
def get_dashboard_summary(db: Session = Depends(get_db)) -> DashboardSummaryResponse:
    return dashboard_service.get_dashboard_summary(db)


@router.get(
    "/trends",
    response_model=DashboardTrendsResponse,
    summary="Get dashboard trends",
    description="Return day-by-day alert volumes for the requested time window.",
)
def get_dashboard_trends(
    days: int = Query(default=7, ge=1, le=90),
    db: Session = Depends(get_db),
) -> DashboardTrendsResponse:
    return dashboard_service.get_dashboard_trends(db, days=days)
