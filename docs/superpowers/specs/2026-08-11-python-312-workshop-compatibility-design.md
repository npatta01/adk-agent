# Python 3.12 Workshop Compatibility Design

**Date:** 2026-08-11

## Objective

Standardize the ecommerce workshop and its deployed MCP service on the Python 3.12 minor release so the materials match the work-hosted JupyterLab runtime (Python 3.12.6) without pinning a patch version.

## Runtime contract

- Supported Python range: `>=3.12,<3.13`.
- Notebook version selector: `3.12`, allowing the host to supply any compatible 3.12 patch release.
- Service container: the uv Python 3.12 Bookworm slim image.
- Python 3.13 is no longer part of the workshop runtime contract.

## Dependency policy

Keep the current workshop dependency versions, including ADK 2.6.3, MCP 1.29.0, FastMCP 3.4.6, and the current Phoenix instrumentation packages. Change a package version only if a clean Python 3.12 resolver or import check proves the current set incompatible.

The notebook dependency list remains in `notebooks/requirements.txt`; notebook cells continue to avoid package-install setup code. A `notebooks/.python-version` file communicates the required minor interpreter to local and hosted tooling.

The service project declares `requires-python = ">=3.12,<3.13"`, and its lockfile is regenerated under Python 3.12 so package markers and resolution reflect the deployed runtime.

## Files

- `notebooks/.python-version`: select Python 3.12 without a patch pin.
- `notebooks/requirements.txt`: document the supported Python range; dependency versions remain unchanged unless verification fails.
- `services/walmart-demo-api/pyproject.toml`: enforce `>=3.12,<3.13`.
- `services/walmart-demo-api/Dockerfile`: build from `ghcr.io/astral-sh/uv:python3.12-bookworm-slim`.
- `services/walmart-demo-api/uv.lock`: regenerate for the narrowed Python range.
- `README.md` and service documentation: state the Python 3.12 runtime requirement.
- Compatibility tests: assert the declared Python range, Docker base, and minor-only notebook selector.

## Verification

1. Create a disposable Python 3.12 environment and install `notebooks/requirements.txt` without modifying the hosted notebook kernel.
2. Import ADK, MCP, Phoenix/OpenInference instrumentation, Google GenAI, ipywidgets, HTTPX, and notebook-format packages under Python 3.12.
3. Run the workshop Skill/notebook tests under the disposable Python 3.12 environment.
4. Run `uv sync --locked --python 3.12` and the service test suite under Python 3.12.
5. Build the service container far enough to verify the Python 3.12 base and dependency installation if the local container runtime is available.
6. Confirm no notebook contains a `pip install` cell.

## Deployment and scope

This change updates source, lockfiles, tests, and the existing draft PR. It does not redeploy Cloud Run; deployment remains a separate explicit action because it changes an external service.
