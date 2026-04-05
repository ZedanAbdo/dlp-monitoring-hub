# Demo Script

## 5-Minute Walkthrough

This walkthrough is designed for a short stakeholder demo on one machine.

## Before You Start

1. Open PowerShell.
2. Run:

```powershell
cd D:\DEVELOPER\nightfall-python-sdk-main\nightfall-python-sdk-main\dlp-monitoring-hub
.\start-demo.ps1
```

3. Wait for both backend and frontend windows to finish startup.
4. Open `http://127.0.0.1:5173`.

## Suggested Talk Track

### Minute 1: Explain the problem

"Today our DLP alerts are spread across multiple tools. This MVP brings them into one oversight hub so analysts can review activity in one place, apply consistent triage, and group related alerts into cases."

### Minute 2: Show the Dashboard

Point out:

- total alerts
- active alerts
- high-risk alerts
- critical risk alerts
- total and open cases
- counts by source and status

Suggested line:

"This gives managers and analysts a quick operating view without needing to switch between vendor consoles."

### Minute 3: Show the Alerts workflow

Go to Alerts and:

- point out the filters
- filter by source or user
- open one of the `repeat-ava-*` alerts
- show the risk reasoning and raw source metadata

Suggested line:

"The analyst can see the original context, update status and ownership, and capture notes in one place."

### Minute 4: Show a case workflow

From Alerts:

- select multiple alerts
- create a case or show an existing linked case

Then go to Cases and:

- open `Repeated user activity across tools`
- show linked alerts grouped together

Suggested line:

"Cases are simple analyst-managed containers. The app does not automatically declare incidents, but it helps analysts organize related work."

### Minute 5: Explain what happens outside the app

Suggested line:

"If something needs formal incident escalation, that still happens through the organization’s established incident process outside this app. This hub is for oversight and triage, not automated response orchestration."

## Key Messages To Reinforce

- this is a central oversight hub for DLP review
- the MVP supports analyst triage and case grouping
- it does not perform autonomous blocking or full SOAR actions
- it creates a clean base for future integrations and automation
