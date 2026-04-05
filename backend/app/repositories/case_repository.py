from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import AlertCaseLink, Case, CaseStatus
from app.schemas import CaseCreate, CaseSortField, CaseUpdate, SortOrder


SORT_COLUMN_MAP = {
    CaseSortField.created_at: Case.created_at,
    CaseSortField.updated_at: Case.updated_at,
    CaseSortField.title: Case.title,
    CaseSortField.status: Case.status,
    CaseSortField.risk_level: Case.risk_level,
}


def list_cases(
    db: Session,
    *,
    page: int,
    page_size: int,
    sort_by: CaseSortField,
    sort_order: SortOrder,
) -> tuple[list[Case], int]:
    sort_column = SORT_COLUMN_MAP[sort_by]
    order_clause = sort_column.asc() if sort_order == SortOrder.asc else sort_column.desc()

    query = select(Case).order_by(order_clause, Case.id.desc()).offset((page - 1) * page_size).limit(page_size)
    items = list(db.scalars(query).all())
    total = db.scalar(select(func.count(Case.id))) or 0
    return items, total


def get_case_by_id(db: Session, case_id: int) -> Case | None:
    return db.scalar(
        select(Case)
        .options(selectinload(Case.alert_links).selectinload(AlertCaseLink.alert))
        .where(Case.id == case_id)
    )


def create_case(db: Session, payload: CaseCreate) -> Case:
    case = Case(**payload.model_dump(exclude={"alert_ids"}))
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


def update_case(db: Session, case: Case, payload: CaseUpdate) -> Case:
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(case, field, value)
    case.updated_at = datetime.utcnow()
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


def case_exists(db: Session, case_id: int) -> bool:
    return db.scalar(select(func.count(Case.id)).where(Case.id == case_id)) not in (None, 0)


def count_cases(db: Session) -> int:
    return db.scalar(select(func.count(Case.id))) or 0


def count_open_cases(db: Session) -> int:
    return db.scalar(select(func.count(Case.id)).where(Case.status != CaseStatus.closed)) or 0
