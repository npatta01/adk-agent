# TLJH Automatic Workshop Sync Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Automatically sync the public workshop repository and link the shared environment before each TLJH user server starts.

**Architecture:** A supported `pre_spawn_hook` computes TLJH's deterministic Unix username, calls TLJH's idempotent `ensure_user()`, runs `/opt/tljh/user/bin/gitpuller` as that account, and creates the shared `.env` symlink. The same configuration is emitted by `create.sh` and deployed to the current VM.

**Tech Stack:** Bash, Python, TLJH `UserCreatingSpawner`, nbgitpuller 1.3.0, pytest, GCP IAP SSH.

## Global Constraints

- Repository: `https://github.com/absurdwall/search-agent-study-group.git`
- Branch: `main`
- Destination: `~/search-agent-study-group`
- Shared environment: `/srv/search-workshop/.env`
- Use `pre_spawn_hook`; it must call `ensure_user()` because it runs before `UserCreatingSpawner.start()`.
- `post_spawn_hook` is unsupported by the installed TLJH spawner.

### Task 1: Add a failing hook behavior test

**Files:**
- Create: `tests/test_tljh_workshop_sync.py`

- [x] Write a test that loads the config with a fake TLJH config object, supplies a fake account and subprocess runner, and asserts the gitpuller command targets the account's workshop directory and creates the `.env` symlink.
- [x] Run `pytest tests/test_tljh_workshop_sync.py -q` and confirm it fails because the current hook has no automatic sync behavior.

### Task 2: Implement the supported pre-spawn hook

**Files:**
- Modify: `infra/tljh-gcp/shared-workshop-env.py`
- Modify: `infra/tljh-gcp/create.sh`

- [x] Add constants for repository URL, branch, destination folder, and gitpuller executable.
- [x] Compute `generate_system_username("jupyter-" + spawner.user.name)`, set `spawner.username_template`, and call `user.ensure_user()` before resolving the account.
- [x] Resolve `pwd.getpwnam(system_username)`.
- [x] Run `runuser -u <account> -- /opt/tljh/user/bin/gitpuller <repo> main <home>/search-agent-study-group` with `check=True`.
- [x] Create the shared `.env` symlink only after sync succeeds, preserving an existing user `.env`.
- [x] Set `c.Spawner.pre_spawn_hook` and remove the unsupported `post_spawn_hook` assignment.
- [x] Run the focused test and confirm it passes.

### Task 3: Update operator documentation

**Files:**
- Modify: `infra/tljh-gcp/README.md`

- [x] Explain that first server start clones and later starts sync the repository automatically.
- [x] Retain the manual nbgitpuller link as an optional immediate refresh path.
- [x] Document that a sync failure blocks startup and should be checked in Hub logs.

### Task 4: Deploy and verify the live VM

**Files:**
- Deploy: `/opt/tljh/config/jupyterhub_config.d/shared-workshop-env.py`

- [x] Copy the checked-in helper to the VM and reload TLJH.
- [x] Confirm the Hub logs no longer report `post_spawn_hook` as unsupported.
- [x] Start a user server and verify `~/search-agent-study-group/.git` and the `.env` symlink as that user.
- [x] Verify the Hub endpoint and systemd service remain healthy.
