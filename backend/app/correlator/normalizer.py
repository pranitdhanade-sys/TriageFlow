from datetime import datetime, timezone
from typing import Any

from app.schemas.incident import IncidentSignalNormalized


def normalize_alert(source: str, payload: dict[str, Any]) -> IncidentSignalNormalized:
    labels = payload.get("labels", {})
    annotations = payload.get("annotations", {})
    return IncidentSignalNormalized(
        source=source,
        external_id=payload.get("fingerprint") or payload.get("id"),
        title=annotations.get("summary") or payload.get("title") or "Alert",
        severity=labels.get("severity", "warning"),
        service=labels.get("service", "unknown-service"),
        alert_name=labels.get("alertname", payload.get("alert_name", "unknown-alert")),
        labels=labels,
        payload=payload,
        started_at=datetime.fromisoformat(payload.get("startsAt")) if payload.get("startsAt") else datetime.now(timezone.utc),
    )
