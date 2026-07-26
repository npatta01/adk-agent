#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Create one TLJH VM in the existing GCP default network.

Required environment:
  GCP_PROJECT   Google Cloud project ID
  ADMIN_USER    Hub bootstrap admin, normally gh-<github-login>

Optional environment:
  GCP_ZONE      default: us-east4-c
  HUB_NAME      default: tljh

Example:
  GCP_PROJECT=my-project ADMIN_USER=gh-octocat ./create.sh
EOF
}

if [[ ${1:-} == "--help" || ${1:-} == "-h" ]]; then
  usage
  exit 0
fi
[[ $# -eq 0 ]] || { usage >&2; exit 2; }

: "${GCP_PROJECT:?Set GCP_PROJECT to the Google Cloud project ID}"
: "${ADMIN_USER:?Set ADMIN_USER to gh-<github-login>}"
GCP_ZONE=${GCP_ZONE:-us-east4-c}
HUB_NAME=${HUB_NAME:-tljh}

[[ "$GCP_PROJECT" =~ ^[a-z][a-z0-9-]{4,28}[a-z0-9]$ ]] || { echo "Invalid GCP_PROJECT" >&2; exit 2; }
[[ "$ADMIN_USER" =~ ^[a-z][a-z0-9-]{1,31}$ ]] || { echo "Invalid ADMIN_USER" >&2; exit 2; }
[[ "$GCP_ZONE" =~ ^[a-z0-9-]+-[a-z]$ ]] || { echo "Invalid GCP_ZONE" >&2; exit 2; }
[[ "$HUB_NAME" =~ ^[a-z]([-a-z0-9]{0,61}[a-z0-9])?$ ]] || { echo "Invalid HUB_NAME" >&2; exit 2; }
command -v gcloud >/dev/null || { echo "gcloud is required" >&2; exit 1; }

region=${GCP_ZONE%-*}
address_name="${HUB_NAME}-ip"
web_rule="${HUB_NAME}-web"
ssh_rule="${HUB_NAME}-iap-ssh"
network_tag="${HUB_NAME}-server"

gcloud services enable compute.googleapis.com --project "$GCP_PROJECT"
gcloud compute networks describe default --project "$GCP_PROJECT" >/dev/null

if ! gcloud compute addresses describe "$address_name" --region "$region" --project "$GCP_PROJECT" >/dev/null 2>&1; then
  gcloud compute addresses create "$address_name" --region "$region" --project "$GCP_PROJECT"
fi

if ! gcloud compute firewall-rules describe "$web_rule" --project "$GCP_PROJECT" >/dev/null 2>&1; then
  gcloud compute firewall-rules create "$web_rule" \
    --project "$GCP_PROJECT" \
    --network default \
    --direction INGRESS \
    --allow tcp:80,tcp:443 \
    --source-ranges 0.0.0.0/0 \
    --target-tags "$network_tag"
fi

if ! gcloud compute firewall-rules describe "$ssh_rule" --project "$GCP_PROJECT" >/dev/null 2>&1; then
  gcloud compute firewall-rules create "$ssh_rule" \
    --project "$GCP_PROJECT" \
    --network default \
    --direction INGRESS \
    --allow tcp:22 \
    --source-ranges 35.235.240.0/20 \
    --target-tags "$network_tag"
fi

if ! gcloud compute instances describe "$HUB_NAME" --zone "$GCP_ZONE" --project "$GCP_PROJECT" >/dev/null 2>&1; then
  startup_script=$(mktemp)
  trap 'rm -f -- "$startup_script"' EXIT
  cat >"$startup_script" <<EOF
#!/usr/bin/env bash
set -euxo pipefail
apt-get update
apt-get install -y curl python3
curl -fsSL https://tljh.jupyter.org/bootstrap.py -o /tmp/tljh-bootstrap.py
python3 /tmp/tljh-bootstrap.py --admin "$ADMIN_USER"
/opt/tljh/user/bin/python -m pip install \
  "google-adk[extensions]>=2.5.0,<3" \
  "langfuse>=3.0" \
  "arize-phoenix-otel>=0.16.0" \
  openinference-instrumentation-google-adk \
  openinference-instrumentation-google-genai \
  openinference-instrumentation-openai \
  openai google-genai httpx python-dotenv nbformat nbgitpuller
install -d -m 0755 /srv/search-workshop
if [[ ! -e /srv/search-workshop/.env ]]; then
  cat >/srv/search-workshop/.env <<'ENV'
OPENROUTER_API_KEY=""
LANGFUSE_PUBLIC_KEY=""
LANGFUSE_SECRET_KEY=""
LANGFUSE_BASE_URL="https://us.cloud.langfuse.com"
OPENROUTER_MODEL="openai/gpt-4.1-mini"
ENV
  chmod 0644 /srv/search-workshop/.env
fi
install -d -m 0755 /opt/tljh/config/jupyterhub_config.d
cat >/opt/tljh/config/jupyterhub_config.d/shared-workshop-env.py <<'PY'
import os
import pwd
import subprocess
from pathlib import Path

from oauthenticator.generic import GenericOAuthenticator
from tljh import user
from tljh.user_creating_spawner import generate_system_username


WORKSHOP_REPO = "https://github.com/absurdwall/search-agent-study-group.git"
WORKSHOP_BRANCH = "main"
WORKSHOP_DIR = "search-agent-study-group"
GITPULLER = "/opt/tljh/user/bin/gitpuller"


class WorkshopAuthenticator(GenericOAuthenticator):
    """Remove the generated Unix account when an admin deletes a Hub user."""

    def delete_user(self, hub_user):
        system_username = generate_system_username("jupyter-" + hub_user.name)
        try:
            account = pwd.getpwnam(system_username)
        except KeyError:
            account = None

        if account is not None:
            expected_home = Path("/home") / system_username
            if Path(account.pw_dir) != expected_home:
                raise RuntimeError(
                    f"Refusing to delete unexpected home directory: {account.pw_dir}"
                )
            subprocess.run(
                ["userdel", "--remove", account.pw_name],
                check=True,
            )

        return super().delete_user(hub_user)


def link_shared_workshop_env(spawner):
    # JupyterHub invokes pre_spawn_hook before UserCreatingSpawner.start().
    # Create the same deterministic account up front; UserCreatingSpawner's
    # later ensure_user call is idempotent.
    system_username = generate_system_username("jupyter-" + spawner.user.name)
    spawner.username_template = system_username
    user.ensure_user(system_username)
    account = pwd.getpwnam(system_username)
    workshop = Path(account.pw_dir) / WORKSHOP_DIR

    subprocess.run(
        [
            "runuser",
            "-u",
            account.pw_name,
            "--",
            GITPULLER,
            WORKSHOP_REPO,
            WORKSHOP_BRANCH,
            str(workshop),
        ],
        check=True,
    )
    os.chown(workshop, account.pw_uid, account.pw_gid)

    destination = workshop / ".env"
    if destination.exists() or destination.is_symlink():
        return

    destination.symlink_to("/srv/search-workshop/.env")
    os.lchown(destination, account.pw_uid, account.pw_gid)


c.Spawner.pre_spawn_hook = link_shared_workshop_env
c.JupyterHub.authenticator_class = WorkshopAuthenticator
PY
tljh-config set services.cull.timeout 1800
tljh-config reload
EOF

  gcloud compute instances create "$HUB_NAME" \
    --project "$GCP_PROJECT" \
    --zone "$GCP_ZONE" \
    --machine-type e2-medium \
    --network default \
    --address "$address_name" \
    --tags "$network_tag" \
    --image-family ubuntu-2404-lts-amd64 \
    --image-project ubuntu-os-cloud \
    --boot-disk-size 40GB \
    --boot-disk-type pd-balanced \
    --no-service-account \
    --no-scopes \
    --metadata enable-oslogin=TRUE \
    --metadata-from-file startup-script="$startup_script" \
    --shielded-secure-boot \
    --shielded-vtpm \
    --shielded-integrity-monitoring
fi

address=$(gcloud compute addresses describe "$address_name" \
  --region "$region" --project "$GCP_PROJECT" --format='value(address)')

cat <<EOF

TLJH VM: $HUB_NAME
Static IP: $address

Installation runs in the background for several minutes.
Point your DNS A record to this IP, then continue with README.md.

To inspect startup progress:
  gcloud compute ssh $HUB_NAME --project $GCP_PROJECT --zone $GCP_ZONE --tunnel-through-iap --command 'sudo journalctl -u google-startup-scripts.service --no-pager'
EOF
