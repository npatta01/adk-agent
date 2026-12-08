# AI Agents & Google ADK

This repository collects presentations, examples, and implementation work for understanding and building AI agents with Google ADK.

## Services

### Ecommerce teaching demo API

[Ecommerce demo service](services/ecommerce-demo-api/README.md) is a deployable Python API for teaching tool use with realistic ecommerce data. It includes:

- clean product search and product-detail REST endpoints backed by Bright Data;
- permanent Firestore caching and an atomic lifetime provider-call quota;
- four deterministic fake-order fixtures linked to real Walmart product IDs;
- a packaged animal-facts dataset exposed through REST and MCP;
- interactive OpenAPI/Swagger documentation; and
- five operations exposed as MCP tools: product search and detail, order listing
  and detail, and a random animal fact.

The service directory contains its source, tests, Docker packaging, safe environment templates, Cloud Run deployment guide, architecture notes, and example REST/MCP calls. Local credentials and deployment secrets are intentionally excluded.

## Presentations

### Agent foundations

An accessible 43-slide introduction to language models, context, tools, agent loops, skills, sub-agents, and Google ADK.

- [Editable presentation project](presentations/agent-foundations/README.md)
- [Standalone HTML deck](presentations/agent-foundations/agent-foundations.html)

The standalone deck is one self-contained HTML file. Download it and open it directly in a modern browser; no server or dependency installation is required.

### Animal Orders exercise intro

An accessible eight-slide cartoon kickoff for the orders-agent exercise. Animal shoppers ask a weather-only shopping agent about missing orders, one ADK engineer adds `list_orders` and `get_order`, and the upgraded agent resolves the queue.

- [Editable presentation project](presentations/orders-agent-intro/README.md)
- [Standalone HTML deck](presentations/orders-agent-intro/orders-agent-intro.html)

The standalone deck is self-contained and works offline in a modern browser.

### MCP, Skills, and subagents intro

A gentle fifteen-slide bridge from the familiar agent runtime into MCP, Skills, and specialist subagents. Present it before the completed Notebook 05 demonstration so the conceptual story stays visible outside the notebook.

- [Editable presentation project](presentations/mcp-skills-subagents-intro/README.md)
- [Standalone HTML deck](presentations/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html)

### Sparky shopping-assistant demo

The original executed notebook presented at work, demonstrating a production-shaped Google ADK shopping assistant with Skills, specialist sub-agents, live product tools, and Phoenix traces.

- [Presentation notebook](presentations/sparky-demo/sparky_demo.ipynb)

The notebook is preserved as a presentation artifact. Re-executing it requires the original Sparky support files, referenced images, credentials, and services, which are not included in this repository. Recorded private-network Phoenix links are archival.

## Notebooks

### PyData Global 2026 · Personalized shopping agent

Start with [Notebook 0 · Check your setup](conferences/pydata-global-2026/notebooks/00_setup.ipynb) in the workshop Hub. The [PyData notebooks](conferences/pydata-global-2026/notebooks/) run live and cover LLM calls, Python tools, MCP and Skills, shopper memory, and Phoenix evaluation.

### ADK and orders workshop

Each notebook is independently runnable and includes saved output and Phoenix screenshots.

1. [ADK Fundamentals](notebooks/01_adk_fundamentals.ipynb) — build one small grounded agent and recognize the model → tool → model loop.
2. [Order Agent with Local Tools](notebooks/02_order_agent_local_tools.ipynb) — establish a clear Python-function baseline without MCP.
3. [Order Agent Optimizations](notebooks/03_order_agent_optimizations.ipynb) — run the same request through local tools, direct MCP, MCP Code, and an Order Skill; then compare real calls, tokens, and latency.
4. [Agent Design Architectures](notebooks/04_agent_design_architectures.ipynb) — compare one ecommerce agent with Skills against a parent with Order and Store specialist subagents.

