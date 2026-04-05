import { useState } from "react";
import type { CreateCasePayload, RiskLevel } from "../types";

type CaseFormProps = {
  canSubmit?: boolean;
  onSubmit: (payload: CreateCasePayload) => Promise<void>;
  onCancel: () => void;
};

function CaseForm({ canSubmit = true, onSubmit, onCancel }: CaseFormProps) {
  const [form, setForm] = useState<CreateCasePayload>({
    title: "",
    assignee: "",
    risk_level: "medium",
    summary: "",
    status: "open",
  });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!canSubmit) {
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      await onSubmit(form);
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Unable to create case");
    } finally {
      setSubmitting(false);
    }
  }

  function setRiskLevel(value: string) {
    setForm((current) => ({ ...current, risk_level: value as RiskLevel }));
  }

  return (
    <form className="stack-form" onSubmit={handleSubmit}>
      {!canSubmit ? <p className="inline-hint">Readonly audit access is active. Case creation is disabled.</p> : null}
      <label>
        Title
        <input
          required
          placeholder="Example: Repeated external sharing review"
          disabled={!canSubmit}
          value={form.title}
          onChange={(event) => setForm((current) => ({ ...current, title: event.target.value }))}
        />
      </label>
      <label>
        Assignee
        <input
          placeholder="analyst@fictional.example"
          disabled={!canSubmit}
          value={form.assignee}
          onChange={(event) => setForm((current) => ({ ...current, assignee: event.target.value }))}
        />
      </label>
      <label>
        Risk level
        <select disabled={!canSubmit} value={form.risk_level} onChange={(event) => setRiskLevel(event.target.value)}>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="critical">Critical</option>
        </select>
      </label>
      <label>
        Summary
        <textarea
          placeholder="Summarize why these alerts belong together and what the analyst should review."
          disabled={!canSubmit}
          rows={4}
          value={form.summary}
          onChange={(event) => setForm((current) => ({ ...current, summary: event.target.value }))}
        />
      </label>
      {error ? <p className="inline-error">{error}</p> : null}
      <div className="modal-actions">
        <button type="submit" disabled={!canSubmit || submitting}>
          {submitting ? "Creating..." : "Create case"}
        </button>
        <button type="button" className="secondary-button" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  );
}

export default CaseForm;
