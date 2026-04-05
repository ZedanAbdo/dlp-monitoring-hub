import { request } from "./http";
import type { CurrentUser } from "../types";

export function getCurrentUser(): Promise<CurrentUser> {
  return request<CurrentUser>("/api/auth/me");
}
