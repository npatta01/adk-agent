# OpenRouter workshop migration and live verification

**Objective:** Switch the four active workshop notebooks to the shared OpenRouter key and execute every cell with real model and tool calls.

**Current status:** Completed and verified with the final patched dependencies. All four notebooks passed live execution, all 60 unit checks passed, and the 139-package dependency audit is clean.

**Authorized scope:** Workshop helpers, notebook generator and active notebook outputs, OpenRouter requirements, setup examples/documentation, and regression checks. Use the existing encrypted key for paid inference and the teaching endpoints. The broader dependency refresh, including service and slide changes, is isolated in [PR #21](https://github.com/npatta01/adk-agent/pull/21) and its [plan](2026-11-29-dependency-refresh.md). PR #20 targets that dependency branch so its review contains only the OpenRouter migration. Concurrent conference work, service renaming, deployments, and changes to the key's spending cap remain outside both PRs.

## PR sequence and split verification

[PR #21](https://github.com/npatta01/adk-agent/pull/21) targets `main` and contains the 23-file dependency/API/presentation refresh. [PR #20](https://github.com/npatta01/adk-agent/pull/20) targets `codex/workshop-dependency-refresh` and contains the focused OpenRouter migration. Merge #21 first; then retarget #20 to `main` if GitHub has not done so automatically, and merge it. Neither PR deploys anything.

The split preserves the previously verified OpenRouter implementation, pinned runtime, notebook sources, and saved results byte for byte. Only the plan records changed. Both branches received fresh unit checks (55 dependency-only tests and 60 OpenRouter tests); the dependency branch also repeated its 34 API tests and all three build/browser suites. This branch repeated hosted REST and direct/Code Mode MCP checks. An initial MCP attempt hit the five-second session timeout; after confirming the service was healthy, the unchanged smoke test passed on retry. No helper timeout or endpoint change was made. The original combined commit remains in history, with the dependency baseline incorporated by a normal merge; no force push was used.

## Design and decisions

- Keep Google ADK, the lesson sequence, hosted REST/MCP tools, Skills, and specialist subagents.
- Route the existing model through ADK's LiteLLM connector using `openrouter/google/gemini-3.1-flash-lite`; the live OpenRouter catalog confirms tool support.
- Read `OPENROUTER_API_KEY` and `OPENROUTER_MODEL` after environment loading. Return the configured model from workshop setup so notebook agents use it consistently.
- Use the ADK OpenInference instrumentor for agent, tool, and model spans. Live verification showed that adding the separate LiteLLM instrumentor duplicates model spans and doubles token totals; it was removed, with a regression check covering the issue.
- Decrypt `.env.workshop.enc.yaml` only into process memory. Child kernels inherit the key in their environment. Never include it in notebook source, outputs, logs, reports, or shell arguments.
- First run the local-tool notebook as a representative live check, then execute all four notebooks in separate fresh kernels and validate their actual results and traces.
- Preserve prior screenshot attachments as explicitly labeled reference traces; new execution outputs and the verification record describe this run.

## Work

- [x] Inspect current helpers, tests, saved-key policy, and provider/tracing documentation.
- [x] Resolve compatible LiteLLM/tracing dependencies and install execution tooling in temporary environments.
- [x] Add regression checks for OpenRouter environment/model selection; migrate runtime, notebooks, and setup documentation.
- [x] Run unit checks and a representative real model/tool/trace smoke test.
- [x] Execute all four active notebooks, verify their behavior and stored traces, and save sanitized outputs.
- [x] Check credentials are absent from artifacts, review the diff, and record final results and costs for the patched dependency set.

## Completion evidence

Completed on 2026-11-29 using Python 3.12.13, ADK 2.15.1, LiteLLM 1.111.1, filelock 4.3.2, and OpenRouter's `google/gemini-3.1-flash-lite`. The execution environment was installed from the complete resolved `notebooks/requirements-dev.txt` set and passes `uv pip check`.

| Notebook | Executed code cells | Live model calls | Model tokens | Elapsed seconds |
| --- | ---: | ---: | ---: | ---: |
| 01 Fundamentals | 6 | 2 | 305 | 8.05 |
| 02 Local order tools | 6 | 3 | 1,539 | 6.44 |
| 03 Order optimizations | 15 | 14 | 17,942 | 18.12 |
| 04 Agent architectures | 15 | 12 | 15,054 | 15.04 |
| Total | 42 | 31 | 34,840 | 47.65 |

- All four notebooks ran in separate fresh kernels, with every code cell executed and no error outputs.
- All eight agent results were checked against the actual local API fixture: Seattle Downtown closes at 8 PM Saturday; the latest July order is WM-DEMO-1004, processing, total $291.00, with both listed items at quantity one.
- Verified local functions, direct MCP, MCP Code tagged discovery followed by execution, Skill loading, and both specialist subagent calls. The MCP Code notebook's existing bounded-call assertions passed.
- Phoenix persisted eight successful traces with 104 spans, including 31 LLM spans. Every result's model-call count and token total exactly matches its stored trace, including nested subagent model calls. No error spans were present.
- OpenRouter reported a billed-usage increase of **$0.001717** across the full four-notebook run. The earlier representative smoke run and initial full execution were separate; the final saved outputs use the patched dependency set.
- The active unit suite passed **60 tests**, including model selection after environment loading, endpoint selection, and one-model-request/one-LLM-span regression coverage. Three upstream Pydantic ReadOnly-schema warnings remain in the synthetic tracing test.
- A read-only independent review found no actionable migration issues.
- The final dependency audit checked 139 packages and found no known vulnerabilities. The initial LiteLLM 1.106.2 constraint pulled filelock 3.x with published advisories; LiteLLM 1.111.1 and filelock 4.3.2 cleared the audit and passed the complete live rerun. OpenAI response types remain on SDK 2.54.0 through the explicit `<3` constraint.
- Exact credential scans passed across sources, executed notebooks, logs, receipts, and exported spans. The encrypted key remains unchanged with permissions 0600. No plaintext key file was created.

The private, Git-ignored evidence packet is under `output/workshop-validation/2026-11-29-openrouter/`: `execution.json`, `verification.json`, `phoenix-spans.json`, and `phoenix-traces.json`. Its files have owner-only permissions. The active notebooks retain their successful execution outputs; saved links to the local Phoenix server are replaced with a rerun note so learners do not receive inaccessible trace links.

## Hosting status and verification scope

The historical teaching API URL returns HTTP 404 for Orders and docs routes. The read-only command `gcloud run services describe walmart-demo-api --project=np-public-training --region=us-east1` reports that the service cannot be found. Therefore these complete live-model runs used the repository's actual demo API on localhost, with synthetic fixtures and an in-memory store, plus a localhost-only Phoenix server.

Since that captured run, a separate deployment restored the teaching API as `https://ecommerce-demo-api-222609509207.us-east1.run.app`. Before creating this PR, read-only checks returned HTTP 200 for `/health`, `/docs`, and the expected synthetic order fixture. The workshop helper defaults use this current URL. The captured complete notebook executions used the local teaching API and local Phoenix as recorded above; this PR does not perform deployments or modify hosted infrastructure.

## Repeating the verification

Install `notebooks/requirements-dev.txt` in Python 3.12 and select a matching Jupyter kernel. Start the repository demo API and a Phoenix collector locally, then set `ORDER_API_BASE_URL`, `PHOENIX_COLLECTOR_ENDPOINT`, and `PHOENIX_UI_URL` in the parent environment. Run:

```bash
sops exec-env .env.workshop.enc.yaml 'python scripts/execute_workshop_notebooks.py --report /tmp/workshop-execution.json'
```

Pass `--kernel NAME` when using a named kernel. The executor uses a fresh kernel per notebook, saves successful outputs, validates live agent results, and refuses to save credential-bearing outputs. Reference screenshots and their static token examples are explicitly labeled as earlier Gemini captures.
