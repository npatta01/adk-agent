# Operate the workshop Hub

Use this runbook after the Hub has been provisioned. For a new VM, start with
the [setup path](README.md#1-create-the-vm) in `README.md`. Run these commands
from `infra/tljh-gcp`. VM commands specify the project and zone. Global
commands specify the project. Keep private deployment evidence separately from
this portable runbook.

## Daily operations at a glance

1. For a routine check, review the [preparation configuration](#current-preparation-configuration)
   and run the [health check](#verify-the-running-hub).
2. To change private access, update the [HTTPS firewall rules](#create-or-update-preparation-firewall-rules).
3. For a teaching window, check [certificate renewal](#preserve-certificate-renewal-with-private-https)
   and follow the [workshop opening procedure](#reopen-for-the-workshop).
4. For capacity changes, use the [sizing procedure](#size-the-vm-resize-it-or-roll-back).
   For an approved emergency login, use the [FirstUse recovery procedure](#apply-owner-only-login).
5. To retire the VM, preview the [teardown command](README.md#7-teardown) and
   follow the [firewall cleanup](#full-teardown-cleanup).

## Current preparation configuration

| Setting | Value |
| --- | --- |
| Project / VM / zone | `np-public-training` / `tljh` / `us-east4-c` |
| Runtime size | `e2-medium`, 4 GB RAM; verified December 6, 2026 |
| Boot disk | Existing 40 GB balanced persistent disk |
| Reserved IP / hostname | `136.70.187.63` / `search-workshop.np-training.dev` |
| Current login | Clerk via GitHub, Google, email code, or username and password |
| Current registration | Open in Clerk with no attendee allowlist |
| Owner binding | Existing Clerk identity → `gh-npatta01` administrator |
| HTTPS source | Approved individual IPv4 addresses (`/32`) |
| SSH recovery | Google IAP and OS Login |
| Certificate validation | HTTP-01 on public port 80 |
| Teaching source | Root-owned `/srv/search-workshop/course.git` snapshot of `npatta01/adk-agent` |
| Phoenix viewer / collector | Separate authenticated HTTPS service; [setup and rollout](phoenix/README.md) |

The IAP API is already enabled in this project. If a fresh project's IAP
connection reports that `iap.googleapis.com` is disabled, enable it once:

```bash
gcloud services enable iap.googleapis.com --project=np-public-training
```

## Size the VM, resize it, or roll back

The earlier `e2-small` single-user preparation check used about 720 MiB at peak,
with about 1,240 MiB still available. Concurrent evaluation later exhausted that
2 GB VM. The current Hub is `e2-medium` (4 GB); do not use the earlier import-only
measurement as a classroom capacity estimate or a reason to downsize.

Both shared-core sizes expose two vCPUs: `e2-small` sustains 0.5 CPU and
`e2-medium` sustains 1 CPU. See [Google's E2 shared-core table](https://docs.cloud.google.com/compute/docs/general-purpose-machines#e2_shared-core).

`create.sh` bootstraps on `e2-medium` (4 GB RAM); the original installation
reached about 2.3 GB peak memory. After bootstrap completes, remove its one-time
startup metadata. Resize only for an explicitly chosen capacity change. The disk and reserved IP persist.
Leave the 40 GB disk in place: reducing an existing boot disk requires a
separate migration.

Check the owner's process count before restarting:

```bash
gcloud compute ssh tljh \
  --project=np-public-training --zone=us-east4-c --tunnel-through-iap \
  --command='sudo pgrep -c -u jupyter-npatta01 || true'
```

Expect `0`. If it is nonzero, save work and stop the user's server before
resizing. The example retains the current `e2-medium` target:

```bash
WORKSHOP_MACHINE_TYPE=e2-medium  # Choose another size only after a capacity decision.

# Run only after the first bootstrap has completed successfully.
gcloud compute instances remove-metadata tljh \
  --project=np-public-training --zone=us-east4-c --keys=startup-script
gcloud compute instances stop tljh \
  --project=np-public-training --zone=us-east4-c
gcloud compute instances set-machine-type tljh \
  --project=np-public-training --zone=us-east4-c \
  --machine-type="$WORKSHOP_MACHINE_TYPE"
gcloud compute instances start tljh \
  --project=np-public-training --zone=us-east4-c
gcloud compute instances describe tljh \
  --project=np-public-training --zone=us-east4-c \
  --format='table(name,status,machineType.basename())'
```

The startup metadata is already removed on the live VM. This prevents later
starts from reinstalling TLJH or Python packages. Systemd still starts the
installed Hub and proxy normally.

Before conference access, measure a representative notebook and expected
concurrent users, then include 20–40% memory headroom as described in the
[TLJH sizing guide](https://tljh.jupyter.org/en/latest/howto/admin/resource-estimation.html).

## Apply owner-only login

**Break-glass only.** Clerk controls sign-in on the current Hub. Use this
legacy FirstUse authenticator only when the Clerk path is unavailable and an
owner-only recovery window is explicitly approved. It is not the normal
attendee setup. For the current path, see [authentication setup](README.md#3-configure-authentication)
and [the per-user reset procedure](README.md#reset-one-users-environment).

This command targets the existing Hub. It refuses to reserve an owner username
without an initialized password. No password value is printed or changed.
The allowed list must contain only `npatta01`; remove any other explicit
`users.allowed` entries before applying this policy.

```bash
gcloud compute ssh tljh \
  --project=np-public-training --zone=us-east4-c --tunnel-through-iap \
  --command='sudo bash -se' <<'REMOTE'
set -euo pipefail
/opt/tljh/hub/bin/python - <<'PY'
import dbm
from pathlib import Path
import yaml
with dbm.open('/opt/tljh/state/passwords.dbm', 'r') as passwords:
    assert b'npatta01' in passwords, 'Initialize the owner password from home first.'
config = yaml.safe_load(Path('/opt/tljh/config/config.yaml').read_text())
assert not (set(config.get('users', {}).get('allowed', [])) - {'npatta01'}), 'Remove other allowed usernames first.'
PY
tljh-config set auth.type firstuseauthenticator.FirstUseAuthenticator
tljh-config add-item users.allowed npatta01
tljh-config add-item auth.FirstUseAuthenticator.blocked_users gh-npatta01
tljh-config set auth.FirstUseAuthenticator.min_password_length 8
tljh-config set auth.FirstUseAuthenticator.allow_all false
tljh-config set auth.FirstUseAuthenticator.allow_existing_users false
tljh-config set auth.FirstUseAuthenticator.create_users false
tljh-config reload hub
REMOTE
```

`allow_existing_users=false` prevents old workshop accounts from bypassing the
allowlist. The owner remains a normal Hub user; administer the VM over IAP.

## Create or update preparation firewall rules

`create.sh` creates `tljh-web` and `tljh-iap-ssh`. The three additional rules
below are already present on the live VM. The guards create only missing
rules; use the update command below when the home IP changes. Each rule
targets only `tljh-server`, preserving unrelated VMs.

```bash
WORKSHOP_HOME_CIDR=YOUR_CURRENT_HOME_PUBLIC_IP/32

if ! gcloud compute firewall-rules describe tljh-deny-other-ssh \
  --project=np-public-training >/dev/null 2>&1; then
  gcloud compute firewall-rules create tljh-deny-other-ssh \
    --project=np-public-training --network=default --direction=INGRESS \
    --priority=1100 --action=DENY --rules=tcp:22 \
    --source-ranges=0.0.0.0/0 --target-tags=tljh-server
fi
if ! gcloud compute firewall-rules describe tljh-home-https \
  --project=np-public-training >/dev/null 2>&1; then
  gcloud compute firewall-rules create tljh-home-https \
    --project=np-public-training --network=default --direction=INGRESS \
    --priority=900 --action=ALLOW --rules=tcp:443 \
    --source-ranges="$WORKSHOP_HOME_CIDR" --target-tags=tljh-server
fi
if ! gcloud compute firewall-rules describe tljh-deny-other-https \
  --project=np-public-training >/dev/null 2>&1; then
  gcloud compute firewall-rules create tljh-deny-other-https \
    --project=np-public-training --network=default --direction=INGRESS \
    --priority=950 --action=DENY --rules=tcp:443 \
    --source-ranges=0.0.0.0/0 --target-tags=tljh-server
fi
```

The home allow at 900 beats the HTTPS deny at 950, which beats the original
public web allow at 1000. The IAP SSH allow at 1000 beats the SSH deny at 1100;
the deny overrides the default network's public SSH allowance.

When the home IP changes, update the existing allow rule using the confirmed
new public address:

```bash
WORKSHOP_HOME_CIDR=YOUR_CURRENT_HOME_PUBLIC_IP/32
gcloud compute firewall-rules update tljh-home-https \
  --project=np-public-training --source-ranges="$WORKSHOP_HOME_CIDR"
```

Do not substitute an unconfirmed VPN or mobile-data address. IAP remains
available to repair an IP lockout.

## Preserve certificate renewal with private HTTPS

Keep port 80 public for redirects and HTTP-01 validation. TLJH's default
TLS-ALPN-01 challenge uses port 443 and would be blocked by the home filter.
The supported [`http-acme.toml`](http-acme.toml) override selects HTTP-01.

`tlsChallenge = false` disables TLJH's generated TLS-ALPN-01 challenge. The
installed Traefik 3.1.4 accepted this override in an isolated startup check;
its decoded configuration had HTTP-01 enabled and TLS-ALPN-01 absent.

```bash
gcloud compute scp http-acme.toml tljh:/tmp/workshop-http-acme.toml \
  --project=np-public-training --zone=us-east4-c --tunnel-through-iap
gcloud compute ssh tljh \
  --project=np-public-training --zone=us-east4-c --tunnel-through-iap \
  --command='sudo bash -se' <<'REMOTE'
set -euo pipefail
install -d -m 0700 /opt/tljh/config/traefik_config.d
install -m 0600 /tmp/workshop-http-acme.toml \
  /opt/tljh/config/traefik_config.d/90-workshop-http-acme.toml
rm -f /tmp/workshop-http-acme.toml
tljh-config reload proxy
tljh-config reload hub
REMOTE
```

This retains the existing certificate and ACME storage. Reload the proxy
before the Hub so the Hub republishes routes after proxy regeneration.

## Reopen for the workshop

For a public workshop, use a production Clerk instance and verify its
[OAuth flow](README.md#3-configure-authentication) before widening HTTPS
access. The current private Hub uses Clerk development mode, which accepts
[test email codes](https://clerk.com/docs/guides/development/testing/test-emails-and-phones).

After a fresh OAuth sign-in opens Notebook 0 and its Phoenix trace, open
HTTPS at the agreed time. These commands retain the preparation rules for
rollback.

```bash
for WORKSHOP_FIREWALL_RULE in tljh-deny-other-https tljh-home-https; do
  gcloud compute firewall-rules update "$WORKSHOP_FIREWALL_RULE" \
    --project=np-public-training --disabled
done
```

At the end of the access window, re-enable those two rules with
`gcloud compute firewall-rules update --no-disabled`. Keep the Clerk owner
binding and the HTTP certificate override in place.

## Verify the running Hub

```bash
gcloud compute instances network-interfaces get-effective-firewalls tljh \
  --project=np-public-training --zone=us-east4-c --network-interface=nic0
gcloud compute ssh tljh \
  --project=np-public-training --zone=us-east4-c --tunnel-through-iap \
  --command='systemctl is-active jupyterhub traefik'
curl --fail --silent --show-error \
  https://search-workshop.np-training.dev/hub/api
```

From home, expect both services to be `active` and the API to return HTTP 200
with the Hub version. From another connection, HTTPS is blocked during prep.

## Full teardown cleanup

`teardown.sh --confirm` deletes the VM, boot disk, reserved IP, and its two base
firewall rules. After an explicitly authorized full teardown, remove any
remaining additional rules:

```bash
for WORKSHOP_FIREWALL_RULE in tljh-deny-other-ssh tljh-home-https tljh-deny-other-https; do
  if gcloud compute firewall-rules describe "$WORKSHOP_FIREWALL_RULE" \
    --project=np-public-training >/dev/null 2>&1; then
    gcloud compute firewall-rules delete "$WORKSHOP_FIREWALL_RULE" \
      --project=np-public-training
  fi
done
```

The two HTTPS rules may already be absent if workshop access was reopened.
