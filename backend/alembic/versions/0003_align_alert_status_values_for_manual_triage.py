"""align alert status values for manual triage

Revision ID: 0003_align_alert_status_values_for_manual_triage
Revises: 0002_add_alert_risk_reasoning
Create Date: 2026-04-03 00:00:01
"""

from alembic import op


revision = "0003_align_alert_status_values_for_manual_triage"
down_revision = "0002_add_alert_risk_reasoning"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("UPDATE alert_events SET status = 'open' WHERE status = 'new'")
    op.execute("UPDATE alert_events SET status = 'reviewing' WHERE status = 'in_review'")
    op.execute("UPDATE alert_events SET status = 'closed' WHERE status = 'resolved'")


def downgrade() -> None:
    op.execute("UPDATE alert_events SET status = 'new' WHERE status = 'open'")
    op.execute("UPDATE alert_events SET status = 'in_review' WHERE status = 'reviewing'")
    op.execute("UPDATE alert_events SET status = 'resolved' WHERE status = 'closed'")
