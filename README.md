# dlp-monitoring-hub

`dlp-monitoring-hub` is a small internal MVP for collecting DLP alerts from multiple vendors, normalizing them into one schema, and supporting manual triage from a single dashboard.

## MVP Features

- Import alerts from CSV files
- Support `Strac`, `Purview`, and `Trustifi`
- Normalize vendor-specific fields into one alert model
- Store alerts in SQLite with SQLAlchemy
- Review alerts in a React dashboard
- Update manual triage fields:
  - `status`
  - `notes`
  - `assignee`
  - `risk_level`
- Filter alerts by:
  - source
  - severity
  - user
  - status
  - date range
- Export a weekly summary report as CSV
- Use a mock current user locally while keeping clean seams for future SSO and RBAC
- Start a realistic fictional demo with seeded alerts and linked cases

## Repo Layout

```text
dlp-monitoring-hub/
  backend/     FastAPI API, SQLAlchemy models, CSV ingestion, reporting
  frontend/    React + Vite + TypeScript dashboard
  TODO.md      Phased implementation plan
```

## Local Setup

### Demo Mode

Use these exact steps for the fastest demo-ready startup:

```powershell
cd D:\DEVELOPER\nightfall-python-sdk-main\nightfall-python-sdk-main\dlp-monitoring-hub
.\start-demo.ps1
```

This starts two PowerShell windows:

- backend on `http://127.0.0.1:8000`
- frontend on `http://127.0.0.1:5173`

After both windows finish installing dependencies and start serving:

1. Open `http://127.0.0.1:5173`
2. Wait for the Dashboard to load
3. Open `http://127.0.0.1:8000/api/docs` if you want to verify the backend is live

The demo startup path resets the local SQLite database and seeds:

- 50 fictional alerts across `Strac`, `Purview`, and `Trustifi`
- a mix of `low`, `medium`, `high`, and `critical` alerts
- repeated-user activity across multiple sources in a 24-hour window
- false positives and closed alerts
- a few linked analyst cases

All demo users, teams, assets, and payloads are fictional. No real PANs or sensitive values are included.

### 1. Backend

```powershell
cd D:\DEVELOPER\nightfall-python-sdk-main\nightfall-python-sdk-main\dlp-monitoring-hub\backend
Copy-Item .env.example .env
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Or use:

```powershell
cd D:\DEVELOPER\nightfall-python-sdk-main\nightfall-python-sdk-main\dlp-monitoring-hub\backend
Copy-Item .env.example .env
.\start-local.ps1
```

Backend runs on `http://127.0.0.1:8000`.

### 2. Frontend

Open a second PowerShell window:

```powershell
cd D:\DEVELOPER\nightfall-python-sdk-main\nightfall-python-sdk-main\dlp-monitoring-hub\frontend
npm install
npm run dev
```

Frontend runs on `http://127.0.0.1:5173`.

The Vite dev server proxies `/api` requests to the FastAPI backend.

## Local Mock Access

The MVP uses a simple current-user abstraction so we can keep development local-friendly without blocking future SSO work.

- Roles:
  - `analyst`
  - `manager`
  - `readonly_audit`
- Default write access:
  - `analyst` and `manager` can import alerts, update triage, create cases, and link alerts to cases
  - `readonly_audit` can view data but cannot modify it

Set the mock user in `backend/.env`:

```powershell
DLP_HUB_MOCK_USER_EMAIL=alex.analyst@example.com
DLP_HUB_MOCK_USER_NAME=Alex Analyst
DLP_HUB_MOCK_USER_ROLE=analyst
```

For quick manual testing, the backend also accepts optional local override headers:

- `X-Mock-User-Email`
- `X-Mock-User-Name`
- `X-Mock-User-Role`

## Demo Walkthrough

Use this short path during a product demo:

1. Open the Dashboard and call out the summary cards, source mix, and recent high-risk queue.
2. Go to Alerts and open one of the `repeat-ava-*` alerts to show repeated-user activity across tools.
3. Show a `critical` alert with escalation status and its `risk_reasoning` in the side panel.
4. Open a `false_positive` alert to demonstrate explainable triage and analyst notes.
5. Select multiple alerts and show the linked-case workflow from the Alerts page.
6. Open Cases and review the linked alerts inside `Repeated user activity across tools`.
7. Mention that local demo access can be switched between `analyst`, `manager`, and `readonly_audit` with the mock user settings.

