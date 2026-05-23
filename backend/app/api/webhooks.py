from datetime import datetime, timezone
from uuid import uuid4

import redis.asyncio as redis
import structlog
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import settings
from app.correlator.normalizer import normalize_alert
from app.schemas.incident import AlertEnvelope, DedupResult, IncidentSignalIn

router = APIRouter(prefix="/ingest", tags=["ingest"])
logger = structlog.get_logger(__name__)


def get_redis() -> redis.Redis:
    return redis.from_url(settings.redis_url, decode_responses=True)


@router.post("/alert")
async def ingest_alert(envelope: AlertEnvelope, cache: redis.Redis = Depends(get_redis)) -> dict:
    normalized = [normalize_alert(envelope.source, alert) for alert in envelope.alerts]
    accepted: list[dict] = []
    deduped: list[DedupResult] = []

    for signal in normalized:
        signal_in = IncidentSignalIn(**signal.model_dump())
        fingerprint = signal_in.fingerprint()
        key = f"dedup:{fingerprint}"
        is_new = await cache.set(key, "1", ex=settings.dedup_window_seconds, nx=True)
        if not is_new:
            deduped.append(DedupResult(accepted=False, fingerprint=fingerprint, reason="duplicate_within_window"))
            continue

        accepted.append(
            {
                "id": str(uuid4()),
                "fingerprint": fingerprint,
                "status": "triggered",
                "received_at": datetime.now(timezone.utc).isoformat(),
                "signal": signal.model_dump(mode="json"),
            }
        )
        logger.info("incident_signal_accepted", incident_fingerprint=fingerprint, source=signal.source)

    if not accepted and deduped:
        raise HTTPException(
            status_code=status.HTTP_202_ACCEPTED,
            detail={"accepted": 0, "deduplicated": [item.model_dump() for item in deduped]},
        )

    return {"accepted": accepted, "deduplicated": [item.model_dump() for item in deduped]}
