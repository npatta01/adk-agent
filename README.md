# AI Agents & Google ADK

This repository collects presentations, examples, and implementation work for understanding and building AI agents with Google ADK.

## Services

### Walmart teaching demo API

[Walmart demo service](services/walmart-demo-api/README.md) is a deployable Python API for teaching tool use with realistic ecommerce data. It includes:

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

The active workshop is one numbered path. Each notebook is complete, independently runnable, and committed with useful output plus offline Phoenix screenshots.

1. [ADK Fundamentals](notebooks/01_adk_fundamentals.ipynb) — build one small grounded agent and recognize the model → tool → model loop.
2. [Order Agent with Local Tools](notebooks/02_order_agent_local_tools.ipynb) — establish a clear Python-function baseline without MCP.
3. [Order Agent Optimizations](notebooks/03_order_agent_optimizations.ipynb) — run the same request through local tools, direct MCP, MCP Code, and an Order Skill; then compare real calls, tokens, and latency.
4. [Agent Design Architectures](notebooks/04_agent_design_architectures.ipynb) — compare one ecommerce agent with Skills against a parent with Order and Store specialist subagents.

The notebooks use short instructions, helpful emoji signposts, and small checkpoints. Setup details live in the focused [`workshop`](workshop/) package so the visible cells stay centered on ADK concepts. When useful, the notebooks render the real helper source with Rich rather than duplicating hidden snippets.

Start JupyterLab from the repository root so the small `workshop` helper package is importable. The notebooks intentionally omit path and package-install plumbing.

### Environment

Hosted JupyterLab uses Python `>=3.12,<3.13` and preinstalls [`notebooks/requirements.txt`](notebooks/requirements.txt). The notebooks never install packages into their kernels.

The workshop loader keeps existing kernel values and checks common `.env` locations, including the notebook/repository directories and `/etc/skel/.env` in the hosted work environment. A successful setup prints only:

```text
✅ Workshop ready · Gemini configured · Phoenix tracing enabled
```

All lesson data is synthetic, but Phoenix records prompts, tool arguments, tool results, and model output. Never enter personal or real customer data.

### Future material

Product-agent notebooks and Skills are preserved under [`future/product`](future/product/README.md). They are not required for the current workshop and will receive their own simplification pass before being taught. You are not missing an assignment by stopping after Notebook 04. ✅
