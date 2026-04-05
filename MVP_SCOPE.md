# MVP Scope

## Core Goal

Provide a small internal hub that centralizes DLP alerts from multiple tools and supports manual analyst triage from one place.

## In Scope

- CSV ingestion for `Strac`, `Purview`, and `Trustifi`
- normalization into one alert schema
- SQLite persistence for alerts, cases, and alert-case links
- dashboard views for alert volume and recent activity
- manual alert triage:
  - `status`
  - `risk_level`
  - `assignee`
  - `notes`
- simple analyst-managed cases
- filters for core alert review workflows
- weekly operational reporting in JSON and CSV
- local demo mode with fictional seeded data
- local-friendly mock auth with future SSO/RBAC seams

## Explicitly Out of Scope

- autonomous blocking or remediation
- automatic incident declaration
- destructive actions in source systems
- outbound notifications or workflow orchestration
- enterprise-grade identity integration in the MVP
- production deployment hardening beyond basic development safeguards

## Success Criteria

- A developer can run the app locally without complex infrastructure.
- A reviewer can import sample alerts and see normalized records in the UI.
- An analyst can triage alerts and group them into cases.
- A stakeholder can review weekly operational summaries and demo data without using real sensitive information.
