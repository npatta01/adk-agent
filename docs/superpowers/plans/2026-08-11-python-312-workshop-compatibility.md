# Python 3.12 Workshop Compatibility Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make Python `>=3.12,<3.13` the enforced and verified runtime for the hosted notebooks and MCP service without pinning a Python patch release.

**Architecture:** Express the minor-version contract in notebook and service configuration, align the container base with Python 3.12, and lock the service under that interpreter. Prove compatibility with disposable Python 3.12 environments that resolve and import the real packages and run the existing service/workshop tests.

**Tech Stack:** Python 3.12, uv, pytest, Google ADK 2.6.3, MCP 1.29.0, FastMCP 3.4.6, Phoenix/OpenInference instrumentation, Docker/Podman when available.

## Global Constraints

- Supported Python range is exactly `>=3.12,<3.13`.
- `.python-version` contains `3.12`, not `3.12.6`.
- Notebook dependency versions remain unchanged unless a clean Python 3.12 resolver or import check fails.
- Notebook cells do not install packages.
- Cloud Run is not redeployed by this plan.
- Unrelated dirty worktree changes are not staged.

## File structure

- `tests/test_python_312_runtime_contract.py`: source contract for the notebook selector, service range, and container base.
- `notebooks/.python-version`: minor-only notebook interpreter selector.
- `notebooks/requirements.txt`: existing package list plus a human-readable Python range comment.
- `services/walmart-demo-api/pyproject.toml`: enforce the Python range.
- `services/walmart-demo-api/Dockerfile`: use the uv Python 3.12 Bookworm slim base.
- `services/walmart-demo-api/uv.lock`: resolve service dependencies for the narrowed range.
- `README.md` and `services/walmart-demo-api/README.md`: document the supported runtime.

---

### Task 1: Lock down the Python 3.12 runtime contract

**Files:**
- Create: `tests/test_python_312_runtime_contract.py`
- Test: `tests/test_python_312_runtime_contract.py`

**Interfaces:**
- Consumes: repository configuration files as text and TOML.
- Produces: deterministic assertions that fail if the project drifts to Python 3.13 or a patch-specific selector.

- [ ] **Step 1: Write failing source-contract tests**

```python
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def test_notebook_runtime_selects_python_312_minor():
    assert (ROOT / "notebooks/.python-version").read_text().strip() == "3.12"
    assert (ROOT / "notebooks/requirements.txt").read_text().startswith("# Python >=3.12,<3.13\n")


def test_service_runtime_is_python_312_only():
    project = tomllib.loads((ROOT / "services/walmart-demo-api/pyproject.toml").read_text())
    assert project["project"]["requires-python"] == ">=3.12,<3.13"
    dockerfile = (ROOT / "services/walmart-demo-api/Dockerfile").read_text()
    assert dockerfile.startswith("FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim\n")


def test_service_lock_matches_runtime_range():
    lock = tomllib.loads((ROOT / "services/walmart-demo-api/uv.lock").read_text())
    assert lock["requires-python"] == ">=3.12,<3.13"
```

- [ ] **Step 2: Run the targeted test and verify RED**

Run:

```bash
pytest -q tests/test_python_312_runtime_contract.py
```

Expected: failure because `notebooks/.python-version` is absent, the service allows Python 3.13, and the Dockerfile uses Python 3.13.

### Task 2: Align notebook and service configuration

**Files:**
- Create: `notebooks/.python-version`
- Modify: `notebooks/requirements.txt`
- Modify: `services/walmart-demo-api/pyproject.toml`
- Modify: `services/walmart-demo-api/Dockerfile`
- Modify: `services/walmart-demo-api/uv.lock`
- Modify: `README.md`
- Modify: `services/walmart-demo-api/README.md`

**Interfaces:**
- Consumes: the runtime contract from Task 1.
- Produces: Python 3.12 configuration consumed by uv, the container build, hosted setup documentation, and compatibility verification.

- [ ] **Step 1: Add the notebook minor selector and requirements header**

Create `notebooks/.python-version` containing:

```text
3.12
```

Prepend this line to `notebooks/requirements.txt` without changing dependency lines:

```text
# Python >=3.12,<3.13
```

- [ ] **Step 2: Narrow the service runtime and container base**

Set:

```toml
requires-python = ">=3.12,<3.13"
```

and:

```dockerfile
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim
```

- [ ] **Step 3: Regenerate the service lock under Python 3.12**

Run:

```bash
uv lock --python 3.12
```

from `services/walmart-demo-api`. Expected: `uv.lock` records `requires-python = ">=3.12,<3.13"` and resolves without dependency changes that are unrelated to the Python range.

- [ ] **Step 4: Document the runtime**

Update the root hosted-workshop setup and service README to state: “Python 3.12 is required; any 3.12 patch release is supported.” Keep ADK 2.6.3 and MCP 1.29.0 compatibility guidance unchanged.

