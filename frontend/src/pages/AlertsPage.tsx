import { useEffect, useState } from "react";
import { createCase, getAlert, importAlertsCsv, linkAlertsToCase, listAlerts, listCases, updateAlert } from "../api";
import { useCurrentUser } from "../auth/CurrentUserContext";
import AlertDetailDrawer from "../components/AlertDetailDrawer";
import AlertFiltersBar from "../components/AlertFiltersBar";
import CaseForm from "../components/CaseForm";
import DataTable from "../components/DataTable";
import PageHeader from "../components/PageHeader";
import PaginationControls from "../components/PaginationControls";
import StatePanel from "../components/StatePanel";
import StatusBadge from "../components/StatusBadge";
import ToastStack, { type Toast } from "../components/ToastStack";
import { formatDateTime, titleCase } from "../lib/format";
import type { Alert, AlertDetail, AlertFilters, AlertUpdatePayload, Case, ImportResponse, AlertsResponse, CreateCasePayload } from "../types";

const defaultFilters: AlertFilters = {
  source_system: "",
  severity_normalized: "",
  risk_level: "",
  status: "",
  user_email: "",
  start_date: "",
  end_date: "",
};

function normalizeFilters(filters: AlertFilters): AlertFilters {
  return {
    ...filters,
    user_email: filters.user_email.trim(),
    start_date: filters.start_date,
    end_date: filters.end_date,
  };
}

