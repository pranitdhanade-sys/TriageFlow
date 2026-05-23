from datetime import datetime, timezone
from typing import Any

import httpx

from app.adapters.base import HealthStatus, MonitoringAdapter
from app.core.config import settings


class DatadogAdapter(MonitoringAdapter):
    platform = "datadog"

    def __init__(self, api_key: str, app_key: str) -> None:
        self._headers = {"DD-API-KEY": api_key, "DD-APPLICATION-KEY": app_key}

    async def health_check(self) -> HealthStatus:
        url = f"{settings.datadog_api_base}/validate"
        async with httpx.AsyncClient(timeout=settings.datadog_timeout_seconds) as client:
            resp = await client.get(url, headers=self._headers)
        return HealthStatus(healthy=resp.status_code == 200, message=resp.text, checked_at=datetime.now(timezone.utc))

    async def fetch_metrics(self, service: str, start: datetime, end: datetime) -> dict[str, Any]:
        query = f"avg:system.cpu.user{{service:{service}}}"
        params = {"from": int(start.timestamp()), "to": int(end.timestamp()), "query": query}
        async with httpx.AsyncClient(timeout=settings.datadog_timeout_seconds) as client:
            resp = await client.get(f"{settings.datadog_api_base}/query", headers=self._headers, params=params)
            resp.raise_for_status()
            return resp.json()

    async def fetch_logs(self, service: str, query: str, start: datetime, end: datetime) -> list[dict[str, Any]]:
        body = {
            "filter": {
                "query": f"service:{service} {query}",
                "from": start.isoformat(),
                "to": end.isoformat(),
            },
            "sort": "timestamp",
            "page": {"limit": 500},
        }
        async with httpx.AsyncClient(timeout=settings.datadog_timeout_seconds) as client:
            resp = await client.post(f"{settings.datadog_app_base}/logs/events/search", headers=self._headers, json=body)
            resp.raise_for_status()
            data = resp.json()
            return data.get("data", [])

    async def fetch_monitors(self, service: str) -> list[dict[str, Any]]:
        params = {"query": f"service:{service}"}
        async with httpx.AsyncClient(timeout=settings.datadog_timeout_seconds) as client:
            resp = await client.get(f"{settings.datadog_api_base}/monitor", headers=self._headers, params=params)
            resp.raise_for_status()
            return resp.json()
