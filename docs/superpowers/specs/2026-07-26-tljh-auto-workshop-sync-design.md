# TLJH Automatic Workshop Sync Design

## Goal

Automatically synchronize the public workshop repository when a user's server
opens and link its `.env` to the shared workshop credentials without custom
Unix-user creation.

## Design

Use three standard JupyterHub `Spawner` settings:

- `Spawner.default_url` points at nbgitpuller's `/git-pull` endpoint with the
  workshop repository, `main` branch, `search-agent-study-group` target, and
  JupyterLab redirect. JupyterHub starts the server normally; the browser then
  runs nbgitpuller and opens the synchronized workspace.
- `Spawner.environment` receives values loaded from
  `/srv/search-workshop/.env` with `python-dotenv`.
- `Spawner.cmd` starts a small `workshop-singleuser` wrapper. The wrapper runs
  as the already-created Unix user, starts a bounded background wait for
  `~/search-agent-study-group`, and then creates
  `~/search-agent-study-group/.env` as a symlink to the shared file. It
  immediately executes the standard `jupyterhub-singleuser` command, so the
  repository is still synchronized by nbgitpuller after the server is ready.

Install `python-dotenv` in TLJH's Hub environment because JupyterHub evaluates
the drop-in. Keep nbgitpuller in TLJH's shared user environment because it is a
Jupyter Server extension.

Keep `infra/tljh-gcp/workshop.py` as the single source of the drop-in.
`create.sh` appends that file verbatim to the generated VM startup script rather
than maintaining a second embedded Python copy. Keep the wrapper in
`infra/tljh-gcp/workshop-singleuser` and install it at
`/usr/local/bin/workshop-singleuser`.

This keeps the earlier `pre_spawn_hook`, early `ensure_user()` call, duplicated
TLJH username logic, `runuser` subprocess, and ownership changes removed. The
wrapper naturally runs with the user's identity and home directory.
Repository synchronization occurs after the server is ready. A sync failure is
shown by nbgitpuller but does not prevent access to the server.

The wrapper creates or repairs symlinks but never replaces a regular `.env`
file. A regular file is treated as user-owned data and must be removed manually
before the shared link can take its place. The background wait is bounded so a
failed repository sync does not leave a process running indefinitely.

Because users read the linked file directly, edits to
`/srv/search-workshop/.env` are visible without copying it. A Hub reload and
user-server restart are still required for the separately injected process
environment to receive updated values.

## Cleanup

- Replace `shared-workshop-env.py` with the focused `workshop.py` drop-in.
- Remove the obsolete live drop-in from the VM after installing its replacement.
- Create or repair links for existing users on their next server restart while
  preserving regular `.env` files.
- Update tests, the runbook, and the existing implementation plan so agents do
  not reintroduce the hook.

## Out of Scope

- Private repository authentication.
- Deleting or overwriting user workspaces or regular `.env` files.
- Changing Clerk, HTTPS, or JupyterHub access controls.
- Changing the shared package environment.
