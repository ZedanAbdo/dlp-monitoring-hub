import { useEffect, useMemo, useState } from "react";
import { getDashboardSummary, getDashboardTrends, listAlerts } from "../api";
import DataTable from "../components/DataTable";
import PageHeader from "../components/PageHeader";
import StatePanel from "../components/StatePanel";
import StatusBadge from "../components/StatusBadge";
import SummaryCard from "../components/SummaryCard";
import { formatDate, formatDateTime, titleCase } from "../lib/format";
import type { Alert, AlertFilters, DashboardSummary, DashboardTrends } from "../types";

const emptyFilters: AlertFilters = {
  source_system: "",
  severity_normalized: "",
  risk_level: "",
  status: "",
  user_email: "",
  start_date: "",
  end_date: "",
};

function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [trends, setTrends] = useState<DashboardTrends | null>(null);
  const [recentAlerts, setRecentAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      setLoading(true);
      setError("");
      try {
        const [summaryResponse, trendsResponse, alertsResponse] = await Promise.all([
          getDashboardSummary(),
          getDashboardTrends(7),
          listAlerts({
            filters: emptyFilters,
            page: 1,
            pageSize: 8,
            sortBy: "timestamp",
            sortOrder: "desc",
          }),
        ]);
        setSummary(summaryResponse);
        setTrends(trendsResponse);
        setRecentAlerts(alertsResponse.items);
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Unable to load dashboard");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, []);

  const statusRows = useMemo(
    () => Object.entries(summary?.alerts_by_status ?? {}).map(([label, value]) => ({ label, value })),
    [summary],
  );
  const sourceRows = useMemo(
    () => Object.entries(summary?.alerts_by_source ?? {}).map(([label, value]) => ({ label, value })),
    [summary],
  );

  if (loading) {
    return <StatePanel title="Loading dashboard" message="Fetching summary metrics and recent activity." />;
  }

  if (error) {
    return <StatePanel title="Dashboard unavailable" message={error} tone="error" />;
  }

  return (
    <div className="page-stack">
      <PageHeader
        title="Dashboard"
        description="A single view of alert volume, source coverage, analyst workload, and recent high-risk activity."
      />

      <section className="summary-grid">
        <SummaryCard label="Total alerts" value={summary?.total_alerts ?? 0} />
        <SummaryCard label="Active alerts" value={summary?.open_alerts ?? 0} />
        <SummaryCard label="High-risk alerts" value={summary?.high_risk_alerts ?? 0} tone="warning" />
        <SummaryCard label="Critical risk alerts" value={summary?.critical_alerts ?? 0} tone="danger" />
        <SummaryCard label="Total cases" value={summary?.total_cases ?? 0} />
        <SummaryCard label="Open cases" value={summary?.open_cases ?? 0} />
      </section>

      <section className="panel-grid">
        <section className="panel">
          <div className="panel-header">
            <h3>Alert counts by status</h3>
          </div>
          {statusRows.length === 0 ? (
            <StatePanel title="No status data" message="Status counts will appear once alerts are imported." />
          ) : (
            <div className="metric-list">
              {statusRows.map((row) => (
                <div className="metric-row" key={row.label}>
                  <StatusBadge value={row.label} variant="status" />
                  <strong>{row.value}</strong>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="panel">
          <div className="panel-header">
            <h3>Alert counts by source</h3>
          </div>
          {sourceRows.length === 0 ? (
            <StatePanel title="No source data" message="Source distribution will appear once alerts are imported." />
          ) : (
            <div className="metric-list">
              {sourceRows.map((row) => (
                <div className="metric-row" key={row.label}>
                  <span>{titleCase(row.label)}</span>
                  <strong>{row.value}</strong>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="panel">
          <div className="panel-header">
            <h3>Recent volume</h3>
          </div>
          {trends?.points.length ? (
            <div className="metric-list">
              {trends.points.map((point) => (
                <div className="metric-row" key={point.date}>
                  <span>{formatDate(point.date)}</span>
                  <strong>{point.total_alerts}</strong>
                </div>
              ))}
            </div>
          ) : (
            <StatePanel title="No trend data" message="Recent volume will appear after alerts are ingested." />
          )}
        </section>
      </section>

      <section className="panel">
        <div className="panel-header">
          <h3>Recent alerts</h3>
        </div>
        <DataTable
          columns={[
            { key: "source", header: "Source", render: (alert) => titleCase(alert.source_system) },
            { key: "user", header: "User", render: (alert) => alert.user_email },
            { key: "data_type", header: "Detected data", render: (alert) => alert.data_type_detected || "Not available" },
            { key: "status", header: "Status", render: (alert) => <StatusBadge value={alert.status} variant="status" /> },
            { key: "risk", header: "Risk", render: (alert) => <StatusBadge value={alert.risk_level} variant="risk" /> },
            { key: "time", header: "Observed", render: (alert) => formatDateTime(alert.timestamp) },
          ]}
          rows={recentAlerts}
          getRowKey={(alert) => alert.id}
          emptyMessage="No recent alerts yet."
        />
      </section>
    </div>
  );
}

export default DashboardPage;
