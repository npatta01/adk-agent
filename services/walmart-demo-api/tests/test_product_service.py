from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import AsyncMock

import pytest

from walmart_demo.adapters.memory import MemoryStateStore
from walmart_demo.errors import InvalidRequest, NotFound, ProviderFailure, QuotaExhausted
from walmart_demo.models import ProductDetails, SearchResponse
from walmart_demo.product_cleaner import clean_product, clean_search
from walmart_demo.product_service import ProductService


FIXTURES = Path(__file__).parent / "fixtures"


@dataclass
class ServiceParts:
    cache: MemoryStateStore
    quota: MemoryStateStore
    provider: AsyncMock
    service: ProductService


@pytest.fixture
def search_payload() -> list[dict]:
    return json.loads((FIXTURES / "walmart_search.json").read_text())


@pytest.fixture
def product_payload() -> list[dict]:
    return json.loads((FIXTURES / "walmart_product.json").read_text())


@pytest.fixture
def service_parts(search_payload, product_payload) -> ServiceParts:
    state = MemoryStateStore(limit=2)
    provider = AsyncMock()
    provider.search.return_value = search_payload
    provider.get_product.return_value = product_payload
    return ServiceParts(
        cache=state,
        quota=state,
        provider=provider,
        service=ProductService(cache=state, quota=state, provider=provider),
    )


async def test_cached_search_skips_provider_and_quota(
    service_parts: ServiceParts, search_payload: list[dict]
):
    cached_search = clean_search(search_payload, "dining table", cached=False)
    await service_parts.cache.put(
        "walmart:search:dining table", "search", cached_search.model_dump()
    )

    result = await service_parts.service.search(" Dining  TABLE ")

    assert result.cached is True
    assert result.query == "dining table"
    service_parts.provider.search.assert_not_awaited()
    assert (await service_parts.quota.read()).used == 0


async def test_cached_read_does_not_mutate_stored_document(
    service_parts: ServiceParts, search_payload: list[dict]
):
    key = "walmart:search:dining table"
    cached_search = clean_search(search_payload, "dining table", cached=False)
    await service_parts.cache.put(key, "search", cached_search.model_dump())

    result = await service_parts.service.search("dining table")

    assert result.cached is True
    stored = await service_parts.cache.get(key)
    assert stored is not None
    assert stored["cached"] is False


async def test_uncached_search_reserves_calls_provider_and_caches(
    service_parts: ServiceParts,
):
    result = await service_parts.service.search(" Dining  TABLE ")

    assert result.cached is False
    assert result.query == "dining table"
    service_parts.provider.search.assert_awaited_once_with("dining table")
    assert (await service_parts.quota.read()).used == 1
    cached = await service_parts.cache.get("walmart:search:dining table")
    assert cached is not None
    assert SearchResponse.model_validate(cached) == result


async def test_uncached_product_reserves_once_and_caches(
    service_parts: ServiceParts,
):
    result = await service_parts.service.get_product("22048376")

    assert result.cached is False
    service_parts.provider.get_product.assert_awaited_once_with("22048376")
    assert (await service_parts.quota.read()).used == 1
    cached = await service_parts.cache.get("walmart:product:22048376")
    assert cached is not None
    assert ProductDetails.model_validate(cached) == result


async def test_quota_exhaustion_still_allows_cached_reads(
    service_parts: ServiceParts, product_payload: list[dict]
):
    cached_product = clean_product(product_payload, "22048376", cached=False)
    await service_parts.cache.put(
        "walmart:product:22048376", "product", cached_product.model_dump()
    )
    await service_parts.quota.reserve()
    await service_parts.quota.reserve()

    result = await service_parts.service.get_product("22048376")

    assert result.cached is True
    service_parts.provider.get_product.assert_not_awaited()
    assert (await service_parts.quota.read()).used == 2


async def test_uncached_request_at_quota_limit_does_not_call_provider(
    service_parts: ServiceParts,
):
    await service_parts.quota.reserve()
    await service_parts.quota.reserve()

    with pytest.raises(QuotaExhausted):
        await service_parts.service.get_product("22048376")

    service_parts.provider.get_product.assert_not_awaited()
    assert (await service_parts.quota.read()).used == 2


async def test_provider_failure_remains_counted(service_parts: ServiceParts):
    service_parts.provider.search.side_effect = ProviderFailure()

    with pytest.raises(ProviderFailure):
        await service_parts.service.search("dining table")

    assert (await service_parts.quota.read()).used == 1
    assert await service_parts.cache.get("walmart:search:dining table") is None


@pytest.mark.parametrize("payload", [[], [{"product_id": "different", "name": "x"}]])
async def test_invalid_product_payload_is_provider_failure_and_not_cached(
    service_parts: ServiceParts, payload: list[dict]
):
    service_parts.provider.get_product.return_value = payload

    with pytest.raises(ProviderFailure):
        await service_parts.service.get_product("22048376")

    assert (await service_parts.quota.read()).used == 1
    assert await service_parts.cache.get("walmart:product:22048376") is None


async def test_provider_product_not_found_remains_not_found(service_parts: ServiceParts):
    service_parts.provider.get_product.side_effect = NotFound()

    with pytest.raises(NotFound):
        await service_parts.service.get_product("22048376")


@pytest.mark.parametrize("query", ["", " \n\t ", "x" * 121])
async def test_invalid_search_is_rejected_before_state_access(
    service_parts: ServiceParts, query: str
):
    with pytest.raises(InvalidRequest):
        await service_parts.service.search(query)

    service_parts.provider.search.assert_not_awaited()
    assert (await service_parts.quota.read()).used == 0


@pytest.mark.parametrize("product_id", ["", "abc", "12-34", "1" * 33])
async def test_invalid_product_id_is_rejected_before_state_access(
    service_parts: ServiceParts, product_id: str
):
    with pytest.raises(InvalidRequest):
        await service_parts.service.get_product(product_id)

    service_parts.provider.get_product.assert_not_awaited()
    assert (await service_parts.quota.read()).used == 0
