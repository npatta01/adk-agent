# Small TLJH on Google Cloud

This is intentionally a small setup for one `e2-medium` and about six users. One script creates the VM; TLJH configuration and the Admin UI handle the rest.

## 1. Create the VM

The included script creates the static IP, firewall rules, and Compute Engine VM, then installs TLJH in the background. It uses the project's existing `default` network.

```bash
gcloud auth login
GCP_PROJECT=my-project \
ADMIN_USER=gh-npatta01 \
./create.sh
```

Defaults are `us-east4-c`, VM name `tljh`, Ubuntu 24.04, `e2-medium`, and a 40-GB balanced disk. Override the first two with `GCP_ZONE` and `HUB_NAME`. The VM has no service account; web traffic is public on 80/443 and SSH is restricted to Google's IAP range.

Create a DNS `A` record for `search-workshop.np-training.dev` pointing to the static IP printed by the script. Installation takes several minutes. Log in once as `gh-npatta01` before changing authentication. Daily disk snapshots are optional but recommended.

## 2. Enable HTTPS

Run these commands in an administrator terminal inside JupyterHub, replacing the two values:

```bash
sudo tljh-config set https.enabled true
sudo tljh-config set https.letsencrypt.email you@example.com
sudo tljh-config add-item https.letsencrypt.domains search-workshop.np-training.dev
sudo tljh-config reload
sudo tljh-config reload proxy
```

DNS must already resolve before Let's Encrypt can issue the certificate. Confirm `https://search-workshop.np-training.dev` works before configuring Clerk.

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
sudo tljh-config set auth.GenericOAuthenticator.username_claim sub
sudo tljh-config set auth.GenericOAuthenticator.userdata_from_id_token False
sudo tljh-config set auth.GenericOAuthenticator.allow_all True
sudo tljh-config add-item auth.GenericOAuthenticator.scope openid
sudo tljh-config add-item auth.GenericOAuthenticator.scope email
read -rsp 'Clerk client secret: ' CLERK_CLIENT_SECRET; echo
sudo tljh-config set auth.GenericOAuthenticator.client_secret "$CLERK_CLIENT_SECRET"
unset CLERK_CLIENT_SECRET
sudo tljh-config reload
```

The Clerk-hosted sign-in page provides both Google and GitHub buttons. User
names are the Clerk `sub` values (for example, `user_...`); manage access and
admin status from **Hub Control Panel → Admin**.

## 4. Workshop repository and packages

Each user's server automatically syncs the workshop repository before it
starts. The first start clones the repository; later starts pull upstream
changes while preserving local work:

```text
~/search-agent-study-group
```

Users can also refresh it immediately without stopping their server with this
link:

[Open or sync `search-agent-study-group`](https://search-workshop.np-training.dev/hub/user-redirect/git-pull?repo=https%3A%2F%2Fgithub.com%2Fabsurdwall%2Fsearch-agent-study-group.git&urlpath=lab%2Ftree%2Fsearch-agent-study-group&branch=main)

The automatic sync uses nbgitpuller as the Unix user who owns the workspace.
If the repository sync fails, the server start fails so the error is visible in
the Hub logs instead of leaving a partial checkout.

nbgitpuller syncs files; it does not install Python packages. `create.sh` installs the combined notebook dependencies once into TLJH's shared user environment, so all users see the same packages. The notebooks' `%pip install` cells should then find the requirements already satisfied.

`create.sh` also creates one shared `/srv/search-workshop/.env`. When a user's Jupyter server starts, it links that file to `~/search-agent-study-group/.env`. Fill it in once over SSH:

```bash
sudo nano /srv/search-workshop/.env
```

All Hub users can read these shared credentials. Do not put personal credentials in this file. If a user already has their own `.env`, the startup hook leaves it unchanged; remove it and restart their server to switch to the shared file.

To install another Python package for everyone, use TLJH's shared user environment:

```bash
sudo /opt/tljh/user/bin/python -m pip install PACKAGE_NAME
```

Restart running user servers afterward so notebooks load the new package. Do not use the system Python's `pip`.

## 5. Add or remove users in the UI

Open **Hub Control Panel → Admin → Add Users**. Paste the six generated Hub usernames, one per line, and leave the Admin checkbox off.

To remove someone, stop their server and delete the Hub user from the same Admin page. This installation intentionally deletes the generated Unix account and its home directory (including the cloned repository) when the Hub user is deleted. This is permanent; if the same Clerk identity signs in again, it receives a clean home and a fresh repository clone. Always stop the server before deleting the user. Deleting a user only in Clerk does not trigger this cleanup; delete the user from Hub as well.

You can also manage the allowlist from an admin terminal:

```bash
sudo tljh-config add-item users.allowed gh-octocat
sudo tljh-config remove-item users.allowed gh-octocat
sudo tljh-config reload
```

That is the whole operating model: GCP Console for the VM, Clerk for identity providers, `tljh-config` for Hub settings, and `/hub/admin` for users.

## 6. Teardown

Preview the exact resources first:

```bash
GCP_PROJECT=my-project ./teardown.sh
```

Delete the VM and boot disk, the two firewall rules, and the reserved IP:

```bash
GCP_PROJECT=my-project ./teardown.sh --confirm
```

This permanently deletes Hub configuration, notebooks, and user homes on the boot disk. It does not delete the default network, DNS, Clerk configuration, or snapshots.
