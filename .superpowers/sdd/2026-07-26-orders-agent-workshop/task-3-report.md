# Task 3 Implementation Report — Reproducible Workshop Setup

## Status

Implemented Task 3 only: the exact pinned JupyterHub dependency manifest,
beginner-facing Orders Agent/Phoenix workshop setup guidance, and focused
documentation contract tests.

Base commit: `37b346325e8cf0345a85db2a61d573a042986bbc`

## Files changed

- `notebooks/requirements-orders-workshop.txt`
  - contains the nine approved packages in the specified order, with exact versions;
- `README.md`
  - links the learner exercise and available solution answer key;
  - explains the 45-minute flow, JupyterHub provisioning, manual Phoenix project
    name, synthetic-data boundary, and conceptual Skills/MCP/subagent preview;
- `tests/test_orders_agent_notebooks.py`
  - verifies the complete pinned manifest and required README onboarding contract;
- `.superpowers/sdd/2026-07-26-orders-agent-workshop/task-3-report.md`
  - this implementation record.

## TDD evidence

### RED

The documentation tests were added before the requirements file or README section.

Command:

```text
pytest -q tests/test_orders_agent_notebooks.py -k "readme or requirements"
```

Observed result:

```text
FF                                                                       [100%]
2 failed, 32 deselected in 0.10s
```

The two expected failures reported the missing
`notebooks/requirements-orders-workshop.txt` file and missing
`### Orders agent and Phoenix workshop` README section. These were feature-missing
assertion failures, not collection or syntax errors.

### GREEN

After adding only the manifest and README section, the same focused command passed:

```text
..                                                                       [100%]
2 passed, 32 deselected in 0.04s
```

The manifest test compares the entire file, including package order, exact pins,
and final newline.

## Verification evidence

- `pytest -q tests` → `85 passed in 0.48s`.
- `ruff check tests/test_orders_agent_notebooks.py` → `All checks passed!`.
- `ruff format --check tests/test_orders_agent_notebooks.py` →
  `1 file already formatted`.
- `git diff --check` → exit 0 with no output.
- The README's exercise, solution, and requirements link targets all exist.
- JWT-shaped, Google-key-shaped, and literal API-key-value scans over the Task 3
  artifacts found no matches.
- Independent read-only review found no Critical, Important, or Minor issues and
  returned a ready-to-commit verdict.

## Self-review

- Confirmed the dependency file exactly matches the approved nine-package set and
  contains no ranges or unpinned entries.
- Confirmed the README distinguishes the learner copy from the answer key and gives
  learners one clear start action: open the exercise, run setup, and enter a name.
- Confirmed JupyterHub—not the learner—is described as preinstalling dependencies
  and copying `.env`; only required key names are documented, never values.
- Confirmed the learning path is explicit: fake weather, one order tool, then two
  order tools, followed by Phoenix comparison and the next-session preview.
- Confirmed no `.env`, notebook, service, deployment, or sharing artifact changed.

## Concerns

None within Task 3. Live Gemini/Phoenix execution and screenshot evidence remain
intentionally deferred to Task 4; no live service or model call was made here.
