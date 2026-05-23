from sqlalchemy import ARRAY, JSON, Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Incident(Base, TimestampMixin):
    __tablename__ = "incidents"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    external_id: Mapped[str | None] = mapped_column(String, index=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    severity: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False, index=True)
    source_platform: Mapped[str] = mapped_column(String, nullable=False)
    affected_services: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)

    signals: Mapped[list["IncidentSignal"]] = relationship(back_populates="incident")


class IncidentSignal(Base, TimestampMixin):
    __tablename__ = "incident_signals"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.id"), index=True)
    signal_type: Mapped[str] = mapped_column(String, index=True)
    source: Mapped[str] = mapped_column(String)
    raw_payload: Mapped[dict] = mapped_column(JSON)
    normalized_payload: Mapped[dict] = mapped_column(JSON)

    incident: Mapped[Incident] = relationship(back_populates="signals")


class RCAReport(Base, TimestampMixin):
    __tablename__ = "rca_reports"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.id"), index=True)
    hypotheses: Mapped[dict] = mapped_column(JSON)
    timeline: Mapped[dict] = mapped_column(JSON)
    runbook: Mapped[dict] = mapped_column(JSON)
    similar_incident_ids: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    confidence_overall: Mapped[float] = mapped_column(Float)
    analysis_duration_seconds: Mapped[float] = mapped_column(Float)
    claude_thread_id: Mapped[str | None] = mapped_column(String)
    signals_used: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)


class Runbook(Base, TimestampMixin):
    __tablename__ = "runbooks"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    incident_id: Mapped[str | None] = mapped_column(ForeignKey("incidents.id"), index=True)
    category: Mapped[str] = mapped_column(String, index=True)
    title: Mapped[str] = mapped_column(String)
    steps: Mapped[dict] = mapped_column(JSON)
    engineer_edited: Mapped[bool] = mapped_column(Boolean, default=False)
    edit_notes: Mapped[str | None] = mapped_column(Text)
    embedding: Mapped[list[float] | None] = mapped_column(ARRAY(Float))
    times_used: Mapped[int] = mapped_column(Integer, default=0)


class PostMortem(Base, TimestampMixin):
    __tablename__ = "post_mortems"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.id"), index=True)
    draft: Mapped[str] = mapped_column(Text)
    five_whys: Mapped[dict] = mapped_column(JSON)
    action_items: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String, default="draft")


class MonitoringIntegration(Base, TimestampMixin):
    __tablename__ = "monitoring_integrations"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    org_id: Mapped[str] = mapped_column(String, index=True)
    platform: Mapped[str] = mapped_column(String, index=True)
    display_name: Mapped[str] = mapped_column(String)
    credentials_ref: Mapped[str] = mapped_column(String)
    config: Mapped[dict] = mapped_column(JSON)
    health_status: Mapped[str] = mapped_column(String, default="unknown")
