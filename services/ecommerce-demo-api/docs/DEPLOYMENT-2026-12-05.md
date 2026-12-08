# Bright Data credential replacement — 2026-12-05

## Objective and authorized scope

Replace the expired Bright Data credential used by the PyData ecommerce teaching
service, store the replacement in the existing SOPS-encrypted deployment file,
redeploy `ecommerce-demo-api` in `np-public-training`, region `us-east1`, and
verify an uncached Walmart search. Preserve the existing service code, Firestore
cache and lifetime quota, scaling settings, and account billing settings.

## Decisions

- Use the existing `.sops.yaml` GCP KMS recipient and encrypted
  `.env.deploy.enc.yaml`; do not introduce another secret store or recipient.
- Obtain the replacement through a hidden local prompt, never through chat.
  Validate it against a read-only Bright Data endpoint before saving it.
- Reuse the running immutable container image for credential and timeout revisions.
  No source rebuild, Git push, IAM change, or JupyterHub update is required.
- Baseline ready revision: `ecommerce-demo-api-00002-4hr`, receiving all traffic.
- Earlier live diagnosis returned provider HTTP 401, `Token expired`.

## Status

- [x] Inspect repository secret policy, deployment guide, and current service.
- [x] Complete the service tests and verify SOPS/KMS access.
- [x] Obtain and encrypt a valid replacement key through the hidden prompt.
- [x] Deploy a new revision and verify readiness and traffic.
- [x] Extend the provider and Cloud Run wait windows for slow uncached searches.
- [x] Verify uncached Walmart search, cache reuse, REST, and MCP behavior.
- [x] Record the final revision, image, quota, and verification evidence.

## Completed key intake

The user entered the replacement through the API-key page and hidden local prompt:

```bash
python3 /private/tmp/pydata-brightdata-key-intake.py
```

The helper validates the replacement using a read-only Bright Data snapshot-list
request, updates only `BRIGHTDATA_API_KEY` through SOPS stdin, verifies a complete
decrypt/compare round trip, atomically replaces the encrypted file with mode
`600`, and writes a sanitized receipt to
`/private/tmp/pydata-brightdata-key-intake-status.json`. It never writes a
plaintext credential or passes one in command arguments. The helper itself has
mode `700` and has passed a Python syntax check.

The user completed Bright Data's email security verification and the hidden
prompt. The sanitized receipt reports `saved`, read-only provider validation
HTTP 200, and completion at `2026-12-05T20:22:55.929562+00:00`. The replacement
is encrypted in the existing file, whose permissions are now `600`. No provider
key was created or revoked by the agent.

## Deployment and live diagnosis

- Revision `ecommerce-demo-api-00003-x47` became ready at
  `2026-12-05T20:24:57.431849Z` and received 100% of traffic, using the same
  immutable image. Its deployed key matches the encrypted replacement.
- REST health, orders, order detail, animal facts, and OpenAPI all returned
  HTTP 200. Direct MCP and Code Mode tool discovery succeeded; the direct MCP
  demo-order call succeeded.
- Fresh query `stainless steel insulated travel mug 20 oz` created Bright Data
  job `sd_mxav48xinkismxa0a` at `2026-12-05T20:25:55.254Z`. The API returned
  HTTP 504 after 182.3 seconds, while the provider reported the same job still
  running after 291 seconds. The replacement key is valid; this exposed a
  separate wait-window mismatch.
- Extended deployed `PROVIDER_TIMEOUT_SECONDS` from 180 to 600 and the Cloud Run
  request timeout from 240 to 660 seconds, preserving image, cache, quota,
  concurrency, scaling, and IAM. No application-code change is needed.
- Final revision `ecommerce-demo-api-00004-n68` is ready and receives 100% of
  traffic. Live inspection confirms the same image, provider timeout 600 seconds,
  Cloud Run timeout 660 seconds, minimum instances 0, maximum instances 1,
  matching encrypted/deployed settings, and no temporary plaintext environment
  files. Tests after the timeout configuration change: **46 passed** in 1.94 s.
- A second fresh query, `ceramic pour over coffee dripper`, started at
  `2026-12-05T20:33:31.013Z` as job `sd_mxave0lh8qx8bdcr6`. Before it started,
  the quota was 54 used / 946 remaining. The first provider job has reached
  `ready`; its API request had already timed out, so it was not cached.
- Read-only retrieval of the first completed snapshot returned nine records;
  the existing response cleaner accepted all nine as valid products, including
  Walmart item `3401171511` at USD 15.81. No provider job was restarted to
  retrieve these results.

## Final verification and outcome

The replacement is deployed successfully. No user action remains for this task.

| Check | Observed result |
| --- | --- |
| Final ready revision | `ecommerce-demo-api-00004-n68`, 100% traffic |
| Fresh REST search | `ceramic pour over coffee dripper`, HTTP 200, `X-Cache: MISS`, `cached: false`, 10 products |
| Fresh search duration | 435.5 seconds; the provider needs several minutes for this uncached query |
| Example fresh item | Walmart `15967623668`, reusable ceramic coffee filter holder, USD 15.65 |
| Repeated REST search | `X-Cache: HIT`, 10 products, 0.391 seconds |
| Direct MCP `search_products` | Same 10 product IDs, `cached: true` |
| Health after search | HTTP 200, `status: ok` |
| Quota after verification | 55 used, 945 remaining, hard lifetime limit 1,000 |
| Cache verification quota | Unchanged after REST and MCP reuse; no additional provider attempt |
| Secret configuration | Deployed key matches SOPS file; encrypted file mode `600`; no plaintext key in Git diff; zero temporary plaintext environment files |
| Configuration checks | Provider 600 seconds, Cloud Run 660 seconds; same image, min 0 / max 1 instances |
| Local checks | 46 tests passed in 1.94 seconds; deployment shell syntax and targeted diff checks passed |

Two fresh provider attempts increased the service counter from 53 to 55. The
first API call timed out under the previous setting; the second succeeded with
the longer wait window. The first completed provider snapshot was retrieved
read-only, without restarting that scrape or injecting its results into cache.
Code Mode was checked for initialization and tool discovery; its cold product
execution was outside this verification. JupyterHub was not changed.

Service: <https://ecommerce-demo-api-222609509207.us-east1.run.app>.

Implementation changes are limited to the encrypted replacement key and
deployment timeout, the Cloud Run manifest timeout, its deployment example,
the service README, and this record. The application image was reused. Existing
unrelated edits, including the November deployment record, were preserved. The
deployment did not change IAM or provider-account billing, reset the cache or
quota, or require a source commit or push.

## Preflight evidence

- Service tests: **46 passed**, using the existing service Python 3.12
  environment and `USE_MEMORY_STORE=true`.
- `bash -n deploy.sh`: passed.
- Existing deployment file decrypts successfully through the configured GCP
  KMS recipient; its Bright Data key is encrypted.
- Initial inspection found all five non-secret deployment settings matched the
  deployed service, and the old encrypted key matched the deployed expired key.
- Deployed immutable image:
  `us-east1-docker.pkg.dev/np-public-training/walmart-demo/ecommerce-demo-api@sha256:587f8f4d1668aad8fe79cac9bc8f60d9c4fb249b756316e0df2ad50edaad5ddb`.
