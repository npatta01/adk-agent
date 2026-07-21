# Walmart teaching demo API

A compact public Python service for teaching REST and MCP tool use with ecommerce data.

## What it exposes

| Route/tool | Data |
| --- | --- |
| `GET /v1/products/search?q=tablet` | Live Walmart search, then permanent cache |
| `GET /v1/products/{product_id}` | Live Walmart PDP, then permanent cache |
| `GET /v1/orders` | Four fake orders; defaults to the last 30 days |
| `GET /v1/orders/{order_id}` | Fake order linked to real Walmart product IDs |
| `POST /mcp` | The same four operations as MCP tools |
| `GET /docs` | Swagger UI |

Only an uncached Bright Data attempt increments the atomic Firestore counter. The hard lifetime ceiling is 1,000 calls; cached products and fake orders continue working after exhaustion.

## Run with uv

```bash
uv sync
cp .env.example .env
set -a; source .env; set +a
uv run uvicorn app:app --reload
```

For local use without Firestore, keep `USE_MEMORY_STORE=true`. Swagger is at <http://127.0.0.1:8000/docs>.

Run the focused tests:

```bash
uv run pytest -q
```

## Encrypted deployment secrets

The repository contains `.env.deploy.enc.yaml`, encrypted by [SOPS](https://github.com/getsops/sops) with this GCP KMS key:

```bash
projects/np-public-training/locations/us-east1/keyRings/walmart-demo-sops/cryptoKeys/deployment-secrets
```

Only `BRIGHTDATA_API_KEY` is encrypted; non-secret deployment settings remain readable in the diff. A developer needs `roles/cloudkms.cryptoKeyEncrypterDecrypter` on that key and authenticated Google Application Default Credentials.

Edit the encrypted file without creating plaintext in the repository:

```bash
sops .env.deploy.enc.yaml
```

Verify that it decrypts:

```bash
sops decrypt .env.deploy.enc.yaml >/dev/null
```

Cloud Run ultimately stores these as service environment variables, visible to principals allowed to inspect the service. SOPS protects the secret in Git; it is not a substitute for Secret Manager at runtime.

## Deploy to Cloud Run

The checked-in script decrypts to a temporary file, builds with Cloud Build, deploys to Cloud Run, and deletes the plaintext file on exit:

```bash
./deploy.sh
```

Equivalent manual commands:

```bash
DEPLOY_ENV="$(mktemp)"
trap 'rm -f "${DEPLOY_ENV}"' EXIT
sops decrypt --output "${DEPLOY_ENV}" .env.deploy.enc.yaml

gcloud builds submit \
  --project=np-public-training \
  --tag=us-east1-docker.pkg.dev/np-public-training/walmart-demo/walmart-demo-api:latest .
gcloud run deploy walmart-demo-api \
  --project=np-public-training \
  --region=us-east1 \
  --image=us-east1-docker.pkg.dev/np-public-training/walmart-demo/walmart-demo-api:latest \
  --env-vars-file="${DEPLOY_ENV}" \
  --allow-unauthenticated \
  --min=0 --max=1
```

The Cloud Run service account needs Firestore access. Cache documents live in `cache_entries`; quota state lives at `service_state/bright_data_quota`. To raise an existing deployment's limit, update that document's `limit` while preserving `used`.

## Structure

```text
app.py               lean FastAPI composition and REST routes
config.py            environment settings
firestore_store.py   permanent cache and atomic quota
orders_service.py    deterministic order queries
product_service.py   Bright Data, cleanup and cache orchestration
mcp_server.py        four MCP tools over the same services
orders.json          deterministic teaching orders
test_app.py          three focused behavior tests
pyproject.toml       uv dependencies
Dockerfile           uv-based Cloud Run image
```
