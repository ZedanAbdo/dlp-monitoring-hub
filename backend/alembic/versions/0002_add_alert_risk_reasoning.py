"""add alert risk reasoning

Revision ID: 0002_add_alert_risk_reasoning
Revises: 0001_create_core_tables
Create Date: 2026-04-03 00:00:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0002_add_alert_risk_reasoning"
down_revision = "0001_create_core_tables"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "alert_events",
        sa.Column("risk_reasoning", sa.Text(), nullable=False, server_default=""),
    )


def downgrade() -> None:
    op.drop_column("alert_events", "risk_reasoning")