The notebooks use short instructions, helpful emoji signposts, and small checkpoints. Setup details live in the focused [`workshop`](workshop/) package so the visible cells stay centered on ADK concepts. When useful, the notebooks render the real helper source with Rich rather than duplicating hidden snippets.

Start JupyterLab from the repository root. The setup cell uses the small notebook bootstrap helper to import `workshop`; learners do not edit paths or install packages inside notebook cells.

### Environment

Hosted JupyterLab uses Python `>=3.12,<3.13` and preinstalls [`notebooks/requirements.txt`](notebooks/requirements.txt). The notebooks never install packages into their kernels.

The active notebooks use ADK's LiteLLM connector through **OpenRouter**. Set `OPENROUTER_API_KEY` and optionally `OPENROUTER_MODEL` (default: `google/gemini-3.1-flash-lite`). Workshop setup loads the environment before constructing the model, and all agents use `workshop.model`.

Set `ORDER_API_BASE_URL` to the teaching API used for your workshop. The REST tools and MCP helpers share this base URL; `MCP_ENDPOINT` and `MCP_CODE_ENDPOINT` can override the MCP URLs separately. The public teaching API uses the generic service name `ecommerce-demo-api` at <https://ecommerce-demo-api-222609509207.us-east1.run.app>; its [interactive API docs](https://ecommerce-demo-api-222609509207.us-east1.run.app/docs) are available at `/docs`; see the [deployment record](services/ecommerce-demo-api/DEPLOYMENT-2026-11-29.md) for verification. The earlier November 29 notebook validation used the repository's API locally with synthetic orders and an in-memory store.

Phoenix captures the agent, tool, and model spans through the ADK instrumentor. The current instrumentor already traces LiteLLM-backed requests; a second LiteLLM instrumentor would duplicate model spans and token totals. The workshop viewer is [Phoenix](https://phoenix.np-training.dev), hosted separately from TLJH with HTTPS and a shared viewer login supplied by the instructor. There is no attendee signup. Each Hub username names its tracing project; the shared viewer can read all workshop projects, so use only synthetic examples.

Set `PHOENIX_API_KEY` to the dedicated workshop **MEMBER writer key**, never the viewer password or an administrator credential. The defaults in [`.env.example`](.env.example) use `PHOENIX_BASE_URL=https://phoenix.np-training.dev`, collector `/v1/traces`, and the same base URL for the UI. Explicit `PHOENIX_COLLECTOR_ENDPOINT` and `PHOENIX_UI_URL` overrides still support a separate local server. The former Phoenix Cloud endpoint is no longer the workshop default. See the [operator setup and rollout guide](infra/tljh-gcp/phoenix/README.md) for SOPS-based configuration and compatible Client/Evals packages.

Saved notebook outputs and attached screenshots keep their original run provenance. Changing the endpoint does not recreate or transfer those historical traces; newly executed cells link to the new service.

The workshop loader keeps existing kernel values and checks common `.env` locations, including the notebook/repository directories and `/etc/skel/.env` in the hosted work environment. A successful setup prints only:

```text
✅ Workshop ready · OpenRouter configured · Phoenix tracing enabled
```

All lesson data is synthetic, but Phoenix records prompts, tool arguments, tool results, and model output. Never enter personal or real customer data.

### Execute the ADK and orders notebooks

Install [`notebooks/requirements-dev.txt`](notebooks/requirements-dev.txt) in a Python 3.12 environment with a matching Jupyter kernel. With the teaching API and Phoenix running, execute the notebooks from the repository root:

```bash
sops exec-env .env.workshop.enc.yaml 'python scripts/execute_workshop_notebooks.py --report /tmp/workshop-execution.json'
```

The script uses a fresh kernel per notebook, saves successful outputs back to the active files, checks that live model/tool/token/trace results exist, and refuses to save output containing the loaded credentials. Set the endpoint variables in the parent environment before running; pass `--kernel NAME` if the environment uses a named kernel.

### Future material

Product-agent examples and take-home material are available under [`future/product`](future/product/README.md).
