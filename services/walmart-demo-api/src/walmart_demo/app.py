"""FastAPI application composition and public error contract."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from time import monotonic
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from google.cloud import firestore_v1

from walmart_demo.adapters.bright_data import BrightDataClient
from walmart_demo.adapters.firestore import FirestoreCacheStore, FirestoreQuotaStore
from walmart_demo.adapters.memory import MemoryStateStore
from walmart_demo.api import create_api_router
from walmart_demo.config import Settings
from walmart_demo.errors import (
    DomainError,
    InvalidRequest,
    NotFound,
    ProviderFailure,
    ProviderTimeout,
    QuotaExhausted,
)
from walmart_demo.order_service import OrderService
from walmart_demo.observability import (
    begin_request,
    configure_structured_logging,
    current_cache_status,
    end_request,
)
from walmart_demo.product_service import ProductService
from walmart_demo.mcp_server import create_mcp_server


logger = logging.getLogger(__name__)
request_logger = logging.getLogger("walmart_demo.request")


def _canonical_route(request: Request) -> str:
    route = request.scope.get("route")
    route_path = getattr(route, "path", None)
    return route_path if isinstance(route_path, str) else "UNMATCHED"


def _is_product_route(request: Request) -> bool:
    return _canonical_route(request) in {
        "/v1/products/search", "/v1/products/{product_id}"
    }


async def _product_error_headers(request: Request) -> dict[str, str] | None:
    if not _is_product_route(request):
        return None
    headers = {
        "X-Cache": current_cache_status(),
        "X-Quota-Limit": str(request.app.state.settings.quota_limit),
    }
    try:
        quota = await request.app.state.product_service.quota_state()
    except Exception as exc:
        logger.error(
            "Quota state unavailable while rendering error",
            extra={
                "error_type": type(exc).__name__,
                "route": _canonical_route(request),
            },
        )
        return headers
    headers.update(
        {
            "X-Quota-Limit": str(quota.limit),
            "X-Quota-Used": str(quota.used),
            "X-Quota-Remaining": str(quota.remaining),
        }
    )
    return headers


def _error_response(
    status_code: int,
    code: str,
    message: str,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message}},
        headers=headers,
    )


class _SafeFastAPI(FastAPI):
    """Stop handled HTTP failures from escaping Starlette into the ASGI server."""

    async def __call__(self, scope: dict, receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await super().__call__(scope, receive, send)
            return

        response_started = False

        async def track_response(message: dict) -> None:
            nonlocal response_started
            if message.get("type") == "http.response.start":
                response_started = True
            await send(message)

        try:
            await super().__call__(scope, receive, track_response)
        except Exception as exc:
            request = Request(scope)
            logger.error(
                "app_error",
                extra={
                    "error_type": type(exc).__name__,
                    "route": _canonical_route(request),
                },
            )
            if not response_started:
                response = _error_response(
                    500,
                    "internal_error",
                    "An unexpected internal error occurred.",
                )
                await response(scope, receive, send)


def _build_product_service(
    settings: Settings, provider: BrightDataClient
) -> ProductService:
    if settings.use_memory_store:
        state = MemoryStateStore(settings.quota_limit)
        return ProductService(cache=state, quota=state, provider=provider)

    client = firestore_v1.AsyncClient(
        project=settings.gcp_project,
        database=settings.firestore_database,
    )
    return ProductService(
        cache=FirestoreCacheStore(client),
        quota=FirestoreQuotaStore(client, settings.quota_limit),
        provider=provider,
    )


class _CanonicalMCPPath:
    """Adapt the un-suffixed public mount path to FastMCP's root route."""

    def __init__(self, app: Any) -> None:
        self._app = app

    async def __call__(self, scope: dict, receive: Any, send: Any) -> None:
        child_scope = dict(scope)
        child_scope["path"] = "/"
        child_scope["raw_path"] = b"/"
        await self._app(child_scope, receive, send)


