import { useEffect, useState } from "react";
import { createCase, getCase, listCases } from "../api";
import { useCurrentUser } from "../auth/CurrentUserContext";
import CaseForm from "../components/CaseForm";
import DataTable from "../components/DataTable";
import PageHeader from "../components/PageHeader";
import PaginationControls from "../components/PaginationControls";
import StatePanel from "../components/StatePanel";
import StatusBadge from "../components/StatusBadge";
import { formatDateTime, titleCase } from "../lib/format";
import type { Case, CaseDetail, CasesResponse, CreateCasePayload } from "../types";

function CasesPage() {
  const { user } = useCurrentUser();
  const canWrite = user?.permissions.can_write ?? false;
  const [cases, setCases] = useState<CasesResponse | null>(null);
  const [selectedCase, setSelectedCase] = useState<CaseDetail | null>(null);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showCreateForm, setShowCreateForm] = useState(false);

  useEffect(() => {
    async function load() {
      setLoading(true);
      setError("");
      try {
        const response = await listCases({
          page,
          pageSize: 15,
          sortBy: "updated_at",
          sortOrder: "desc",
        });
        setCases(response);
        if (!selectedCase && response.items[0]) {
          const detail = await getCase(response.items[0].id);
          setSelectedCase(detail);
        }
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Unable to load cases");
      } finally {
        setLoading(false);
      }
    }

    void load();
  }, [page]);

  async function handleSelectCase(caseId: number) {
    try {
      const detail = await getCase(caseId);
      setSelectedCase(detail);
    } catch (detailError) {
      setError(detailError instanceof Error ? detailError.message : "Unable to load case detail");
    }
  }

  async function handleCreateCase(payload: CreateCasePayload) {
    if (!canWrite) {
      throw new Error("Readonly audit access cannot create cases");
    }
    const created = await createCase(payload);
    setShowCreateForm(false);
    setSelectedCase(created);
    setPage(1);
    const refreshed = await listCases({
      page: 1,
      pageSize: 15,
      sortBy: "updated_at",
      sortOrder: "desc",
    });
    setCases(refreshed);
  }

  return (
    <div className="page-stack">
      <PageHeader
        title="Cases"
        description="Group related alerts into analyst-managed cases and track shared review context."
        actions={
          <button type="button" disabled={!canWrite} onClick={() => setShowCreateForm(true)}>
            Create case
          </button>
        }
      />

      {!canWrite ? <StatePanel title="Read-only access" message="This profile can review cases but cannot create or update them." /> : null}

      {showCreateForm ? (
        <section className="panel">
          <div className="panel-header">
            <h3>New case</h3>
          </div>
          <CaseForm canSubmit={canWrite} onSubmit={handleCreateCase} onCancel={() => setShowCreateForm(false)} />
        </section>
      ) : null}

      {loading ? <StatePanel title="Loading cases" message="Fetching case queue." /> : null}
      {error && !loading ? <StatePanel title="Unable to load cases" message={error} tone="error" /> : null}

      {!loading && !error ? (
        <div className="cases-layout">
          <section className="panel">
            <div className="panel-header">
              <h3>Case list</h3>
              <span>{cases?.total ?? 0} total cases</span>
            </div>
            <DataTable
              columns={[
                { key: "title", header: "Title", render: (item) => item.title },
                { key: "status", header: "Status", render: (item) => <StatusBadge value={item.status} variant="status" /> },
                { key: "risk", header: "Risk", render: (item) => <StatusBadge value={item.risk_level} variant="risk" /> },
                { key: "assignee", header: "Assignee", render: (item) => item.assignee || "Unassigned" },
                { key: "updated", header: "Updated", render: (item) => formatDateTime(item.updated_at) },
              ]}
              rows={cases?.items ?? []}
              getRowKey={(item) => item.id}
              onRowClick={(item) => void handleSelectCase(item.id)}
              emptyMessage="No cases available yet."
            />
            <PaginationControls
              page={cases?.page ?? page}
              pageSize={cases?.page_size ?? 15}
              total={cases?.total ?? 0}
              onPageChange={setPage}
            />
          </section>

          <section className="panel">
            <div className="panel-header">
              <h3>Case details</h3>
            </div>
            {selectedCase ? (
              <div className="detail-content">
                <section className="detail-section">
                  <h4>{selectedCase.title}</h4>
                  <div className="detail-badges">
                    <StatusBadge value={selectedCase.status} variant="status" />
                    <StatusBadge value={selectedCase.risk_level} variant="risk" />
                  </div>
                </section>
                <section className="detail-section">
                  <p><strong>Assignee:</strong> {selectedCase.assignee || "Unassigned"}</p>
                  <p><strong>Created:</strong> {formatDateTime(selectedCase.created_at)}</p>
                  <p><strong>Updated:</strong> {formatDateTime(selectedCase.updated_at)}</p>
                </section>
                <section className="detail-section">
                  <h4>Summary</h4>
                  <p>{selectedCase.summary || "No summary provided."}</p>
                </section>
                <section className="detail-section">
                  <h4>Linked alerts</h4>
                  {selectedCase.linked_alerts.length ? (
                    <div className="linked-list">
                      {selectedCase.linked_alerts.map((alert) => (
                        <article key={alert.id} className="linked-item">
                          <div>
                            <strong>{alert.source_alert_id}</strong>
                            <div className="cell-subtext">
                              {titleCase(alert.source_system)} - {alert.user_email}
                            </div>
                          </div>
                          <div className="detail-badges compact">
                            <StatusBadge value={alert.status} variant="status" />
                            <StatusBadge value={alert.risk_level} variant="risk" />
                          </div>
                        </article>
                      ))}
                    </div>
                  ) : (
                    <p>No alerts are linked to this case yet.</p>
                  )}
                </section>
              </div>
            ) : (
              <StatePanel title="No case selected" message="Choose a case from the list to review its details." />
            )}
          </section>
        </div>
      ) : null}
    </div>
  );
}

export default CasesPage;
