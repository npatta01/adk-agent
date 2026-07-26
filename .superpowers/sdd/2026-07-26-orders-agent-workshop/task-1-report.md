# Task 1 — Tested Orders REST Function Tools

## Status

Complete. The existing orders service was not changed.

## Implementation

- Added `notebooks/orders_agent_tools.py`, a notebook-importable REST boundary for
  the public `/health`, `/v1/orders`, and `/v1/orders/{order_id}` endpoints.
- Added learner-safe `OrderAPIError` translation for timeouts, HTTP status errors,
  transport errors, and invalid JSON.
- Added strict inclusive ISO date validation, date-range validation, and exact demo
  order ID validation.
- Validated response shapes before returning data to notebook callers.

## Files changed

- `notebooks/orders_agent_tools.py`
- `tests/test_orders_agent_tools.py`
- `.superpowers/sdd/2026-07-26-orders-agent-workshop/task-1-report.md`

## TDD evidence

### RED

Command:

```bash
pytest -q tests/test_orders_agent_tools.py
```

Output:

```text
ERROR tests/test_orders_agent_tools.py - FileNotFoundError: [Errno 2] No such file or directory: '/home/npatta01/.codex/worktrees/61ec/adk_agent/notebooks/orders_agent_tools.py'
1 error in 0.05s
```

This failed as expected because the test module attempted to import the required
`notebooks/orders_agent_tools.py` boundary before it existed. No production
implementation had been written at this point.

### GREEN

Command:

```bash
pytest -q tests/test_orders_agent_tools.py
```

Output:

```text
...............                                                          [100%]
15 passed in 0.01s
```

The focused suite runs entirely with mocked HTTPX or `_get_json` boundaries; it
does not require network access.

Additional check:

```bash
python -m py_compile notebooks/orders_agent_tools.py
```

Result: passed.

## Self-review

- Confirmed the base URL, timeout, route paths, validation messages, and public
  function signatures match the task brief exactly.
- Confirmed the HTTP 500 translation exposes only the status code, never response
  body text.
- Confirmed malformed dates and order IDs reject before calling `_get_json`.
- Confirmed valid order summaries must be a list of dictionaries and order details
  must be a dictionary.
- Confirmed `git diff --check` passes.

## Concerns

None. The task intentionally uses strict payload-shape checks but does not impose
per-field schema validation, so the implementation preserves that specified scope.
