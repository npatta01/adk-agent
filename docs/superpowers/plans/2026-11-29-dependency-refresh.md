# Dependency refresh implementation plan

> Execute inline, with the existing tests and clean temporary environments as the verification gates.

**Goal:** Refresh the notebooks, teaching API, and three slide apps to current compatible stable dependencies.

**Architecture:** Keep the notebook requirements and service manifest separate. Resolve their direct dependencies against the official registries, update the npm lockfiles, and preserve the workshop's Python 3.12 runtime and existing behavior.

**Scope:** Refresh the compatible Python baseline, migrate the teaching service for its updated MCP/FastMCP dependencies, and refresh the three presentation apps. The separate [OpenRouter migration in PR #20](https://github.com/npatta01/adk-agent/pull/20) adds model routing and live notebook outputs on top of this branch. No deployments, shared environment changes, or credentials are included.

## Constraints and decisions

- Python remains `>=3.12,<3.13`.
- Use the newest compatible Google GenAI 2.x release: ADK 2.15.1 requires `google-genai<3`.
- Check the ADK/MCP and FastMCP Code Mode APIs with installed packages and the existing service tests before accepting their updates.
- Declare the Node minimum required by the refreshed build and browser tooling.
- Retain rebuilt standalone decks so their embedded libraries and source fingerprints match the refreshed manifests; preserve slide content and artwork.
- Keep test environments, package caches, and diagnostic output in `/tmp`.

## Tasks

- [x] Inventory the manifests, existing compatibility constraints, and current registry metadata.
- [x] Resolve and install the refreshed Python requirements in a clean Python 3.12 environment; update `notebooks/requirements.txt` and the version contract in `tests/test_adk_workshop_versions.py`.
- [x] Update `services/ecommerce-demo-api/pyproject.toml`; verify the API and Code Mode tests using the memory store.
- [x] Update all three `presentations/*/package.json` files and regenerate their `package-lock.json` files; verify builds and existing tests.
- [x] Align the setup documentation, review the final diff, and record verification and any intentionally retained constraints below.

## Verification

- Install and check the full notebook requirements on Python 3.12, then run `python -m pytest -q tests future/product/tests`.
- Install the service dependency groups and run `USE_MEMORY_STORE=true python -m pytest -q` in the service directory.
- For each slide app, run a clean npm install, its build commands and existing test suites, plus `npm audit` and `npm outdated`.
- Run `git diff --check` and inspect the final status for unrelated edits or generated artifacts.

## Status

Dependency-only branch completed and independently reverified on 2026-11-29 after the PR split. The two existing deferred-material test failures remain outside this change.

### Changes and compatibility decisions

- Notebook baseline: ADK 2.15.1, MCP 2.3.0, Google GenAI 2.34.0, Phoenix OTEL 0.17.3, OpenInference ADK 1.1.9, and Google GenAI instrumentation 1.6.7. Updated HTTPX, Rich, dotenv, and nbformat; declared IPython 9.19.1 explicitly. PR #20 separately adds the OpenRouter connector and its tracing changes.
- API baseline: FastMCP 4.2.6 and MCP 2.3.0, with current compatible FastAPI, Firestore, Pydantic, Uvicorn, and pytest floors.
- Migrated the SDK server to `MCPServer`, moved transport options to the HTTP app, and updated the integration tests to HTTPX2, two-stream transport tuples, and snake_case model fields. The upstream reference is the [MCP 2 migration guide](https://py.sdk.modelcontextprotocol.io/v2/migration/).
- Replaced Monty's removed `max_duration_secs` with `max_feed_duration_secs`, which limits total sandbox computation. Retained the 10-second wall-clock timeout, 50 MB memory limit, and six-call limit.
- Slide baseline: React/React DOM 19.3.1, Vite 8.4.0, React plugin 6.3.0, Lucide 1.84.0, Puppeteer Core 25.19.0, and singlefile plugin 2.3.4. Prism 1.30.0 was already current.
- Declared Node.js >=22.12.0 and removed the unsupported `--test-isolation=none` option so the existing tests run on Node 22.
- Added `presentations/agent-foundations/requirements.txt` for Pillow 13.0.0 and pillow-heif 1.9.0, which the source-image script and its tests import.
- Ruling: retain the regenerated HTML artifacts. Their source fingerprint includes the dependency manifest, and the artifacts embed React; retaining the old files would leave stale libraries and fail the source/artifact consistency test.

### Verified evidence

- Python 3.12.13: dependency-only checkout, `python -m pytest -q tests` — 55 passed.
- API memory-store suite: `USE_MEMORY_STORE=true python -m pytest -q` — 34 passed with no warnings.
- Broader notebook/deferred-material suite: 76 passed, two pre-existing failures described below.
- Both isolated Python environments pass `uv pip check`; `pip-audit` found no known vulnerabilities in either installed set.
- All three slide apps pass clean `npm ci`, production builds, and their test suites. Foundations: 22 JavaScript plus four Python tests; Orders: 10 tests plus four Sites packaging tests; MCP: 14 tests plus four Sites packaging tests.
- Browser checks cover rebuilt standalone decks, navigation, reduced motion, offline operation, and mobile layout. The separate Foundations browser verifier confirms all 43 slides, six chapters, mobile bounds, and zero console errors.
- `npm outdated --json` is empty for all three apps. All three `npm audit` results report zero vulnerabilities.
- An offline ADK integration smoke test exercised a real runner through model → function tool → model, loaded a SkillToolset, and captured five OpenInference spans without external model or telemetry calls.
- A second integration smoke test connected the actual notebook MCP helpers to the upgraded API on localhost. Tool filtering, detailed discovery, direct order lookup, and Code Mode execution all passed using synthetic data and no external product-provider calls.
- Read-only independent review found no actionable migration issues or remaining validation gaps in the scoped dependency changes.
- Final `git diff --check` passed; manifest dependencies and engine declarations match all three npm lockfiles. Concurrent focused-slide work was left untouched.

### Existing failures outside this update

Two tests in `future/product/tests/test_walmart_agent_notebooks.py` fail identically against an unmodified `git archive HEAD` source copy:

- `test_notebooks_are_valid_and_deterministic`: the deferred builder looks for screenshots under `future/product/notebooks/assets`, while the assets remain under the main notebook tree.
- `test_readme_links_both_notebooks_and_skill`: the deferred README no longer contains the links expected by the older test.

These deferred-material files were left unchanged. Hosted TLJH environments and deployed services were not modified; they require their normal separately authorized update process to use the new local baseline.
