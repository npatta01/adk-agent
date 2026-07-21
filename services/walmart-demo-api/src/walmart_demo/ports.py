"""State persistence interfaces used by the application layer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class QuotaState:
    """Current consumption of the configured provider request quota."""

    limit: int
    used: int

    @property
    def remaining(self) -> int:
        return max(0, self.limit - self.used)


class CacheStore(Protocol):
    async def get(self, key: str) -> dict | None: ...

    async def put(self, key: str, kind: str, response: dict) -> None: ...


class QuotaStore(Protocol):
    async def reserve(self) -> QuotaState: ...

    async def read(self) -> QuotaState: ...
