# Small TLJH on Google Cloud

The Hub uses one `e2-medium` (4 GB RAM), verified on December 6, 2026. It uses
FirstUse username/password authentication, uses an allowlist during private
preparation, and limits HTTPS to the confirmed home IP. Phoenix runs on a separate
VM at [phoenix.np-training.dev](https://phoenix.np-training.dev), with HTTPS and a
shared viewer login. See the [Phoenix setup guide](phoenix/README.md).

Use the [operations runbook](OPERATIONS.md) for the exact `gcloud` and IAP
commands to resize or roll back, reapply login/firewall settings, update the
home IP, preserve certificate renewal, reopen conference access, and verify
the running Hub. It also records the measured preparation workload used for
the sizing decision.

The earlier 2 GB preparation size ran out of memory during concurrent evaluation.
The subsequent two-user check on 4 GB is not a classroom capacity estimate. Size
conference capacity from representative notebook memory and concurrent users.

The deployment project is `np-public-training`. The existing hostname remains
`search-workshop.np-training.dev`; a DNS name is independent of the GCP
project that hosts the VM.

## 1. Create the VM

The included script creates the static IP, firewall rules, and Compute Engine VM, then installs TLJH in the background. It uses the project's existing `default` network.

```bash
gcloud auth login
GCP_PROJECT=np-public-training \
ADMIN_USER=gh-npatta01 \
./create.sh
```

Bootstrap defaults are `us-east4-c`, VM name `tljh`, Ubuntu 24.04, `e2-medium`, and a 40-GB balanced disk. Override the first two with `GCP_ZONE` and `HUB_NAME`. The VM has no service account. The base script allows web traffic on 80/443 and adds an IAP SSH rule; apply the additional rules in the [operations runbook](OPERATIONS.md#create-or-update-preparation-firewall-rules) to override the default network's broader SSH access and restrict preparation HTTPS.

Create a DNS `A` record for `search-workshop.np-training.dev` pointing to the static IP printed by the script. Installation takes several minutes. Wait for bootstrap to finish, then configure HTTPS and authentication over IAP SSH. Daily disk snapshots are optional.

Recreating this VM in another GCP project assigns a new static IP. Update the
Squarespace `A` record to that new IP before enabling HTTPS; the Clerk callback
URL does not change because the hostname stays the same.

## 2. Enable HTTPS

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
configuring login. Install the [HTTP certificate override](OPERATIONS.md#preserve-certificate-renewal-with-private-https) before limiting HTTPS to the home IP.

## 3. Configure authentication

The live deployment uses `firstuseauthenticator.FirstUseAuthenticator`.
Returning users supply the password they chose on their first login. The
[owner-only login](OPERATIONS.md#apply-owner-only-login) and
[workshop-opening](OPERATIONS.md#reopen-for-the-workshop) commands are in the
operations runbook.

On a fresh deployment, first establish HTTPS and the home-IP firewall. Then,
over IAP, temporarily enable FirstUse registration while keeping the bootstrap
administrator blocked:

```bash
sudo tljh-config set auth.type firstuseauthenticator.FirstUseAuthenticator
sudo tljh-config add-item auth.FirstUseAuthenticator.blocked_users gh-npatta01
sudo tljh-config set auth.FirstUseAuthenticator.min_password_length 8
sudo tljh-config set auth.FirstUseAuthenticator.create_users true
sudo tljh-config set auth.FirstUseAuthenticator.allow_all true
sudo tljh-config reload hub
```

Create the normal `npatta01` account from the allowed home connection, then
apply the runbook's guarded owner-only command. Do not grant administrator
privileges to an unclaimed username.

### Optional: switch to Clerk OIDC

Clerk is an alternative to the current FirstUse flow. Enable Google and GitHub in the Clerk
application, and add this redirect URL:

```text
https://search-workshop.np-training.dev/hub/oauth_callback
```

Create a Clerk OAuth application and configure TLJH with its client ID and
secret. The following is the complete OIDC setup; replace the client ID and
secret, but keep the Clerk instance URLs:

```bash
sudo tljh-config set auth.type oauthenticator.generic.GenericOAuthenticator
sudo tljh-config set auth.GenericOAuthenticator.client_id CLERK_CLIENT_ID
sudo tljh-config set auth.GenericOAuthenticator.authorize_url https://next-shark-17.clerk.accounts.dev/oauth/authorize
sudo tljh-config set auth.GenericOAuthenticator.token_url https://next-shark-17.clerk.accounts.dev/oauth/token
sudo tljh-config set auth.GenericOAuthenticator.userdata_url https://next-shark-17.clerk.accounts.dev/oauth/userinfo
sudo tljh-config set auth.GenericOAuthenticator.oauth_callback_url https://search-workshop.np-training.dev/hub/oauth_callback
sudo tljh-config set auth.GenericOAuthenticator.username_claim email
sudo tljh-config set auth.GenericOAuthenticator.userdata_from_id_token False
sudo tljh-config set auth.GenericOAuthenticator.allow_all True
sudo tljh-config add-item auth.GenericOAuthenticator.scope openid
sudo tljh-config add-item auth.GenericOAuthenticator.scope email
sudo tljh-config remove-item users.admin gh-npatta01
sudo tljh-config add-item users.admin npatta01@gmail.com
read -rsp 'Clerk client secret: ' CLERK_CLIENT_SECRET; echo
sudo tljh-config set auth.GenericOAuthenticator.client_secret "$CLERK_CLIENT_SECRET"
unset CLERK_CLIENT_SECRET
sudo tljh-config reload
```

The Clerk-hosted sign-in page provides both Google and GitHub buttons. User
names are their verified primary email addresses. The `email` scope already
provides this value, so no custom authenticator or mapping is needed. Manage
access and admin status from **Hub Control Panel → Admin**.

Email punctuation such as `.` and `@` is valid in the Hub username. TLJH keeps
that email visible in JupyterHub and deterministically derives a separate Linux
account name for the user's server and home directory. The Linux name can be
shortened and given a numeric suffix, so never strip punctuation or guess it;
use `generate_system_username` as shown in the cleanup procedure below.

## 4. Workshop repository and packages

The course comes from the private source repository, `npatta01/adk-agent`.
The Hub pulls a read-only teaching repository at `/srv/search-workshop/course.git`.
Its `COURSE-SOURCE.txt` records the source revision. Only the workshop notebooks,
helpers, assets, Skills, and shared requirements are exported. The course
repository contains independent snapshot commits, so student servers can pull
the files with their ordinary Linux permissions.

Each new server opens nbgitpuller, clones or updates `~/adk-agent`, and goes
straight to `presentations/pydata-global-2026/notebooks/00_setup.ipynb`.
Existing servers can [sync and open Notebook 0](https://search-workshop.np-training.dev/hub/user-redirect/git-pull?repo=file%3A%2F%2F%2Fsrv%2Fsearch-workshop%2Fcourse.git&branch=main&targetPath=adk-agent&urlpath=lab%2Ftree%2Fadk-agent%2Fpresentations%2Fpydata-global-2026%2Fnotebooks%2F00_setup.ipynb).
The explicit `targetPath` keeps refreshes in the same checkout.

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

The shared environment pins **ADK 2.15.1** with **MCP 2.3.0** and **Google GenAI 2.34.0**. ADK 2.15.1 supports MCP 2.x but requires `google-genai<3`, so keep the GenAI SDK on the compatible 2.x release. Keep the shared environment and [`workshop/requirements.txt`](../../workshop/requirements.txt) aligned so every participant runs the APIs shown in the workshop. Updating the requirements in Git does not update an already running hub; install them into its shared user environment before teaching with this baseline.

The active workshop routes model calls through OpenRouter using LiteLLM 1.111.1 with filelock 4.3.2. The ADK OpenInference instrumentor captures its model calls as well as agent/tool spans. Fill in `OPENROUTER_API_KEY`; `OPENROUTER_MODEL` defaults to `google/gemini-3.1-flash-lite`. Set `ORDER_API_BASE_URL` to a working teaching API and configure the Phoenix collector independently.

`create.sh` also creates one shared `/srv/search-workshop/.env`, readable by the
`jupyterhub-users` group. Fill in the model/API settings once over SSH:

```bash
sudo nano /srv/search-workshop/.env
```

For Phoenix, use the [SOPS/IAP configuration helper](phoenix/README.md#configure-the-existing-hub)
to validate a dedicated MEMBER writer key and merge only the Phoenix settings.
It supports a read-only dry run, keeps other credentials, and restarts no users.
The viewer password belongs in the browser login, never in the notebook env.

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

## 5. Apply configuration updates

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

## 6. Manage users

With the current FirstUse flow, registration and the owner allowlist are
managed through `tljh-config` using the operations runbook. To block an account,
add its exact username to `auth.FirstUseAuthenticator.blocked_users` and reload
the Hub.

If the optional Clerk flow is enabled, Clerk controls authentication: approve
people through its dashboard or waitlist and limit its sign-up window. Hub
accounts are created on the first permitted sign-in.

Use **Hub Control Panel → Admin** to manage admin status and running servers.
To revoke access, block the account in the active authenticator, then stop and
delete the Hub user. Stock TLJH deliberately leaves the Unix account and home
directory in place, so removing the Hub record alone does not remove the
user's files.

### Permanently delete a user's files

First stop the user's server from the Hub Admin page. Then run this manually
over SSH when you want a clean reset. Replace `person@example.com` with the
exact Hub username shown in the Admin page. The helper computes TLJH's
shortened Unix name (including its collision-avoidance hash), and the
home-directory check prevents deleting the wrong account:

```bash
HUB_USER='person@example.com'
SYSTEM_USER="$(sudo /opt/tljh/hub/bin/python3 - "$HUB_USER" <<'PY'
import sys
from tljh.user_creating_spawner import generate_system_username

print(generate_system_username("jupyter-" + sys.argv[1]))
PY
)"
HOME_DIR="$(getent passwd "$SYSTEM_USER" | cut -d: -f6)"
test "$HOME_DIR" = "/home/$SYSTEM_USER" || {
  echo "Refusing to delete unexpected account/home: $SYSTEM_USER $HOME_DIR" >&2
  exit 1
}
sudo userdel --remove "$SYSTEM_USER"
```

Afterward, an allowed user can sign in again and TLJH will create a
new home. Deleting only `~/adk-agent` is less destructive: the
next server start will clone/sync that repository again. Deleting an entire
home while leaving its Unix account in place is not supported; remove the
account with the procedure above so TLJH can recreate it.

Use `gcloud` and IAP for the VM and Hub configuration. FirstUse is the current
login method; Clerk applies only if explicitly enabled. The existing owner is
a normal user, while `/hub/admin` is available only to configured administrators.

## 7. Teardown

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
