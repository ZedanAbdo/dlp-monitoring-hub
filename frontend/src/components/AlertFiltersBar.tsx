import type { AlertFilters } from "../types";

type AlertFiltersBarProps = {
  filters: AlertFilters;
  onChange: (filters: AlertFilters) => void;
  onApply: () => void;
  onReset: () => void;
};

function AlertFiltersBar({ filters, onChange, onApply, onReset }: AlertFiltersBarProps) {
  function update<K extends keyof AlertFilters>(key: K, value: AlertFilters[K]) {
    onChange({ ...filters, [key]: value });
  }

  return (
    <section className="panel">
      <div className="panel-header">
        <h3>Alert filters</h3>
      </div>
      <div className="filter-grid">
        <label>
          Source
          <select value={filters.source_system} onChange={(event) => update("source_system", event.target.value)}>
            <option value="">All sources</option>
            <option value="strac">Strac</option>
            <option value="purview">Purview</option>
            <option value="trustifi">Trustifi</option>
          </select>
        </label>
        <label>
          Severity
          <select
            value={filters.severity_normalized}
            onChange={(event) => update("severity_normalized", event.target.value)}
          >
            <option value="">All severities</option>
            <option value="informational">Informational</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="critical">Critical</option>
          </select>
        </label>
        <label>
          Risk
          <select value={filters.risk_level} onChange={(event) => update("risk_level", event.target.value)}>
            <option value="">All risk levels</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="critical">Critical</option>
          </select>
        </label>
        <label>
          Status
          <select value={filters.status} onChange={(event) => update("status", event.target.value)}>
            <option value="">All statuses</option>
            <option value="open">Open</option>
            <option value="reviewing">Reviewing</option>
            <option value="awareness_issued">Awareness Issued</option>
            <option value="escalated">Escalated</option>
            <option value="closed">Closed</option>
            <option value="false_positive">False Positive</option>
          </select>
        </label>
        <label>
          User email
          <input
            placeholder="Search by user email"
            value={filters.user_email}
            onChange={(event) => update("user_email", event.target.value)}
          />
        </label>
        <label>
          Start date and time
          <input type="datetime-local" value={filters.start_date} onChange={(event) => update("start_date", event.target.value)} />
        </label>
        <label>
          End date and time
          <input type="datetime-local" value={filters.end_date} onChange={(event) => update("end_date", event.target.value)} />
        </label>
      </div>
      <div className="filter-actions">
        <button type="button" onClick={onApply}>
          Apply
        </button>
        <button type="button" className="secondary-button" onClick={onReset}>
          Clear
        </button>
      </div>
    </section>
  );
}

export default AlertFiltersBar;
