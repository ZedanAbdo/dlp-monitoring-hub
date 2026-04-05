# Deploy Local

## Purpose

This guide explains how to run the DLP Monitoring Hub MVP on one machine for local demos or evaluation.

## Prerequisites

Install these tools on the machine:

- Python 3.11 or later
- Node.js 20 or later
- npm
- PowerShell

## Option 1: Fast Demo Startup

This is the easiest option for a single-machine demo.

```powershell
cd D:\DEVELOPER\nightfall-python-sdk-main\nightfall-python-sdk-main\dlp-monitoring-hub
.\start-demo.ps1
```

This will:

- create a backend virtual environment if needed
- install backend dependencies
- seed fictional demo data
- start the FastAPI backend
- install frontend dependencies
- start the Vite frontend

Open:

- frontend: `http://127.0.0.1:5173`
- backend docs: `http://127.0.0.1:8000/api/docs`

## Option 2: Manual Startup

### Backend

```powershell
cd D:\DEVELOPER\nightfall-python-sdk-main\nightfall-python-sdk-main\dlp-monitoring-hub\backend
Copy-Item .env.example .env
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m app.seed_data --reset
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Frontend

Open a second PowerShell window:

```powershell
cd D:\DEVELOPER\nightfall-python-sdk-main\nightfall-python-sdk-main\dlp-monitoring-hub\frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

## Mock Access

The MVP uses a mock current user for local operation.

You can control that in `backend/.env`:

```powershell
DLP_HUB_MOCK_USER_EMAIL=alex.analyst@example.com
DLP_HUB_MOCK_USER_NAME=Alex Analyst
DLP_HUB_MOCK_USER_ROLE=analyst
```

Supported roles:

- `analyst`
- `manager`
- `readonly_audit`

## Notes

- Demo mode resets the local SQLite database each time it runs.
- The seeded demo data is fictional and safe for demonstrations.
- This local setup is intended for evaluation and demos, not production deployment.
