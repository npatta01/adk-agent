# Task 1 report: Trace-Anatomy Assets and Teaching Flow

## Status

Implemented Task 1 in the approved worktree. The builder now regenerates the full Store
loop in Notebook 01, the five-boundary Order loop in Notebook 02, and concise trace-reading
prompts in Notebooks 03 and 04. The report itself is written at the requested path and is
outside the plan's commit scope.

## Files

Modified:

- `scripts/build_simplified_workshop_notebooks.py`
- `tests/test_simplified_workshop_notebooks.py`
- `notebooks/01_adk_fundamentals.ipynb`
- `notebooks/02_order_agent_local_tools.ipynb`
- `notebooks/03_order_agent_optimizations.ipynb`
- `notebooks/04_agent_design_architectures.ipynb`

Added supplied screenshots:

- `notebooks/assets/fundamentals/phoenix-store-tool-definition.png`
- `notebooks/assets/orders/phoenix-order-trace-overview.png`
- `notebooks/assets/orders/phoenix-order-tool-definitions.png`
- `notebooks/assets/orders/phoenix-list-orders-result.png`
- `notebooks/assets/orders/phoenix-order-context-growth.png`
- `notebooks/assets/orders/phoenix-get-order-result.png`
- `notebooks/assets/orders/phoenix-order-final-answer.png`

## TDD evidence

### RED

Command:

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q tests/test_simplified_workshop_notebooks.py
```

Observed output:

```text
...FFF......                                                             [100%]
3 failed, 9 passed in 0.97s
```

The three expected failures covered the missing Store loop anatomy, the reader-facing
`MCP` sentence in Notebook 02, and the missing concise prompts in Notebooks 03 and 04.

### GREEN

Notebook regeneration:

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" scripts/build_simplified_workshop_notebooks.py
```

Observed output:

```text
built 01_adk_fundamentals.ipynb
built 02_order_agent_local_tools.ipynb
built 03_order_agent_optimizations.ipynb
built 04_agent_design_architectures.ipynb
```

Scoped structural tests:

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q tests/test_simplified_workshop_notebooks.py
```

Observed output:

```text
............                                                             [100%]
12 passed in 0.98s
```

## Asset checks

- All seven target files compare byte-for-byte with their supplied source files (`cmp` exit 0 for each).
- All seven files are valid 8-bit RGBA PNGs.
- Dimensions: Store tool definition `668x635`; Order overview `1538x1039`; tool definitions `816x1040`; list result `810x1109`; context growth `1160x1220`; get result `1157x1214`; final answer `1154x1141`.
- Notebook 01 embeds three trace screenshots, including the new tool-definition screenshot.
- Notebook 02 embeds all six Order screenshots in the approved sequence: overview, tool definitions, list result, context growth, get result, final answer.

## Self-review

- Notebook 01 imports and displays `_STORE_HOURS` before `show_source(get_store_hours)`.
- Notebook 01 explains model call 1, the tool definition, the message-history append, and model call 2, with `2 LLM calls · 1 tool call`.
- Notebook 01 does not contain the removed Phoenix-unavailable sentence.
- Notebook 02 has the requested goal, five-boundary sequence, token table, and context-growth explanation.
- Notebook 02 reader-facing markdown contains no `MCP`; shared helper names in other notebooks were left unchanged.
- Tool calls are not assigned an LLM token split. Call 1 is explicitly marked as total-only where the split is not visible; no prompt/completion split was inferred.
- A read-only nbformat inspection found zero outputs in all four regenerated notebooks, confirming that notebooks were regenerated but not executed. Attachment counts are 3, 6, 3, and 2 for Notebooks 01–04.
- `py_compile` passed for the builder and structural test files.
- `git diff --check` passed.
- Unrelated pre-existing worktree changes were preserved and are not part of the Task 1 file scope.

## Concerns

1. The brief names the Order overview source directory as `.../1dedd1aa-a3eb-4063-b8a8-ee5a032c618c/`, but the unique requested basename exists under `.../1dedd1aa-a3eb-4063-b8a8-ee5a032c6180/`. The matching source file was used; the target content and filename mapping are correct.
2. The supplied screenshots expose only the token totals specified in the brief for the relevant boundaries. The notebooks preserve that limitation rather than inventing a call-1 split or any tool-call split.

## Review fix round 1/5

Addressed all three findings in the owned teaching flow and structural tests:

- Notebook 01 now reports visible model totals of `174 total tokens` and `249 total tokens`, with no prompt/completion split invented.
- The message-history explanation is a separate markdown cell before the grounded-answer screenshot.
- Structural tests now verify ordered screenshot cells and descriptive attachment alt text for Store and Order sequences.

### RED

Command:

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q tests/test_simplified_workshop_notebooks.py
```

Exact observed output after adding the review guards:

```text
...F........                                                             [100%]
__________________ test_store_notebook_teaches_the_full_loop ___________________

    assert "174 total tokens" in all_text
E   AssertionError: assert '174 total tokens' in '...'

1 failed, 11 passed in 1.00s
```

### GREEN

Regeneration command:

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" scripts/build_simplified_workshop_notebooks.py
```

Exact observed output:

```text
built 01_adk_fundamentals.ipynb
built 02_order_agent_local_tools.ipynb
built 03_order_agent_optimizations.ipynb
built 04_agent_design_architectures.ipynb
```

Scoped test command:

```bash
"$(cat /tmp/adk-workshop-py312-path)/bin/python" -m pytest -q tests/test_simplified_workshop_notebooks.py
```

Exact observed output:

```text
............                                                             [100%]
12 passed in 0.99s
```

Notebooks were regenerated but not executed.
