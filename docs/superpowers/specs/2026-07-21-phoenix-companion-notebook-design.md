# Phoenix Companion Notebook Design

## Objective

Add a beginner-friendly Phoenix-instrumented companion to `notebooks/01_adk_fundamentals.ipynb` without changing the original Langfuse notebook. The companion must teach the same stateless-to-agent progression with native Google Gemini, export traces to the Phoenix Cloud space `adk-demo-search`, and place them in Phoenix project `npatta01`.

## Deliverables

- `notebooks/01_adk_fundamentals_phoenix.ipynb`
- Phoenix variables in `.env.example`
- A short Phoenix companion entry in `README.md`
- An executed, reviewable rendering produced outside the committed notebook
- Real Phoenix screenshots embedded after the user supplies them from the exported traces

## Notebook Structure

The companion preserves the source notebook's teaching progression and section order:

1. Goal
2. Setup
3. Stateless model calls
4. Explicitly resent history
5. Catalog search tool
6. ADK session and tool use
7. Checks
8. Phoenix trace walkthrough
9. Next steps

The companion uses Google's native Gemini API for both direct calls and ADK. The catalog data, ADK agent, session, and lesson conclusions remain equivalent to the source notebook.

## Tracing Design

The setup cell reads these values from `.env`:

- `GOOGLE_API_KEY`
- `PHOENIX_API_KEY`
- `PHOENIX_COLLECTOR_ENDPOINT`, defaulting to `https://app.phoenix.arize.com/s/adk-demo-search`
- `PHOENIX_PROJECT_NAME`, defaulting to `npatta01`
- `GOOGLE_MODEL` (default `gemini-3.1-flash-lite`)

The API key is never embedded in a cell, output, Markdown attachment, committed file, command line, or rendered artifact.

`phoenix.otel.register()` creates the OpenTelemetry tracer provider for project `npatta01`. The OpenInference Google GenAI and Google ADK instrumentors attach to that provider. Direct model calls run within named parent spans so Phoenix displays the existing lesson names:

- `01 — State preference`
- `02 — Stateless question`
- `03 — Resend history`

The Google ADK instrumentor captures the two `run_debug` turns, agent/model activity, and catalog tool call. Instrumentation is initialized once per kernel to prevent duplicate spans when the setup cell is rerun. The Checks section force-flushes the provider before asking the reader to inspect Phoenix.

## Security and Failure Handling

- `.env.example` contains only empty secret values and safe defaults.
- The setup cell rejects missing Google or Phoenix keys without printing their values.
- Phoenix endpoint and project name are validated as non-empty.
- The notebook warns that prompts, model responses, tool arguments, and tool results are sent to the shared project.
- Only synthetic catalog data is used.
- The temporary Phoenix key supplied for validation remains process-local and should be rotated afterward.
- Export or authentication failures must remain visible during execution; the notebook must not silently claim that traces arrived.

## Screenshot Workflow

The initial implementation exports traces and identifies the expected Phoenix entries. The user then captures and supplies three screenshots corresponding to:

1. the stateless question trace;
2. the model-to-tool-to-model ADK flow; and
3. the function call/tool schema details.

Those images replace the original Langfuse screenshots and are embedded as notebook attachments. No placeholder image is presented as a Phoenix screenshot.

The committed notebook is the sole storage location for the screenshots. The repository does not keep duplicate PNG files. When the deterministic builder regenerates the notebook, it first reads the six existing attachment payloads from the tracked companion notebook, validates that every required attachment is present, and then copies those payloads into the rebuilt Markdown cells. If the notebook or an attachment is missing, the builder fails with a clear error instead of producing a notebook with broken images.

## Verification

- Validate notebook JSON with `nbformat`.
- Compile every non-magic Python cell with top-level `await` enabled.
- Scan the notebook and repository diff for the supplied Phoenix key and JWT-like secrets.
- Execute top-to-bottom in a clean kernel with credentials supplied only through environment variables.
- Confirm expected outputs and force-flush completion.
- Query Phoenix through its authenticated API to verify that project `npatta01` received the new traces and capture trace identifiers.
- Clear committed notebook outputs after execution, preserving a separate rendered review copy.
- After screenshot insertion, repeat structural validation and rendering.

## Out of Scope

- Modifying the original Langfuse notebook
- Supporting runtime switching between Langfuse and Phoenix
- Publishing or deploying the notebook
- Creating or pushing a branch or pull request
- Persisting credentials in repository files
