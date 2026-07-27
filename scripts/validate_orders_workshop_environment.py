"""Validate the prepared Orders-agent workshop environment before learners arrive."""

from __future__ import annotations

import importlib.metadata
import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_VERSIONS = {
    "google-adk": "2.5.0",
    "arize-phoenix-otel": "0.16.1",
    "openinference-instrumentation-google-adk": "0.1.17",
    "openinference-instrumentation-google-genai": "1.2.0",
    "google-genai": "2.12.1",
    "httpx": "0.28.1",
    "rich": "14.2.0",
    "python-dotenv": "1.1.0",
    "nbformat": "5.10.4",
}


def validate_environment() -> None:
    """Raise a concise error when the workshop image is not ready."""
    mismatches = []
    for distribution, expected_version in EXPECTED_VERSIONS.items():
        try:
            actual_version = importlib.metadata.version(distribution)
        except importlib.metadata.PackageNotFoundError:
            actual_version = "not installed"
        if actual_version != expected_version:
            mismatches.append(
                f"{distribution}={actual_version} (expected {expected_version})"
            )
    if sys.version_info[:2] != (3, 13):
        mismatches.append(
            f"Python={sys.version_info.major}.{sys.version_info.minor} (expected 3.13)"
        )
    if mismatches:
        raise RuntimeError("Workshop dependency mismatch: " + "; ".join(mismatches))

    required = ["GOOGLE_API_KEY", "PHOENIX_API_KEY", "PHOENIX_COLLECTOR_ENDPOINT", "JUPYTERHUB_USER"]
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise RuntimeError("Missing workshop configuration: " + ", ".join(missing))

    notebooks_path = str(ROOT / "notebooks")
    if notebooks_path not in sys.path:
        sys.path.insert(0, notebooks_path)
    from orders_agent_tools import healthcheck
    from opentelemetry import trace
    from phoenix.otel import register

    healthcheck()
    tracer_provider = register(
        project_name=f"{os.environ['JUPYTERHUB_USER']}-preflight",
        batch=True,
        verbose=False,
    )
    with trace.get_tracer("orders-agent-workshop-preflight").start_as_current_span(
        "orders-agent-workshop-preflight"
    ):
        pass
    if not tracer_provider.force_flush():
        raise RuntimeError("Phoenix telemetry did not flush before the timeout.")


if __name__ == "__main__":
    validate_environment()
    print("Orders workshop environment: ready")
