"""Production-process fixture that injects an unexpected REST service failure."""

from __future__ import annotations

from walmart_demo.app import create_app
from walmart_demo.config import Settings
from walmart_demo.order_service import OrderService
from walmart_demo.ports import QuotaState


class InjectedFailureProductService:
    async def search(self, query: str):
        del query
        raise RuntimeError("UVICORN-RAW-FAILURE-MARKER")

    async def quota_state(self) -> QuotaState:
        return QuotaState(limit=100, used=0)


app = create_app(
    Settings(
        brightdata_api_key="process-test-provider-key",
        quota_limit=100,
        use_memory_store=True,
    ),
    product_service=InjectedFailureProductService(),
    order_service=OrderService(),
)
