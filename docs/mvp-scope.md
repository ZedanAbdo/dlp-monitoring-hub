# DLP Monitoring Hub MVP: Scope

## MVP Objective

The MVP is meant to prove that a single internal oversight hub can centralize DLP review work across multiple sources and support manual analyst triage in a practical way.

## In Scope

The MVP includes:

- CSV-based alert ingestion from Strac, Purview, and Trustifi
- alert normalization into one common model
- centralized alert storage
- dashboard views for summary and recent activity
- manual alert triage:
  - status
  - risk level
  - assignee
  - notes
- manual case creation and alert-to-case linking
- weekly operational reporting
- local-friendly demo and mock access modes

## Out Of Scope

The MVP does not include:

- autonomous blocking or quarantine actions
- automatic incident creation
- automated outbound notifications
- playbook automation
- direct remediation in external systems
- enterprise SSO implementation
- a full SOAR capability set

## Why The Scope Is Intentionally Narrow

This MVP is designed to validate the operating model before introducing automation and integration complexity.

That means the product focuses on:

- visibility before orchestration
- analyst judgment before automation
- consistency before scale

This is often the right first step when a team wants better DLP oversight but is not yet ready to automate response decisions.

## Success Criteria For The MVP

The MVP is successful if stakeholders can see that it:

- reduces manual review effort across multiple DLP tools
- provides a clearer analyst workflow for triage
- supports grouping related alerts into cases
- gives leadership a basic operational reporting view
- creates a foundation for future integrations and automation
