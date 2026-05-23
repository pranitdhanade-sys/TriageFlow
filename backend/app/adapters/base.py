from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class HealthStatus:
    healthy: bool
    message: str
    checked_at: datetime


class MonitoringAdapter(ABC):
    platform: str

    @abstractmethod
    async def health_check(self) -> HealthStatus:
        raise NotImplementedError

    @abstractmethod
    async def fetch_metrics(self, service: str, start: datetime, end: datetime) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def fetch_logs(self, service: str, query: str, start: datetime, end: datetime) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    async def fetch_monitors(self, service: str) -> list[dict[str, Any]]:
        raise NotImplementedError
