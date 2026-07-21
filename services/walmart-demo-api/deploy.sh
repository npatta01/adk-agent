#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

PROJECT_ID="${PROJECT_ID:-np-public-training}"
REGION="${REGION:-us-east1}"
SERVICE="${SERVICE:-walmart-demo-api}"
IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/walmart-demo/${SERVICE}:latest"
RENDERED_SERVICE="$(mktemp)"
export PROJECT_ID REGION SERVICE IMAGE RENDERED_SERVICE
trap 'rm -f "${RENDERED_SERVICE}"' EXIT

gcloud builds submit --project="${PROJECT_ID}" --tag="${IMAGE}" .
sops exec-env .env.deploy.enc.yaml \
  'envsubst < service.yaml > "${RENDERED_SERVICE}"'
gcloud run services replace "${RENDERED_SERVICE}" \
  --project="${PROJECT_ID}" \
  --region="${REGION}" \
  --quiet
gcloud run services add-iam-policy-binding "${SERVICE}" \
  --project="${PROJECT_ID}" \
  --region="${REGION}" \
  --member=allUsers \
  --role=roles/run.invoker \
  --quiet
