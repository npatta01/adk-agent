# Walmart Teaching Demo API

A read-only FastAPI service for Walmart product lookups and deterministic demo
orders. REST, Swagger UI, and the Streamable HTTP MCP endpoint share the same
services. Product misses can call Bright Data; order reads are local fixtures.
Clean product search and detail responses are cached permanently, with no
automatic expiration.

`GET /v1/orders` accepts an inclusive `start_date` and `end_date`. When both
are omitted, it defaults to the last 30 calendar days including today. Supplying
only one date returns `400 invalid_request`. The MCP `list_orders` tool follows
the same rule.

Only a live Bright Data attempt consumes quota. The lifetime ceiling is always
1,000 calls: `QUOTA_LIMIT` may lower that ceiling but cannot raise it. After
exhaustion, cached products and every order endpoint remain available. Product
responses expose cache and quota state in `X-Cache` and `X-Quota-*` headers.
Request telemetry is emitted as one JSON object per line using canonical route
templates; raw paths, query strings, authorization values, and provider payloads
are not logged.

## Local offline mode

The memory store needs no Google Cloud credentials or Firestore. Install the
project and its test tools in a virtual environment:

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e '.[test]'
```

Start the public service with a dummy provider key. The Bright Data value is
required configuration but is not used by order requests or cached product
requests:

```bash
export BRIGHTDATA_API_KEY='unused-in-memory-mode'
export USE_MEMORY_STORE='true'
.venv/bin/uvicorn walmart_demo.app:app --reload --port 8080 --no-access-log
```

In another terminal, verify health and call a public offline endpoint:

```bash
curl --fail-with-body --silent --show-error http://localhost:8080/health
curl --fail-with-body --silent --show-error \
  'http://localhost:8080/v1/orders?start_date=2026-01-01&end_date=2026-12-31'
```

Swagger UI is at <http://localhost:8080/docs>. All operations are public, so no
authorization is required.

To list the four MCP tools from a terminal with MCP Inspector (Node.js 22.7.5+
required). The Inspector version is pinned so this workflow remains
reproducible:

```bash
npx -y @modelcontextprotocol/inspector@1.0.0 --cli \
  http://localhost:8080/mcp \
  --transport http \
  --method tools/list
```

The canonical `/mcp` endpoint intentionally accepts `POST` only. FastMCP's
stateless JSON response mode keeps tool discovery and calls compatible with the
official MCP client without opening the optional SSE `GET` or session `DELETE`
methods.

## Local container

Build and run with the same offline configuration:

```bash
docker build -t walmart-demo-api:local .
docker run --rm --publish 127.0.0.1:8080:8080 \
  --env BRIGHTDATA_API_KEY='unused-in-memory-mode' \
  --env USE_MEMORY_STORE='true' \
  walmart-demo-api:local
```

Repeat the health, order, Swagger, and MCP Inspector checks above. The image
runs as an unprivileged user and listens on Cloud Run's `PORT` (default 8080).

## Cloud Run runbook (instructions only)

These instructions deploy to the training project without creating a custom
service account, a service-account key, or Secret Manager entries. Cloud Run
uses the project's default Compute Engine service account and Application
Default Credentials for Firestore. Do not set `GOOGLE_APPLICATION_CREDENTIALS`.

The local `.env.deploy` file is excluded from both Git and the Docker build
context. Its values are stored as Cloud Run environment variables and are
visible to principals who can inspect the service configuration. This is an
intentional simplicity trade-off for this toy demo.
Keyword discovery can take over a minute, so the deployment template gives the
Bright Data polling workflow a 180-second deadline.

Choose the remaining deployment values:

```bash
export PROJECT_ID='np-public-training'
export REGION='us-east1'
export FIRESTORE_LOCATION='nam5'
export SERVICE='walmart-demo-api'
export REPOSITORY='walmart-demo'
export IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/${SERVICE}:latest"
```

### 1. Enable APIs

**EXTERNAL ACTION — REQUIRES USER AUTHORIZATION**

```bash
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  firestore.googleapis.com \
  --project="${PROJECT_ID}"
```

### 2. Create Firestore only if absent

The application expects a Firestore Native `(default)` database. First perform
the read-only check:

```bash
gcloud firestore databases describe \
  --database='(default)' \
  --project="${PROJECT_ID}"
