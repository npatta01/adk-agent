# Workshop Python helpers

This package supports the workshop notebooks and local self-study. Start with
the [notebook index](../presentations/pydata-global-2026/notebooks/README.md) or
the [local setup guide](../README.md#run-locally).

| File | What it does |
| --- | --- |
| `local.py` | Starts the fixture catalog, Phoenix, and JupyterLab on loopback. Use `--check` to verify search and details. |
| `environment.py` | Finds workshop settings on the Hub or on your computer. |
| `models.py` | Builds the OpenRouter model adapter. |
| `runtime.py` | Starts ADK sessions, runs agent turns, and configures Phoenix tracing. |
| `catalog.py` | Calls product search and details over REST. It also provides the CLI used by the script-backed Skill. |
| `tools.py` | Defines the order lookup, order history, and store-hours Python tools. |
| `mcp.py` | Connects ADK to the demo service's MCP endpoints and closes the connections. |
| `display.py` | Shows source code, Skills, tool results, and comparisons in JupyterLab. |
| `evaluation.py` | Prepares case datasets and extracts evidence for the Phoenix evaluators. |
| `__init__.py` | Exposes common helpers and Skill paths for notebooks that import from `workshop`. |

`requirements.txt` pins the notebook environment. `requirements-dev.txt` adds
the packages for running tests and notebook checks.

Helpers specific to the PyData lessons, including the shopping agent and product
cards, live beside the notebooks. [PyData helpers](../presentations/pydata-global-2026/notebooks/pydata_course)
