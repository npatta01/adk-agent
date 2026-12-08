# Ecommerce API deployment guide

## Run with the live catalog locally

From `services/ecommerce-demo-api`, copy `.env.example` to `.env` if you need a new configuration file. Set `BRIGHTDATA_API_KEY` and keep `PRODUCT_CATALOG_MODE=provider`. `USE_MEMORY_STORE=true` keeps the cache and quota counter in memory while still calling Bright Data on a cache miss.

```bash
uv run --env-file .env uvicorn ecommerce_demo_api.app:app --reload
```

The service and container use Python 3.12. The direct MCP server uses MCP Python SDK 2.x, and its HTTP test clients use `httpx2`. [Dependencies](../pyproject.toml)

## Edit the deployment settings

The deploy script reads `.env.deploy.enc.yaml`. SOPS encrypts `BRIGHTDATA_API_KEY` with Google Cloud KMS and keeps the other settings readable in the diff. To edit or decrypt the file, use Google Application Default Credentials with `roles/cloudkms.cryptoKeyEncrypterDecrypter` on the configured key. [SOPS configuration](.sops.yaml) · [Example deployment settings](.env.deploy.example)

Run these commands from `services/ecommerce-demo-api`.

```bash
sops --config deploy/.sops.yaml deploy/.env.deploy.enc.yaml
sops decrypt deploy/.env.deploy.enc.yaml >/dev/null
```

Cloud Run stores the decrypted settings as service environment variables. Principals with permission to inspect the service can see those values. [December 5 deployment and verification record](../docs/DEPLOYMENT-2026-12-05.md)

## Deploy to Cloud Run

Run the checked-in script from `services/ecommerce-demo-api`. It builds the image with Cloud Build, deploys that build by digest, and restores public invocation. It uses a temporary rendered manifest and deletes it on exit.

```bash
./deploy/cloud-run.sh
```

The `ecommerce-demo-api` service scales to zero when idle and runs at most one instance. The request timeout is 660 seconds. Bright Data can take up to 600 seconds on a cache miss in the deployed configuration. [Cloud Run manifest](service.yaml) · [Deployment script](cloud-run.sh)

The Cloud Run service account needs Firestore access. Cached responses live in `cache_entries`. The quota counter lives at `service_state/bright_data_quota`. To adjust a deployment’s quota within the 1,000-call ceiling, update the document’s `limit` and preserve `used`.
