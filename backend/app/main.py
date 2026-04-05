from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db import Base, engine
from app.routers import admin, alerts, auth, cases, dashboard, reports
from app.schemas import HealthResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="DLP Monitoring Hub API",
    version="0.1.0",
    summary="Backend API for ingesting, triaging, and reporting DLP alerts.",
    openapi_tags=[
        {"name": "Alerts", "description": "Normalized alert event APIs and CSV import."},
        {"name": "Cases", "description": "Analyst-managed investigation cases."},
        {"name": "Dashboard", "description": "Summary and trend data for the dashboard."},
        {"name": "Reports", "description": "Explicit weekly operational reporting and CSV exports."},
        {"name": "Auth", "description": "Current-user abstraction for local development and future SSO integration."},
        {"name": "Admin", "description": "Protected placeholders for future identity and permission administration."},
        {"name": "Health", "description": "Operational health endpoint."},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get(f"{settings.api_prefix}/health", response_model=HealthResponse, tags=["Health"], summary="Health check")
def health() -> HealthResponse:
    return HealthResponse(status="ok", app_name=settings.app_name)


app.include_router(alerts.router, prefix=settings.api_prefix)
app.include_router(cases.router, prefix=settings.api_prefix)
app.include_router(dashboard.router, prefix=settings.api_prefix)
app.include_router(reports.router, prefix=settings.api_prefix)
app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(admin.router, prefix=settings.api_prefix)
