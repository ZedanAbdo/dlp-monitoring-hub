import { useEffect, useMemo, useState } from "react";
import type { AlertDetail, AlertStatus, AlertUpdatePayload, RiskLevel } from "../types";
import { formatDateTime, titleCase } from "../lib/format";
import StatusBadge from "./StatusBadge";

type AlertDetailDrawerProps = {
  alert: AlertDetail | null;
  canEdit: boolean;
  onClose: () => void;
  onDirtyChange: (dirty: boolean) => void;
  onSave: (payload: AlertUpdatePayload) => Promise<void>;
};

type TriageFormState = {
  status: AlertStatus;
  risk_level: RiskLevel;
  assignee: string;
  notes: string;
};

function AlertDetailDrawer({ alert, canEdit, onClose, onDirtyChange, onSave }: AlertDetailDrawerProps) {
  const [form, setForm] = useState<TriageFormState | null>(null);
  const [saving, setSaving] = useState(false);
  const [expandedRawPayload, setExpandedRawPayload] = useState(false);

  useEffect(() => {
    if (!alert) {
      setForm(null);
      onDirtyChange(false);
      return;
    }

    setForm({
      status: alert.status,
      risk_level: alert.risk_level,
      assignee: alert.assignee,
      notes: alert.notes,
    });
    setExpandedRawPayload(false);
    onDirtyChange(false);
  }, [alert, onDirtyChange]);

  const isDirty = useMemo(() => {
    if (!alert || !form) {
      return false;
    }
    return (
      form.status !== alert.status ||
      form.risk_level !== alert.risk_level ||
      form.assignee !== alert.assignee ||
      form.notes !== alert.notes
    );
  }, [alert, form]);

  useEffect(() => {
    onDirtyChange(isDirty);
  }, [isDirty, onDirtyChange]);

  useEffect(() => {
    function handleBeforeUnload(event: BeforeUnloadEvent) {
      if (!isDirty) {
        return;
      }
      event.preventDefault();
      event.returnValue = "";
    }

    window.addEventListener("beforeunload", handleBeforeUnload);
    return () => window.removeEventListener("beforeunload", handleBeforeUnload);
  }, [isDirty]);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!form || !isDirty || !canEdit) {
      return;
    }

    setSaving(true);
    try {
      await onSave(form);
    } finally {
      setSaving(false);
    }
  }

  function handleClose() {
    if (isDirty && !window.confirm("You have unsaved triage changes. Discard them and close?")) {
      return;
    }
    onClose();
  }

  function prettyRawPayload(value: string): string {
    try {
      return JSON.stringify(JSON.parse(value), null, 2);
    } catch {
      return value;
    }
  }

  return (
    <aside className={`detail-drawer ${alert ? "open" : ""}`}>
      <div className="detail-header">
        <div>
          <h3>Alert details</h3>
          <p>{alert ? alert.source_alert_id : "Select an alert from the queue"}</p>
        </div>
        <button type="button" className="secondary-button" onClick={handleClose}>
          Close
        </button>
      </div>

      {alert && form ? (
        <div className="detail-content">
          <section className="detail-section">
            <h4>Overview</h4>
            <dl className="detail-list">
              <div><dt>Source</dt><dd>{titleCase(alert.source_system)}</dd></div>
              <div><dt>User</dt><dd>{alert.user_email}</dd></div>
              <div><dt>User name</dt><dd>{alert.user_name || "Not available"}</dd></div>
              <div><dt>Detected data</dt><dd>{alert.data_type_detected || "Not available"}</dd></div>
              <div><dt>Channel</dt><dd>{alert.channel || "Not available"}</dd></div>
              <div><dt>Asset</dt><dd>{alert.asset_name || "Not available"}</dd></div>
            </dl>
          </section>

          <section className="detail-section">
            <h4>Audit</h4>
            <p><strong>Occurred:</strong> {formatDateTime(alert.timestamp)}</p>
            <p><strong>Created:</strong> {formatDateTime(alert.created_at)}</p>
            <p><strong>Last updated:</strong> {formatDateTime(alert.updated_at)}</p>
          </section>

          <section className="detail-section">
            <h4>Current state</h4>
            <div className="detail-badges">
              <StatusBadge value={alert.status} variant="status" />
              <StatusBadge value={alert.risk_level} variant="risk" />
              <StatusBadge value={alert.severity_normalized} variant="severity" />
            </div>
          </section>

          <section className="detail-section">
            <h4>Manual Triage</h4>
            {!canEdit ? <p className="inline-hint">Readonly audit access is active. Triage edits are disabled.</p> : null}
            <form className="stack-form" onSubmit={handleSubmit}>
              <label>
                Status
                <select
                  value={form.status}
                  disabled={!canEdit}
                  onChange={(event) => setForm((current) => current ? { ...current, status: event.target.value as AlertStatus } : current)}
                >
                  <option value="open">Open</option>
                  <option value="reviewing">Reviewing</option>
                  <option value="awareness_issued">Awareness Issued</option>
                  <option value="escalated">Escalated</option>
                  <option value="closed">Closed</option>
                  <option value="false_positive">False Positive</option>
                </select>
              </label>
              <label>
                Risk level
                <select
                  value={form.risk_level}
                  disabled={!canEdit}
                  onChange={(event) => setForm((current) => current ? { ...current, risk_level: event.target.value as RiskLevel } : current)}
                >
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="critical">Critical</option>
                </select>
              </label>
              <label>
                Assignee
                <input
                  value={form.assignee}
                  disabled={!canEdit}
                  onChange={(event) => setForm((current) => current ? { ...current, assignee: event.target.value } : current)}
                />
              </label>
              <label>
                Notes
                <textarea
                  rows={5}
                  value={form.notes}
                  disabled={!canEdit}
                  onChange={(event) => setForm((current) => current ? { ...current, notes: event.target.value } : current)}
                />
              </label>
              <div className="drawer-actions">
                <button type="submit" disabled={!canEdit || !isDirty || saving}>
                  {saving ? "Saving..." : "Save triage"}
                </button>
                {canEdit && isDirty ? <span className="dirty-indicator">Unsaved changes</span> : <span className="saved-indicator">{canEdit ? "Saved" : "View only"}</span>}
              </div>
            </form>
          </section>

          <section className="detail-section">
            <h4>Risk reasoning</h4>
            <p>{alert.risk_reasoning || "No risk reasoning has been recorded for this alert."}</p>
          </section>

          <section className="detail-section">
            <h4>Linked cases</h4>
            {alert.linked_cases.length ? (
              <div className="linked-list">
                {alert.linked_cases.map((item) => (
                  <article key={item.id} className="linked-item">
                    <div>
                      <strong>{item.title}</strong>
                      <div className="cell-subtext">Case #{item.id}</div>
                    </div>
                    <div className="detail-badges compact">
                      <StatusBadge value={item.status} variant="status" />
                      <StatusBadge value={item.risk_level} variant="risk" />
                    </div>
                  </article>
                ))}
              </div>
            ) : (
              <p>This alert is not linked to a case yet.</p>
            )}
          </section>

          <section className="detail-section">
            <h4>Description</h4>
            <p>{alert.description || "No additional description is available for this alert."}</p>
          </section>

          <section className="detail-section">
            <details open={expandedRawPayload} onToggle={(event) => setExpandedRawPayload((event.target as HTMLDetailsElement).open)}>
              <summary>Raw source metadata</summary>
              <pre className="raw-payload">{prettyRawPayload(alert.raw_payload_json)}</pre>
            </details>
          </section>
        </div>
      ) : (
        <div className="detail-empty">Select an alert from the table to review its details and triage fields.</div>
      )}
    </aside>
  );
}

export default AlertDetailDrawer;
