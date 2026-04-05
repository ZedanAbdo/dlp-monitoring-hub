"""create core tables

Revision ID: 0001_create_core_tables
Revises:
Create Date: 2026-04-02 00:00:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_create_core_tables"
down_revision = None
branch_labels = None
depends_on = None


alert_event_status = sa.Enum(
    "new",
    "in_review",
    "escalated",
    "resolved",
    "false_positive",
    name="alerteventstatus",
    native_enum=False,
)
case_status = sa.Enum(
    "open",
    "in_progress",
    "pending",
    "closed",
    name="casestatus",
    native_enum=False,
)
risk_level = sa.Enum(
    "low",
    "medium",
    "high",
    "critical",
    name="risklevel",
    native_enum=False,
)
severity_level = sa.Enum(
    "informational",
    "low",
    "medium",
    "high",
    "critical",
    "unknown",
    name="severitylevel",
    native_enum=False,
)


def upgrade() -> None:
    op.create_table(
        "alert_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("source_system", sa.String(length=50), nullable=False),
        sa.Column("source_alert_id", sa.String(length=255), nullable=False),
        sa.Column("timestamp", sa.DateTime(), nullable=False),
        sa.Column("user_email", sa.String(length=255), nullable=False),
        sa.Column("user_name", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("team_name", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("channel", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("asset_name", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("data_type_detected", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("severity_source", severity_level, nullable=False, server_default="unknown"),
        sa.Column("severity_normalized", severity_level, nullable=False, server_default="medium"),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("raw_payload_json", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("status", alert_event_status, nullable=False, server_default="new"),
        sa.Column("risk_level", risk_level, nullable=False, server_default="medium"),
        sa.Column("assignee", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint(
            "source_system",
            "source_alert_id",
            name="uq_alert_event_source_system_and_source_alert_id",
        ),
    )
    op.create_index("ix_alert_events_source_system", "alert_events", ["source_system"])
    op.create_index("ix_alert_events_source_alert_id", "alert_events", ["source_alert_id"])
    op.create_index("ix_alert_events_timestamp", "alert_events", ["timestamp"])
    op.create_index("ix_alert_events_user_email", "alert_events", ["user_email"])
    op.create_index("ix_alert_events_team_name", "alert_events", ["team_name"])
    op.create_index("ix_alert_events_channel", "alert_events", ["channel"])
    op.create_index("ix_alert_events_severity_source", "alert_events", ["severity_source"])
    op.create_index("ix_alert_events_severity_normalized", "alert_events", ["severity_normalized"])
    op.create_index("ix_alert_events_status", "alert_events", ["status"])
    op.create_index("ix_alert_events_risk_level", "alert_events", ["risk_level"])
    op.create_index("ix_alert_events_assignee", "alert_events", ["assignee"])
    op.create_index("ix_alert_events_source_system_timestamp", "alert_events", ["source_system", "timestamp"])
    op.create_index("ix_alert_events_status_timestamp", "alert_events", ["status", "timestamp"])
    op.create_index("ix_alert_events_user_email_timestamp", "alert_events", ["user_email", "timestamp"])
    op.create_index("ix_alert_events_severity_status", "alert_events", ["severity_normalized", "status"])

    op.create_table(
        "cases",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("status", case_status, nullable=False, server_default="open"),
        sa.Column("risk_level", risk_level, nullable=False, server_default="medium"),
        sa.Column("assignee", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("summary", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("ix_cases_title", "cases", ["title"])
    op.create_index("ix_cases_status", "cases", ["status"])
    op.create_index("ix_cases_risk_level", "cases", ["risk_level"])
    op.create_index("ix_cases_assignee", "cases", ["assignee"])
    op.create_index("ix_cases_status_risk_level", "cases", ["status", "risk_level"])
    op.create_index("ix_cases_assignee_status", "cases", ["assignee", "status"])

    op.create_table(
        "alert_case_links",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("alert_id", sa.Integer(), nullable=False),
        sa.Column("case_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["alert_id"], ["alert_events.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("alert_id", "case_id", name="uq_alert_case_link_alert_id_case_id"),
    )
    op.create_index("ix_alert_case_links_alert_id", "alert_case_links", ["alert_id"])
    op.create_index("ix_alert_case_links_case_id", "alert_case_links", ["case_id"])


def downgrade() -> None:
    op.drop_index("ix_alert_case_links_case_id", table_name="alert_case_links")
    op.drop_index("ix_alert_case_links_alert_id", table_name="alert_case_links")
    op.drop_table("alert_case_links")

    op.drop_index("ix_cases_assignee_status", table_name="cases")
    op.drop_index("ix_cases_status_risk_level", table_name="cases")
    op.drop_index("ix_cases_assignee", table_name="cases")
    op.drop_index("ix_cases_risk_level", table_name="cases")
    op.drop_index("ix_cases_status", table_name="cases")
    op.drop_index("ix_cases_title", table_name="cases")
    op.drop_table("cases")

    op.drop_index("ix_alert_events_severity_status", table_name="alert_events")
    op.drop_index("ix_alert_events_user_email_timestamp", table_name="alert_events")
    op.drop_index("ix_alert_events_status_timestamp", table_name="alert_events")
    op.drop_index("ix_alert_events_source_system_timestamp", table_name="alert_events")
    op.drop_index("ix_alert_events_assignee", table_name="alert_events")
    op.drop_index("ix_alert_events_risk_level", table_name="alert_events")
    op.drop_index("ix_alert_events_status", table_name="alert_events")
    op.drop_index("ix_alert_events_severity_normalized", table_name="alert_events")
    op.drop_index("ix_alert_events_severity_source", table_name="alert_events")
    op.drop_index("ix_alert_events_channel", table_name="alert_events")
    op.drop_index("ix_alert_events_team_name", table_name="alert_events")
    op.drop_index("ix_alert_events_user_email", table_name="alert_events")
    op.drop_index("ix_alert_events_timestamp", table_name="alert_events")
    op.drop_index("ix_alert_events_source_alert_id", table_name="alert_events")
    op.drop_index("ix_alert_events_source_system", table_name="alert_events")
    op.drop_table("alert_events")
