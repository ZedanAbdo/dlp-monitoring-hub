# TODO

## Phase 1: Foundation

- [x] Create a self-contained FastAPI backend and React frontend
- [x] Define one normalized alert schema for all sources
- [x] Add SQLite + SQLAlchemy setup
- [x] Create API endpoints for listing alerts, importing CSVs, updating triage, and exporting reports
- [x] Build a simple dashboard with filters and inline triage editing

## Phase 2: CSV Ingestion Hardening

- [ ] Add sample CSV fixtures for Strac, Purview, and Trustifi
- [ ] Add parser tests for vendor-specific edge cases
- [ ] Improve duplicate detection using source + source event id + timestamp fingerprints
- [ ] Add import result history to show which file created which alerts
- [ ] Add validation feedback for malformed rows

## Phase 3: Dashboard Improvements

- [ ] Add pagination and server-side sorting
- [ ] Add alert detail drawer for normalized and raw payload fields
- [ ] Add saved filters for analysts
- [ ] Add quick counters for open, in review, escalated, and resolved alerts

## Phase 4: Reporting and Operations

- [ ] Add richer weekly summary metrics and grouped breakdowns
- [ ] Add CSV and JSON export options for reports
- [ ] Add audit fields for triage updates
- [ ] Add seed/demo data command for local environments

## Phase 5: Production Readiness

- [ ] Add authentication and basic role separation
- [ ] Move settings into environment-specific config
- [ ] Add structured logging and error handling
- [ ] Add backend and frontend tests in CI
- [ ] Prepare migration path from SQLite to Postgres
