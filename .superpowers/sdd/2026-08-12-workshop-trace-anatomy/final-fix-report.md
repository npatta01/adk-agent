# Final-fix report — workshop trace anatomy

Date: 2026-08-12

## Changes

- `workshop/runtime.py` now reports `RunResult.tokens` as the sum of the extracted per-model-call `total_token_count` values.
- `tests/test_workshop_runtime.py` explicitly covers the fixture behavior `100 + 150 = 250`.
- Notebook 01 builder prose and structural assertions now state:
  - call 1: `174 total tokens = 143 prompt + 31 completion`
  - call 2: `249 total tokens = 236 prompt + 13 completion`
- All four canonical notebooks were regenerated without execution.

## TDD evidence

RED, before the implementation changes:

```text
$ python -m pytest -q tests/test_workshop_runtime.py::test_run_agent_sums_token_totals_across_model_calls tests/test_simplified_workshop_notebooks.py::test_store_notebook_teaches_the_full_loop
FF                                                                       [100%]
runtime: expected 100 + 150, received 150
notebook: expected the prompt/completion split, found the old “split not visible” prose
```

GREEN, after the minimal fixes and notebook regeneration:

```text
$ python scripts/build_simplified_workshop_notebooks.py
built 01_adk_fundamentals.ipynb
built 02_order_agent_local_tools.ipynb
built 03_order_agent_optimizations.ipynb
built 04_agent_design_architectures.ipynb

$ python -m pytest -q tests/test_workshop_runtime.py::test_run_agent_sums_token_totals_across_model_calls tests/test_simplified_workshop_notebooks.py::test_store_notebook_teaches_the_full_loop
..                                                                       [100%]
2 passed, 4 warnings
```

## Final verification

```text
$ python -m pytest -q tests/test_workshop_runtime.py tests/test_simplified_workshop_notebooks.py
.....................                                                    [100%]
21 passed, 4 warnings in 0.88s

$ git diff --check
(no output)

$ generated-notebook execution-state check
01_adk_fundamentals.ipynb: outputs=0, execution_counts=0
02_order_agent_local_tools.ipynb: outputs=0, execution_counts=0
03_order_agent_optimizations.ipynb: outputs=0, execution_counts=0
04_agent_design_architectures.ipynb: outputs=0, execution_counts=0
```

## Token-extraction check

The current code has one `usage_metadata` extraction path: it collects metadata from each returned event, then reads each event’s `total_token_count`. The focused fixture contains exactly two usage-bearing model events (`100` and `150`); its function-call event contributes one tool call and no additional cumulative usage entry. The test asserts `model_calls == 2`, `tool_calls == 1`, and `tokens == 100 + 150 == 250`. Repository search found no second token-extraction path or duplicate cumulative fixture.

## Concerns

- Runtime tests emit four existing ADK `BaseAgentConfig` deprecation warnings; they do not fail the suite and are unrelated to this fix.
- Regeneration intentionally removed prior notebook execution outputs; the notebooks were not executed, per review instructions. The controller should execute them after review.
- Unrelated pre-existing worktree edits were preserved and are outside this fix wave.
