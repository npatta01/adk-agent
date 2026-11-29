# Small TLJH on Google Cloud

This is intentionally a small workshop setup on one `e2-medium`. One script
creates the VM; TLJH configuration, Clerk, and the Admin UI handle the rest.
There is no configured user-count limit; available CPU and memory are the
practical limits when several notebooks run at once.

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

Defaults are `us-east4-c`, VM name `tljh`, Ubuntu 24.04, `e2-medium`, and a 40-GB balanced disk. Override the first two with `GCP_ZONE` and `HUB_NAME`. The VM has no service account; web traffic is public on 80/443 and SSH is restricted to Google's IAP range.

Create a DNS `A` record for `search-workshop.np-training.dev` pointing to the static IP printed by the script. Installation takes several minutes. Log in once as `gh-npatta01` before changing authentication. Daily disk snapshots are optional but recommended.

Recreating this VM in another GCP project assigns a new static IP. Update the
Squarespace `A` record to that new IP before enabling HTTPS; the Clerk callback
URL does not change because the hostname stays the same.

## 2. Enable HTTPS

Run these commands in an administrator terminal inside JupyterHub, replacing the two values:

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
configuring Clerk.

## 3. Configure Clerk

Clerk is the only identity provider. Enable Google and GitHub in the Clerk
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

Each user's browser automatically opens nbgitpuller after their server is
ready. The first visit clones the repository; later visits pull upstream
changes while preserving local work, then open JupyterLab here:

```text
~/search-agent-study-group
```

Users can also refresh it immediately without stopping their server with this
link:

[Open or sync `search-agent-study-group`](https://search-workshop.np-training.dev/hub/user-redirect/git-pull?repo=https%3A%2F%2Fgithub.com%2Fabsurdwall%2Fsearch-agent-study-group.git&targetPath=search-agent-study-group&urlpath=lab%2Ftree%2Fsearch-agent-study-group&branch=main)

The explicit `targetPath` keeps this link aligned with the automatic startup
sync. Without it, nbgitpuller derives the folder name from the URL and may
create a second folder named `search-agent-study-group.git`.

If a sync fails, nbgitpuller shows the error in the browser without blocking
access to the running server. The user can return to the Hub home page or open
JupyterLab directly and retry the sync link later.

nbgitpuller syncs files; it does not install Python packages. `create.sh` installs the combined dependencies from the project notebook requirements into TLJH's shared user environment, so all users see the same packages. Distributed notebooks never install packages into individual kernels.

The shared environment pins **ADK 2.15.1** with **MCP 2.3.0** and **Google GenAI 2.34.0**. ADK 2.15.1 supports MCP 2.x but requires `google-genai<3`, so keep the GenAI SDK on the compatible 2.x release. Keep the shared environment and [`notebooks/requirements.txt`](../../notebooks/requirements.txt) aligned so every participant runs the APIs shown in the workshop. Updating the requirements in Git does not update an already running hub; install them into its shared user environment before teaching with this baseline.

The active workshop routes model calls through OpenRouter using LiteLLM 1.111.1 with filelock 4.3.2. The ADK OpenInference instrumentor captures its model calls as well as agent/tool spans. Fill in `OPENROUTER_API_KEY`; `OPENROUTER_MODEL` defaults to `google/gemini-3.1-flash-lite`. Set `ORDER_API_BASE_URL` to a working teaching API and configure the Phoenix collector independently.

`create.sh` also creates one shared `/srv/search-workshop/.env`. Fill it in once
over SSH:

```bash
sudo nano /srv/search-workshop/.env
```

TLJH's `/etc/skel` creates this link in each new user's home directory:

```text
~/.env -> /srv/search-workshop/.env
```

The link always reads the shared file; credentials are not copied into user
homes. The workshop notebooks use `load_dotenv()`, which finds `.env` in the
parent home directory when they run inside `~/search-agent-study-group`.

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

Clerk controls who can authenticate. With the Clerk waitlist enabled, approve a
person in the Clerk dashboard; the Hub user is created automatically on their
first successful sign-in. For a short open enrollment period, temporarily
enable Clerk sign-ups and disable them again afterward. No JupyterHub user
needs to be pre-created.

Use **Hub Control Panel → Admin** to manage admin status and running servers.
To revoke access, block or delete the identity in Clerk, then stop and delete
the Hub user. Stock TLJH deliberately leaves the Unix account and home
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

Afterward, the same Clerk identity can sign in again and TLJH will create a
new home. Deleting only `~/search-agent-study-group` is less destructive: the
next server start will clone/sync that repository again. Deleting an entire
home while leaving its Unix account in place is not supported; remove the
account with the procedure above so TLJH can recreate it.

That is the whole operating model: GCP Console for the VM, Clerk for sign-in
and access approval, `tljh-config` for Hub settings, and `/hub/admin` for
servers and Hub administrators.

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
