# Testing

## Backend

Install backend dependencies for development and tests:

```powershell
cd D:\DEVELOPER\nightfall-python-sdk-main\nightfall-python-sdk-main\dlp-monitoring-hub\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Run the backend test suite:

```powershell
pytest
```

Backend coverage now includes:

- CSV parser behavior and import endpoint behavior
- alert filtering and patch update flows
- RBAC enforcement
- weekly reporting JSON and CSV responses
- demo seed sanity checks

## Frontend

Install frontend dependencies:

```powershell
cd D:\DEVELOPER\nightfall-python-sdk-main\nightfall-python-sdk-main\dlp-monitoring-hub\frontend
npm install
```

Run the frontend tests:

```powershell
npm run test:run
```

Frontend coverage currently focuses on:

- alerts table rendering from API results
- filter bar behavior
- alert triage form editing and readonly behavior

## Suggested Local Flow

Use this sequence during routine development:

1. Run backend tests after API or data-model changes.
2. Run frontend tests after UI or client-layer changes.
3. Start the app with `.\start-demo.ps1` when you want a realistic end-to-end manual check.

## Notes

- The backend tests use an in-memory SQLite database and override FastAPI dependencies.
- The frontend tests use Vitest with jsdom and React Testing Library.
- CSV export responses are validated as text responses rather than browser downloads.
