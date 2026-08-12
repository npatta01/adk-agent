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

## Notebooks

### From a stateless LLM to a grounded ADK agent

[Notebook 1 — Langfuse](notebooks/01_adk_fundamentals.ipynb) is a beginner-friendly walkthrough of:

- independent LLM calls and explicitly resent history;
- an ADK conversation session;
- a generic catalog-search tool;
- automatic Langfuse tracing; and
- public trace screenshots embedded directly in the notebook.

[Notebook 1 — Phoenix companion](notebooks/01_adk_fundamentals_phoenix.ipynb) follows the same examples with native Gemini 3.1 Flash-Lite while exporting OpenTelemetry traces to Arize Phoenix project `npatta01`. It uses named parent spans for the three direct Gemini calls and automatic instrumentation for the Google ADK agent/tool flow.

To run it:

```bash
cp .env.example .env
```

The workshop helpers also load `notebooks/.env`, which is convenient when a
hosted JupyterLab session writes files beside the notebooks.

Fill the model and tracing credentials required by the notebook you choose:

- Langfuse notebook: `OPENROUTER_API_KEY`, `LANGFUSE_PUBLIC_KEY`, and `LANGFUSE_SECRET_KEY`
- Phoenix notebook: `GOOGLE_API_KEY` and `PHOENIX_API_KEY`

The Phoenix endpoint, Gemini model, and OpenRouter model have usable defaults in `.env.example`. In the Phoenix notebook, replace the marked placeholder cell with the setup cell from the internal wiki, then change `PHOENIX_PROJECT_NAME` to your name or another unique study-group project name. Do not save or share a notebook after pasting credentials. `.env` remains ignored by Git and must never be committed.

### Product shopping agent: function tools and Agent Skill

[Notebook 2 — ordinary function tools](notebooks/02_product_function_tools_phoenix.ipynb) builds a shopping agent with two directly registered ADK tools: product search and product details.

[Notebook 3 — self-contained Agent Skill](notebooks/03_product_agent_skill_phoenix.ipynb) runs the same prompts through the directory-backed [`product-shopping` skill](skills/product-shopping/SKILL.md). The skill packages its procedure and trusted product CLI together, so the Phoenix trace shows skill loading and script execution instead of direct product function tools.

Both notebooks reuse the Phoenix participant setup described above. Notebook 3 runs only the repository-owned skill script with ADK's local executor; do not use that executor for unknown or user-supplied skills.

### Orders agent and Phoenix workshop

[Notebook 4 — exercise](notebooks/04_orders_agent_exercise_phoenix.ipynb) is the learner copy for a 45-minute hands-on lesson. [Notebook 4 — solution](notebooks/04_orders_agent_solution_phoenix.ipynb) is the available answer key; learners can consult it at any point.

For the hosted workshop, JupyterHub runs Python 3.12 and preinstalls the versions in [`requirements.txt`](notebooks/requirements.txt). Any Python 3.12 patch release is supported; the repository does not pin 3.12.6 specifically. The environment also supplies `GOOGLE_API_KEY`, `PHOENIX_API_KEY`, `PHOENIX_COLLECTOR_ENDPOINT`, and `JUPYTERHUB_USER`. Instructors provide those values; learners do not need to edit or display them. Learners open the learner copy and run its hidden setup cell; their JupyterHub username becomes the Phoenix project name.

The hidden setup cell imports the prepared [`orders_workshop` package](notebooks/orders_workshop/), which owns tracing and the reusable traced-turn helper. Learners work directly with [`tools_weather.py`](notebooks/orders_workshop/tools_weather.py) and [`tools_order.py`](notebooks/orders_workshop/tools_order.py), rendered in the notebook as source files.

The lesson progresses from a complete fake-weather example to a one-tool order list and then a multi-tool order-details request. After each run, answer the numbered concept-check questions while using Phoenix to inspect the actual model calls, tool calls, arguments, and token totals. Prompts, responses, tool arguments, and tool results are traced, so use only synthetic classroom data—never personal or customer data.

The closing preview connects this lesson to Skills, MCP, and subagents. Those patterns are introduced conceptually; this notebook does not run them.

### MCP, Skills, and subagents workshop sequel

[Notebook 05 — Instructor](notebooks/05_orders_mcp_skill_subagents_demo_phoenix.ipynb) is the complete live Order lesson. It consolidates the small Python MCP discovery, then runs one synthetic request through direct MCP tools, Order MCP Code, and the script-free [`order-support` Skill](skills/order-support/SKILL.md). The one collapsed setup cell uses the prepared [`mcp_workshop` helper package](notebooks/mcp_workshop/) so participants see the agent code without transport and tracing plumbing.

[Notebook 06 — Instructor](notebooks/06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb) runs one mixed Order + Store request two ways: one ecommerce agent with multiple Skills, then one parent with two single-turn ecommerce specialists. The paired Phoenix traces make shared context, delegation, model loops, and token usage concrete.

Skills and subagents are presented as two different context boundaries, not competing features with one universal winner.

[Notebook 07 — Learner](notebooks/07_product_mcp_skill_takehome_exercise_phoenix.ipynb) provides one fixed prompt and the two direct Product MCP tools. Learners write system instructions and Agent wiring for a direct Product agent, then complete the five procedure lines in the [`product-shopping-code` Skill scaffold](notebooks/product_takehome/product-shopping-code/SKILL.md) and build the Skill-backed version with the same prompt.

[Notebook 08 — After-session](notebooks/08_ecommerce_composition_takehome_exercise_phoenix.ipynb) asks learners to combine the provided Order capability with their Product work twice: one ecommerce agent with specialist subagents, and one ecommerce agent with multiple Skills. Both paths use the same mixed request and are compared in Phoenix.

Hosted JupyterLab uses Python `>=3.12,<3.13` and installs the complete dependency set from [`notebooks/requirements.txt`](notebooks/requirements.txt); distributed notebooks do not install packages into their kernels. These materials pin **ADK 2.6.3** with **MCP 1.29.0**. ADK 2.6.3 requires MCP below 2.0, so do not upgrade this workshop environment to MCP 2.0 independently. All lesson data is synthetic, but Phoenix records prompts, tool arguments, tool results, and model output; never enter personal or real customer data.
