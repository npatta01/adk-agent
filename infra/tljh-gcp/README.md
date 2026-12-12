# Small TLJH on Google Cloud

This directory provisions and operates the private JupyterHub used for the
PyData workshop. The current Hub is an `e2-medium` (4 GB RAM), verified on
December 6, 2026. Clerk handles sign-in. During preparation, only approved IP addresses can reach HTTPS. Phoenix runs on a separate VM at
[phoenix.np-training.dev](https://phoenix.np-training.dev) with a shared viewer
login. See the [Phoenix setup guide](phoenix/README.md) for its credentials,
configuration helper, and verification record.

## Start here

| Job | Path |
| --- | --- |
| Build a Hub from scratch | Follow the [setup path](#1-create-the-vm) in this file, in order. |
| Operate the existing private Hub | Use the [operations runbook](OPERATIONS.md), starting with [the current configuration](OPERATIONS.md#current-preparation-configuration) and [the health check](OPERATIONS.md#verify-the-running-hub). |
| Prepare for or close a teaching window | Use [reopen for the workshop](OPERATIONS.md#reopen-for-the-workshop) and re-enable the preparation rules afterward. |
| Repair one attendee's environment | Use [reset one user's environment](#reset-one-users-environment). |
| Retire the deployment | Preview [teardown](#7-teardown), then follow [additional firewall cleanup](OPERATIONS.md#full-teardown-cleanup). |

The deployment project is `np-public-training`, and the hostname is
`search-workshop.np-training.dev`. A DNS name is independent of the GCP
project that hosts the VM.

## Setup path

The steps below are for a new VM or a deliberate rebuild. For changes to the
existing Hub, use the operations runbook so access and rollback checks stay
together.

### 1. Create the VM

Run the included script from this directory. It creates the static IP, base
firewall rules, and Compute Engine VM, then installs TLJH in the background on
the project's existing `default` network.

```bash
gcloud auth login
GCP_PROJECT=np-public-training \
ADMIN_USER=gh-npatta01 \
./create.sh
```

Bootstrap defaults are `us-east4-c`, VM name `tljh`, Ubuntu 24.04,
`e2-medium`, and a 40-GB balanced disk. Override the zone or name with
`GCP_ZONE` or `HUB_NAME`. The VM has no service account. The base script allows
web traffic on ports 80/443 and adds an IAP SSH rule. Apply the additional
[preparation firewall rules](OPERATIONS.md#create-or-update-preparation-firewall-rules)
before private testing.

Create a DNS `A` record for `search-workshop.np-training.dev` pointing to the
static IP printed by the script. Installation takes several minutes. Wait for
bootstrap to finish before configuring HTTPS and authentication over IAP SSH.
Daily disk snapshots are optional.

Recreating this VM in another GCP project assigns a new static IP. Update the
Squarespace `A` record to that new IP before enabling HTTPS; the Clerk callback
URL does not change because the hostname stays the same.

### 2. Enable HTTPS

Run these commands on the VM over IAP SSH, replacing the contact email:

```bash
sudo tljh-config set https.enabled true
sudo tljh-config set https.letsencrypt.email you@example.com
sudo tljh-config add-item https.letsencrypt.domains search-workshop.np-training.dev
sudo tljh-config reload proxy
sudo tljh-config reload hub
```

DNS must already resolve before Let's Encrypt can issue the certificate. Reload
the proxy first so Traefik creates its HTTPS entrypoint before JupyterHub starts
using it. Confirm `https://search-workshop.np-training.dev` works before
configuring login. Install the [HTTP certificate override](OPERATIONS.md#preserve-certificate-renewal-with-private-https)
before limiting HTTPS to the home IP.

### 3. Configure authentication

The private Hub uses the **Agent Workshop** Clerk development instance.
From the [Hub login page](https://search-workshop.np-training.dev/hub/login),
choose **Sign in**. New attendees can choose **Sign up** on the Clerk page.
On the consent screen, check for **Agent Workshop Notebooks** and
**Verify your identity**. Select **Allow** to open your notebook workspace.
Clerk offers GitHub and Google sign-in.
The manual signup form asks for a username and password and works without an
email address. An account with a verified email can also sign in with an email
code.

In TLJH, the root-only override at
`/opt/tljh/config/jupyterhub_config.d/95-workshop-clerk.py` configures
`oauthenticator.generic.GenericOAuthenticator` with Clerk's OAuth endpoints and
the `openid` scope. The OAuth application uses this callback.

```text
https://search-workshop.np-training.dev/hub/oauth_callback
```

Keep the Clerk OAuth client secret in the encrypted operator bundle. The Hub
uses the Clerk subject claim (`sub`) to resolve a stable workspace. The
existing owner's Clerk identity maps to the `gh-npatta01` administrator
account. New attendees receive separate `clerk-…` workspaces. An attendee
keeps their workspace when they change profile details or add a sign-in method
to the same Clerk account.

Anyone who can reach the private Hub can register through Clerk. Attendees
can create a username and password without providing an email address.
Network access follows the [preparation firewall rules](OPERATIONS.md#create-or-update-preparation-firewall-rules).

#### Change the sign-in names

For the Hub button, connect to the VM over IAP.

```bash
gcloud compute ssh tljh \
  --project=np-public-training --zone=us-east4-c --tunnel-through-iap
```

On the VM, open the file that holds the display name.

```bash
sudoedit /opt/tljh/config/jupyterhub_config.d/96-workshop-login-label.py
```

Set `workshop_login_button_label` to the exact text for the Hub button. The
current label configuration is below.

```python
c.GenericOAuthenticator.login_service = "Agent Workshop"
c.JupyterHub.template_paths = ["/opt/tljh/config/workshop-templates"]
c.JupyterHub.template_vars = {"workshop_login_button_label": "Sign in"}
```

When rebuilding the Hub, install the [login template](templates/login.html)
at `/opt/tljh/config/workshop-templates/login.html`. It inherits the built-in
page and sets the button text. [JupyterHub template reference](https://jupyterhub.readthedocs.io/en/stable/reference/templates.html)

Save the file, then reload the Hub from the VM.

```bash
sudo /opt/tljh/hub/bin/tljh-config reload hub
```

For the consent heading, select the **Agent Workshop** development instance
in the Clerk Dashboard and open **OAuth applications**. Select the Hub client
with the callback URL above, edit its **Name**, and save. [Clerk OAuth application settings](https://clerk.com/docs/guides/configure/auth-strategies/oauth/how-clerk-implements-oauth)

Start a fresh [Hub sign-in](https://search-workshop.np-training.dev/hub/login) to
check the button and the consent heading.

### 4. Workshop repository and packages

The course comes from the private source repository, `npatta01/adk-agent`.
The Hub pulls a read-only teaching repository at `/srv/search-workshop/course.git`.
Its `COURSE-SOURCE.txt` records the source revision. Only the workshop notebooks,
helpers, assets, Skills, and shared requirements are exported. The course
repository contains independent snapshot commits, so student servers can pull
the files with their ordinary Linux permissions.

Each new server opens nbgitpuller, clones or updates `~/adk-agent`, and goes
straight to `presentations/pydata-global-2026/notebooks/00_setup.ipynb`.
For an already-running JupyterLab session, share the
[attendee sync and reset steps](#sync-or-reset-workshop-notebooks).
The sync link uses the same `targetPath=adk-agent` as server startup.

Prepare the course repository before enabling student access. Export the
reviewed teaching paths from a pinned source revision, then commit the export
to `main` of the server-local bare repository. For an update, fast-forward
that branch so existing JupyterLab checkouts can pull the revision. Keep the
bare repository root-owned with read access for students. Git needs the exact
path configured as a trusted `safe.directory` for its local upload-pack.
Verify `git ls-remote file:///srv/search-workshop/course.git refs/heads/main`
as an ordinary local user.

nbgitpuller syncs files. Manage the shared Python environment separately using
the exported `workshop/requirements.txt`. Attendee notebooks use the Hub's
installed dependencies.

The shared environment pins **ADK 2.15.1** with **MCP 2.3.0** and **Google
GenAI 2.34.0**. ADK 2.15.1 supports MCP 2.x but requires `google-genai<3`,
so keep the GenAI SDK on the compatible 2.x release. Keep the shared
environment and [`workshop/requirements.txt`](../../workshop/requirements.txt)
aligned. Updating requirements in Git does not update an already running Hub;
install them into its shared user environment before teaching with this
baseline.

The active workshop routes model calls through OpenRouter using LiteLLM 1.111.1
with filelock 4.3.2. The ADK OpenInference instrumentor captures model calls
as well as agent/tool spans. Fill in `OPENROUTER_API_KEY`. `OPENROUTER_MODEL` defaults to `google/gemini-3.1-flash-lite`. Set
`ORDER_API_BASE_URL` only when overriding the default teaching API, and
configure the Phoenix collector independently.

`create.sh` also creates one shared `/srv/search-workshop/.env`, readable by the
`jupyterhub-users` group. Fill in the model/API settings once over SSH:

```bash
sudo nano /srv/search-workshop/.env
```

For Phoenix, use the [SOPS/IAP configuration helper](phoenix/README.md#configure-the-existing-hub)
to validate a dedicated MEMBER writer key and merge only the Phoenix settings.
It supports a read-only dry run, keeps other credentials, and restarts no users.
The viewer password belongs in the browser login, never in the notebook env.
The Phoenix guide owns the detailed package, credential, and trace-verification
workflow.

TLJH's `/etc/skel` creates this link in each new user's home directory:

```text
~/.env -> /srv/search-workshop/.env
```

The link always reads the shared file; credentials are not copied into user
homes. The workshop notebooks use `load_dotenv()`, which finds `.env` in the
parent home directory when they run inside `~/adk-agent`.

Restart running kernels or user servers after changing the shared file so code
loads the new values.

All Hub users can read these shared credentials through the link. Do not put
personal credentials in this file.

To install another Python package for everyone, use TLJH's shared user environment:

```bash
sudo /opt/tljh/user/bin/python -m pip install PACKAGE_NAME
```

Restart running user servers afterward so notebooks load the new package. Do not use the system Python's `pip`.

### 5. Apply configuration updates

`workshop.py` is the complete workshop-specific JupyterHub configuration. To
apply a newer copy and the shared link to an existing VM, run from this
directory:

```bash
gcloud compute scp workshop.py tljh:/tmp/workshop.py \
  --project np-public-training --zone us-east4-c --tunnel-through-iap
gcloud compute ssh tljh \
  --project np-public-training --zone us-east4-c --tunnel-through-iap \
  --command 'sudo ln -sfn /srv/search-workshop/.env /etc/skel/.env && sudo rm -f /usr/local/bin/workshop-singleuser && sudo install -m 0644 /tmp/workshop.py /opt/tljh/config/jupyterhub_config.d/workshop.py && rm -f /tmp/workshop.py && sudo tljh-config reload hub'
```

`/etc/skel` affects only accounts created afterward. Create or repair links for
existing TLJH users with this one-time command. Regular `.env` files are left
unchanged:

```bash
sudo bash -c '
for home_dir in /home/jupyter-*; do
  [ -d "$home_dir" ] || continue
  system_user=$(stat -c %U "$home_dir")
  if [ -L "$home_dir/.env" ]; then
    runuser -u "$system_user" -- ln -sfn /srv/search-workshop/.env "$home_dir/.env"
  elif [ ! -e "$home_dir/.env" ]; then
    runuser -u "$system_user" -- ln -s /srv/search-workshop/.env "$home_dir/.env"
  fi
done'
```

These commands do not delete user homes, notebooks, or repository checkouts.

## Daily operations

The [operations runbook](OPERATIONS.md) is the front door for access windows,
firewall changes, capacity changes, and health checks. Use the procedure below
when one attendee needs a safe checkout or home reset.

### 6. Manage users

Open [Hub Admin](https://search-workshop.np-training.dev/hub/admin) to find a
user and manage their server. Ask the attendee for the username in their
JupyterLab address, the segment after `/user/`. Match it to the exact name in
Admin. Clerk display names and email addresses can differ from Hub names.

#### Reset one user's environment

Start with the [attendee sync and reset steps](#sync-or-reset-workshop-notebooks)
for a stuck kernel or stale course files. Use the procedure below if an
administrator needs to replace the attendee’s checkout or reset their home
directory to clear user-installed packages and settings.

1. Ask the attendee to save their notebooks and wait before opening the Hub
   again. In Hub Admin, select **Stop Server** beside their exact username.
2. Connect to the VM over IAP.

```bash
gcloud compute ssh tljh \
  --project=np-public-training --zone=us-east4-c --tunnel-through-iap
```

3. Copy the exact Hub username into `HUB_USER`. Use `checkout` to refresh the
   course files, or change `RESET_SCOPE` to `home` for a fresh user environment.

```bash
HUB_USER='PASTE_EXACT_HUB_USERNAME'
RESET_SCOPE=checkout

sudo bash -s -- "$HUB_USER" "$RESET_SCOPE" <<'RESET'
set -euo pipefail
hub_user=$1
scope=$2
system_user="$(/opt/tljh/hub/bin/python3 - "$hub_user" <<'PY'
import sys
from tljh.user_creating_spawner import generate_system_username

print(generate_system_username("jupyter-" + sys.argv[1]))
PY
)"
home_dir="$(getent passwd "$system_user" | cut -d: -f6)"
if [[ "$home_dir" != "/home/$system_user" || ! -d "$home_dir" || -L "$home_dir" ]]; then
  echo "Expected a regular home for $system_user. Check the Hub username." >&2
  exit 1
fi

process_status=0
pgrep -u "$system_user" >/dev/null || process_status=$?
if [[ "$process_status" != 1 ]]; then
  echo "Stop the attendee's server and confirm its processes have exited." >&2
  exit 1
fi

case "$scope" in
  checkout) source="$home_dir/adk-agent" ;;
  home) source="$home_dir" ;;
  *) echo "Choose checkout or home." >&2
     exit 1 ;;
esac
if [[ ! -d "$source" || -L "$source" ]]; then
  echo "Expected a regular directory at $source." >&2
  exit 1
fi

backup="$(mktemp -d /home/.workshop-reset.XXXXXXXX)"
saved="$backup/$(basename "$source")"
printf 'Backup directory %s\n' "$backup"
mv -T -- "$source" "$saved"

if [[ "$scope" == home ]]; then
  if ! /usr/sbin/mkhomedir_helper "$system_user" 0077 /etc/skel \
    || ! test -L "$home_dir/.env" \
    || ! runuser -u "$system_user" -- test -r "$home_dir/.env"; then
    if [[ -e "$home_dir" || -L "$home_dir" ]]; then
      mv -T -- "$home_dir" "$backup/incomplete-home"
    fi
    mv -T -- "$saved" "$home_dir"
    echo "Could not initialize the fresh home. Restored the original." >&2
    exit 1
  fi
fi
printf 'Reset complete. Original files are at %s\n' "$saved"
RESET
```

4. Ask the attendee to start their server and open Notebook 0. The Hub
   restores the course checkout from its teaching repository. Run the setup
   check to confirm the shared environment is readable.

The reset preserves the attendee's Clerk account, Hub username, and Linux
UID. The original checkout or home is moved to the root-only backup printed
by the command. To restore it, stop the same server again, move the
replacement directory aside, and move the saved directory back to its
original path.

## Retire the deployment

### 7. Teardown

Preview the exact resources first:

```bash
GCP_PROJECT=np-public-training ./teardown.sh
```

Delete the VM and boot disk, the two firewall rules, and the reserved IP:

```bash
GCP_PROJECT=np-public-training ./teardown.sh --confirm
```

This permanently deletes Hub configuration, notebooks, and user homes on the boot disk. It does not delete the default network, DNS, Clerk configuration, or snapshots.

The base script manages its two original firewall rules. Follow the
[additional cleanup commands](OPERATIONS.md#full-teardown-cleanup) for the
SSH deny rule and any remaining preparation HTTPS rules.

## Sync or reset workshop notebooks

When you start a new server from the Hub landing page, it syncs `adk-agent`
and opens Notebook 0. If you already have JupyterLab open, save and close
your course notebooks. Use the sync link below and wait for Notebook 0 to
open, then reopen the notebook you want to use.
[Sync the workshop notebooks](https://search-workshop.np-training.dev/hub/user-redirect/git-pull?repo=file%3A%2F%2F%2Fsrv%2Fsearch-workshop%2Fcourse.git&branch=main&targetPath=adk-agent&urlpath=lab%2Ftree%2Fadk-agent%2Fpresentations%2Fpydata-global-2026%2Fnotebooks%2F00_setup.ipynb)

- **Restart Python.** Select **Kernel → Restart Kernel** to clear the
  notebook’s Python state, then run its cells from the top.
- **Restore one notebook.** Sync keeps your edits when they overlap a course
  update. To get the published copy, save and close the notebook and move it
  to a folder outside `adk-agent` in the file browser. Sync again to restore
  the published file at its original path.
- **Reset the course folder.** Save and close your course notebooks. In the
  file browser, rename `adk-agent` to an unused name such as `adk-agent-backup`.
  Sync again to create a fresh `adk-agent`. Your work stays in the renamed folder.
