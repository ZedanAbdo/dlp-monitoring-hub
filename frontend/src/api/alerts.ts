import { request } from "./http";
import type { Alert, AlertDetail, AlertFilters, AlertsResponse, AlertSortField, AlertUpdatePayload, ImportResponse, SortOrder } from "../types";

export type ListAlertsParams = {
  filters: AlertFilters;
  page: number;
  pageSize: number;
  sortBy: AlertSortField;
  sortOrder: SortOrder;
};

function buildQuery(params: ListAlertsParams): string {
  const query = new URLSearchParams();
  const { filters, page, pageSize, sortBy, sortOrder } = params;

  if (filters.source_system) query.set("source_system", filters.source_system);
  if (filters.severity_normalized) query.set("severity_normalized", filters.severity_normalized);
  if (filters.risk_level) query.set("risk_level", filters.risk_level);
  if (filters.status) query.set("status", filters.status);
  if (filters.user_email) query.set("user_email", filters.user_email);
  if (filters.start_date) query.set("start_date", filters.start_date);
  if (filters.end_date) query.set("end_date", filters.end_date);
  query.set("page", String(page));
  query.set("page_size", String(pageSize));
  query.set("sort_by", sortBy);
  query.set("sort_order", sortOrder);

  return query.toString();
}

export function listAlerts(params: ListAlertsParams): Promise<AlertsResponse> {
  return request<AlertsResponse>(`/api/alerts?${buildQuery(params)}`);
}

export function getAlert(id: number): Promise<AlertDetail> {
  return request<AlertDetail>(`/api/alerts/${id}`);
}

export function updateAlert(id: number, payload: AlertUpdatePayload): Promise<Alert> {
  return request<Alert>(`/api/alerts/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function importAlertsCsv(sourceSystem: string, file: File): Promise<ImportResponse> {
  const form = new FormData();
  form.append("source_system", sourceSystem);
  form.append("file", file);
  return request<ImportResponse>("/api/alerts/import-csv", {
    method: "POST",
    body: form,
  });
}
