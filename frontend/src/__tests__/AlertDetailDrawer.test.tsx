import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import AlertDetailDrawer from "../components/AlertDetailDrawer";
import type { AlertDetail } from "../types";


const alert: AlertDetail = {
  id: 1,
  source_system: "strac",
  source_alert_id: "str-1001",
  timestamp: "2026-04-03T10:00:00Z",
  user_email: "ava.mitchell@fictional.example",
  user_name: "Ava Mitchell",
  team_name: "Finance",
  channel: "Slack public channel",
  asset_name: "finance-rollup.csv",
  data_type_detected: "regulated financial data",
  severity_source: "high",
  severity_normalized: "high",
  description: "Finance rollup shared to a broadly visible workspace.",
  raw_payload_json: "{\"workspace\":\"corp-wide\"}",
  status: "reviewing",
  risk_level: "high",
  risk_reasoning: "Repeated user activity across sources increases risk.",
  assignee: "",
  notes: "",
  created_at: "2026-04-03T10:00:00Z",
  updated_at: "2026-04-03T10:00:00Z",
  linked_cases: [],
};


describe("AlertDetailDrawer", () => {
  it("renders and saves triage changes", async () => {
    const onSave = vi.fn().mockResolvedValue(undefined);
    const onClose = vi.fn();
    const onDirtyChange = vi.fn();

    render(
      <AlertDetailDrawer
        alert={alert}
        canEdit
        onClose={onClose}
        onDirtyChange={onDirtyChange}
        onSave={onSave}
      />,
    );

    fireEvent.change(screen.getByLabelText("Status"), { target: { value: "escalated" } });
    fireEvent.change(screen.getByLabelText("Assignee"), { target: { value: "casey.analyst@fictional.example" } });
    fireEvent.change(screen.getByLabelText("Notes"), { target: { value: "Escalated after review" } });
    fireEvent.click(screen.getByRole("button", { name: "Save triage" }));

    await waitFor(() =>
      expect(onSave).toHaveBeenCalledWith({
        status: "escalated",
        risk_level: "high",
        assignee: "casey.analyst@fictional.example",
        notes: "Escalated after review",
      }),
    );
  });

  it("shows readonly state when editing is disabled", () => {
    render(
      <AlertDetailDrawer
        alert={alert}
        canEdit={false}
        onClose={vi.fn()}
        onDirtyChange={vi.fn()}
        onSave={vi.fn()}
      />,
    );

    expect(screen.getByText("Readonly audit access is active. Triage edits are disabled.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Save triage" })).toBeDisabled();
  });
});
