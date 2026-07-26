# TLJH Project Migration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the TLJH VM in `np-training` with a clean `e2-medium` TLJH VM in `np-public-training`, preserving only shared configuration and credentials while discarding user homes.

**Architecture:** Use the existing `infra/tljh-gcp/create.sh` and `teardown.sh` scripts. Copy the current Clerk/TLJH configuration and shared workshop `.env` through a private temporary directory, create and verify the replacement, then delete the old VM, boot disk, firewall rules, static IP, and temporary secret copies. The public hostname remains `search-workshop.np-training.dev`; only its DNS A record changes.

**Tech Stack:** Google Cloud CLI, Compute Engine, TLJH, JupyterHub, Traefik, Clerk OIDC, Let's Encrypt, nbgitpuller.

## Current Status

- Replacement: `np-public-training` / `us-east4-c` / `tljh` / `136.70.136.17`.
- Verified: startup succeeded; JupyterHub and Traefik are active; Clerk OIDC,
  nbgitpuller, shared packages, and the shared `.env` are installed; no user
  homes were migrated. Public DNS resolves to the replacement, HTTP redirects
  to HTTPS, and Let's Encrypt serves a valid certificate for the hostname.
- Removed: the source VM, boot disk, `tljh-web`, `tljh-iap-ssh`, and `tljh-ip`
  from `np-training`.
- Completed: Clerk login redirects to the existing Clerk application, the Hub
  API returns HTTP 200, usernames use Clerk's verified primary email claim,
  `npatta01@gmail.com` is the configured Hub admin, and the final target
  contains zero migrated user homes.

## Global Constraints

- Target project: `np-public-training`.
- Source project: `np-training`.
- Zone: `us-east4-c`; machine: `e2-medium`; boot disk: 40 GB `pd-balanced`.
- Preserve Clerk/TLJH configuration and `/srv/search-workshop/.env`; do not migrate user homes or notebooks.
- Keep the hostname and Clerk callback URL at `search-workshop.np-training.dev`.
- Never print Clerk secrets or shared `.env` contents.
- Do not delete unrelated GCP resources.

---

### Task 1: Update operator instructions

**Files:**
- Modify: `infra/tljh-gcp/README.md`
- Modify: `infra/tljh-gcp/create.sh`
- Modify: `infra/tljh-gcp/teardown.sh`

**Interfaces:**
- Consumes: existing environment-variable interface for `GCP_PROJECT`, `GCP_ZONE`, `HUB_NAME`, and `ADMIN_USER`.
- Produces: copy-paste examples targeting `np-public-training` and an explicit DNS migration note.

- [x] Replace generic `my-project` examples with `np-public-training` in operator-facing examples.
- [x] State that `search-workshop.np-training.dev` remains the hostname even though the GCP project changes.
- [x] Document that moving projects assigns a new static IP and requires updating the Squarespace DNS A record.
- [x] Run `bash -n infra/tljh-gcp/create.sh infra/tljh-gcp/teardown.sh` and `git diff --check`.

### Task 2: Capture reusable configuration without user data

**Files:**
- Read remotely: `/opt/tljh/config/config.yaml`
- Read remotely: `/srv/search-workshop/.env`
- Create temporarily: mode-`0700` directory under `/tmp`

**Interfaces:**
- Consumes: source VM `tljh` in `np-training`.
- Produces: private local copies used only for the replacement VM.

- [x] Confirm the exact source VM, boot disk, static IP, and two TLJH firewall rules.
- [x] Copy the TLJH config and shared `.env` into a `mktemp -d` directory without displaying their contents.
- [x] Set copied file permissions to `0600`.

### Task 3: Create and configure the replacement

**Files:**
- Execute: `infra/tljh-gcp/create.sh`
- Write remotely: `/opt/tljh/config/config.yaml`
- Write remotely: `/srv/search-workshop/.env`

**Interfaces:**
- Consumes: `GCP_PROJECT=np-public-training`, `ADMIN_USER=gh-npatta01`, and the private configuration copies.
- Produces: replacement VM `tljh`, static IP `tljh-ip`, firewall rules `tljh-web` and `tljh-iap-ssh`.

- [x] Run `GCP_PROJECT=np-public-training ADMIN_USER=gh-npatta01 ./infra/tljh-gcp/create.sh`.
- [x] Wait for `google-startup-scripts.service` to finish successfully.
- [x] Install the preserved config with HTTPS temporarily disabled until DNS points to the replacement.
- [x] Install the preserved shared `.env` with mode `0644`, matching the documented shared-credential model.
- [x] Reload JupyterHub and verify it uses `GenericOAuthenticator` with Clerk and `UserCreatingSpawner`.
- [x] Verify the repository sync configuration and shared package environment are present.

### Task 4: Remove the source deployment

**Files:**
- Execute: `infra/tljh-gcp/teardown.sh`

**Interfaces:**
- Consumes: source project `np-training`.
- Produces: no source TLJH VM, boot disk, TLJH firewall rules, or `tljh-ip` address.

- [x] Run the teardown preview with `GCP_PROJECT=np-training` and confirm it names only the source TLJH resources.
- [x] Run `GCP_PROJECT=np-training ./infra/tljh-gcp/teardown.sh --confirm`.
- [x] Verify the source VM, boot disk, address, and two firewall rules are absent.

### Task 5: DNS, HTTPS, and final verification

**Files:**
- Read remotely: JupyterHub and Traefik service status and logs.

**Interfaces:**
- Consumes: replacement static IP and user-managed Squarespace DNS.
- Produces: working `https://search-workshop.np-training.dev` deployment.

- [x] Ask the user to update the Squarespace A record to the replacement static IP (`136.70.136.17`).
- [x] Verify public DNS resolves to the replacement IP.
- [x] Enable the preserved TLJH HTTPS configuration and reload Traefik before reloading the Hub.
- [x] Verify HTTPS, Clerk login redirect, JupyterHub, Traefik, nbgitpuller target path, and absence of migrated user homes.
- [x] Remove the temporary secret directory.
- [x] Run `pytest -q tests`, shell syntax checks, and `git diff --check` (37 tests passed).
- [x] Commit and push the documentation updates to `codex/gcp-tljh-simple` / PR #7 (`945148d`).
