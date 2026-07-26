# TLJH Automatic Workshop Sync Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the custom TLJH pre-spawn hook with supported JupyterHub settings for automatic nbgitpuller synchronization and shared credentials.

**Architecture:** `Spawner.default_url` opens nbgitpuller after the user server starts. `Spawner.environment` injects values loaded from `/srv/search-workshop/.env`; no custom account creation, subprocess, ownership change, or symlink is required.

**Tech Stack:** Bash, Python, JupyterHub 5.5, TLJH `UserCreatingSpawner`, nbgitpuller 1.3, python-dotenv, pytest, GCP IAP SSH.

## Global Constraints

- Repository: `https://github.com/absurdwall/search-agent-study-group.git`
- Branch: `main`
- Destination: `~/search-agent-study-group`
- Shared environment source: `/srv/search-workshop/.env`
- Do not print shared environment values.
- Do not delete user homes, repositories, notebooks, or existing user `.env` files.
- Keep unrelated `docs/research/` files out of the commit.

---

### Task 1: Specify the supported configuration

**Files:**
- Modify: `tests/test_tljh_workshop_sync.py`
- Create: `infra/tljh-gcp/workshop.py`
- Delete: `infra/tljh-gcp/shared-workshop-env.py`

**Interfaces:**
- Consumes: `dotenv.dotenv_values('/srv/search-workshop/.env')`.
- Produces: `c.Spawner.environment` and `c.Spawner.default_url`.

- [ ] Replace the hook test with a test that loads `workshop.py` using a fake
  `dotenv_values`, asserts only non-`None` values enter `Spawner.environment`,
  and parses `Spawner.default_url` to verify `repo`, `branch`, `targetPath`, and
  `urlpath`.
- [ ] Run `pytest tests/test_tljh_workshop_sync.py -q` and confirm failure because
  `workshop.py` does not exist.
- [ ] Add this minimal configuration:

```python
from urllib.parse import urlencode

from dotenv import dotenv_values


c.Spawner.environment = {
    key: value
    for key, value in dotenv_values('/srv/search-workshop/.env').items()
    if value is not None
}
c.Spawner.default_url = '/git-pull?' + urlencode(
    {
        'repo': 'https://github.com/absurdwall/search-agent-study-group.git',
        'branch': 'main',
        'targetPath': 'search-agent-study-group',
        'urlpath': 'lab/tree/search-agent-study-group',
    }
)
```

- [ ] Delete `shared-workshop-env.py` and run the focused test until it passes.

### Task 2: Emit the simplified config during creation

**Files:**
- Modify: `infra/tljh-gcp/create.sh`
- Test: `tests/test_tljh_workshop_sync.py`

**Interfaces:**
- Consumes: TLJH Hub and user Python environments created by bootstrap.
- Produces: Hub `python-dotenv`, user `nbgitpuller`, and
  `/opt/tljh/config/jupyterhub_config.d/workshop.py`.

- [ ] Add a failing assertion that `create.sh` installs `python-dotenv` with
  `/opt/tljh/hub/bin/python` and contains the same `default_url` and
  `Spawner.environment` settings without `pre_spawn_hook`, `runuser`, or
  `ensure_user`.
- [ ] Run the focused test and confirm the expected assertion failure.
- [ ] Install `python-dotenv` into the Hub environment and replace the embedded
  hook with the minimal configuration from Task 1.
- [ ] Run the focused test and the full test suite.

### Task 3: Update the operator runbook

**Files:**
- Modify: `infra/tljh-gcp/README.md`

**Interfaces:**
- Consumes: the behavior established by Tasks 1-2.
- Produces: accurate create, update, troubleshooting, and cleanup instructions.

- [ ] State that sync starts after the user server is ready and failures do not
  block server access.
- [ ] Explain that shared keys are process environment variables, not a linked
  `.env` file.
- [ ] Document that editing `/srv/search-workshop/.env` requires
  `sudo tljh-config reload hub` and user-server restarts.
- [ ] Remove hook, symlink, and Hub-log troubleshooting claims.

### Task 4: Deploy, verify, review, and publish

**Files:**
- Deploy: `/opt/tljh/config/jupyterhub_config.d/workshop.py`
- Remove: `/opt/tljh/config/jupyterhub_config.d/shared-workshop-env.py`

**Interfaces:**
- Consumes: the tested drop-in and current `np-public-training` VM.
- Produces: healthy live Hub using the simplified settings and an updated PR #7.

- [ ] Install `python-dotenv` in `/opt/tljh/hub`, install `workshop.py`, remove
  only the obsolete drop-in, and reload the Hub.
- [ ] Verify JupyterHub and Traefik are active, the Hub API and public login
  return HTTP 200, the installed config contains the expected nbgitpuller URL,
  and only environment key names are reported.
- [ ] Ask an independent reviewer to inspect the final diff and verification
  evidence; resolve actionable findings.
- [ ] Run `pytest -q tests`, shell syntax checks, and `git diff --check`.
- [ ] Commit only the scoped files and push `codex/gcp-tljh-simple` to PR #7.
