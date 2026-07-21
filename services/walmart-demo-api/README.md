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

## Deploy to Cloud Run

Create `.env.deploy` from `.env.deploy.example`, insert the Bright Data key, and keep that file out of Git.

```bash
PROJECT_ID=np-public-training
REGION=us-east1
SERVICE=walmart-demo-api
IMAGE="$REGION-docker.pkg.dev/$PROJECT_ID/walmart-demo/$SERVICE:latest"

gcloud builds submit --project="$PROJECT_ID" --tag="$IMAGE" .
gcloud run deploy "$SERVICE" \
  --project="$PROJECT_ID" \
  --region="$REGION" \
  --image="$IMAGE" \
  --env-vars-file=.env.deploy \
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
