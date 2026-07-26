# TLJH Automatic Workshop Sync Design

## Goal

Automatically synchronize the public workshop repository when a user's server
opens and provide the shared workshop credentials without custom Unix-user
creation or filesystem hooks.

## Design

Use two standard JupyterHub `Spawner` settings:

- `Spawner.default_url` points at nbgitpuller's `/git-pull` endpoint with the
  workshop repository, `main` branch, `search-agent-study-group` target, and
  JupyterLab redirect. JupyterHub starts the server normally; the browser then
  runs nbgitpuller and opens the synchronized workspace.
- `Spawner.environment` receives values loaded from
  `/srv/search-workshop/.env` with `python-dotenv`. The workshop notebooks call
  `load_dotenv()` and then `os.getenv()`, so existing spawned environment values
  remain authoritative without a per-user `.env` symlink.

Install `python-dotenv` in TLJH's Hub environment because JupyterHub evaluates
the drop-in. Keep nbgitpuller in TLJH's shared user environment because it is a
Jupyter Server extension.

Keep `infra/tljh-gcp/workshop.py` as the single source of the drop-in.
`create.sh` appends that file verbatim to the generated VM startup script rather
than maintaining a second embedded Python copy.

This removes the `pre_spawn_hook`, early `ensure_user()` call, duplicated TLJH
username logic, `runuser` subprocess, ownership changes, and shared `.env`
symlink. Repository synchronization occurs after the server is ready. A sync
failure is shown by nbgitpuller but does not prevent access to the server.

Editing `/srv/search-workshop/.env` requires a Hub reload and restart of running
user servers before the new values appear in their environments.

## Cleanup

- Replace `shared-workshop-env.py` with the focused `workshop.py` drop-in.
- Remove the obsolete live drop-in from the VM after installing its replacement.
- Leave existing user files and `.env` symlinks untouched; they are harmless and
  deleting user-owned files is outside this change.
- Update tests, the runbook, and the existing implementation plan so agents do
  not reintroduce the hook.

## Out of Scope

- Private repository authentication.
- Deleting or overwriting user workspaces.
- Changing Clerk, HTTPS, or JupyterHub access controls.
- Changing the shared package environment.
