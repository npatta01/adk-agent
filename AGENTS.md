# ADK Workshop Instructions

This repository teaches Python developers to build, trace, and evaluate a personalized shopping agent. Use clear, encouraging language and give learners a checkpoint they can verify.

## Repository layout

- [PyData workshop](presentations/pydata-global-2026/README.md) is the active course. Notebooks 0–5 are the guided workshop, and Notebooks 6–7 are optional labs.
- The [slides directory](presentations/pydata-global-2026/slides/README.md) contains editable chapter sources and the generated HTML deck. Follow the [slide instructions](presentations/pydata-global-2026/slides/AGENTS.md) for rebuilds, published routes, and slide anchors.
- [Intro Workshop 2026](presentations/intro-workshop-2026/README.md) contains the earlier standalone decks, original artwork, and the shopping agent demo. The PyData guide links earlier notebook editions.
- [`workshop/`](workshop/) contains shared Python helpers for environment loading, models, catalog tools, MCP, tracing, and evaluation.
- [Ecommerce teaching API](services/ecommerce-demo-api/README.md) owns the REST and MCP contracts and the recorded catalog responses used for local study.
- [`skills/`](skills/) contains the order-support and store-information Skills. The course uses a separate [product-research Skill](presentations/pydata-global-2026/notebooks/assets/skills/product-research/SKILL.md).
- [JupyterHub and Phoenix operations](infra/tljh-gcp/OPERATIONS.md) covers the hosted environment. The [Hub setup guide](infra/tljh-gcp/README.md#4-workshop-repository-and-packages) documents notebook sync and shared packages.

## Notebook source and teaching

- Edit [the notebook generator](presentations/pydata-global-2026/notebooks/build_notebooks.py) and regenerate the affected notebooks for changes to Notebooks 1–7. Check other lessons that use the same helper or teaching pattern.
- Notebook 0 and `notebook0_utils.py` form a separately verified pair. When changing them, verify the setup check again and update the [verification receipt](presentations/pydata-global-2026/notebooks/notebook0-verification.json) alongside the changed files.
- Give learners complete cells to run. Introduce the scenario and mechanism, run the example, inspect the result or trace, and end with a takeaway. Keep shopper prompts and system instructions distinct.
- Keep setup and connection plumbing in shared helpers. Show the code learners are there to understand, such as agent construction, Python tools, MCP calls and filters, Skill loading, or memory lookup.
- Use Rich or IPython helpers for readable prompts, source, results, and comparisons. Explain what to notice in a trace or screenshot and how it relates to the lesson.

## Runtime and evidence

- Use Python 3.12. The hosted Hub supplies dependencies and configuration. Keep installs out of attendee cells and preserve the shared environment loader, including its `/etc/skel/.env` fallback.
- Run hosted workshop exercises live. For self-study, use the [local launcher](README.md#run-locally) with the recorded catalog. Live model calls and Phoenix use the optional root `.env`.
- Use sample shopper requests and synthetic order data in shared traces and screenshots. Keep plaintext credentials in the environment and out of notebooks, outputs, and Git.
- Label live runs, historical captures, and constructed examples clearly. Link to the exact Phoenix trace when verified. Report model and tool calls, tokens, and latency from observed evidence, with the measurement scope.
- For comparisons, hold the shopper request, model, and base instructions steady. Explain what each design puts in model context and which trade-offs the results show.

## Verification

- For notebook edits, run the [source verifier](presentations/pydata-global-2026/notebooks/verify_notebooks.py) and [course contract checks](presentations/pydata-global-2026/notebooks/verify_contracts.py) with the [workshop dependencies](workshop/requirements-dev.txt). For live verification, run affected lessons in fresh kernels with the authorized services, check the outputs, and record the exact traces in the [notebook handoff](presentations/pydata-global-2026/verification/NOTEBOOKS-HANDOFF.md).
- Run the workshop tests from the repository root with `uv run --python 3.12 --with-requirements workshop/requirements-dev.txt python -m pytest -q tests`. For API changes, run `uv run pytest -q` from `services/ecommerce-demo-api/`.
- For slide changes, use the build and verification commands in the [slide README](presentations/pydata-global-2026/slides/README.md). Check the affected published links and notebook downloads when moving files or changing routes.

This repository is the source for the workshop. For an authorized Hub sync, include the notebooks, helper code, Skills, and required dependencies described in the Hub setup guide. Follow the operations runbook for authorized deployments and access changes.
