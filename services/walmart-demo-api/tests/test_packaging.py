"""Static assertions for the container and operator runbook."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).parents[1]
BRIGHT_DATA_KEY_NAME = "BRIGHTDATA_" + "API_KEY"


def _read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def test_runtime_module_exports_lazy_asgi_app() -> None:
    from walmart_demo.app import app

    assert callable(app)


def test_env_example_contains_only_expected_names_and_dummy_values() -> None:
    lines = [line for line in _read(".env.example").splitlines() if line]
    assignments = dict(line.split("=", 1) for line in lines)

    assert assignments == {
        BRIGHT_DATA_KEY_NAME: "unused-in-memory-mode",
        "USE_MEMORY_STORE": "true",
    }
    assert all(re.fullmatch(r"[A-Z][A-Z0-9_]*=[A-Za-z0-9_-]+", line) for line in lines)


def test_dockerfile_is_cloud_run_compatible_and_non_root() -> None:
    dockerfile = _read("Dockerfile")

    assert dockerfile.startswith("FROM python:3.13-slim\n")
    assert "pip install --no-cache-dir ." in dockerfile
    assert ".[test]" not in dockerfile
    assert 'ENTRYPOINT ["/usr/bin/tini", "-g", "--"]' in dockerfile
    assert re.search(r"^USER\s+(?!root\b)\S+", dockerfile, re.MULTILINE)
    assert (
        'CMD ["sh", "-c", "uvicorn walmart_demo.app:app --host 0.0.0.0 '
        '--port ${PORT:-8080} --no-access-log"]'
    ) in dockerfile


def test_readme_covers_local_and_container_workflows() -> None:
    readme = _read("README.md")

    expected = (
        f"export {BRIGHT_DATA_KEY_NAME}='unused-in-memory-mode'",
        "export USE_MEMORY_STORE='true'",
        "uvicorn walmart_demo.app:app --reload --port 8080 --no-access-log",
        "docker build -t walmart-demo-api:local .",
        "docker run",
        "--publish 127.0.0.1:8080:8080",
        "http://localhost:8080/docs",
        "@modelcontextprotocol/inspector@1.0.0",
        "http://localhost:8080/mcp",
    )
    for text in expected:
        assert text in readme

    assert "--publish 8080:8080" not in readme
    assert "@modelcontextprotocol/inspector@latest" not in readme
    assert "DEMO_API_KEY" not in readme
    assert "Authorization: Bearer" not in readme


def test_readme_covers_guarded_cloud_run_runbook() -> None:
    readme = _read("README.md")
    gitignore = _read(".gitignore")

    expected = (
        "gcloud services enable",
        "firestore.googleapis.com",
        "gcloud firestore databases create",
        "roles/datastore.user",
        "default Compute Engine service account",
        "gcloud builds submit",
        "gcloud run deploy",
        "--env-vars-file=.env.deploy",
        "--min 0 --max 1",
        "EXTERNAL ACTION — REQUIRES USER AUTHORIZATION",
        "service_state/bright_data_quota",
        "spend limit",
        "gcloud run services describe",
        'curl --fail-with-body --silent --show-error "${SERVICE_URL}/health"',
    )
    for text in expected:
        assert text in readme

    assert ".env.deploy" in gitignore
    assert "--service-account=" not in readme
    assert "--set-secrets=" not in readme
    assert "export GOOGLE_APPLICATION_CREDENTIALS=" not in readme
    assert "GOOGLE_APPLICATION_CREDENTIALS:" not in readme
