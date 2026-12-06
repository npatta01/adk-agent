# Workshop integration verification

Verified December 6, 2026, from an isolated branch based on `origin/main`
(`3ed9a61`). This records the setup PR checks; the earlier two-user experiment
was a separate deployment test.

| Check | Observed result |
| --- | --- |
| Runtime default | HTTPS UI/base `https://phoenix.np-training.dev`; authenticated HTTP/protobuf export to `/v1/traces` |
| Operator helper live dry run | Phoenix confirmed MEMBER identity; IAP inspected the shared TLJH env; no file/package change or user restart |
| Updated runtime live ADK export | Four spans retrieved through the Phoenix API for the exact returned trace/session; deterministic local ADK model, **zero provider calls** |
| Workshop regression suite | `72 passed`; endpoint/auth/overrides, credential-safe configuration, existing tracing and workshop checks |
| Future product checks | `24 passed, 2 failed`; both failures reproduce from unchanged HEAD behavior, as described below |
| Notebook validation | All six edited notebooks pass `nbformat.validate`; all lesson outputs and attachments preserved |
| Notebook generators | All four active setup notes and both future notebooks' changed setup cells match their generators |
| Future notebook setup output | Only the two changed setup cells per future notebook have obsolete output, execution count and timestamps cleared |
| Requirements | Python 3.12.13; clean installation of dev requirements; `uv pip check` reports all 145 installed packages compatible |
| Shell/diff checks | `bash -n infra/tljh-gcp/create.sh` and `git diff --check` pass |

Installed versions included ADK 2.15.1, LiteLLM 1.111.1, OpenAI 2.54.0, Phoenix
Client 3.8.0, Evals 3.10.0, OTEL 0.17.3, ADK instrumentor 1.1.9 and Rich 15.0.0.
The server is separate from this client environment.

The live setup check used project `workshop-pr-setup-check`, session
`setup-ff91b3d2f3bb`, and trace `3d768a7eaf4ba4ebf17668891a28b800`.
[Open the setup trace](https://phoenix.np-training.dev/redirects/traces/3d768a7eaf4ba4ebf17668891a28b800)
with the shared viewer login. The API check proves the new setup's ADK
instrumentation and authenticated exporter reach the service, and that the
returned trace link identifies the exported record. A fresh browser check was
not completed because Chrome detached; the deployed viewer was inspected during
the earlier two-user test. This is not a new model-quality or judge test.

Commands, from the repository root with a fresh Python 3.12 environment:

```bash
uv venv --python 3.12 /tmp/phoenix-pr-check
uv --no-cache pip install --python /tmp/phoenix-pr-check/bin/python -r notebooks/requirements-dev.txt
uv --no-cache pip check --python /tmp/phoenix-pr-check/bin/python
/tmp/phoenix-pr-check/bin/python -m pytest -q -p no:cacheprovider tests
/tmp/phoenix-pr-check/bin/python -m pytest -q -p no:cacheprovider future/product/tests
bash -n infra/tljh-gcp/create.sh
git diff --check
sops exec-env "$PHOENIX_SECRETS" 'python3 infra/tljh-gcp/configure_phoenix.py --dry-run'
```

The operator selects `PHOENIX_SECRETS` as described in [the setup guide](README.md).
No key appears in command arguments or the dry-run receipt. The four runtime
regressions were observed failing on the old setup before implementation.

Repository-wide pytest collection also discovers the separate ecommerce service
tests. Those require that service's own FastMCP environment; collection in the
workshop environment stops with `ModuleNotFoundError: fastmcp`. The workshop
suite above passes without adding server-only dependencies to the Hub.

The future-product suite has two pre-existing failures: its generator cannot find
`turn-1-tool-definitions.png`, and an older test expects notebook links absent
from its unchanged README. The original HEAD builder and README reproduce these
failures. The setup-specific checks pass, including execution with fake external
credentials, preservation of existing settings and refusal to write `.env`.
Full future lesson regeneration/execution is outside this endpoint update.

Final review found a missing standalone Google GenAI instrumentor dependency in
the future setup. An executable setup regression reproduced that import failure.
The fix uses the installed ADK instrumentor for agent/model/tool spans and removes
the extra import/instrumentation from both notebooks and their generator. The
tracing-cell regression now passes. The final combined run is **96 passed**, with
only the same two baseline future failures.

No full lesson was re-executed, no new judge batch was run, and no live Hub
packages or configuration were changed for this PR. The private repository's PR
does not update the public teaching mirror. Complete the documented package,
credential and mirror rollout before attendees use this configuration.
