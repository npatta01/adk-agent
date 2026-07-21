"""Cache-first orchestration for live Walmart product data."""

from __future__ import annotations

import re

from walmart_demo.adapters.bright_data import BrightDataClient
from walmart_demo.errors import InvalidRequest
from walmart_demo.models import ProductDetails, SearchResponse
from walmart_demo.observability import mark_bright_data_called, mark_cache
from walmart_demo.ports import CacheStore, QuotaState, QuotaStore
from walmart_demo.product_cleaner import clean_product, clean_search, normalize_query


_PRODUCT_ID_PATTERN = re.compile(r"^[0-9]{1,32}$")


class ProductService:
    """Coordinate permanent cache reads, quota reservation, and provider calls."""

    def __init__(
        self,
        cache: CacheStore,
        quota: QuotaStore,
        provider: BrightDataClient,
    ) -> None:
        self._cache = cache
        self._quota = quota
        self._provider = provider

    async def search(self, query: str) -> SearchResponse:
        """Return a cached search or spend one quota unit on a live search."""

        canonical_query = normalize_query(query)
        if not canonical_query:
            raise InvalidRequest("query must not be empty")
        if len(canonical_query) > 120:
            raise InvalidRequest("query must be at most 120 characters")

        key = f"walmart:search:{canonical_query}"
        cached = await self._cache.get(key)
        if cached is not None:
            mark_cache("HIT")
            return SearchResponse.model_validate(cached).model_copy(
                update={"cached": True}
            )
        mark_cache("MISS")
        await self._quota.reserve()
        mark_bright_data_called()
        payload = await self._provider.search(canonical_query)
        response = clean_search(payload, canonical_query, cached=False)
        await self._cache.put(key, "search", response.model_dump(mode="json"))
        return response

    async def get_product(self, product_id: str) -> ProductDetails:
        """Return a cached product or spend one quota unit on a live lookup."""

        if _PRODUCT_ID_PATTERN.fullmatch(product_id) is None:
            raise InvalidRequest("product_id must contain 1 to 32 decimal digits")

        key = f"walmart:product:{product_id}"
        cached = await self._cache.get(key)
        if cached is not None:
            mark_cache("HIT")
            return ProductDetails.model_validate(cached).model_copy(
                update={"cached": True}
            )
        mark_cache("MISS")
        await self._quota.reserve()
        mark_bright_data_called()
        payload = await self._provider.get_product(product_id)
        response = clean_product(payload, product_id, cached=False)
        await self._cache.put(key, "product", response.model_dump(mode="json"))
        return response

    async def quota_state(self) -> QuotaState:
        """Return the current provider quota state for response metadata."""

        return await self._quota.read()
