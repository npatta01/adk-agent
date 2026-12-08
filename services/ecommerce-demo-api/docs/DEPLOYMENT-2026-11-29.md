# Ecommerce teaching API deployment — 2026-11-29

## Current service

- Project: `np-public-training`; region: `us-east1`.
- Service: `ecommerce-demo-api`.
- Public URL: <https://ecommerce-demo-api-222609509207.us-east1.run.app>.
- [Swagger UI](https://ecommerce-demo-api-222609509207.us-east1.run.app/docs).
- Direct MCP: `/mcp`; Code Mode: `/mcp-code`.
- Ready revision: `ecommerce-demo-api-00002-4hr`, serving 100% of traffic.
- Cloud Build: `5a7a2078-4b9f-4c40-8cde-d8182d54e791` — successful.
- Immutable image:
  `us-east1-docker.pkg.dev/np-public-training/walmart-demo/ecommerce-demo-api@sha256:587f8f4d1668aad8fe79cac9bc8f60d9c4fb249b756316e0df2ad50edaad5ddb`.
- Minimum zero, maximum one instance; concurrency 80; timeout 240 seconds.

The user authorized retiring `walmart-demo-api`; its deletion completed and its
health URL returns HTTP 404. The ecommerce health URL returns HTTP 200.

## Repository migration

The source directory is `services/ecommerce-demo-api`. The deployment script and
Python project use the same generic name. Example configuration, workshop
clients, the product client, tests, and local documentation reference the new
endpoint and directory.

The internal Artifact Registry repository and KMS key retain their existing
names. The existing Firestore cache and lifetime provider quota are preserved.
The SOPS ciphertext is moved unchanged; no plaintext secret is included.
Historical deployment revision IDs and immutable source citations remain valid
records of the earlier service.

## Verification

- API suite: **46 passed**, including regression checks for every REST success
  schema, expected error schemas, and actual payload validation.
- Workshop and product-client suites: **69 passed**; three existing upstream
  Pydantic `ReadOnly` warnings.
- All six REST endpoints returned payloads matching their published JSON schemas.
- Actual 400, 404, and 422 error payloads matched the documented schemas.
- Swagger visibly displayed the product response schema and nested fields.
- Product search and details were cache hits. Provider quota at verification:
  52 used, 948 remaining; no new provider request was needed.
- Direct MCP discovery/calls, Code Mode discovery/execution, and the actual
  workshop REST/ADK MCP and product clients passed against the new endpoint.

Repeat the local checks from the repository root in the matching Python 3.12
workshop environment:

```bash
python -m pytest -q tests future/product/tests/test_walmart_product_skill.py
cd services/ecommerce-demo-api
USE_MEMORY_STORE=true uv run --python 3.12 pytest -q
```

No workshop VM or running notebook kernel was modified by this deployment.
