# Phoenix Companion Notebook Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax and must be checked only after verification.

**Goal:** Add a runnable Phoenix-instrumented companion to the ADK fundamentals notebook, export real traces to Phoenix project `npatta01`, and provide a sanitized rendered notebook for review.

**Architecture:** Preserve the teaching flow with native Gemini direct calls and a native Gemini Google ADK agent. Replace Langfuse setup with one kernel-safe Phoenix OpenTelemetry setup using explicit OpenInference Google GenAI and Google ADK instrumentors. Wrap the three direct Gemini calls in named parent spans, let the ADK instrumentor capture the agent/tool turns, and force-flush the provider before validation.

**Tech Stack:** Jupyter/nbformat, Python 3.11+, `arize-phoenix-otel`, OpenTelemetry, OpenInference Google GenAI and Google ADK instrumentors, Google GenAI SDK, Google ADK, pytest, nbconvert.

## Global Constraints

- Do not modify `notebooks/01_adk_fundamentals.ipynb`.
- Never place, print, persist, or commit the Phoenix API key or Google API key.
- Keep credentials in process environment only during execution.
- Default the collector endpoint to `https://app.phoenix.arize.com/s/adk-demo-search` and project to `npatta01` while permitting environment overrides.
- Do not push, publish publicly, create a PR, or alter Phoenix sharing settings.
- Commit only cleared notebook outputs; keep executed/rendered review artifacts outside the repository.
- Use `apply_patch` for authored source edits and scripts for mechanical notebook generation.

## Current Status — 2026-07-21

- Tasks 1–6 are implemented on `agent/add-phoenix-companion`.
- The companion uses native Google Gemini; `gemini-3.1-flash-lite` is the stable cost-efficient default.
- The notebook executed all 14 code cells without errors using process-only credentials and `gemini-3.1-flash-lite`.
- Phoenix project `npatta01` contains the three named direct-call traces and two ADK traces; the second ADK trace includes model → `search_items` → model spans.
- The executed notebook and HTML pass JWT/Google-key scans. The tailnet-only rendered artifact returns HTTP 200.
- All six Phoenix screenshots are embedded as self-contained Jupyter attachments across the stateless, model → tool → model, and function-call/tool-definition sections.
- The last fully executed notebook and rendered HTML contain all six attachments and passed credential scans. A fresh run of the wiki-cell presentation revision is temporarily blocked by repeated Gemini `503 high demand` responses; model/tracing behavior is unchanged.
- Participant configuration now uses a two-line placeholder cell that users replace with the setup cell from the internal wiki; it explicitly tells them to change `PHOENIX_PROJECT_NAME`. There are no interactive key prompts.

## Task 1: Add failing structural tests

**Files:**

- Create: `tests/test_phoenix_companion_notebook.py`
- Reference: `notebooks/01_adk_fundamentals.ipynb`
- Target: `notebooks/01_adk_fundamentals_phoenix.ipynb`

- [ ] Create tests that assert the companion notebook exists and parses with `nbformat`.
- [ ] Assert the original notebook's SHA-256 remains unchanged during generation.
- [ ] Assert the notebook contains Phoenix setup, project `npatta01`, all three named parent spans, ADK instrumentation, `force_flush`, and a final Checks section.
- [ ] Assert no literal secret values or JWT-shaped strings occur in notebook, README, `.env.example`, generator, or tests.
- [ ] Compile every non-magic code cell after wrapping it in an async function so top-level `await` is accepted.
- [ ] Run `pytest -q tests/test_phoenix_companion_notebook.py`; expect failure because the companion/generator do not exist yet.
- [ ] Commit the red test: `git add tests && git commit -m "Test Phoenix companion notebook structure"`.

## Task 2: Build the Phoenix notebook reproducibly

**Files:**

- Create: `scripts/build_phoenix_companion_notebook.py`
- Create: `notebooks/01_adk_fundamentals_phoenix.ipynb`
- Test: `tests/test_phoenix_companion_notebook.py`

- [ ] Implement a deterministic `nbformat` builder that uses the original notebook as the teaching reference but authors Phoenix-specific cells explicitly.
- [ ] Add installation imports for `arize-phoenix-otel`, OpenInference Google GenAI/Google ADK instrumentation, Google GenAI, Google ADK, dotenv, and nbformat support.
- [ ] Add a credential-validation cell that reads environment variables without printing their values.
- [ ] Register Phoenix once per kernel using `phoenix.otel.register(project_name=..., batch=True)` and explicitly instrument Google GenAI and Google ADK once.
- [ ] Preserve the three direct-call examples with Gemini and wrap them in spans named exactly `01 — State preference`, `02 — Stateless question`, and `03 — Resend history`.
- [ ] Preserve the catalog tool, ADK agent, in-memory runner, and two `run_debug` turns.
- [ ] Add a flush cell that calls `tracer_provider.force_flush()` and reports only success/failure metadata.
- [ ] Add a Checks section explaining the expected Phoenix trace shapes and three screenshots that will be embedded after the user supplies them.
- [ ] Run the builder and `pytest -q tests/test_phoenix_companion_notebook.py`; expect all tests to pass.
- [ ] Commit: `git add scripts notebooks tests && git commit -m "Add Phoenix ADK fundamentals companion"`.

