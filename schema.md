# Schema

## Overview

The DLP Monitoring Hub uses three core entities:

- `AlertEvent`: one normalized alert from a source system such as Strac, Purview, or Trustifi
- `Case`: an analyst-managed investigation record
- `AlertCaseLink`: a join table that allows multiple alerts to be attached to a case

This model keeps ingestion separate from investigation workflow, which makes the MVP easier to maintain and extend.

## Entities

### `AlertEvent`

Represents a single source alert after normalization.

- Identity: `id`
- Source tracking: `source_system`, `source_alert_id`
- Event context: `timestamp`, `user_email`, `user_name`, `team_name`, `channel`, `asset_name`
- Detection context: `data_type_detected`, `severity_source`, `severity_normalized`, `description`
- Audit/debug context: `raw_payload_json`
- Triage fields: `status`, `risk_level`, `risk_reasoning`, `assignee`, `notes`
- Lifecycle fields: `created_at`, `updated_at`

Important constraints and indexes:

- Unique on `source_system + source_alert_id`
- Indexed for common analyst filters: source, timestamp, user, status, normalized severity, risk level, team, channel, assignee

### `Case`

Represents a manual analyst case that groups one or more alerts.

- Identity: `id`
- Analyst fields: `title`, `status`, `risk_level`, `assignee`, `summary`
- Lifecycle fields: `created_at`, `updated_at`

Important indexes:

- Indexed on `status`, `risk_level`, and `assignee`
- Composite indexes support queue-style filtering

### `AlertCaseLink`

Bridge table between alerts and cases.

- Identity: `id`
- Foreign keys: `alert_id`, `case_id`

Important constraints:

- Unique on `alert_id + case_id`
- Indexed on both foreign keys

## Enum Choices

- `AlertEventStatus`: `new`, `in_review`, `escalated`, `resolved`, `false_positive`
- `CaseStatus`: `open`, `in_progress`, `pending`, `closed`
- `RiskLevel`: `low`, `medium`, `high`, `critical`
- `SeverityLevel`: `informational`, `low`, `medium`, `high`, `critical`, `unknown`

## Risk Scoring

- `risk_level` is assigned by a transparent rules-based service during import
- `risk_reasoning` stores the human-readable explanation for that score
- The current rules consider sensitive data types, source severity, external/public sharing indicators, repeat activity by the same user, and multi-source activity within 24 hours

## SQLite Notes

- Enums are stored with `native_enum=False` so SQLite remains compatible.
- `raw_payload_json` is stored as text containing JSON to keep SQLite behavior predictable for the MVP.
- Foreign keys and indexes are compatible with SQLite and easy to migrate later to Postgres.
