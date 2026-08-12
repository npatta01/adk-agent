# Workshop Trace Anatomy Design

## Goal

Make the first two workshop notebooks explain the agent loop from evidence in
Phoenix, without adding telemetry parsing or intimidating helper code.

## Teaching sequence

### Notebook 01 — learn one complete agent loop

Notebook 01 remains the detailed first-principles lesson.

1. Show the small `_STORE_HOURS` dictionary in its own bounded output cell.
2. Show the `get_store_hours` Python source.
3. Run the Store agent and keep Gemini's answer visible.
4. Explain the trace as two model calls and one tool call:
   - Model call 1 receives the system instruction, user message, and tool
     definition. Its output is a structured request to call
     `get_store_hours`.
   - The tool runs and its returned JSON is appended to message history.
   - Model call 2 receives that updated history and writes the grounded answer.
5. Place the supplied tool-definition screenshot immediately after the first
   Store trace screenshot.
6. Use the existing grounded-answer screenshot after the explanation of the
   tool result entering history.
7. Add a compact trace recap before the checkpoint with the call counts and
   only token values visible in the supplied evidence. Do not invent missing
   prompt/completion splits.
8. Remove the sentence about Phoenix being unavailable. Describe screenshots
   as annotated trace evidence, not fallbacks.

Selected Fundamentals assets:

- Existing Store call-tree screenshot.
- New supplied Store tool-definition screenshot.
- Existing Store tool-result and final-answer screenshot.

## Notebook 02 — reinforce with a multi-step Order request

Notebook 02 is entirely about an Order agent built with ordinary Python tools.
It must not mention MCP.

After the live run, add an annotated Order trace walkthrough using the six
supplied screenshots:

1. Full trace tree and first model input.
2. Both tool definitions (`list_orders`, `get_order`).
3. `list_orders` input and returned summaries.
4. Second model call showing accumulated history and its `get_order` request.
5. `get_order` input and full returned Order record.
6. Third model call showing both tool results in history and the final answer.

The walkthrough explicitly states:

- 3 LLM calls.
- 2 tool calls.
- Call 1 chooses `list_orders`.
- Call 2 reads the summaries and chooses `get_order` for the returned ID.
- Call 3 reads both tool results and produces the grounded answer.
- Model token totals visible in the screenshots are 283, 567, and 1,206.
- For model call 2, the visible split is 541 prompt and 26 completion tokens.
- For model call 3, the visible split is 1,081 prompt and 125 completion
  tokens.
- Tool calls do not have LLM input/output tokens; their relevant evidence is
  parameters, returned payload, and latency.
- The prompt/completion split for model call 1 is not shown in the supplied
  screenshot and must be labeled unavailable rather than inferred.

## Later notebooks

Notebooks 03 and 04 keep their architecture focus. Add only short, accurate
trace-reading prompts where useful:

- Count LLM and tool boundaries.
- Notice which schemas or Skills enter context.
- Compare total token usage already reported by the notebook.

Do not duplicate the full screenshot anatomy lesson or add runtime Phoenix
trace parsing.

## Assets

Copy the supplied screenshots into stable notebook asset directories and
reference those committed copies from the generated notebooks. Use descriptive
filenames and alt text. The canonical notebook builder remains the source of
cell order and prose.

## Implementation boundaries

- Modify the notebook builder and its structural tests.
- Regenerate all affected notebooks from the builder.
- Execute affected notebooks top-to-bottom with Python 3.12.
- Preserve exact Phoenix links and visible Gemini outputs.
- Render and verify the private tailnet HTML views.
- Preserve unrelated worktree changes.

## Validation

- Structural tests assert `_STORE_HOURS` display, screenshot order, the explicit
  two-call Store explanation, the five-call Order explanation, and absence of
  `MCP` in Notebook 02 reader-facing text.
- All affected code cells execute with non-null execution counts and no error
  outputs.
- Secret and traceback scans remain clean.
- The full Python 3.12 test suite passes.
- Final HTML views return HTTP 200 and remain tailnet-only.
