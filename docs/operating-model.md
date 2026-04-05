# DLP Monitoring Hub MVP: Operating Model

## Overview

The operating model for the MVP is intentionally simple and analyst-led.

The hub is used to collect, review, and organize DLP alerts. It does not make response decisions on its own.

## End-To-End Flow

### 1. Alert Intake

Alerts are imported from supported DLP tools into the hub.

For the MVP, intake starts with CSV exports from:

- Strac
- Purview
- Trustifi

Each alert is normalized into a shared schema so analysts can review different sources in one queue.

### 2. Initial Review

An analyst reviews incoming alerts in the Alerts page.

They can:

- filter by source, severity, user, status, and date
- review the original source context
- see the system-generated risk reasoning
- update status, risk level, assignee, and notes

This creates a consistent first-pass triage process across tools.

### 3. Case Creation

If multiple alerts appear related, the analyst can group them into a case.

A case is a manual analyst-managed container for related alerts. It is not an automatically declared incident.

Analysts should create a case when:

- multiple alerts involve the same user or team
- several alerts appear to be part of the same pattern
- a review needs shared notes and ownership
- a manager wants a single object to track follow-up

### 4. Ongoing Case Handling

Once a case exists, analysts can:

- review linked alerts together
- assign ownership
- summarize findings
- track basic case status

This helps teams move from isolated alert review to a more structured investigation workflow without adding heavy process overhead.

## How Alerts Become Cases

Alerts do not automatically become cases in the MVP.

That conversion is a human decision.

The analyst decides whether one or more alerts should be grouped because they share context, risk, or investigation needs. This is important because many DLP alerts are noisy, repetitive, or low-value on their own.

The app supports this by allowing:

- one alert to be linked to a case
- multiple alerts to be grouped into a new case
- multiple alerts to be added to an existing case

## Analyst Responsibilities

Analysts are expected to use the hub to:

- review new alerts
- determine whether the alert appears valid
- update triage fields
- identify repeated patterns or related activity
- group related alerts into cases
- escalate outside the app when required

## Where Incident Escalation Happens

Formal incident escalation happens outside the app.

The hub supports oversight and preparation, but the actual escalation path should continue to follow the organization’s existing processes, such as:

- security incident management workflows
- SOC escalation procedures
- case management or ticketing systems
- legal, privacy, or compliance review channels

In practice, the hub helps an analyst recognize that something should be escalated. The escalation itself still occurs in the systems and processes the organization already trusts for incident handling.

## Manager Oversight

Managers can use the hub to understand:

- weekly alert volume
- source distribution
- high-risk activity
- false positive patterns
- case workload

This supports operational oversight without forcing managers into raw vendor consoles.

## Audit And Read-Only Use

Read-only users can review activity, trends, and case context without changing records. This supports transparency and governance while keeping operational control with analysts and managers.
