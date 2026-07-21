"""Firestore-backed cache and provider quota state."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from typing import Any

from google.cloud import firestore_v1

from walmart_demo.config import MAX_LIFETIME_PROVIDER_CALLS
from walmart_demo.errors import QuotaExhausted
from walmart_demo.ports import QuotaState


class FirestoreCacheStore:
    """Permanent cache entries stored under deterministic document IDs."""

    def __init__(self, client: Any, source: str = "bright_data") -> None:
        self._collection = client.collection("cache_entries")
        self._source = source

    def _document(self, key: str) -> Any:
        document_id = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return self._collection.document(document_id)

    async def get(self, key: str) -> dict | None:
        snapshot = await self._document(key).get()
        if not snapshot.exists:
            return None
        data = snapshot.to_dict() or {}
        return data.get("clean_response")

    async def put(self, key: str, kind: str, response: dict) -> None:
        await self._document(key).set(
            {
                "kind": kind,
                "canonical_key": key,
                "created_at": firestore_v1.SERVER_TIMESTAMP,
                "source": self._source,
                "clean_response": response,
            }
        )


class FirestoreQuotaStore:
    """Atomic global provider quota accounting in Firestore."""

    def __init__(
        self,
        client: Any,
        limit: int,
        transactional: Callable = firestore_v1.async_transactional,
    ) -> None:
        if limit < 0:
            raise ValueError("limit must be non-negative")
        self._client = client
        self._limit = min(limit, MAX_LIFETIME_PROVIDER_CALLS)
        self._document = client.collection("service_state").document(
            "bright_data_quota"
        )
        self._transactional = transactional

    def _state_from_data(self, data: dict[str, Any]) -> tuple[QuotaState, bool]:
        """Return a ceiling-safe state and whether persisted values were valid."""

        raw_limit = data.get("limit", self._limit)
        raw_used = data.get("used", 0)
        if (
            isinstance(raw_limit, bool)
            or not isinstance(raw_limit, int)
            or raw_limit < 0
            or isinstance(raw_used, bool)
            or not isinstance(raw_used, int)
            or raw_used < 0
        ):
            return QuotaState(limit=self._limit, used=self._limit), False
        effective_limit = min(
            self._limit, raw_limit, MAX_LIFETIME_PROVIDER_CALLS
        )
        return QuotaState(limit=effective_limit, used=raw_used), True

    async def reserve(self) -> QuotaState:
        @self._transactional
        async def reserve_in_transaction(transaction: Any) -> QuotaState:
            snapshot = await self._document.get(transaction=transaction)
            if not snapshot.exists:
                if self._limit == 0:
                    raise QuotaExhausted
                transaction.set(
                    self._document, {"limit": self._limit, "used": 1}
                )
                return QuotaState(limit=self._limit, used=1)

            state, valid = self._state_from_data(snapshot.to_dict() or {})
            if not valid or state.used >= state.limit:
                raise QuotaExhausted

            used = state.used + 1
            transaction.update(
                self._document, {"limit": state.limit, "used": used}
            )
            return QuotaState(limit=state.limit, used=used)

        return await reserve_in_transaction(self._client.transaction())

    async def read(self) -> QuotaState:
        snapshot = await self._document.get()
        if not snapshot.exists:
            return QuotaState(limit=self._limit, used=0)
        state, _ = self._state_from_data(snapshot.to_dict() or {})
        return state
