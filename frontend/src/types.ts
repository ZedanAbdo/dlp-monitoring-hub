export type AlertStatus = "open" | "reviewing" | "awareness_issued" | "escalated" | "closed" | "false_positive";
export type RiskLevel = "low" | "medium" | "high" | "critical";
export type SeverityLevel = "informational" | "low" | "medium" | "high" | "critical" | "unknown";
export type SortOrder = "asc" | "desc";
export type UserRole = "analyst" | "manager" | "readonly_audit";
export type AlertSortField =
  | "timestamp"
  | "created_at"
  | "updated_at"
  | "severity_normalized"
  | "risk_level"
  | "status"
  | "source_system";
export type CaseStatus = "open" | "in_progress" | "pending" | "closed";
export type CaseSortField = "created_at" | "updated_at" | "title" | "status" | "risk_level";

export type Alert = {
  id: number;
  source_system: string;
  source_alert_id: string;
  timestamp: string;
  user_email: string;
  user_name: string;
  team_name: string;
  channel: string;
  asset_name: string;
  data_type_detected: string;
  severity_source: SeverityLevel;
  severity_normalized: SeverityLevel;
  description: string;
  raw_payload_json: string;
  status: AlertStatus;
  risk_level: RiskLevel;
  risk_reasoning: string;
  assignee: string;
  notes: string;
  created_at: string;
  updated_at: string;
};

export type LinkedCaseSummary = {
  id: number;
  title: string;
  status: CaseStatus;
  risk_level: RiskLevel;
  assignee: string;
};

export type AlertDetail = Alert & {
  linked_cases: LinkedCaseSummary[];
};

export type AlertsResponse = {
  total: number;
  page: number;
  page_size: number;
  sort_by: AlertSortField;
  sort_order: SortOrder;
  items: Alert[];
};

export type AlertFilters = {
  source_system: string;
  severity_normalized: string;
  risk_level: string;
  status: string;
  user_email: string;
  start_date: string;
  end_date: string;
};

export type AlertUpdatePayload = Partial<Pick<Alert, "status" | "risk_level" | "assignee" | "notes">>;

export type ImportResponse = {
  source_system: string;
  file_name: string;
  total_rows: number;
  imported: number;
  skipped: number;
  failed: number;
  skipped_duplicates: number;
  skipped_missing_id: number;
  errors: string[];
  message: string;
};

export type Case = {
  id: number;
  title: string;
  status: CaseStatus;
  risk_level: RiskLevel;
  assignee: string;
  summary: string;
  created_at: string;
  updated_at: string;
};

export type LinkedAlertSummary = {
  id: number;
  source_system: string;
  source_alert_id: string;
  user_email: string;
  data_type_detected: string;
  status: AlertStatus;
  risk_level: RiskLevel;
  timestamp: string;
};

export type CaseDetail = Case & {
  linked_alerts: LinkedAlertSummary[];
};

export type CasesResponse = {
  total: number;
  page: number;
  page_size: number;
  sort_by: CaseSortField;
  sort_order: SortOrder;
  items: Case[];
};

export type CreateCasePayload = {
  title: string;
  status?: CaseStatus;
  risk_level?: RiskLevel;
  assignee?: string;
  summary?: string;
  alert_ids?: number[];
};

export type UpdateCasePayload = Partial<CreateCasePayload>;

export type LinkAlertsToCasePayload = {
  alert_ids: number[];
};

export type DashboardSummary = {
  total_alerts: number;
  open_alerts: number;
  high_risk_alerts: number;
  critical_alerts: number;
  unassigned_alerts: number;
  total_cases: number;
  open_cases: number;
  alerts_by_source: Record<string, number>;
  alerts_by_status: Record<string, number>;
};

export type DashboardTrendPoint = {
  date: string;
  total_alerts: number;
  by_source: Record<string, number>;
};

export type DashboardTrends = {
  days: number;
  points: DashboardTrendPoint[];
};

export type CurrentUserPermissions = {
  can_write: boolean;
  can_access_sensitive_settings: boolean;
};

export type CurrentUser = {
  email: string;
  name: string;
  role: UserRole;
  permissions: CurrentUserPermissions;
};
