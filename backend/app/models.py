from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class AlertEventStatus(str, Enum):
    open = "open"
    reviewing = "reviewing"
    awareness_issued = "awareness_issued"
    escalated = "escalated"
    closed = "closed"
    false_positive = "false_positive"


class CaseStatus(str, Enum):
    open = "open"
    in_progress = "in_progress"
    pending = "pending"
    closed = "closed"


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class SeverityLevel(str, Enum):
    informational = "informational"
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"
    unknown = "unknown"


class AlertEvent(Base):
    __tablename__ = "alert_events"
    __table_args__ = (
        UniqueConstraint(
            "source_system",
            "source_alert_id",
            name="uq_alert_event_source_system_and_source_alert_id",
        ),
        Index("ix_alert_events_source_system_timestamp", "source_system", "timestamp"),
        Index("ix_alert_events_status_timestamp", "status", "timestamp"),
        Index("ix_alert_events_user_email_timestamp", "user_email", "timestamp"),
        Index("ix_alert_events_severity_status", "severity_normalized", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    source_system: Mapped[str] = mapped_column(String(50), index=True)
    source_alert_id: Mapped[str] = mapped_column(String(255), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True)
    user_email: Mapped[str] = mapped_column(String(255), index=True)
    user_name: Mapped[str] = mapped_column(String(255), default="")
    team_name: Mapped[str] = mapped_column(String(255), default="", index=True)
    channel: Mapped[str] = mapped_column(String(255), default="", index=True)
    asset_name: Mapped[str] = mapped_column(String(255), default="")
    data_type_detected: Mapped[str] = mapped_column(String(255), default="")
    severity_source: Mapped[SeverityLevel] = mapped_column(
        SqlEnum(SeverityLevel, native_enum=False),
        default=SeverityLevel.unknown,
        index=True,
    )
    severity_normalized: Mapped[SeverityLevel] = mapped_column(
        SqlEnum(SeverityLevel, native_enum=False),
        default=SeverityLevel.medium,
        index=True,
    )
    description: Mapped[str] = mapped_column(Text, default="")
    raw_payload_json: Mapped[str] = mapped_column(Text, default="{}")
    status: Mapped[AlertEventStatus] = mapped_column(
        SqlEnum(AlertEventStatus, native_enum=False),
        default=AlertEventStatus.open,
        index=True,
    )
    risk_level: Mapped[RiskLevel] = mapped_column(
        SqlEnum(RiskLevel, native_enum=False),
        default=RiskLevel.medium,
        index=True,
    )
    risk_reasoning: Mapped[str] = mapped_column(Text, default="")
    assignee: Mapped[str] = mapped_column(String(255), default="", index=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    case_links: Mapped[list["AlertCaseLink"]] = relationship(
        back_populates="alert",
        cascade="all, delete-orphan",
    )

    @property
    def source(self) -> str:
        return self.source_system

    @property
    def severity(self) -> str:
        return self.severity_normalized.value

    @property
    def occurred_at(self) -> datetime:
        return self.timestamp

    @property
    def title(self) -> str:
        return self.data_type_detected or f"{self.source_system} alert"

    @property
    def policy_name(self) -> str:
        return self.data_type_detected

    @property
    def file_name(self) -> str:
        return self.asset_name

    @property
    def destination(self) -> str:
        return self.channel


class Case(Base):
    __tablename__ = "cases"
    __table_args__ = (
        Index("ix_cases_status_risk_level", "status", "risk_level"),
        Index("ix_cases_assignee_status", "assignee", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), index=True)
    status: Mapped[CaseStatus] = mapped_column(
        SqlEnum(CaseStatus, native_enum=False),
        default=CaseStatus.open,
        index=True,
    )
    risk_level: Mapped[RiskLevel] = mapped_column(
        SqlEnum(RiskLevel, native_enum=False),
        default=RiskLevel.medium,
        index=True,
    )
    assignee: Mapped[str] = mapped_column(String(255), default="", index=True)
    summary: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    alert_links: Mapped[list["AlertCaseLink"]] = relationship(
        back_populates="case",
        cascade="all, delete-orphan",
    )


class AlertCaseLink(Base):
    __tablename__ = "alert_case_links"
    __table_args__ = (
        UniqueConstraint("alert_id", "case_id", name="uq_alert_case_link_alert_id_case_id"),
        Index("ix_alert_case_links_alert_id", "alert_id"),
        Index("ix_alert_case_links_case_id", "case_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    alert_id: Mapped[int] = mapped_column(ForeignKey("alert_events.id", ondelete="CASCADE"), index=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id", ondelete="CASCADE"), index=True)

    alert: Mapped[AlertEvent] = relationship(back_populates="case_links")
    case: Mapped[Case] = relationship(back_populates="alert_links")