```

If that command reports that the database does not exist, authorize this
one-time, location-sensitive operation. A Firestore location cannot be changed
after creation.

**EXTERNAL ACTION — REQUIRES USER AUTHORIZATION**

```bash
gcloud firestore databases create \
  --database='(default)' \
  --location="${FIRESTORE_LOCATION}" \
  --type=firestore-native \
  --project="${PROJECT_ID}"
```

### 3. Allow the default runtime identity to use Firestore

Resolve the project's default Compute Engine service account and grant it
Firestore data access. This does not create an identity or key. If the binding
already exists, the command is idempotent.

**EXTERNAL ACTION — REQUIRES USER AUTHORIZATION**

```bash
PROJECT_NUMBER="$(gcloud projects describe "${PROJECT_ID}" --format='value(projectNumber)')"
DEFAULT_RUNTIME_SA="${PROJECT_NUMBER}-compute@developer.gserviceaccount.com"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${DEFAULT_RUNTIME_SA}" \
  --role='roles/datastore.user'
```

### 4. Create the local deployment environment

Copy the template and replace the placeholder with the existing Bright Data
key. Do not commit this file.

```bash
cp .env.deploy.example .env.deploy
chmod 600 .env.deploy
```

### 5. Set the provider safety rail

**EXTERNAL ACTION — REQUIRES USER AUTHORIZATION:** before allowing product
traffic, use the Bright Data control panel to set a spend limit or billing alert
appropriate for this demo. The application's separate immutable lifetime limit
is 1,000 live calls.

### 6. Build the image

Create the Docker repository once, then submit this directory to Cloud Build.
The deployer and Cloud Build identity need permission to build and push images.

**EXTERNAL ACTION — REQUIRES USER AUTHORIZATION**

```bash
gcloud artifacts repositories create "${REPOSITORY}" \
  --repository-format=docker \
  --location="${REGION}" \
  --project="${PROJECT_ID}"

gcloud builds submit \
  --tag="${IMAGE}" \
  --project="${PROJECT_ID}" \
  .
```

If the repository already exists, skip only its create command.

### 7. Deploy

This intentionally scales to zero and permits at most one instance to bound
demo cost. REST, MCP, health, and Swagger metadata are all public. The immutable
Firestore-backed lifetime limit still caps live Bright Data attempts at 1,000.

**EXTERNAL ACTION — REQUIRES USER AUTHORIZATION**

```bash
gcloud run deploy "${SERVICE}" \
  --image="${IMAGE}" \
  --region="${REGION}" \
  --project="${PROJECT_ID}" \
  --env-vars-file=.env.deploy \
  --allow-unauthenticated \
  --min 0 --max 1
```

### 8. Verify Cloud Run

These commands read service state and call the deployed public service:

```bash
SERVICE_URL="$(gcloud run services describe "${SERVICE}" \
  --region="${REGION}" \
  --project="${PROJECT_ID}" \
  --format='value(status.url)')"

test -n "${SERVICE_URL}"
curl --fail-with-body --silent --show-error "${SERVICE_URL}/health"

curl --fail-with-body --silent --show-error \
  "${SERVICE_URL}/v1/orders?start_date=2026-01-01&end_date=2026-12-31"
```

Inspect the revision and URL independently:

```bash
gcloud run services describe "${SERVICE}" \
  --region="${REGION}" \
  --project="${PROJECT_ID}"
```

### 9. Reset the demo quota

The global counter lives at `service_state/bright_data_quota`. Deleting only
that document resets usage; the next product miss recreates it with the deployed
`QUOTA_LIMIT`. Cached product documents are unaffected. Run this from the local
virtual environment with Application Default Credentials for the target project.

**EXTERNAL ACTION — REQUIRES USER AUTHORIZATION**

```bash
PROJECT_ID="${PROJECT_ID}" .venv/bin/python - <<'PY'
import os

from google.cloud import firestore

client = firestore.Client(project=os.environ["PROJECT_ID"])
client.collection("service_state").document("bright_data_quota").delete()
print("Quota document deleted; the next provider call will recreate it.")
PY
```

After authorization and reset, repeat the public verification request and
inspect the `X-Quota-Used` and `X-Quota-Remaining` response headers on a product
request.

## Tests

```bash
.venv/bin/python -m pytest -q
```
