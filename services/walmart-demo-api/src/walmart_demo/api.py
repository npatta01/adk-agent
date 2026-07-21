"""Public REST routes for products and deterministic orders."""

from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Request, Response

from walmart_demo.models import (
    ErrorEnvelope,
    OrderDetails,
    OrderSummary,
    ProductDetails,
    SearchResponse,
)
from walmart_demo.order_service import OrderService
from walmart_demo.product_service import ProductService


_PRODUCT_RESPONSE_HEADERS = {
    "X-Cache": {
        "description": "Whether the clean product response came from cache.",
        "schema": {
            "type": "string",
            "enum": ["HIT", "MISS", "NOT_APPLICABLE"],
        },
    },
    "X-Quota-Limit": {
        "description": "Configured provider-call quota.",
        "schema": {"type": "integer", "minimum": 0},
    },
    "X-Quota-Used": {
        "description": "Provider calls reserved so far.",
        "schema": {"type": "integer", "minimum": 0},
    },
    "X-Quota-Remaining": {
        "description": "Provider-call quota still available.",
        "schema": {"type": "integer", "minimum": 0},
    },
}


_ERROR_DESCRIPTIONS = {
    400: "Invalid request parameters.",
    404: "Requested resource was not found.",
    429: "Live provider-call quota exhausted.",
    500: "Unexpected internal failure.",
    502: "Upstream provider failure.",
    504: "Upstream provider timeout.",
}


def _error_responses(*statuses: int) -> dict[int, dict]:
    return {
        status: {"model": ErrorEnvelope, "description": _ERROR_DESCRIPTIONS[status]}
        for status in statuses
    }


def _product_responses(*error_statuses: int) -> dict[int, dict]:
    responses = {
        200: {
            "description": "Successful product response.",
            "headers": _PRODUCT_RESPONSE_HEADERS,
        },
        **_error_responses(*error_statuses),
    }
    for status in error_statuses:
        responses[status]["headers"] = _PRODUCT_RESPONSE_HEADERS
    return responses


def get_product_service(request: Request) -> ProductService:
    return request.app.state.product_service


def get_order_service(request: Request) -> OrderService:
    return request.app.state.order_service


async def _add_product_headers(
    response: Response,
    result: SearchResponse | ProductDetails,
    service: ProductService,
) -> None:
    quota = await service.quota_state()
    response.headers["X-Cache"] = "HIT" if result.cached else "MISS"
    response.headers["X-Quota-Limit"] = str(quota.limit)
    response.headers["X-Quota-Used"] = str(quota.used)
    response.headers["X-Quota-Remaining"] = str(quota.remaining)


def create_api_router() -> APIRouter:
    """Create the four public versioned routes."""

    router = APIRouter(prefix="/v1")

    @router.get(
        "/products/search",
        response_model=SearchResponse,
        responses=_product_responses(400, 429, 500, 502, 504),
    )
    async def search_products(
        q: Annotated[str, Query(min_length=1, max_length=120)],
        response: Response,
        service: Annotated[ProductService, Depends(get_product_service)],
    ) -> SearchResponse:
        result = await service.search(q)
        await _add_product_headers(response, result, service)
        return result

    @router.get(
        "/products/{product_id}",
        response_model=ProductDetails,
        responses=_product_responses(400, 404, 429, 500, 502, 504),
    )
    async def get_product(
        product_id: Annotated[str, Path(pattern=r"^[0-9]{1,32}$")],
        response: Response,
        service: Annotated[ProductService, Depends(get_product_service)],
    ) -> ProductDetails:
        result = await service.get_product(product_id)
        await _add_product_headers(response, result, service)
        return result

    @router.get(
        "/orders",
        response_model=list[OrderSummary],
        responses=_error_responses(400, 500),
    )
    async def list_orders(
        service: Annotated[OrderService, Depends(get_order_service)],
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[OrderSummary]:
        return service.list_orders(start_date, end_date)

    @router.get(
        "/orders/{order_id}",
        response_model=OrderDetails,
        responses=_error_responses(404, 500),
    )
    async def get_order(
        order_id: str,
        service: Annotated[OrderService, Depends(get_order_service)],
    ) -> OrderDetails:
        return service.get_order(order_id)

    return router
