import { request } from "./http";
import type { Case, CaseDetail, CasesResponse, CaseSortField, CreateCasePayload, LinkAlertsToCasePayload, SortOrder, UpdateCasePayload } from "../types";

export type ListCasesParams = {
  page: number;
  pageSize: number;
  sortBy: CaseSortField;
  sortOrder: SortOrder;
};

export function listCases(params: ListCasesParams): Promise<CasesResponse> {
  const query = new URLSearchParams({
    page: String(params.page),
    page_size: String(params.pageSize),
    sort_by: params.sortBy,
    sort_order: params.sortOrder,
  });
  return request<CasesResponse>(`/api/cases?${query.toString()}`);
}

export function getCase(id: number): Promise<CaseDetail> {
  return request<CaseDetail>(`/api/cases/${id}`);
}

export function createCase(payload: CreateCasePayload): Promise<CaseDetail> {
  return request<CaseDetail>("/api/cases", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function updateCase(id: number, payload: UpdateCasePayload): Promise<Case> {
  return request<Case>(`/api/cases/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function linkAlertsToCase(id: number, payload: LinkAlertsToCasePayload): Promise<CaseDetail> {
  return request<CaseDetail>(`/api/cases/${id}/alerts`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}
