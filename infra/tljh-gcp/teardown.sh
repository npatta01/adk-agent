#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Delete only the GCP resources created by create.sh.

Required environment:
  GCP_PROJECT   Google Cloud project ID

Optional environment:
  GCP_ZONE      default: us-east4-c
  HUB_NAME      default: tljh

Preview:
  GCP_PROJECT=np-public-training ./teardown.sh

Delete:
  GCP_PROJECT=np-public-training ./teardown.sh --confirm
EOF
}

case ${1:-} in
  --help|-h) usage; exit 0 ;;
  "") confirm=false ;;
  --confirm) confirm=true ;;
  *) usage >&2; exit 2 ;;
esac

: "${GCP_PROJECT:?Set GCP_PROJECT to the Google Cloud project ID}"
GCP_ZONE=${GCP_ZONE:-us-east4-c}
HUB_NAME=${HUB_NAME:-tljh}

[[ "$GCP_PROJECT" =~ ^[a-z][a-z0-9-]{4,28}[a-z0-9]$ ]] || { echo "Invalid GCP_PROJECT" >&2; exit 2; }
[[ "$GCP_ZONE" =~ ^[a-z0-9-]+-[a-z]$ ]] || { echo "Invalid GCP_ZONE" >&2; exit 2; }
[[ "$HUB_NAME" =~ ^[a-z]([-a-z0-9]{0,61}[a-z0-9])?$ ]] || { echo "Invalid HUB_NAME" >&2; exit 2; }
command -v gcloud >/dev/null || { echo "gcloud is required" >&2; exit 1; }

region=${GCP_ZONE%-*}
address_name="${HUB_NAME}-ip"
web_rule="${HUB_NAME}-web"
ssh_rule="${HUB_NAME}-iap-ssh"

cat <<EOF
Project: $GCP_PROJECT
Resources to delete:
  VM and boot disk: $HUB_NAME ($GCP_ZONE)
  Firewall rules:   $web_rule, $ssh_rule
  Reserved IP:      $address_name ($region)

Not deleted: the default network, DNS, Clerk, snapshots, or other resources.
WARNING: deleting the boot disk permanently removes Hub configuration and user homes.
EOF

if [[ "$confirm" != true ]]; then
  echo
  echo "Preview only. Re-run with --confirm to delete these exact resources."
  exit 0
fi

if gcloud compute instances describe "$HUB_NAME" --zone "$GCP_ZONE" --project "$GCP_PROJECT" >/dev/null 2>&1; then
  gcloud compute instances delete "$HUB_NAME" \
    --zone "$GCP_ZONE" \
    --project "$GCP_PROJECT" \
    --delete-disks boot \
    --quiet
fi

for rule in "$web_rule" "$ssh_rule"; do
  if gcloud compute firewall-rules describe "$rule" --project "$GCP_PROJECT" >/dev/null 2>&1; then
    gcloud compute firewall-rules delete "$rule" --project "$GCP_PROJECT" --quiet
  fi
done

if gcloud compute addresses describe "$address_name" --region "$region" --project "$GCP_PROJECT" >/dev/null 2>&1; then
  gcloud compute addresses delete "$address_name" \
    --region "$region" \
    --project "$GCP_PROJECT" \
    --quiet
fi

echo "Teardown complete. Remove DNS and Clerk configuration manually if no longer needed."
