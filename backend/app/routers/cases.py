from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth import CurrentUser, require_write_access
from app.db import get_db
from app.schemas import AlertCaseLinkRequest, CaseCreate, CaseDetailResponse, CaseListResponse, CaseRead, CaseSortField, CaseUpdate, SortOrder
from app.services import case_service

router = APIRouter(prefix="/cases", tags=["Cases"])


@router.get(
    "",
    response_model=CaseListResponse,
    summary="List cases",
    description="List analyst cases with pagination and sorting.",
)
def get_cases(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
    sort_by: CaseSortField = Query(default=CaseSortField.updated_at),
    sort_order: SortOrder = Query(default=SortOrder.desc),
    db: Session = Depends(get_db),
) -> CaseListResponse:
    return case_service.list_cases(db, page=page, page_size=page_size, sort_by=sort_by, sort_order=sort_order)


@router.get(
    "/{case_id}",
    response_model=CaseDetailResponse,
    summary="Get case",
    description="Fetch one case by its internal ID.",
)
def get_case(case_id: int, db: Session = Depends(get_db)) -> CaseDetailResponse:
    return case_service.get_case(db, case_id)


@router.post(
    "",
    response_model=CaseDetailResponse,
    status_code=201,
    summary="Create case",
    description="Create a new analyst case.",
)
def create_case(
    payload: CaseCreate,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_write_access),
) -> CaseDetailResponse:
    return case_service.create_case(db, payload)


@router.patch(
    "/{case_id}",
    response_model=CaseRead,
    summary="Update case",
    description="Update an existing analyst case.",
)
def patch_case(
    case_id: int,
    payload: CaseUpdate,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_write_access),
) -> CaseRead:
    return case_service.update_case(db, case_id, payload)


@router.post(
    "/{case_id}/alerts",
    response_model=CaseDetailResponse,
    summary="Link alerts to case",
    description="Manually attach one or more alerts to an existing case.",
)
def link_alerts_to_case(
    case_id: int,
    payload: AlertCaseLinkRequest,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_write_access),
) -> CaseDetailResponse:
    return case_service.link_alerts_to_case(db, case_id, payload)
