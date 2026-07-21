from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from walmart_demo.adapters.memory import MemoryStateStore
from walmart_demo.app import create_app
from walmart_demo.config import Settings
from walmart_demo.order_service import OrderService
from walmart_demo.product_service import ProductService


class FakeBrightDataClient:
    def __init__(self, fixtures: Path) -> None:
        self.search_payload = json.loads(
            (fixtures / "walmart_search.json").read_text(encoding="utf-8")
        )
        self.product_payload = json.loads(
            (fixtures / "walmart_product.json").read_text(encoding="utf-8")
        )
        self.search_queries: list[str] = []
        self.product_ids: list[str] = []

    async def search(self, query: str) -> list[dict]:
        self.search_queries.append(query)
        return self.search_payload

    async def get_product(self, product_id: str) -> list[dict]:
        self.product_ids.append(product_id)
        return self.product_payload


@pytest.fixture
def settings() -> Settings:
    return Settings(
        brightdata_api_key="provider-secret",
        quota_limit=3,
        use_memory_store=True,
    )


@pytest.fixture
def state_store(settings: Settings) -> MemoryStateStore:
    return MemoryStateStore(limit=settings.quota_limit)


@pytest.fixture
def provider() -> FakeBrightDataClient:
    return FakeBrightDataClient(Path(__file__).parent / "fixtures")


@pytest.fixture
def product_service(
    state_store: MemoryStateStore, provider: FakeBrightDataClient
) -> ProductService:
    return ProductService(cache=state_store, quota=state_store, provider=provider)


@pytest.fixture
def order_service() -> OrderService:
    return OrderService()


@pytest.fixture
def client(
    settings: Settings,
    product_service: ProductService,
    order_service: OrderService,
) -> TestClient:
    app = create_app(settings, product_service, order_service)
    return TestClient(app, raise_server_exceptions=False)


@pytest.fixture
def auth_headers(settings: Settings) -> dict[str, str]:
    del settings
    return {}
