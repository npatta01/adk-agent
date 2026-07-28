# TLJH Shared Workshop Environment Link Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Provide the shared workshop environment as `~/.env` using TLJH's documented `/etc/skel` pattern.

**Architecture:** New accounts inherit a symlink from `/etc/skel/.env`; a safe one-time command creates the same link for existing homes. JupyterHub configuration remains limited to the nbgitpuller default URL.

**Tech Stack:** Bash, TLJH, nbgitpuller, python-dotenv, pytest, GCP IAP SSH.

## Global Constraints

- Link: `~/.env` -> `/srv/search-workshop/.env`.
- Never overwrite a regular user-created `.env` file.
- Do not add a spawn hook or wrapper.
- Do not print shared environment values.
- Do not stage unrelated `docs/research/` files.

---

### Task 1: Simplify provisioning and Hub configuration

**Files:**
- Modify: `infra/tljh-gcp/create.sh`
- Modify: `infra/tljh-gcp/workshop.py`
- Modify: `tests/test_tljh_workshop_sync.py`
- Remove: `infra/tljh-gcp/workshop-singleuser`
- Remove: `tests/test_tljh_workshop_singleuser.py`

- [x] Create `/etc/skel/.env` after provisioning the shared file.
- [x] Remove `Spawner.environment`, `Spawner.cmd`, Hub python-dotenv, and the
  custom wrapper while retaining nbgitpuller's `Spawner.default_url`.
- [x] Run the focused and full tests plus shell syntax checks.

### Task 2: Document and deploy

**Files:**
- Modify: `infra/tljh-gcp/README.md`
- Modify: `docs/superpowers/specs/2026-07-26-tljh-auto-workshop-sync-design.md`

- [x] Document `~/.env`, `/etc/skel`, existing-user linking, regular-file
  preservation, and kernel/server restart behavior.
- [x] Deploy `/etc/skel/.env`, create links for existing homes, remove the
  obsolete wrapper, install the simplified `workshop.py`, and reload the Hub.

### Task 3: Verify, review, and publish

- [x] Verify all existing homes have either the shared link or a preserved
  regular `.env`, services and HTTPS are healthy, and deployed checksums match.
- [x] Run `pytest -q tests`, shell syntax checks, and `git diff --check`.
- [x] Obtain an independent review and resolve actionable findings.
- [x] Commit only scoped files and push `codex/gcp-tljh-simple` to PR #7.
