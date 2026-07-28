# TLJH Shared Workshop Environment Link Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create `~/search-agent-study-group/.env` as a safe symlink to `/srv/search-workshop/.env` for every TLJH user.

**Architecture:** A small wrapper starts a bounded background wait for nbgitpuller to create the repository, then creates or repairs the symlink while preserving any regular `.env` file. `Spawner.cmd` launches the wrapper, which immediately executes TLJH's normal `jupyterhub-singleuser` command.

**Tech Stack:** Bash, JupyterHub 5.5, TLJH `UserCreatingSpawner`, nbgitpuller, pytest, GCP IAP SSH.

## Global Constraints

- Link: `~/search-agent-study-group/.env` -> `/srv/search-workshop/.env`.
- Never overwrite a regular user-created `.env` file.
- Keep the custom account-creation/pre-spawn hook removed.
- Do not print shared environment values.
- Do not stage unrelated `docs/research/` files.

---

### Task 1: Add the single-user wrapper test-first

**Files:**
- Create: `infra/tljh-gcp/workshop-singleuser`
- Create: `tests/test_tljh_workshop_singleuser.py`

**Interfaces:**
- Consumes: `$HOME`, optional test overrides beginning with `WORKSHOP_`, and the standard single-user arguments.
- Produces: a background symlink attempt followed by `exec` of `jupyterhub-singleuser`.

- [ ] Write a pytest that runs the wrapper with a temporary home and fake single-user command, creates `.git` after launch, and asserts `.env` becomes a symlink to the shared file.
- [ ] Add a second case proving a regular `.env` file remains unchanged.
- [ ] Run `pytest -q tests/test_tljh_workshop_singleuser.py` and confirm it fails because the wrapper is absent.
- [ ] Implement a bounded loop in `workshop-singleuser`; create or repair only symlinks, leave regular files unchanged, start the loop in the background, then `exec` `/opt/tljh/user/bin/jupyterhub-singleuser`.
- [ ] Run the focused test until it passes and run `bash -n infra/tljh-gcp/workshop-singleuser`.

### Task 2: Wire provisioning and configuration

**Files:**
- Modify: `infra/tljh-gcp/create.sh`
- Modify: `infra/tljh-gcp/workshop.py`
- Modify: `tests/test_tljh_workshop_sync.py`

**Interfaces:**
- Consumes: checked-in `workshop.py` and `workshop-singleuser` beside `create.sh`.
- Produces: `/usr/local/bin/workshop-singleuser` and `c.Spawner.cmd = ['/usr/local/bin/workshop-singleuser']`.

- [ ] Extend the existing config test to expect `Spawner.cmd`; run it and confirm the expected failure.
- [ ] Set `Spawner.cmd` in `workshop.py` and make `create.sh` embed and install the checked-in wrapper with mode `0755`.
- [ ] Run the focused tests, `bash -n infra/tljh-gcp/create.sh`, and the full test suite.

### Task 3: Document, deploy, verify, and publish

**Files:**
- Modify: `infra/tljh-gcp/README.md`
- Modify: `docs/superpowers/specs/2026-07-26-tljh-auto-workshop-sync-design.md`

**Interfaces:**
- Consumes: the tested wrapper and current `np-public-training` VM.
- Produces: an accurate runbook, live links for existing users on restart, and updated PR #7.

- [ ] Document the repository-level symlink, regular-file preservation, and direct visibility of shared-file edits.
- [ ] Install the wrapper and updated `workshop.py` on `tljh`, reload the Hub, and restart only a controlled test/admin server if needed for verification.
- [ ] Verify services and HTTPS, confirm the deployed files match local checksums, and verify a real user link without printing secret values.
- [ ] Run `pytest -q tests`, all shell syntax checks, and `git diff --check`.
- [ ] Obtain an independent review, resolve actionable findings, commit only scoped files, and push `codex/gcp-tljh-simple` to PR #7.
