"""Bounded asynchronous client for Bright Data's dataset APIs."""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
from time import monotonic
from typing import Any

import httpx

from walmart_demo.config import Settings
from walmart_demo.errors import NotFound, ProviderFailure, ProviderTimeout


_BASE_URL = "https://api.brightdata.com/datasets/v3"
_POLL_BACKOFF_SECONDS = (0.25, 0.5, 1.0, 2.0, 3.0)


class BrightDataClient:
    """Fetch Walmart search and product datasets from Bright Data."""

    def __init__(
        self,
        settings: Settings,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._settings = settings
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient()

    async def __aenter__(self) -> BrightDataClient:
        return self

    async def __aexit__(
        self,
        exc_type: object,
        exc_value: object,
        traceback: object,
    ) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Close the HTTP client only when this adapter created it."""

        if self._owns_client:
            await self._client.aclose()

    async def search(self, query: str) -> list[dict[str, Any]]:
        """Trigger a search snapshot, wait for it, and return its records."""

        deadline = monotonic() + self._settings.provider_timeout_seconds
        response = await self._request(
            "POST",
            f"{_BASE_URL}/trigger",
            deadline=deadline,
            params={
                "dataset_id": self._settings.search_dataset_id,
                "include_errors": "true",
                "type": "discover_new",
                "discover_by": "keyword",
                "limit_per_input": "10",
            },
            json=[
                {
                    "keyword": query,
                    "domain": "https://www.walmart.com",
                }
            ],
        )
        trigger_result = self._json(response)
        if not isinstance(trigger_result, Mapping):
            raise ProviderFailure()
        snapshot_id = trigger_result.get("snapshot_id")
        if not isinstance(snapshot_id, str) or not snapshot_id:
            raise ProviderFailure()

        await self._wait_until_ready(snapshot_id, deadline)
        snapshot = await self._request(
            "GET",
            f"{_BASE_URL}/snapshot/{snapshot_id}",
            deadline=deadline,
            params={"format": "json"},
        )
        return self._array_json(snapshot)

    async def get_product(self, product_id: str) -> list[dict[str, Any]]:
        """Scrape one Walmart product URL and return its provider records."""

        deadline = monotonic() + self._settings.provider_timeout_seconds
        response = await self._request(
            "POST",
            f"{_BASE_URL}/scrape",
            deadline=deadline,
            params={
                "dataset_id": self._settings.product_dataset_id,
                "format": "json",
                "include_errors": "true",
            },
            json=[{"url": f"https://www.walmart.com/ip/{product_id}"}],
            not_found_on_404=True,
        )
        return self._array_json(response)

    async def _wait_until_ready(self, snapshot_id: str, deadline: float) -> None:
        attempt = 0
        while True:
            self._remaining(deadline)
            response = await self._request(
                "GET",
                f"{_BASE_URL}/progress/{snapshot_id}",
                deadline=deadline,
            )
            progress = self._json(response)
            if not isinstance(progress, Mapping):
                raise ProviderFailure()

            status = progress.get("status")
            if status == "ready":
                return
            if not isinstance(status, str) or status in {
                "failed",
                "error",
                "canceled",
                "cancelled",
            }:
                raise ProviderFailure()

            remaining = self._remaining(deadline)
            delay = _POLL_BACKOFF_SECONDS[
                min(attempt, len(_POLL_BACKOFF_SECONDS) - 1)
            ]
            await asyncio.sleep(min(delay, remaining))
            attempt += 1

    async def _request(
        self,
        method: str,
        url: str,
        *,
        deadline: float,
        not_found_on_404: bool = False,
        **kwargs: Any,
    ) -> httpx.Response:
        remaining = self._remaining(deadline)
        try:
            response = await self._client.request(
                method,
                url,
                headers={
                    "Authorization": (
                        f"Bearer {self._settings.brightdata_api_key}"
                    )
                },
                timeout=remaining,
                **kwargs,
            )
        except httpx.TimeoutException as exc:
            raise ProviderTimeout() from exc
        except httpx.RequestError as exc:
            raise ProviderFailure() from exc

        if response.status_code == 404 and not_found_on_404:
            raise NotFound()
        if response.is_error:
            raise ProviderFailure()
        return response

    @staticmethod
    def _remaining(deadline: float) -> float:
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise ProviderTimeout()
        return remaining

    @staticmethod
    def _json(response: httpx.Response) -> Any:
        try:
            return response.json()
        except ValueError as exc:
            raise ProviderFailure() from exc

    @classmethod
    def _array_json(cls, response: httpx.Response) -> list[dict[str, Any]]:
        result = cls._json(response)
        if not isinstance(result, list) or any(
            not isinstance(item, dict) for item in result
        ):
            raise ProviderFailure()
        return result
