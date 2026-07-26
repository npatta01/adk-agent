# TLJH Automatic Workshop Sync Design

## Goal

Every user server start should synchronize the public workshop repository into
the user's home directory and expose the shared workshop `.env` file there.

## Design

JupyterHub invokes `pre_spawn_hook` before TLJH's `UserCreatingSpawner.start()`.
The hook therefore computes TLJH's deterministic system username and calls
TLJH's idempotent `ensure_user()` first. It then runs nbgitpuller's `gitpuller`
executable as that Unix account and creates
`~/search-agent-study-group/.env` as a symlink to `/srv/search-workshop/.env`.
The spawner repeats the same account setup idempotently afterward.

The repository is public, so no per-user GitHub credentials are required.
nbgitpuller preserves local changes while bringing in upstream changes. A
sync failure fails the server start, making the problem visible rather than
leaving an incomplete workspace.

## Scope

- Modify the TLJH config emitted by `create.sh`.
- Keep the same config in the checked-in live-deploy helper.
- Update the runbook to explain automatic first clone and subsequent sync.
- Add one unit test for the hook's command and shared-env link behavior.
- Deploy the config to the current VM and verify a fresh spawn.

## Out of scope

- Private repository authentication.
- Deleting or overwriting user files.
- Changing Clerk or JupyterHub authentication.
