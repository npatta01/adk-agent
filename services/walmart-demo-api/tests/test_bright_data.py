from __future__ import annotations

import json
from dataclasses import replace
from unittest.mock import AsyncMock, call, patch

import httpx
import pytest
import respx

from walmart_demo.adapters.bright_data import BrightDataClient
from walmart_demo.config import Settings
from walmart_demo.errors import NotFound, ProviderFailure, ProviderTimeout


@pytest.fixture
def settings() -> Settings:
    return Settings(
        brightdata_api_key="brightdata-test-key",
        search_dataset_id="search-dataset",
        product_dataset_id="product-dataset",
        provider_timeout_seconds=5,
    )


@respx.mock
async def test_product_constructs_walmart_url(settings: Settings):
    route = respx.post(
        "https://api.brightdata.com/datasets/v3/scrape",
        params={
            "dataset_id": settings.product_dataset_id,
            "format": "json",
            "include_errors": "true",
        },
    ).mock(
        return_value=httpx.Response(200, json=[{"product_id": "22048376"}])
    )

    result = await BrightDataClient(settings).get_product("22048376")

    assert result == [{"product_id": "22048376"}]
    assert json.loads(route.calls[0].request.content) == [
        {"url": "https://www.walmart.com/ip/22048376"}
    ]


@respx.mock
async def test_search_triggers_polls_and_downloads_snapshot(settings: Settings):
    trigger = respx.post(
        "https://api.brightdata.com/datasets/v3/trigger",
        params={
            "dataset_id": settings.search_dataset_id,
            "include_errors": "true",
            "type": "discover_new",
            "discover_by": "keyword",
            "limit_per_input": "10",
        },
    ).mock(return_value=httpx.Response(200, json={"snapshot_id": "snapshot-1"}))
    progress = respx.get(
        "https://api.brightdata.com/datasets/v3/progress/snapshot-1"
    ).mock(return_value=httpx.Response(200, json={"status": "ready"}))
    snapshot = respx.get(
        "https://api.brightdata.com/datasets/v3/snapshot/snapshot-1",
        params={"format": "json"},
    ).mock(return_value=httpx.Response(200, json=[{"product_id": "123"}]))

    result = await BrightDataClient(settings).search("wireless headphones")

    assert result == [{"product_id": "123"}]
    assert json.loads(trigger.calls[0].request.content) == [
        {
            "keyword": "wireless headphones",
            "domain": "https://www.walmart.com",
        }
    ]
    assert len(progress.calls) == 1
    assert len(snapshot.calls) == 1


@respx.mock
async def test_search_keeps_polling_through_nonterminal_provider_phase(
    settings: Settings,
):
    respx.post("https://api.brightdata.com/datasets/v3/trigger").mock(
        return_value=httpx.Response(200, json={"snapshot_id": "snapshot-1"})
    )
    progress = respx.get(
        "https://api.brightdata.com/datasets/v3/progress/snapshot-1"
    ).mock(
        side_effect=[
            httpx.Response(200, json={"status": "finalizing"}),
            httpx.Response(200, json={"status": "ready"}),
        ]
    )
    respx.get(
        "https://api.brightdata.com/datasets/v3/snapshot/snapshot-1"
    ).mock(return_value=httpx.Response(200, json=[]))

    with patch(
        "walmart_demo.adapters.bright_data.asyncio.sleep", new=AsyncMock()
    ):
        assert await BrightDataClient(settings).search("coffee") == []

    assert len(progress.calls) == 2


@respx.mock
async def test_authorization_is_sent_as_bearer_token(settings: Settings):
    route = respx.post(
        "https://api.brightdata.com/datasets/v3/scrape"
    ).mock(return_value=httpx.Response(200, json=[]))

    await BrightDataClient(settings).get_product("1")

    assert route.calls[0].request.headers["Authorization"] == (
        f"Bearer {settings.brightdata_api_key}"
    )


@respx.mock
async def test_provider_401_maps_to_failure_without_response_body(
    settings: Settings,
):
    secret_body = "provider diagnostic that must not escape"
    respx.post("https://api.brightdata.com/datasets/v3/scrape").mock(
        return_value=httpx.Response(401, text=secret_body)
    )

    with pytest.raises(ProviderFailure) as exc_info:
        await BrightDataClient(settings).get_product("1")

    assert secret_body not in str(exc_info.value)
    assert str(exc_info.value) == ProviderFailure.default_message


