import { request } from "./http";
import type { DashboardSummary, DashboardTrends } from "../types";

export function getDashboardSummary(): Promise<DashboardSummary> {
  return request<DashboardSummary>("/api/dashboard/summary");
}

export function getDashboardTrends(days = 7): Promise<DashboardTrends> {
  return request<DashboardTrends>(`/api/dashboard/trends?days=${days}`);
}