- [ ] **Step 5: Run the source contract and verify GREEN**

Run:

```bash
pytest -q tests/test_python_312_runtime_contract.py
```

Expected: 3 tests pass.

### Task 3: Prove notebook dependency compatibility in a clean Python 3.12 environment

**Files:**
- Read: `notebooks/requirements.txt`
- Read: `tests/test_mcp_agent_skills.py`
- Read: `tests/test_mcp_skill_workshop_notebooks.py`
- Read: `tests/test_store_hours_tool.py`

**Interfaces:**
- Consumes: unchanged notebook package pins and Python 3.12.
- Produces: install, import, and workshop-test evidence independent of the host Python 3.13 environment.

- [ ] **Step 1: Create a disposable Python 3.12 environment**

```bash
compat_dir=$(mktemp -d)
uv venv --python 3.12 "$compat_dir/.venv"
uv pip install --python "$compat_dir/.venv/bin/python" -r notebooks/requirements.txt pytest
```

- [ ] **Step 2: Smoke-import the workshop packages**

```bash
"$compat_dir/.venv/bin/python" -c 'import google.adk, mcp, arize.otel, openinference.instrumentation.google_adk, openinference.instrumentation.google_genai, google.genai, ipywidgets, httpx, rich, dotenv, nbformat, langfuse, litellm, openai; print("Python 3.12 notebook imports passed")'
```

Expected: imports succeed and the interpreter reports Python 3.12.

- [ ] **Step 3: Run the workshop tests under Python 3.12**

```bash
"$compat_dir/.venv/bin/python" -m pytest -q \
  tests/test_mcp_agent_skills.py \
  tests/test_mcp_skill_workshop_notebooks.py \
  tests/test_store_hours_tool.py \
  tests/test_python_312_runtime_contract.py
```

Expected: zero failures.

- [ ] **Step 4: Confirm notebooks contain no install cells**

```bash
rg -n "(^|[^A-Za-z])(!pip|%pip|pip install|uv pip install)" notebooks --glob '*.ipynb'
```

Expected: no matches in distributed workshop notebooks.

### Task 4: Prove service compatibility under Python 3.12

**Files:**
- Read: `services/walmart-demo-api/pyproject.toml`
- Read: `services/walmart-demo-api/uv.lock`
- Read: `services/walmart-demo-api/test_app.py`

**Interfaces:**
- Consumes: service runtime configuration from Task 2.
- Produces: locked install and service-test evidence under Python 3.12.

- [ ] **Step 1: Sync the locked environment with Python 3.12**

Run from `services/walmart-demo-api`:

```bash
uv sync --locked --python 3.12
uv run --no-sync python -c 'import sys, fastmcp, mcp; assert sys.version_info[:2] == (3, 12); print(sys.version)'
```

Expected: locked sync and imports succeed under Python 3.12.

- [ ] **Step 2: Run service tests under Python 3.12**

```bash
USE_MEMORY_STORE=true uv run --no-sync pytest -q test_app.py
```

Expected: zero failures; third-party warnings may be reported separately.

- [ ] **Step 3: Verify the container definition**

If `podman` is installed, run:

```bash
podman build -t localhost/ecommerce-teaching-demo:python312 .
podman run --rm localhost/ecommerce-teaching-demo:python312 python --version
```

Expected: image builds and prints Python 3.12.x. If no container runtime is installed, record that the Dockerfile contract and uv sync were verified instead.

### Task 5: Commit and update the existing draft PR

**Files:**
- Modify: files listed in Tasks 1 and 2.

**Interfaces:**
- Consumes: green Python 3.12 compatibility evidence.
- Produces: a focused commit on draft PR #12.

- [ ] **Step 1: Run final relevant verification**

```bash
pytest -q tests/test_python_312_runtime_contract.py
USE_MEMORY_STORE=true uv run --no-sync pytest -q test_app.py
```

Run the second command from `services/walmart-demo-api`. Re-run the disposable notebook Python 3.12 import and test commands from Task 3.

- [ ] **Step 2: Stage only compatibility files**

```bash
git add \
  README.md \
  notebooks/.python-version \
  notebooks/requirements.txt \
  services/walmart-demo-api/Dockerfile \
  services/walmart-demo-api/README.md \
  services/walmart-demo-api/pyproject.toml \
  services/walmart-demo-api/uv.lock \
  tests/test_python_312_runtime_contract.py \
  docs/superpowers/plans/2026-08-11-python-312-workshop-compatibility.md
```

- [ ] **Step 3: Commit, push, and verify PR head**

```bash
git commit -m "build: standardize workshop on Python 3.12"
git push
gh pr view 12 --json url,state,isDraft,headRefOid
```

Expected: PR #12 remains an open draft and its head matches local `HEAD`.
