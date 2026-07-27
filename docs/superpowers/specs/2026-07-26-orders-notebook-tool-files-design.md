# Orders notebook tool-file design

## Objective

Make the Orders workshop notebook easier to teach by showing learners the actual tool files and keeping workshop plumbing out of the visible learning path.

## Design

- Add `notebooks/tools_weather.py` containing the deterministic weather fixture and `get_weather` tool.
- Add `notebooks/tools_order.py` containing the Orders API wrapper, `healthcheck`, `list_orders`, and `get_order`.
- Keep `notebooks/orders_agent_tools.py` as a compatibility shim that re-exports the order module for existing callers.
- In the notebook, use `IPython.display.Code(filename=..., language="python")` to render each file. This removes `inspect.getsource` and the Rich dependency from the lesson.
- The learner defines the Agent, then runs a single visible `InMemoryRunner` construction cell. No learner-facing validation code checks markers or tool names.
- The hidden setup cell imports the tool functions from `tools_order` and the weather example imports `get_weather` from `tools_weather`.

## Verification

- Notebook tests assert both tool files exist, imports use the new module names, rendered cells use IPython `Code`, and no Rich/source-inspection code remains.
- The generated exercise and solution notebooks remain structurally paired except for the learner/solution Agent cell.
- Run the focused notebook test suite and lint the changed Python files.
