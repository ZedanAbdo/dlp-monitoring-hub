import argparse
import json
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.db import Base, SessionLocal, engine
from app.models import AlertCaseLink, AlertEvent, AlertEventStatus, Case, CaseStatus, RiskLevel, SeverityLevel


def build_demo_alerts(now: datetime) -> list[AlertEvent]:
    people = [
        {"email": "ava.mitchell@fictional.example", "name": "Ava Mitchell", "team": "Finance"},
        {"email": "noah.bennett@fictional.example", "name": "Noah Bennett", "team": "Finance"},
        {"email": "maya.rivera@fictional.example", "name": "Maya Rivera", "team": "Legal"},
        {"email": "liam.parker@fictional.example", "name": "Liam Parker", "team": "Legal"},
        {"email": "zoe.carter@fictional.example", "name": "Zoe Carter", "team": "HR"},
        {"email": "ethan.foster@fictional.example", "name": "Ethan Foster", "team": "HR"},
        {"email": "nina.reed@fictional.example", "name": "Nina Reed", "team": "Sales"},
        {"email": "owen.brooks@fictional.example", "name": "Owen Brooks", "team": "Sales"},
        {"email": "sami.khan@fictional.example", "name": "Sami Khan", "team": "Engineering"},
        {"email": "iris.wu@fictional.example", "name": "Iris Wu", "team": "Engineering"},
        {"email": "leah.morris@fictional.example", "name": "Leah Morris", "team": "Customer Success"},
        {"email": "daniel.price@fictional.example", "name": "Daniel Price", "team": "Customer Success"},
    ]
    assignees = [
        "casey.analyst@fictional.example",
        "riley.analyst@fictional.example",
        "jordan.manager@fictional.example",
        "",
    ]
    patterns = [
        {
            "source": "strac",
            "channel": "Slack private channel",
            "asset": "client-renewal-notes.txt",
            "data_type": "customer contact data",
            "severity_source": SeverityLevel.low,
            "severity_normalized": SeverityLevel.low,
            "risk_level": RiskLevel.low,
            "status": AlertEventStatus.open,
            "description": "Customer notes mentioned in a private workspace conversation.",
            "reasoning": "Low-severity collaboration event with limited audience and no external share indicator.",
            "payload": {"workspace": "go-to-market", "visibility": "private", "policy": "Customer Data"},
        },
        {
            "source": "purview",
            "channel": "Exchange Online",
            "asset": "boarding-plan.xlsx",
            "data_type": "employee directory data",
            "severity_source": SeverityLevel.medium,
            "severity_normalized": SeverityLevel.medium,
            "risk_level": RiskLevel.medium,
            "status": AlertEventStatus.reviewing,
            "description": "Spreadsheet with directory data sent outside the company.",
            "reasoning": "External email activity and moderate source severity raise the alert to medium risk.",
            "payload": {"policy": "Employee Data", "matched_items": 6, "recipient_domain": "partner-mail.example"},
        },
        {
            "source": "trustifi",
            "channel": "Secure Email Gateway",
            "asset": "benefits-roster.csv",
            "data_type": "regulated hr data",
            "severity_source": SeverityLevel.high,
            "severity_normalized": SeverityLevel.high,
            "risk_level": RiskLevel.high,
            "status": AlertEventStatus.awareness_issued,
            "description": "Outbound email contained regulated HR data destined for an external consultant.",
            "reasoning": "Regulated data combined with external sharing warrants elevated analyst follow-up.",
            "payload": {"policy": "HR Regulated Data", "encryption_used": False, "recipient_domain": "consulting-demo.example"},
        },
        {
            "source": "strac",
            "channel": "Slack public channel",
            "asset": "finance-rollup.csv",
            "data_type": "regulated financial data",
            "severity_source": SeverityLevel.critical,
            "severity_normalized": SeverityLevel.critical,
            "risk_level": RiskLevel.critical,
            "status": AlertEventStatus.escalated,
            "description": "Finance rollup shared to a public collaboration channel with broad audience exposure.",
            "reasoning": "Public sharing of regulated financial data and critical source severity require escalation.",
            "payload": {"workspace": "corp-wide", "visibility": "public", "policy": "Regulated Financial Data"},
        },
        {
            "source": "purview",
            "channel": "SharePoint Online",
            "asset": "vendor-contacts.docx",
            "data_type": "vendor contact data",
            "severity_source": SeverityLevel.low,
            "severity_normalized": SeverityLevel.low,
            "risk_level": RiskLevel.low,
            "status": AlertEventStatus.false_positive,
            "description": "Document matched a broad policy but only contained test vendor references.",
            "reasoning": "Analyst verified that the content was benign reference data and closed it as a false positive.",
            "payload": {"policy": "Contact Data", "match_type": "keyword_only", "shared_link": "internal_only"},
        },
    ]

    alerts: list[AlertEvent] = []
    for index in range(45):
        person = people[index % len(people)]
        pattern = patterns[index % len(patterns)]
        timestamp = now - timedelta(hours=(index * 5) % 168, minutes=(index * 17) % 60)

        alerts.append(
            AlertEvent(
                source_system=pattern["source"],
                source_alert_id=f"{pattern['source'][:3]}-demo-{1000 + index}",
                timestamp=timestamp,
                user_email=person["email"],
                user_name=person["name"],
                team_name=person["team"],
                channel=str(pattern["channel"]),
                asset_name=str(pattern["asset"]),
                data_type_detected=str(pattern["data_type"]),
                severity_source=pattern["severity_source"],
                severity_normalized=pattern["severity_normalized"],
                description=str(pattern["description"]),
                raw_payload_json=json.dumps(
                    {
                        **pattern["payload"],
                        "demo_record": True,
                        "review_bucket": f"batch-{index % 4 + 1}",
                    }
                ),
                status=pattern["status"],
                risk_level=pattern["risk_level"],
                risk_reasoning=str(pattern["reasoning"]),
                assignee=assignees[index % len(assignees)],
                notes="" if index % 3 else "Queued for analyst follow-up during demo review.",
            )
        )

    # Repeated-user pattern across sources in a short window.
    repeated_user = people[0]
    repeated_events = [
        {
            "source": "strac",
            "channel": "Slack public channel",
            "asset": "regional-pipeline.csv",
            "data_type": "regulated sales forecast",
            "severity_source": SeverityLevel.high,
            "severity_normalized": SeverityLevel.high,
            "risk_level": RiskLevel.high,
            "status": AlertEventStatus.reviewing,
            "description": "Forecast export discussed in a broadly visible channel.",
            "reasoning": "Repeated user activity across collaboration tools suggests elevated handling risk.",
            "payload": {"workspace": "sales-ops", "visibility": "public"},
        },
        {
            "source": "purview",
            "channel": "Exchange Online",
            "asset": "regional-pipeline.xlsx",
            "data_type": "regulated sales forecast",
            "severity_source": SeverityLevel.high,
            "severity_normalized": SeverityLevel.high,
            "risk_level": RiskLevel.high,
            "status": AlertEventStatus.reviewing,
            "description": "Forecast workbook emailed externally during the same review window.",
            "reasoning": "Repeated sharing pattern for the same user and same data set raises confidence in the signal.",
            "payload": {"policy": "Revenue Planning", "recipient_domain": "dealdesk-demo.example"},
        },
        {
            "source": "trustifi",
            "channel": "Secure Email Gateway",
            "asset": "regional-pipeline-summary.pdf",
            "data_type": "regulated sales forecast",
            "severity_source": SeverityLevel.critical,
            "severity_normalized": SeverityLevel.critical,
            "risk_level": RiskLevel.critical,
            "status": AlertEventStatus.escalated,
            "description": "A third outbound sharing event for the same user was detected within 24 hours.",
            "reasoning": "Cross-source repeated activity inside 24 hours and critical severity justify escalation.",
            "payload": {"recipient_domain": "external-board-demo.example", "encrypted": False},
        },
    ]
    for offset, event in enumerate(repeated_events):
        alerts.append(
            AlertEvent(
                source_system=event["source"],
                source_alert_id=f"repeat-ava-{offset + 1}",
                timestamp=now - timedelta(hours=18 - (offset * 4)),
                user_email=repeated_user["email"],
                user_name=repeated_user["name"],
                team_name=repeated_user["team"],
                channel=event["channel"],
                asset_name=event["asset"],
                data_type_detected=event["data_type"],
                severity_source=event["severity_source"],
                severity_normalized=event["severity_normalized"],
                description=event["description"],
                raw_payload_json=json.dumps({**event["payload"], "demo_record": True, "pattern": "repeated-user"}),
                status=event["status"],
                risk_level=event["risk_level"],
                risk_reasoning=event["reasoning"],
                assignee="riley.analyst@fictional.example",
                notes="Included in repeated-user demo storyline.",
            )
        )

    # Add a few explicit false positives and closed items for demonstration.
    alerts.extend(
        [
            AlertEvent(
                source_system="purview",
                source_alert_id="pur-demo-fp-1",
                timestamp=now - timedelta(days=2, hours=3),
                user_email="leah.morris@fictional.example",
                user_name="Leah Morris",
                team_name="Customer Success",
                channel="OneDrive",
                asset_name="customer-template.docx",
                data_type_detected="template placeholder text",
                severity_source=SeverityLevel.low,
                severity_normalized=SeverityLevel.low,
                description="Template content triggered a broad policy rule.",
                raw_payload_json=json.dumps({"policy": "Generic PII", "match_type": "placeholder"}),
                status=AlertEventStatus.false_positive,
                risk_level=RiskLevel.low,
                risk_reasoning="Template placeholders were reviewed and confirmed to contain no live customer data.",
                assignee="casey.analyst@fictional.example",
                notes="Safe to demonstrate false positive handling.",
            ),
            AlertEvent(
                source_system="trustifi",
                source_alert_id="trs-demo-closed-1",
                timestamp=now - timedelta(days=4, hours=6),
                user_email="iris.wu@fictional.example",
                user_name="Iris Wu",
                team_name="Engineering",
                channel="Secure Email Gateway",
                asset_name="service-ownership-list.csv",
                data_type_detected="internal contact list",
                severity_source=SeverityLevel.medium,
                severity_normalized=SeverityLevel.medium,
                description="Email policy triggered on an approved internal transfer.",
                raw_payload_json=json.dumps({"recipient_domain": "internal-demo.example", "policy": "Contact Data"}),
                status=AlertEventStatus.closed,
                risk_level=RiskLevel.low,
                risk_reasoning="Reviewed and closed after confirming the transfer stayed within approved internal domains.",
                assignee="casey.analyst@fictional.example",
                notes="Closed after validation with engineering operations.",
            ),
        ]
    )

    return alerts