@respx.mock
async def test_product_provider_404_maps_to_not_found_without_response_body(
    settings: Settings,
):
    secret_body = "private provider diagnostic"
    respx.post("https://api.brightdata.com/datasets/v3/scrape").mock(
        return_value=httpx.Response(404, text=secret_body)
    )

    with pytest.raises(NotFound) as exc_info:
        await BrightDataClient(settings).get_product("404")

    assert secret_body not in str(exc_info.value)


@respx.mock
async def test_polling_deadline_maps_to_provider_timeout(settings: Settings):
    timeout_settings = replace(settings, provider_timeout_seconds=1)
    respx.post("https://api.brightdata.com/datasets/v3/trigger").mock(
        return_value=httpx.Response(200, json={"snapshot_id": "slow-snapshot"})
    )
    progress = respx.get(
        "https://api.brightdata.com/datasets/v3/progress/slow-snapshot"
    ).mock(return_value=httpx.Response(200, json={"status": "running"}))

    with (
        patch(
            "walmart_demo.adapters.bright_data.monotonic",
            side_effect=[10.0, 10.0, 10.0, 10.0, 11.1],
        ),
        patch(
            "walmart_demo.adapters.bright_data.asyncio.sleep",
            new=AsyncMock(),
        ),
        pytest.raises(ProviderTimeout),
    ):
        await BrightDataClient(timeout_settings).search("slow query")

    assert len(progress.calls) == 1


@respx.mock
@pytest.mark.parametrize("result", [{"product_id": "1"}, "not-an-array", None])
async def test_product_rejects_non_array_json(settings: Settings, result: object):
    respx.post("https://api.brightdata.com/datasets/v3/scrape").mock(
        return_value=httpx.Response(200, json=result)
    )

    with pytest.raises(ProviderFailure):
        await BrightDataClient(settings).get_product("1")


@respx.mock
@pytest.mark.parametrize("result", [{"product_id": "1"}, "not-an-array", None])
async def test_search_rejects_non_array_snapshot_json(
    settings: Settings, result: object
):
    respx.post("https://api.brightdata.com/datasets/v3/trigger").mock(
        return_value=httpx.Response(200, json={"snapshot_id": "snapshot-1"})
    )
    respx.get(
        "https://api.brightdata.com/datasets/v3/progress/snapshot-1"
    ).mock(return_value=httpx.Response(200, json={"status": "ready"}))
    respx.get(
        "https://api.brightdata.com/datasets/v3/snapshot/snapshot-1"
    ).mock(return_value=httpx.Response(200, json=result))

    with pytest.raises(ProviderFailure):
        await BrightDataClient(settings).search("query")


@respx.mock
async def test_search_backoff_is_bounded_and_caps_at_three_seconds(
    settings: Settings,
):
    respx.post("https://api.brightdata.com/datasets/v3/trigger").mock(
        return_value=httpx.Response(200, json={"snapshot_id": "snapshot-1"})
    )
    progress = respx.get(
        "https://api.brightdata.com/datasets/v3/progress/snapshot-1"
    ).mock(
        side_effect=[
            *[
                httpx.Response(200, json={"status": "running"})
                for _ in range(7)
            ],
            httpx.Response(200, json={"status": "ready"}),
        ]
    )
    respx.get(
        "https://api.brightdata.com/datasets/v3/snapshot/snapshot-1"
    ).mock(return_value=httpx.Response(200, json=[]))
    sleep = AsyncMock()

    with patch("walmart_demo.adapters.bright_data.asyncio.sleep", new=sleep):
        await BrightDataClient(settings).search("query")

    assert len(progress.calls) == 8
    assert sleep.await_args_list == [
        call(0.25),
        call(0.5),
        call(1.0),
        call(2.0),
        call(3.0),
        call(3.0),
        call(3.0),
    ]


async def test_context_manager_closes_internally_created_client(
    settings: Settings,
):
    owned_client = AsyncMock(spec=httpx.AsyncClient)

    with patch(
        "walmart_demo.adapters.bright_data.httpx.AsyncClient",
        return_value=owned_client,
    ):
        async with BrightDataClient(settings):
            pass

    owned_client.aclose.assert_awaited_once_with()


async def test_close_does_not_close_injected_client(settings: Settings):
    injected_client = AsyncMock(spec=httpx.AsyncClient)
    client = BrightDataClient(settings, client=injected_client)

    await client.aclose()

    injected_client.aclose.assert_not_awaited()
