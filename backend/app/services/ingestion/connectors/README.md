# Connectors

This folder defines ingestion connectors for the DLP Monitoring Hub.

## Design

- A connector owns how source data is acquired.
- Normalization still targets the shared `AlertEventCreate` schema.
- CSV connectors are the active MVP implementations.
- API connectors are documented placeholders so future work can plug into the same import pipeline without reshaping the rest of the backend.

## Current Connector Types

- `csv`
  - reads uploaded file bytes
  - uses source-specific row parsers
  - preserves the current MVP import behavior
- `api`
  - placeholder only today
  - documents expected auth and config shape
  - should eventually fetch remote source records and normalize them into `AlertEventCreate`

## Placeholder API Connector Shapes

### Strac API

- auth mode: `bearer_token`
- expected config:
  - `base_url`
  - `api_token`
  - optional `workspace_id`
- implementation note:
  - expect paginated alert reads plus a checkpoint such as `last_seen_at` or provider cursor

### Purview API

- auth mode: `azure_ad_client_credentials`
- expected config:
  - `tenant_id`
  - `client_id`
  - `client_secret`
  - optional `base_url`
- implementation note:
  - expect token acquisition, explicit alert time windows, and throttling-aware pagination

### Trustifi API

- auth mode: `api_key`
- expected config:
  - `base_url`
  - `api_key`
  - optional `account_id`
- implementation note:
  - expect incremental polling and source-specific outbound event mapping

## How To Add A New Source Connector

1. Add or reuse a source-specific normalization function that returns `ParsedRowResult` or `AlertEventCreate`.
2. Create a connector class or instance that implements the `IngestionConnector` contract from `base.py`.
3. Register the connector in `registry.py` using a `(source_system, connector_type)` key.
4. If the connector is API-based, document its auth and config fields with `ConnectorAuthShape`.
5. Reuse the shared import persistence flow in `service.py` so duplicate handling, scoring, and summary logging stay consistent.

## Recommended API Connector Shape

For a real API connector, keep these responsibilities inside the connector:

- auth token or API key handling
- remote pagination and retry rules
- checkpoint support such as `since`, `cursor`, or `last_seen_at`
- mapping remote records into the normalized alert schema

Keep these responsibilities outside the connector:

- duplicate checks in the local database
- risk scoring
- analyst triage defaults
- import summary aggregation after normalization

## Safety Notes

- Do not put real secrets in code or tests.
- Use mock or fixture responses for connector tests.
- Make external calls opt-in and explicit when API connectors are implemented later.
