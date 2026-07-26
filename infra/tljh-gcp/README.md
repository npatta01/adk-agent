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

DNS must already resolve before Let's Encrypt can issue the certificate. Confirm `https://search-workshop.np-training.dev` works before configuring OAuth.

## 3. Configure Auth0

Auth0 is the single broker because JupyterHub uses one authenticator while this Hub accepts both Google and GitHub.

In Auth0:

1. Create a Regular Web Application.
2. Set its callback URL to `https://search-workshop.np-training.dev/hub/oauth_callback`.
3. Enable the Google and GitHub social connections for this application.
4. Add [post-login.js](auth0/post-login.js) as a Login Flow Action.
5. Give the Action two secrets:
   - `JUPYTERHUB_CLIENT_ID`: the Auth0 application client ID
   - `CLAIM_NAMESPACE`: `https://search-workshop.np-training.dev/claims`

The Action allows verified `@walmart.com` Google accounts and GitHub accounts. It keeps their Hub identities separate:

- `john.doe@walmart.com` becomes `g-john-doe`
- GitHub `octocat` becomes `gh-octocat`

Check that the six resulting names are unique and no longer than 32 characters.

Then configure TLJH, replacing the placeholders:

```bash
sudo tljh-config set auth.type auth0
sudo tljh-config set auth.Auth0OAuthenticator.auth0_domain tenant.us.auth0.com
sudo tljh-config set auth.Auth0OAuthenticator.client_id AUTH0_CLIENT_ID
sudo tljh-config set auth.Auth0OAuthenticator.oauth_callback_url https://search-workshop.np-training.dev/hub/oauth_callback
sudo tljh-config set auth.Auth0OAuthenticator.username_claim https://search-workshop.np-training.dev/claims/hub_username
sudo tljh-config set auth.Auth0OAuthenticator.userdata_from_id_token True
sudo tljh-config set auth.Auth0OAuthenticator.allow_existing_users True
sudo tljh-config add-item auth.Auth0OAuthenticator.scope openid
sudo tljh-config add-item auth.Auth0OAuthenticator.scope profile
sudo tljh-config add-item auth.Auth0OAuthenticator.scope email
sudo tljh-config add-item users.admin gh-npatta01
```

Enter the client secret without putting it directly in shell history:

```bash
read -rsp 'Auth0 client secret: ' AUTH0_CLIENT_SECRET; echo
sudo tljh-config set auth.Auth0OAuthenticator.client_secret "$AUTH0_CLIENT_SECRET"
unset AUTH0_CLIENT_SECRET
sudo tljh-config reload
```

Keep the current administrator session open and test Auth0 in a private browser window.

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

That is the whole operating model: GCP Console for the VM, Auth0 UI for identity providers, `tljh-config` for Hub settings, and `/hub/admin` for users.

## 6. Teardown

Preview the exact resources first:

```bash
GCP_PROJECT=my-project ./teardown.sh
```

Delete the VM and boot disk, the two firewall rules, and the reserved IP:

```bash
GCP_PROJECT=my-project ./teardown.sh --confirm
```

This permanently deletes Hub configuration, notebooks, and user homes on the boot disk. It does not delete the default network, DNS, Auth0 configuration, or snapshots.
