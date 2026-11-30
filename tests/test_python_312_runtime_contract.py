from pathlib import Path
import tomllib


ROOT = Path(__file__).resolve().parents[1]


def test_notebook_runtime_selects_python_312_minor():
    assert (ROOT / "notebooks/.python-version").read_text().strip() == "3.12"
    assert (ROOT / "notebooks/requirements.txt").read_text().startswith(
        "# Python >=3.12,<3.13\n"
    )


def test_service_runtime_is_python_312_only():
    project = tomllib.loads(
        (ROOT / "services/ecommerce-demo-api/pyproject.toml").read_text()
    )
    assert project["project"]["requires-python"] == ">=3.12,<3.13"

    dockerfile = (ROOT / "services/ecommerce-demo-api/Dockerfile").read_text()
    assert dockerfile.startswith(
        "FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim\n"
    )