function AlertsPage() {
  const { user } = useCurrentUser();
  const canWrite = user?.permissions.can_write ?? false;
  const [filters, setFilters] = useState<AlertFilters>(defaultFilters);
  const [activeFilters, setActiveFilters] = useState<AlertFilters>(defaultFilters);
  const [alerts, setAlerts] = useState<AlertsResponse | null>(null);
  const [selectedAlert, setSelectedAlert] = useState<AlertDetail | null>(null);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [sourceSystem, setSourceSystem] = useState("strac");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [importMessage, setImportMessage] = useState("");
  const [isDetailDirty, setIsDetailDirty] = useState(false);
  const [toasts, setToasts] = useState<Toast[]>([]);
  const [selectedAlertIds, setSelectedAlertIds] = useState<number[]>([]);
  const [showCreateCaseForm, setShowCreateCaseForm] = useState(false);
  const [showLinkCaseForm, setShowLinkCaseForm] = useState(false);
  const [availableCases, setAvailableCases] = useState<Case[]>([]);
  const [caseToLink, setCaseToLink] = useState("");

  function pushToast(toast: Omit<Toast, "id">) {
    const id = Date.now() + Math.floor(Math.random() * 1000);
    setToasts((current) => [...current, { id, ...toast }]);
    window.setTimeout(() => {
      setToasts((current) => current.filter((item) => item.id !== id));
    }, 3500);
  }

  useEffect(() => {
    async function load() {
      setLoading(true);
      setError("");
      try {
        const response = await listAlerts({
          filters: activeFilters,
          page,
          pageSize: 20,
          sortBy: "timestamp",
          sortOrder: "desc",
        });
        setAlerts(response);
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Unable to load alerts");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [activeFilters, page]);

  useEffect(() => {
    async function loadAvailableCases() {
      try {
        const response = await listCases({
          page: 1,
          pageSize: 100,
          sortBy: "updated_at",
          sortOrder: "desc",
        });
        setAvailableCases(response.items);
        if (!caseToLink && response.items[0]) {
          setCaseToLink(String(response.items[0].id));
        }
      } catch {
        // Keep the workflow simple if case list loading fails.
      }
    }

    void loadAvailableCases();
  }, []);

  async function handleImport(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!canWrite) {
      setImportMessage("Readonly audit access cannot import alerts.");
      return;
    }
    if (!selectedFile) {
      setImportMessage("Select a CSV file first.");
      return;
    }

    try {
      const response: ImportResponse = await importAlertsCsv(sourceSystem, selectedFile);
      setImportMessage(response.message);
      pushToast({ tone: "success", title: "Import completed", message: response.message });
      setPage(1);
      setActiveFilters({ ...activeFilters });
      setSelectedFile(null);
    } catch (importError) {
      const message = importError instanceof Error ? importError.message : "Import failed";
      setImportMessage(message);
      pushToast({ tone: "error", title: "Import failed", message });
    }
  }

  async function openAlertDetail(alertId: number) {
    if (isDetailDirty && !window.confirm("You have unsaved triage changes. Discard them and open another alert?")) {
      return;
    }
    try {
      const detail = await getAlert(alertId);
      setSelectedAlert(detail);
    } catch (detailError) {
      setError(detailError instanceof Error ? detailError.message : "Unable to load alert detail");
    }
  }

  async function handleSaveTriage(payload: AlertUpdatePayload) {
    if (!selectedAlert || !canWrite) {
      return;
    }

    try {
      const updated = await updateAlert(selectedAlert.id, payload);
      setSelectedAlert({
        ...updated,
        linked_cases: selectedAlert.linked_cases,
      });
      setAlerts((current) =>
        current
          ? {
              ...current,
              items: current.items.map((item) => (item.id === updated.id ? updated : item)),
            }
          : current,
      );
      setIsDetailDirty(false);
      pushToast({
        tone: "success",
        title: "Triage updated",
        message: `Saved alert ${updated.source_alert_id}.`,
      });
    } catch (saveError) {
      const message = saveError instanceof Error ? saveError.message : "Unable to save triage changes";
      pushToast({ tone: "error", title: "Save failed", message });
      throw saveError;
    }
  }

  function handleCloseDrawer() {
    setSelectedAlert(null);
    setIsDetailDirty(false);
  }

  function toggleAlertSelection(alertId: number) {
    setSelectedAlertIds((current) =>
      current.includes(alertId) ? current.filter((id) => id !== alertId) : [...current, alertId],
    );
  }

  async function handleCreateCaseFromAlerts(payload: CreateCasePayload) {
    if (!canWrite) {
      throw new Error("Readonly audit access cannot create cases");
    }
    const created = await createCase({
      ...payload,
      alert_ids: selectedAlertIds,
    });
    setShowCreateCaseForm(false);
    setSelectedAlertIds([]);
    pushToast({
      tone: "success",
      title: "Case created",
      message: `Created case "${created.title}" with ${created.linked_alerts.length} linked alerts.`,
    });
    const refreshedCases = await listCases({
      page: 1,
      pageSize: 100,
      sortBy: "updated_at",
      sortOrder: "desc",
    });
    setAvailableCases(refreshedCases.items);
  }

  async function handleLinkSelectedAlerts() {
    if (!canWrite) {
      pushToast({ tone: "error", title: "Action blocked", message: "Readonly audit access cannot link alerts to cases." });
      return;
    }
    if (!caseToLink) {
      pushToast({ tone: "error", title: "No case selected", message: "Choose an existing case first." });
      return;
    }

    try {
      const linkedCase = await linkAlertsToCase(Number(caseToLink), { alert_ids: selectedAlertIds });
      setSelectedAlertIds([]);
      setShowLinkCaseForm(false);
      pushToast({
        tone: "success",
        title: "Alerts linked",
        message: `Linked alerts to case "${linkedCase.title}".`,
      });
      if (selectedAlert && selectedAlertIds.includes(selectedAlert.id)) {
        const detail = await getAlert(selectedAlert.id);
        setSelectedAlert(detail);
      }
    } catch (linkError) {
      const message = linkError instanceof Error ? linkError.message : "Unable to link alerts";
      pushToast({ tone: "error", title: "Link failed", message });
    }
  }

  return (
    <div className="page-stack">
      <ToastStack toasts={toasts} onDismiss={(id) => setToasts((current) => current.filter((toast) => toast.id !== id))} />
      <PageHeader
        title="Alerts"
        description="Review alerts from all connected sources, apply filters, and complete analyst triage."
        actions={
          <form className="import-inline-form" onSubmit={handleImport}>
            <select value={sourceSystem} disabled={!canWrite} onChange={(event) => setSourceSystem(event.target.value)}>
              <option value="strac">Strac</option>
              <option value="purview">Purview</option>
              <option value="trustifi">Trustifi</option>
            </select>
            <input disabled={!canWrite} type="file" accept=".csv" onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)} />
            <button type="submit" disabled={!canWrite}>Import alerts</button>
          </form>
        }
      />

      {importMessage ? <StatePanel title="Import summary" message={importMessage} /> : null}

      {selectedAlertIds.length ? (
        <section className="panel">
          <div className="panel-header">
            <h3>Selected alerts</h3>
            <span>{selectedAlertIds.length} selected</span>
          </div>
          <div className="bulk-actions">
            <button type="button" disabled={!canWrite} onClick={() => setShowCreateCaseForm((current) => !current)}>
              Create case from selected
            </button>
            <button type="button" disabled={!canWrite} className="secondary-button" onClick={() => setShowLinkCaseForm((current) => !current)}>
              Link to existing case
            </button>
            <button type="button" className="secondary-button" onClick={() => setSelectedAlertIds([])}>
              Clear selection
            </button>
          </div>
          {!canWrite ? <p className="inline-hint">Readonly audit access can review linked cases but cannot create or modify them.</p> : null}

          {showCreateCaseForm ? (
            <div className="bulk-panel">
              <CaseForm canSubmit={canWrite} onSubmit={handleCreateCaseFromAlerts} onCancel={() => setShowCreateCaseForm(false)} />
            </div>
          ) : null}

          {showLinkCaseForm ? (
            <div className="bulk-panel">
              <label>
                Existing case
                <select disabled={!canWrite} value={caseToLink} onChange={(event) => setCaseToLink(event.target.value)}>
                  {availableCases.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.title}
                    </option>
                  ))}
                </select>
              </label>
              <div className="filter-actions">
                <button type="button" disabled={!canWrite} onClick={() => void handleLinkSelectedAlerts()}>
                  Link selected alerts
                </button>
                <button type="button" className="secondary-button" onClick={() => setShowLinkCaseForm(false)}>
                  Cancel
                </button>
              </div>
            </div>
          ) : null}
        </section>
      ) : null}

      <div className="alerts-layout">
        <div className="alerts-main">
          <AlertFiltersBar
            filters={filters}
            onChange={setFilters}
            onApply={() => {
              setPage(1);
              setActiveFilters(normalizeFilters({ ...filters }));
            }}
            onReset={() => {
              setPage(1);
              setFilters(defaultFilters);
              setActiveFilters({ ...defaultFilters });
            }}
          />

          {loading ? <StatePanel title="Loading alerts" message="Fetching alert queue." /> : null}
          {error && !loading ? <StatePanel title="Unable to load alerts" message={error} tone="error" /> : null}
          {!loading && !error ? (
            <section className="panel">
              <div className="panel-header">
                <h3>Alert queue</h3>
                <span>{alerts?.total ?? 0} total alerts</span>
              </div>

              <DataTable
                columns={[
                  {
                    key: "select",
                    header: "",
                    render: (alert) => (
                      <input
                        type="checkbox"
                        checked={selectedAlertIds.includes(alert.id)}
                        onChange={(event) => {
                          event.stopPropagation();
                          toggleAlertSelection(alert.id);
                        }}
                        onClick={(event) => event.stopPropagation()}
                      />
                    ),
                  },
                  {
                    key: "source",
                    header: "Source",
                    render: (alert) => (
                      <div>
                        <strong>{titleCase(alert.source_system)}</strong>
                        <div className="cell-subtext">{alert.source_alert_id}</div>
                      </div>
                    ),
                  },
                  { key: "user", header: "User", render: (alert) => alert.user_email },
                  { key: "data", header: "Detected data", render: (alert) => alert.data_type_detected || "Not available" },
                  { key: "severity", header: "Severity", render: (alert) => <StatusBadge value={alert.severity_normalized} variant="severity" /> },
                  { key: "risk", header: "Risk", render: (alert) => <StatusBadge value={alert.risk_level} variant="risk" /> },
                  { key: "status", header: "Status", render: (alert) => <StatusBadge value={alert.status} variant="status" /> },
                  { key: "assignee", header: "Assignee", render: (alert) => alert.assignee || "Unassigned" },
                  { key: "time", header: "Observed", render: (alert) => formatDateTime(alert.timestamp) },
                ]}
                rows={alerts?.items ?? []}
                getRowKey={(alert) => alert.id}
                onRowClick={(alert) => void openAlertDetail(alert.id)}
                emptyMessage="No alerts match the current filters."
              />

              <PaginationControls
                page={alerts?.page ?? page}
                pageSize={alerts?.page_size ?? 20}
                total={alerts?.total ?? 0}
                onPageChange={setPage}
              />
            </section>
          ) : null}
        </div>

        <AlertDetailDrawer
          alert={selectedAlert}
          canEdit={canWrite}
          onClose={handleCloseDrawer}
          onDirtyChange={setIsDetailDirty}
          onSave={handleSaveTriage}
        />
      </div>
    </div>
  );
}

export default AlertsPage;
