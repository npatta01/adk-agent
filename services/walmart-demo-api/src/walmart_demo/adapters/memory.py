"""Process-local state storage for development and tests."""

from __future__ import annotations

import asyncio
from copy import deepcopy

from walmart_demo.config import MAX_LIFETIME_PROVIDER_CALLS
from walmart_demo.errors import QuotaExhausted
from walmart_demo.ports import QuotaState


class MemoryStateStore:
    """Permanent process-local cache plus concurrency-safe quota accounting."""

    def __init__(self, limit: int) -> None:
        if limit < 0:
            raise ValueError("limit must be non-negative")
        self._limit = min(limit, MAX_LIFETIME_PROVIDER_CALLS)
        self._used = 0
        self._cache: dict[str, dict] = {}
        self._quota_lock = asyncio.Lock()

    async def get(self, key: str) -> dict | None:
        response = self._cache.get(key)
        return deepcopy(response) if response is not None else None

    async def put(self, key: str, kind: str, response: dict) -> None:
        del kind
        self._cache[key] = deepcopy(response)

    async def reserve(self) -> QuotaState:
        async with self._quota_lock:
            if self._used >= self._limit:
                raise QuotaExhausted
            self._used += 1
            return QuotaState(limit=self._limit, used=self._used)

    async def read(self) -> QuotaState:
        async with self._quota_lock:
            return QuotaState(limit=self._limit, used=self._used)
