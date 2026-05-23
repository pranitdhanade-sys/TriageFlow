from datetime import datetime, timezone
from hashlib import sha256
from typing import Any

from pydantic import BaseModel, Field


class IncidentSignalIn(BaseModel):
    source: str
    external_id: str | None = None
    title: str
    severity: str = "warning"
    service: str
    alert_name: str
    labels: dict[str, str] = Field(default_factory=dict)
    payload: dict[str, Any] = Field(default_factory=dict)
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def fingerprint(self) -> str:
        labels_hash = sha256(str(sorted(self.labels.items())).encode()).hexdigest()[:16]
        return f"{self.service}:{self.alert_name}:{labels_hash}"


class AlertEnvelope(BaseModel):
    source: str
    alerts: list[dict[str, Any]]


class IncidentSignalNormalized(BaseModel):
    source: str
    external_id: str | None
    title: str
    severity: str
    service: str
    alert_name: str
    labels: dict[str, str]
    payload: dict[str, Any]
    started_at: datetime


class DedupResult(BaseModel):
    accepted: bool
    fingerprint: str
    reason: str | None = None
