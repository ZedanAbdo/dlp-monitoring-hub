from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories import alert_repository
from app.schemas import (
    AlertDetailResponse,
    AlertEventRead,
    AlertEventUpdate,
    AlertFilters,
    LinkedCaseSummary,
    AlertListResponse,
    AlertSortField,
    ImportResponse,
    SortOrder,
)
from app.services.ingestion.service import import_csv_file


def list_alerts(
    db: Session,
    *,
    filters: AlertFilters,
    page: int,
    page_size: int,
    sort_by: AlertSortField,
    sort_order: SortOrder,
) -> AlertListResponse:
    if filters.start_date and filters.end_date and filters.start_date > filters.end_date:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="start_date must be before end_date")

    items, total = alert_repository.list_alerts(
        db,
        filters=filters,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return AlertListResponse(
        total=total,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        items=[AlertEventRead.model_validate(item) for item in items],
    )


def get_alert(db: Session, alert_id: int) -> AlertDetailResponse:
    alert = alert_repository.get_alert_by_id(db, alert_id)
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return AlertDetailResponse(
        **AlertEventRead.model_validate(alert).model_dump(),
        linked_cases=[LinkedCaseSummary.model_validate(link.case) for link in alert.case_links],
    )


def update_alert(db: Session, alert_id: int, payload: AlertEventUpdate) -> AlertEventRead:
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="At least one field must be provided")
    if payload.assignee is not None and len(payload.assignee.strip()) > 255:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="assignee must be 255 characters or fewer")
    if "assignee" in updates and updates["assignee"] is not None:
        updates["assignee"] = updates["assignee"].strip()

    alert = alert_repository.get_alert_by_id(db, alert_id)
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    updated = alert_repository.update_alert(db, alert, AlertEventUpdate(**updates))
    return AlertEventRead.model_validate(updated)


def import_alerts_csv(db: Session, *, source_system: str, file_name: str, content: bytes) -> ImportResponse:
    summary = import_csv_file(db, source_system=source_system, file_name=file_name, content=content)
    return ImportResponse(
        source_system=summary.source_system,
        file_name=summary.file_name,
        total_rows=summary.total_rows,
        imported=summary.imported,
        skipped=summary.skipped,
        failed=summary.failed,
        skipped_duplicates=summary.skipped_duplicates,
        skipped_missing_id=summary.skipped_missing_id,
        errors=summary.errors,
        message=(
            f"Processed {summary.total_rows} rows from {summary.file_name}: "
            f"{summary.imported} imported, {summary.skipped} skipped, {summary.failed} failed"
        ),
    )
