"""Environment-backed application settings."""

from __future__ import annotations

import os
from dataclasses import dataclass

MAX_LIFETIME_PROVIDER_CALLS = 1_000


def _required_secret(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"{name} must be set to a nonempty value")
    return value


def _integer(name: str, default: int, maximum: int | None = None) -> int:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")
    if maximum is not None and value > maximum:
        raise ValueError(f"{name} must not exceed {maximum}")
    return value


def _boolean(name: str, default: bool) -> bool:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    normalized = raw_value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean")


@dataclass(frozen=True, slots=True)
class Settings:
    """Typed runtime configuration for the API."""

    brightdata_api_key: str
    gcp_project: str | None = None
    firestore_database: str = "(default)"
    quota_limit: int = 1_000
    search_dataset_id: str = "gd_l95fol7l1ru6rlo116"
    product_dataset_id: str = "gd_l95fol7l1ru6rlo116"
    provider_timeout_seconds: int = 55
    use_memory_store: bool = False

    @classmethod
    def from_env(cls) -> Settings:
        """Build settings from process environment variables."""

        project = (
            os.getenv("GCP_PROJECT") or os.getenv("GOOGLE_CLOUD_PROJECT") or ""
        ).strip()
        database = os.getenv("FIRESTORE_DATABASE", "(default)").strip()
        if not database:
            raise ValueError("FIRESTORE_DATABASE must be set to a nonempty value")

        return cls(
            brightdata_api_key=_required_secret("BRIGHTDATA_API_KEY"),
            gcp_project=project or None,
            firestore_database=database,
            quota_limit=_integer(
                "QUOTA_LIMIT", MAX_LIFETIME_PROVIDER_CALLS,
                MAX_LIFETIME_PROVIDER_CALLS,
            ),
            search_dataset_id=os.getenv(
                "SEARCH_DATASET_ID", "gd_l95fol7l1ru6rlo116"
            ).strip(),
            product_dataset_id=os.getenv(
                "PRODUCT_DATASET_ID", "gd_l95fol7l1ru6rlo116"
            ).strip(),
            provider_timeout_seconds=_integer("PROVIDER_TIMEOUT_SECONDS", 55),
            use_memory_store=_boolean("USE_MEMORY_STORE", False),
        )
