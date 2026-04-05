from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories import alert_repository, case_repository, link_repository
from app.schemas import (
    AlertCaseLinkRequest,
    CaseCreate,
    CaseDetailResponse,
    CaseListResponse,
    CaseRead,
    CaseSortField,
    CaseUpdate,
    LinkedAlertSummary,
    SortOrder,
)


def list_cases(
    db: Session,
    *,
    page: int,
    page_size: int,
    sort_by: CaseSortField,
    sort_order: SortOrder,
) -> CaseListResponse:
    items, total = case_repository.list_cases(
        db,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return CaseListResponse(
        total=total,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        items=[CaseRead.model_validate(item) for item in items],
    )


def get_case(db: Session, case_id: int) -> CaseDetailResponse:
    case = case_repository.get_case_by_id(db, case_id)
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
    return CaseDetailResponse(
        **CaseRead.model_validate(case).model_dump(),
        linked_alerts=[LinkedAlertSummary.model_validate(link.alert) for link in case.alert_links],
    )


def create_case(db: Session, payload: CaseCreate) -> CaseDetailResponse:
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="title is required")
    payload.title = title
    payload.assignee = payload.assignee.strip()
    payload.summary = payload.summary.strip()

    if payload.alert_ids:
        alerts = alert_repository.get_alerts_by_ids(db, payload.alert_ids)
        if len(alerts) != len(set(payload.alert_ids)):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="One or more alert IDs are invalid")

    case = case_repository.create_case(db, payload)
    if payload.alert_ids:
        link_repository.create_links(db, case_id=case.id, alert_ids=list(dict.fromkeys(payload.alert_ids)))
    return get_case(db, case.id)


def update_case(db: Session, case_id: int, payload: CaseUpdate) -> CaseRead:
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="At least one field must be provided")
    if "title" in updates and not (updates["title"] or "").strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="title cannot be empty")
    if payload.title is not None:
        payload.title = payload.title.strip()
    if payload.assignee is not None:
        payload.assignee = payload.assignee.strip()
    if payload.summary is not None:
        payload.summary = payload.summary.strip()

    case = case_repository.get_case_by_id(db, case_id)
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
    updated = case_repository.update_case(db, case, payload)
    return CaseRead.model_validate(updated)


def link_alerts_to_case(db: Session, case_id: int, payload: AlertCaseLinkRequest) -> CaseDetailResponse:
    case = case_repository.get_case_by_id(db, case_id)
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")

    alerts = alert_repository.get_alerts_by_ids(db, payload.alert_ids)
    if len(alerts) != len(set(payload.alert_ids)):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="One or more alert IDs are invalid")

    link_repository.create_links(db, case_id=case_id, alert_ids=list(dict.fromkeys(payload.alert_ids)))
    return get_case(db, case_id)
