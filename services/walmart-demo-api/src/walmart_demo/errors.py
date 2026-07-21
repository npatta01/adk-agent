"""Domain exceptions shared by API and service layers."""

from __future__ import annotations


class DomainError(Exception):
    """Base class for errors safe to map to a public error response."""

    code = "domain_error"
    default_message = "The operation could not be completed."

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)


class InvalidRequest(DomainError):
    code = "invalid_request"
    default_message = "The request parameters are invalid."


class QuotaExhausted(DomainError):
    code = "quota_exhausted"
    default_message = (
        "The Bright Data request quota has been exhausted. "
        "Cached products and all orders remain available."
    )


class NotFound(DomainError):
    code = "not_found"
    default_message = "The requested resource was not found."


class ProviderFailure(DomainError):
    code = "provider_failure"
    default_message = "The upstream product data provider failed."


class ProviderTimeout(DomainError):
    code = "provider_timeout"
    default_message = "The upstream product data provider timed out."
