import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import AlertsPage from "../pages/AlertsPage";


vi.mock("../auth/CurrentUserContext", () => ({
  useCurrentUser: () => ({
    user: {
      email: "casey.analyst@fictional.example",
      name: "Casey Analyst",
      role: "analyst",
      permissions: {
        can_write: true,
        can_access_sensitive_settings: false,
      },
    },
    loading: false,
    error: "",
  }),
}));

vi.mock("../api", () => ({
  listAlerts: vi.fn().mockResolvedValue({
    total: 2,
    page: 1,
    page_size: 20,
    sort_by: "timestamp",
    sort_order: "desc",
    items: [
      {
        id: 1,
        source_system: "strac",
        source_alert_id: "str-1001",
        timestamp: "2026-04-03T10:00:00Z",
        user_email: "ava.mitchell@fictional.example",
        user_name: "Ava Mitchell",
        team_name: "Finance",
        channel: "Slack",
        asset_name: "finance-rollup.csv",
        data_type_detected: "regulated financial data",
        severity_source: "high",
        severity_normalized: "high",
        description: "Alert one",
        raw_payload_json: "{}",
        status: "reviewing",
        risk_level: "high",
        risk_reasoning: "Reasoning one",
        assignee: "casey.analyst@fictional.example",
        notes: "",
        created_at: "2026-04-03T10:00:00Z",
        updated_at: "2026-04-03T10:00:00Z",
      },
      {
        id: 2,
        source_system: "purview",
        source_alert_id: "pvw-2001",
        timestamp: "2026-04-03T09:00:00Z",
        user_email: "maya.rivera@fictional.example",
        user_name: "Maya Rivera",
        team_name: "Legal",
        channel: "Exchange Online",
        asset_name: "nda-draft.docx",
        data_type_detected: "confidential document",
        severity_source: "medium",
        severity_normalized: "medium",
        description: "Alert two",
        raw_payload_json: "{}",
        status: "open",
        risk_level: "medium",
        risk_reasoning: "Reasoning two",
        assignee: "",
        notes: "",
        created_at: "2026-04-03T09:00:00Z",
        updated_at: "2026-04-03T09:00:00Z",
      },
    ],
  }),
  listCases: vi.fn().mockResolvedValue({
    total: 0,
    page: 1,
    page_size: 100,
    sort_by: "updated_at",
    sort_order: "desc",
    items: [],
  }),
  getAlert: vi.fn(),
  importAlertsCsv: vi.fn(),
  updateAlert: vi.fn(),
  createCase: vi.fn(),
  linkAlertsToCase: vi.fn(),
}));


describe("AlertsPage", () => {
  it("renders the alerts table with returned rows", async () => {
    render(<AlertsPage />);

    await waitFor(() => expect(screen.getByText("ava.mitchell@fictional.example")).toBeInTheDocument());

    expect(screen.getByText("maya.rivera@fictional.example")).toBeInTheDocument();
    expect(screen.getByText("regulated financial data")).toBeInTheDocument();
    expect(screen.getByText("confidential document")).toBeInTheDocument();
  });
});