def _register_exception_handlers(app: FastAPI) -> None:
    domain_statuses = (
        (InvalidRequest, 400),
        (QuotaExhausted, 429),
        (NotFound, 404),
        (ProviderFailure, 502),
        (ProviderTimeout, 504),
    )

    async def handle_domain_error(
        request: Request, exc: DomainError
    ) -> JSONResponse:
        status_code = next(
            (
                mapped_status
                for error_type, mapped_status in domain_statuses
                if isinstance(exc, error_type)
            ),
            500,
        )
        if isinstance(exc, ProviderTimeout):
            message = ProviderTimeout.default_message
        elif isinstance(exc, ProviderFailure):
            message = ProviderFailure.default_message
        else:
            message = exc.message
        return _error_response(
            status_code, exc.code, message,
            await _product_error_headers(request),
        )

    app.add_exception_handler(DomainError, handle_domain_error)

    async def handle_http_error(
        request: Request, exc: HTTPException
    ) -> JSONResponse:
        if isinstance(exc.detail, dict):
            code = str(exc.detail.get("code", "http_error"))
            message = str(exc.detail.get("message", "The request failed."))
        else:
            code = "http_error"
            message = str(exc.detail)
        headers = dict(exc.headers or {})
        headers.update(await _product_error_headers(request) or {})
        return _error_response(exc.status_code, code, message, headers)

    app.add_exception_handler(HTTPException, handle_http_error)

    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        del exc
        return _error_response(
            400, "invalid_request", "The request parameters are invalid.",
            await _product_error_headers(request),
        )

    app.add_exception_handler(RequestValidationError, handle_validation_error)

    async def handle_unexpected_error(
        request: Request, exc: Exception
    ) -> JSONResponse:
        del exc
        return _error_response(
            500, "internal_error", "An unexpected internal error occurred.",
            await _product_error_headers(request),
        )

    app.add_exception_handler(Exception, handle_unexpected_error)


def _install_openapi(app: FastAPI) -> None:
    def custom_openapi() -> dict[str, Any]:
        if app.openapi_schema is not None:
            return app.openapi_schema
        schema = get_openapi(
            title=app.title,
            version=app.version,
            description=app.description,
            routes=app.routes,
        )
        for path, path_item in schema.get("paths", {}).items():
            if not path.startswith("/v1"):
                continue
            for operation in path_item.values():
                if isinstance(operation, dict):
                    operation.get("responses", {}).pop("422", None)
        app.openapi_schema = schema
        return schema

    app.openapi = custom_openapi


def create_app(
    settings: Settings,
    product_service: ProductService | None = None,
    order_service: OrderService | None = None,
) -> FastAPI:
    """Compose the HTTP application from configuration and domain services."""

    configure_structured_logging()

    owned_provider: BrightDataClient | None = None
    if product_service is None:
        owned_provider = BrightDataClient(settings)
        product_service = _build_product_service(settings, owned_provider)
    if order_service is None:
        order_service = OrderService()

    mcp = create_mcp_server(product_service, order_service)
    mcp_http_app = mcp.streamable_http_app()

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        del application
        async with mcp.session_manager.run():
            try:
                yield
            finally:
                if owned_provider is not None:
                    await owned_provider.aclose()

    app = _SafeFastAPI(
        title="Walmart Teaching Demo API",
        version="1.0.0",
        description="Read-only Walmart product lookups and deterministic demo orders.",
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.product_service = product_service
    app.state.order_service = order_service
    app.state.mcp_server = mcp

    @app.middleware("http")
    async def log_request(request: Request, call_next):
        request_id = uuid4().hex
        telemetry, token = begin_request()
        started = monotonic()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            route_path = _canonical_route(request)
            request_logger.info(
                "request_complete",
                extra={
                    "request_id": request_id,
                    "route": route_path,
                    "status": status,
                    "duration_ms": round((monotonic() - started) * 1000, 3),
                    "cache_status": telemetry.cache_status,
                    "bright_data_called": telemetry.bright_data_called,
                },
            )
            end_request(token)

    _register_exception_handlers(app)
    app.include_router(create_api_router())
    app.add_route(
        "/mcp",
        _CanonicalMCPPath(mcp_http_app),
        methods=["POST"],
        include_in_schema=False,
    )

    @app.get("/health", include_in_schema=False)
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    _install_openapi(app)

    return app


class _EnvironmentConfiguredApplication:
    """Build the production ASGI app on first use, not on module import."""

    def __init__(self) -> None:
        self._application: FastAPI | None = None

    async def __call__(self, scope: dict, receive: Any, send: Any) -> None:
        if self._application is None:
            self._application = create_app(Settings.from_env())
        await self._application(scope, receive, send)


app = _EnvironmentConfiguredApplication()
