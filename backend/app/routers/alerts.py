from datetime import datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.auth import CurrentUser, require_write_access
from app.db import get_db
from app.schemas import (
    AlertDetailResponse,
    AlertEventRead,
    AlertEventStatus,
    AlertEventUpdate,
    AlertFilters,
    AlertListResponse,
    AlertSortField,
    ImportResponse,
    RiskLevel,
    SeverityLevel,
    SortOrder,
)
from app.services import alert_service

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get(
    "",
    response_model=AlertListResponse,
    summary="List alerts",
    description="List normalized alert events with filtering, pagination, and sorting.",
)
def get_alerts(
    source_system: str | None = Query(default=None),
    severity_normalized: SeverityLevel | None = Query(default=None),
    risk_level: RiskLevel | None = Query(default=None),
    status: AlertEventStatus | None = Query(default=None),
    user_email: str | None = Query(default=None),
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
    sort_by: AlertSortField = Query(default=AlertSortField.timestamp),
    sort_order: SortOrder = Query(default=SortOrder.desc),
    db: Session = Depends(get_db),
) -> AlertListResponse:
    filters = AlertFilters(
        source_system=source_system,
        severity_normalized=severity_normalized,
        risk_level=risk_level,
        status=status,
        user_email=user_email,
        start_date=start_date,
        end_date=end_date,
    )
    return alert_service.list_alerts(
        db,
        filters=filters,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get(
    "/{alert_id}",
    response_model=AlertDetailResponse,
    summary="Get alert",
    description="Fetch one normalized alert event by its internal ID.",
)
def get_alert(alert_id: int, db: Session = Depends(get_db)) -> AlertDetailResponse:
    return alert_service.get_alert(db, alert_id)


@router.patch(
    "/{alert_id}",
    response_model=AlertEventRead,
    summary="Update alert triage fields",
    description="Update analyst-managed triage fields for an alert.",
)
def patch_alert(
    alert_id: int,
    payload: AlertEventUpdate,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_write_access),
) -> AlertEventRead:
    return alert_service.update_alert(db, alert_id, payload)


@router.post(
    "/import-csv",
    response_model=ImportResponse,
    summary="Import alerts from CSV",
    description="Upload a CSV export from Strac, Purview, or Trustifi and import it into normalized alert events.",
)
async def import_alerts_csv(
    source_system: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_write_access),
) -> ImportResponse:
    content = await file.read()
    try:
        return alert_service.import_alerts_csv(
            db,
            source_system=source_system,
            file_name=file.filename or "upload.csv",
            content=content,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