def build_demo_cases() -> list[Case]:
    return [
        Case(
            title="Finance sharing review",
            status=CaseStatus.in_progress,
            risk_level=RiskLevel.high,
            assignee="casey.analyst@fictional.example",
            summary="Manual case grouping for recent finance and planning exports shared outside approved channels.",
        ),
        Case(
            title="Repeated user activity across tools",
            status=CaseStatus.open,
            risk_level=RiskLevel.critical,
            assignee="riley.analyst@fictional.example",
            summary="Tracks the repeated cross-source sharing pattern for a single user within a 24-hour window.",
        ),
        Case(
            title="HR policy noise review",
            status=CaseStatus.pending,
            risk_level=RiskLevel.medium,
            assignee="jordan.manager@fictional.example",
            summary="Used in the demo to show false positives and policy tuning follow-up without incident creation.",
        ),
    ]


def seed_database(session: Session, reset: bool = False) -> None:
    if reset:
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

    if session.query(AlertEvent).first():
        return

    now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    alerts = build_demo_alerts(now)
    session.add_all(alerts)
    session.flush()

    cases = build_demo_cases()
    session.add_all(cases)
    session.flush()

    links = [
        AlertCaseLink(alert_id=alerts[3].id, case_id=cases[0].id),
        AlertCaseLink(alert_id=alerts[8].id, case_id=cases[0].id),
        AlertCaseLink(alert_id=alerts[45].id, case_id=cases[1].id),
        AlertCaseLink(alert_id=alerts[46].id, case_id=cases[1].id),
        AlertCaseLink(alert_id=alerts[47].id, case_id=cases[1].id),
        AlertCaseLink(alert_id=alerts[12].id, case_id=cases[2].id),
        AlertCaseLink(alert_id=alerts[48].id, case_id=cases[2].id),
    ]
    session.add_all(links)
    session.commit()


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed demo data for the DLP Monitoring Hub.")
    parser.add_argument("--reset", action="store_true", help="Drop and recreate tables before seeding demo data.")
    args = parser.parse_args()

    session = SessionLocal()
    try:
        seed_database(session, reset=args.reset)
    finally:
        session.close()


if __name__ == "__main__":
    main()