## Screenshots

README screenshots were not added here because I could not run the UI in this shell to capture real application images. After the first local demo run, the best screenshots to add are:

- Dashboard overview with summary cards and recent alerts
- Alert detail drawer showing `risk_reasoning` and raw metadata
- Cases page with linked alerts visible

## Auth Integration Notes

- Current-user resolution lives in `backend/app/auth.py`.
- Real SSO can plug into `get_current_user()` by replacing the mock-header and env lookup with bearer token, session, or upstream identity-header parsing.
- Group-to-role mapping should resolve into the internal roles `analyst`, `manager`, and `readonly_audit`.
- Protected placeholders for future sensitive identity settings live under `GET /api/admin/auth-placeholder` and currently require `manager` access.
- The frontend reads `GET /api/auth/me` once at startup and uses that response to disable write actions in local readonly mode.

## First Manual Run

1. Start the backend with the commands above.
2. Start the frontend in a second PowerShell window.
3. Open `http://127.0.0.1:5173`.
4. Confirm the Dashboard loads without errors.
5. Go to Alerts and import one of the sample CSV files from `backend/sample_data`.
6. Open an alert, update its triage fields, and save.
7. Go to Cases and confirm you can open or create a case.

## Supported CSV Columns

The importer is forgiving, but the cleanest results come from CSV files that include common fields such as:

- `id`, `alert_id`, or `event_id`
- `severity`
- `user`, `user_email`, or `actor`
- `timestamp`, `created_at`, or `date`
- `status`
- `policy`, `rule`, or `policy_name`
- `file_name` or `resource`
- `destination` or `channel`

Vendor-specific CSV mappings are defined in the parser modules under `backend/app/services/ingestion/parsers`.

## Backend API

- `GET /api/health`
- `GET /api/auth/me`
- `GET /api/alerts`
- `PATCH /api/alerts/{alert_id}`
- `POST /api/alerts/import-csv`
- `GET /api/cases`
- `POST /api/cases`
- `POST /api/cases/{case_id}/alerts`
- `GET /api/reports/weekly?start=YYYY-MM-DD&end=YYYY-MM-DD`
- `GET /api/admin/auth-placeholder`

## Developer Notes

- Backend test and development dependencies live in [backend/requirements-dev.txt](/D:/DEVELOPER/nightfall-python-sdk-main/nightfall-python-sdk-main/dlp-monitoring-hub/backend/requirements-dev.txt).
- Frontend tests use Vitest and React Testing Library through `npm run test:run`.
- Additional project notes live in [TESTING.md](/D:/DEVELOPER/nightfall-python-sdk-main/nightfall-python-sdk-main/dlp-monitoring-hub/TESTING.md), [KNOWN_LIMITATIONS.md](/D:/DEVELOPER/nightfall-python-sdk-main/nightfall-python-sdk-main/dlp-monitoring-hub/KNOWN_LIMITATIONS.md), and [MVP_SCOPE.md](/D:/DEVELOPER/nightfall-python-sdk-main/nightfall-python-sdk-main/dlp-monitoring-hub/MVP_SCOPE.md).

## Architecture Notes

- The backend keeps normalization logic in one service module so new sources are easy to add.
- The database schema is intentionally small for the MVP.
- The frontend uses plain React state and fetch calls to avoid premature abstraction.
- Reporting is generated server-side so weekly exports are consistent regardless of client behavior.
- Auth is intentionally lightweight for the MVP: role checks are centralized now so a real identity provider can be added later without reworking every route.

## Folder Guide

### `backend/`

Owns the API, database, CSV import flow, normalization logic, and weekly report generation.

### `frontend/`

Owns the dashboard UI for filters, alert review, triage updates, CSV upload, and report export.

### `TODO.md`

Captures the phased delivery plan so the MVP can grow without losing simplicity.
