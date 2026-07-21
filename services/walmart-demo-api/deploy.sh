#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

PROJECT_ID="${PROJECT_ID:-np-public-training}"
REGION="${REGION:-us-east1}"
SERVICE="${SERVICE:-walmart-demo-api}"
IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/walmart-demo/${SERVICE}:latest"
DECRYPTED_ENV="$(mktemp)"
trap 'rm -f "${DECRYPTED_ENV}"' EXIT

sops decrypt --output "${DECRYPTED_ENV}" .env.deploy.enc.yaml
gcloud builds submit --project="${PROJECT_ID}" --tag="${IMAGE}" .
gcloud run deploy "${SERVICE}" \
  --project="${PROJECT_ID}" \
  --region="${REGION}" \
  --image="${IMAGE}" \
  --env-vars-file="${DECRYPTED_ENV}" \
  --allow-unauthenticated \
  --min=0 \
  --max=1 \
  --timeout=240 \
  --quiet
