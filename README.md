# DLP Monitoring Hub (MVP)

## Overview

The DLP Monitoring Hub is a centralized platform designed to aggregate, normalize, and triage Data Loss Prevention (DLP) alerts across multiple systems.

This project was built to support PCI DSS monitoring, incident response alignment, and secure data handling practices.

## Key Capabilities

- Centralized ingestion of DLP alerts (CSV-based, extensible to APIs)
- Unified alert schema across multiple tools (Strac, Purview, etc.)
- Manual triage workflow (awareness-first model)
- Risk classification and analyst-driven decision making
- Case management foundation
- Audit-ready data structure

## Architecture

- Backend: FastAPI + SQLAlchemy + SQLite
- Frontend: React + Vite + TypeScript
- Data Flow:
  1. Alert ingestion
  2. Normalization
  3. Storage
  4. Analyst triage

## Security & Compliance Alignment

This platform aligns with:

- PCI DSS Requirement 10 (Logging & Monitoring)
- PCI DSS Requirement 12.10 (Incident Response)
- Data protection and DLP governance practices

## Roadmap

### Phase 1 (Completed)
- MVP alert ingestion and visualization
- Manual triage workflow

### Phase 2 (In Progress)
- Risk scoring engine
- Repeated offender detection
- Escalation rules

### Phase 3
- API integrations (Strac, Purview, Trustifi)
- Alert correlation and case automation
- Reporting and audit evidence generation

## Future Vision

Transform the platform into:

> A centralized DLP oversight and incident qualification engine for enterprise environments.

## Author

Abdelrahman Zidan