## Task 3: Document configuration and notebook choice

**Files:**

- Modify: `.env.example`
- Modify: `README.md`
- Test: `tests/test_phoenix_companion_notebook.py`

- [ ] Add empty `PHOENIX_API_KEY`, the Phoenix collector endpoint, and `PHOENIX_PROJECT_NAME=npatta01` to `.env.example`.
- [ ] Add a concise README section linking both notebooks, explaining that the Phoenix companion sends telemetry to Phoenix, and stating that real keys belong only in `.env` or process environment.
- [ ] Run the structural and secret tests.
- [ ] Commit: `git add .env.example README.md tests && git commit -m "Document Phoenix companion configuration"`.

## Task 4: Execute privately and verify real trace delivery

**Files:**

- Input: `notebooks/01_adk_fundamentals_phoenix.ipynb`
- Create outside repo: `/home/npatta01/codex-rendered/plans/01_adk_fundamentals_phoenix.executed.ipynb`

- [ ] Confirm the required environment-variable names exist without printing values.
- [ ] Start an isolated process with the user-supplied Google and Phoenix keys present only in its environment.
- [ ] Execute the notebook top-to-bottom into the external rendered-artifact directory with `jupyter nbconvert --execute` or `nbclient`; expect exit code 0.
- [ ] Query Phoenix through an authenticated API/client call using the same in-memory environment and confirm project `npatta01` contains fresh traces matching the named direct-call spans and ADK activity.
- [ ] Record only non-secret verification evidence: execution status, trace/project names, and timestamps/counts.

## Task 5: Produce and verify a sanitized review artifact

**Files:**

- Create outside repo: `/home/npatta01/codex-rendered/plans/01_adk_fundamentals_phoenix.html`
- Modify: `/home/npatta01/codex-rendered/index.html`

- [ ] Scan the executed notebook for credentials/JWT-like strings; abort rendering if any are present.
- [ ] Render the executed notebook to HTML under the tailnet-only portal directory.
- [ ] Add or update its link in the portal index without disturbing unrelated entries.
- [ ] Verify the HTTPS artifact returns successfully through `https://npatta01-framework.tail481212.ts.net/` and confirm Tailscale Serve remains tailnet-only (no Funnel/public listener).
- [ ] Run final repository checks: `pytest -q`, notebook compilation, secret scan, and `git diff --check`.
- [ ] Confirm the committed notebook has no execution outputs and the original notebook hash is unchanged.
- [ ] Inspect `git status` and recent commits; do not push.

## Task 6: Add screenshots after trace review

**Files:**

- Modify: `notebooks/01_adk_fundamentals_phoenix.ipynb`
- Modify: `scripts/build_phoenix_companion_notebook.py`
- Test: `tests/test_phoenix_companion_notebook.py`

- [ ] Receive the user's Phoenix screenshots for the stateless question, model→tool→model flow, and function/tool schema.
- [ ] Add the images as notebook attachments with descriptive alt text and short teaching captions.
- [ ] Rebuild, rerun structural/secret tests, re-execute, and regenerate the sanitized HTML.
- [ ] Commit the screenshot update and hand back the final local branch for the user's PR.

## Task 7: Remove duplicate screenshot files

**Files:**

- Modify: `scripts/build_phoenix_companion_notebook.py`
- Modify: `tests/test_phoenix_companion_notebook.py`
- Delete: `notebooks/assets/phoenix/*.png`
- Preserve: `notebooks/01_adk_fundamentals_phoenix.ipynb`

**Interfaces:**

- Consumes: the six `image/png` payloads already stored in Markdown-cell `attachments` inside `notebooks/01_adk_fundamentals_phoenix.ipynb`.
- Produces: `load_embedded_attachments() -> dict[str, dict[str, str]]`, which returns the validated attachment mappings used by `markdown_with_png_attachments()`.

- [ ] Add a failing test that asserts `notebooks/assets/phoenix` contains no PNG files and that running the builder preserves the SHA-256 digest of each embedded attachment.
- [ ] Run `pytest -q tests/test_phoenix_companion_notebook.py`; expect failure because the PNG files still exist and the builder still reads `ASSET_DIR`.
- [ ] Replace `ASSET_DIR` and filesystem PNG reads with a loader that reads the current `OUTPUT`, collects all required attachment mappings, and raises `ValueError("Missing embedded Phoenix attachment: <filename>")` for an absent payload.
- [ ] Delete the six PNG files with `git rm notebooks/assets/phoenix/*.png`.
- [ ] Run the builder and `pytest -q tests/test_phoenix_companion_notebook.py`; expect every attachment digest to remain unchanged and all tests to pass.
- [ ] Validate notebook JSON, render the sanitized HTML, run the repository secret scan and `git diff --check`, then commit and push the PR update.

## Plan Review Checklist

- [x] Every approved design requirement maps to a task above.
- [x] All created and modified paths are explicit.
- [x] Credential handling forbids persistence and logging.
- [x] Execution, trace verification, output clearing, and artifact delivery are covered.
- [x] No TODO, TBD, placeholder implementation, or unresolved interface choice remains.
