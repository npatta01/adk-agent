# TLJH Automatic Workshop Sync Design

## Goal

Automatically synchronize the public workshop repository and make one shared
`.env` available to every user with standard TLJH filesystem behavior.

## Design

Use two independent, supported mechanisms:

- `Spawner.default_url` points at nbgitpuller's `/git-pull` endpoint with the
  workshop repository, `main` branch, `search-agent-study-group` target, and
  JupyterLab redirect.
- `/srv/search-workshop/.env` holds the shared workshop values. A symlink at
  `/etc/skel/.env` makes new TLJH accounts receive
  `~/.env -> /srv/search-workshop/.env`, following TLJH's documented shared-data
  pattern.

The workshop notebooks call `load_dotenv()`. From a notebook inside
`~/search-agent-study-group`, python-dotenv searches parent directories and
finds `~/.env`. The shared file remains the single source; credentials are not
copied into user homes.

`/etc/skel` only affects accounts created afterward. Deployment therefore runs
a one-time, ownership-preserving link operation for existing TLJH homes. It
creates or repairs symlinks but never replaces a regular user-created `.env`
file.

This needs no custom spawn hook, wrapper command, Hub-side dotenv loading,
Unix-user lookup in JupyterHub configuration, or repository-specific
filesystem timing. Restart a running kernel or user server after changing the
shared file so code reloads its values.

## Files

- `infra/tljh-gcp/workshop.py`: nbgitpuller default URL only.
- `infra/tljh-gcp/create.sh`: creates the shared file and `/etc/skel/.env`.
- `infra/tljh-gcp/README.md`: creation, existing-user migration, updates, and
  credential warning.

## Out of Scope

- Private repository authentication.
- Replacing regular user-created `.env` files.
- Deleting or overwriting user workspaces.
- Changing Clerk, HTTPS, access controls, or shared packages.
