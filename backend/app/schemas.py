from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from app.auth import UserRole
from app.models import AlertEventStatus, CaseStatus, RiskLevel, SeverityLevel


class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"


class AlertSortField(str, Enum):
    timestamp = "timestamp"
    created_at = "created_at"
    updated_at = "updated_at"
    severity_normalized = "severity_normalized"
    risk_level = "risk_level"
    status = "status"
    source_system = "source_system"


class CaseSortField(str, Enum):
    created_at = "created_at"
    updated_at = "updated_at"
    title = "title"
    status = "status"
    risk_level = "risk_level"


class AlertEventBase(BaseModel):
    source_system: str
    source_alert_id: str
    timestamp: datetime
    user_email: str
    user_name: str = ""
    team_name: str = ""
    channel: str = ""
    asset_name: str = ""
    data_type_detected: str = ""
    severity_source: SeverityLevel = SeverityLevel.unknown
    severity_normalized: SeverityLevel = SeverityLevel.medium
    description: str = ""
    raw_payload_json: str = "{}"
    status: AlertEventStatus = AlertEventStatus.open
    risk_level: RiskLevel = RiskLevel.medium
    risk_reasoning: str = ""
    assignee: str = ""
    notes: str = ""


class AlertEventCreate(AlertEventBase):
    pass


class AlertEventRead(AlertEventBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AlertEventUpdate(BaseModel):
    status: AlertEventStatus | None = None
    risk_level: RiskLevel | None = None
    assignee: str | None = None
    notes: str | None = None

    model_config = ConfigDict(extra="forbid")


class AlertFilters(BaseModel):
    source_system: str | None = None
    severity_normalized: SeverityLevel | None = None
    risk_level: RiskLevel | None = None
    status: AlertEventStatus | None = None
    user_email: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None


class AlertListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    sort_by: AlertSortField
    sort_order: SortOrder
    items: list[AlertEventRead]


class CaseBase(BaseModel):
    title: str
    status: CaseStatus = CaseStatus.open
    risk_level: RiskLevel = RiskLevel.medium
    assignee: str = ""
    summary: str = ""


class CaseCreate(CaseBase):
    alert_ids: list[int] = Field(default_factory=list)


class CaseRead(CaseBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CaseUpdate(BaseModel):
    title: str | None = None
    status: CaseStatus | None = None
    risk_level: RiskLevel | None = None
    assignee: str | None = None
    summary: str | None = None


class CaseListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    sort_by: CaseSortField
    sort_order: SortOrder
    items: list[CaseRead]


class AlertCaseLinkBase(BaseModel):
    alert_id: int
    case_id: int


class AlertCaseLinkCreate(AlertCaseLinkBase):
    pass


class AlertCaseLinkRead(AlertCaseLinkBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class AlertCaseLinkRequest(BaseModel):
    alert_ids: list[int] = Field(default_factory=list, min_length=1)


class ImportResponse(BaseModel):
    source_system: str
    file_name: str
    total_rows: int
    imported: int
    skipped: int
    failed: int
    skipped_duplicates: int = 0
    skipped_missing_id: int = 0
    errors: list[str] = Field(default_factory=list)
    message: str


class ReportFormat(str, Enum):
    json = "json"
    csv = "csv"


class ReportCountItem(BaseModel):
    label: str
    count: int


class WeeklyTrendComparison(BaseModel):
    previous_period_start: date
    previous_period_end: date
    current_total_alerts: int
    previous_total_alerts: int
    delta_alerts: int


class WeeklyReportResponse(BaseModel):
    start_date: date
    end_date: date
    total_alerts_ingested: int
    alerts_by_source: list[ReportCountItem]
    alerts_by_status: list[ReportCountItem]
    alerts_by_risk_level: list[ReportCountItem]
    top_users: list[ReportCountItem]
    top_teams: list[ReportCountItem]
    false_positive_count: int
    escalated_count: int
    cases_created: int
    trend_comparison: WeeklyTrendComparison | None = None


class DashboardSummaryResponse(BaseModel):
    total_alerts: int
    open_alerts: int
    high_risk_alerts: int
    critical_alerts: int
    unassigned_alerts: int
    total_cases: int
    open_cases: int
    alerts_by_source: dict[str, int]
    alerts_by_status: dict[str, int]


class DashboardTrendPoint(BaseModel):
    date: date
    total_alerts: int
    by_source: dict[str, int]


class DashboardTrendsResponse(BaseModel):
    days: int
    points: list[DashboardTrendPoint]


class HealthResponse(BaseModel):
    status: str
    app_name: str


class CurrentUserPermissions(BaseModel):
    can_write: bool
    can_access_sensitive_settings: bool


class CurrentUserResponse(BaseModel):
    email: str
    name: str
    role: UserRole
    permissions: CurrentUserPermissions


class SensitiveAreaPlaceholderResponse(BaseModel):
    area: str
    status: str
    message: str
    visible_to_role: UserRole


class LinkedCaseSummary(BaseModel):
    id: int
    title: str
    status: CaseStatus
    risk_level: RiskLevel
    assignee: str = ""

    model_config = ConfigDict(from_attributes=True)


class LinkedAlertSummary(BaseModel):
    id: int
    source_system: str
    source_alert_id: str
    user_email: str
    data_type_detected: str = ""
    status: AlertEventStatus
    risk_level: RiskLevel
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


class AlertDetailResponse(AlertEventRead):
    linked_cases: list[LinkedCaseSummary] = Field(default_factory=list)


class CaseDetailResponse(CaseRead):
    linked_alerts: list[LinkedAlertSummary] = Field(default_factory=list)


# Compatibility aliases for parts of the current MVP frontend.
AlertRead = AlertEventRead
AlertUpdate = AlertEventUpdate
AlertCreate = AlertEventCreate
