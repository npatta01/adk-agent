# Task 2 Implementation Report — Paired Orders-Agent Notebooks

## Status

Implemented Task 2 only: a deterministic `nbformat` builder, paired offline exercise/solution notebooks, focused contract tests, safe successful-output preservation, and the `--without-screenshots` CLI path.

Base commit: `21e5d7e608f63edecbb766397e805779d860d3ff`

## TDD Evidence

### Initial RED

Command:

```text
pytest -q tests/test_orders_agent_notebooks.py
```

Observed result: exit 1, `23 failed`. Collection succeeded; failures were the expected missing-feature failures because `scripts/build_orders_agent_notebooks.py` and both target notebooks did not exist.

### Initial GREEN

Commands:

```text
python scripts/build_orders_agent_notebooks.py --without-screenshots
pytest -q tests/test_orders_agent_notebooks.py
```

Observed result: builder exit 0 and `23 passed`.

### Review-driven RED/GREEN

Independent review found that unindented f-string interpolation prevented Markdown dedenting, Phoenix registration would print its own verbose configuration, and fixed ADK session IDs would resume history when a run cell was repeated. Regression coverage was added before implementation.

RED command/result:

```text
pytest -q tests/test_orders_agent_notebooks.py
# 3 failed, 22 passed
```

First review GREEN command/result:

```text
python scripts/build_orders_agent_notebooks.py --without-screenshots
pytest -q tests/test_orders_agent_notebooks.py
# 25 passed
```

The regression tests now verify reader-facing Markdown has no accidental indented code blocks, `register()` receives `verbose=False`, and the trace helper deletes the fixed in-memory session before every turn.

A follow-up quality review asked the fresh-session test to prove delete-before-run ordering and identified that an exception from `run_debug()` bypassed telemetry flushing. The ordering assertion was strengthened with a shared event log. A failing-turn regression was then written and observed RED (`1 failed, 25 deselected`) before the helper was changed to flush error spans without masking the original runner exception, even if flushing itself raises. The resulting focused suite was GREEN with `26 passed`.

## Files Changed

- `scripts/build_orders_agent_notebooks.py`
  - deterministic shared cell primitives and stable cell IDs;
  - hidden one-cell setup, dependency/config checks, file-backed tool import, health check, idempotent instrumentation, named parent traces, telemetry flush, and fresh-session reset;
  - worked fake-weather example, Rich tool inspection, guided Agent build, exact July 2026 prompts, trace questions, scorecard, and conceptual bridge;
  - safe successful-output preservation and offline CLI support.
- `tests/test_orders_agent_notebooks.py`
  - 26 structural, pedagogical, compilation, determinism, CLI, preservation, runtime-helper, Markdown-rendering, and secret-safety tests.
- `notebooks/04_orders_agent_exercise_phoenix.ipynb`
  - 27 cells, 8 uniquely named code cells, exactly two learner markers, and no saved outputs.
- `notebooks/04_orders_agent_solution_phoenix.ipynb`
  - 27 cells, 8 uniquely named code cells, completed grounding instruction and exact tool registration, and no offline-placeholder outputs.
- `.superpowers/sdd/2026-07-26-orders-agent-workshop/task-2-report.md`
  - this implementation record.

## Verification Evidence

- Task 1 + Task 2 focused suite: `pytest -q tests/test_orders_agent_tools.py tests/test_orders_agent_notebooks.py` → final post-review result recorded below.
- Existing notebook regressions: `pytest -q tests/test_phoenix_companion_notebook.py tests/test_walmart_agent_notebooks.py` → `27 passed`.
- Static checks: `ruff check scripts/build_orders_agent_notebooks.py tests/test_orders_agent_notebooks.py` → passed; `python -m py_compile ...` → exit 0.
- Structured notebook QA: each notebook has the exact eight-section order, 27 cells, 8 code cells, zero outputs, unique non-empty code names, and valid source parity for every same-name code cell.
- Safety scan: no JWT-shaped value, Google-key-shaped value, or literal API-key assignment found in the Task 2 artifacts.

## Design Reconciliations

- The learner Agent cell necessarily has different source in the exercise and solution. It therefore has a variant-specific `metadata.name`; every same-name code cell across the pair has identical source. This preserves safe name/source-keyed output copying while keeping all shared code byte-identical.
- The validation guard constructs the learner marker from two string fragments. Its behavior remains the specified marker check, while the visible exercise contains exactly two `# YOUR TURN:` edits and the solution contains none.
- Successful outputs are preserved exactly as specified: only when both code-cell name and source match; any existing error output rejects the whole preservation attempt.

## Scope Boundaries and Concerns

- Live Gemini/Phoenix execution, saved solution outputs, screenshot capture/annotation, and attachment embedding remain intentionally deferred to Task 4. `embed_solution_screenshots()` currently fails closed, and Task 2 generation uses `--without-screenshots`.
- Requirements and README changes remain intentionally deferred to Task 3.
- No service, deployment, public sharing, credential, or `.env` changes were made.
- Repository-wide `pytest -q` cannot collect the pre-existing service test in this environment because the out-of-scope `mcp` package is not installed. Task-focused and all tests under `tests/` are verified separately below.

## Final Post-Review Verification

Both independent follow-up reviews returned no findings. Fresh pre-commit evidence after the final offline regeneration:

```text
python scripts/build_orders_agent_notebooks.py --without-screenshots
# exit 0

pytest -q tests/test_orders_agent_tools.py tests/test_orders_agent_notebooks.py
# 41 passed in 0.27s

pytest -q tests/test_phoenix_companion_notebook.py tests/test_walmart_agent_notebooks.py
# 27 passed in 0.17s

pytest -q tests
# 77 passed in 0.34s

ruff check scripts/build_orders_agent_notebooks.py tests/test_orders_agent_notebooks.py
# All checks passed

ruff format --check scripts/build_orders_agent_notebooks.py tests/test_orders_agent_notebooks.py
# 2 files already formatted

python -m py_compile scripts/build_orders_agent_notebooks.py tests/test_orders_agent_notebooks.py
# exit 0
```
