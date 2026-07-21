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

Fill the model and tracing credentials required by the notebook you choose:

- Langfuse notebook: `OPENROUTER_API_KEY`, `LANGFUSE_PUBLIC_KEY`, and `LANGFUSE_SECRET_KEY`
- Phoenix notebook: `GOOGLE_API_KEY` and `PHOENIX_API_KEY`

The Phoenix endpoint, Gemini model, and OpenRouter model have usable defaults in `.env.example`. In the Phoenix notebook, replace the marked placeholder cell with the setup cell from the internal wiki, then change `PHOENIX_PROJECT_NAME` to your name or another unique study-group project name. Do not save or share a notebook after pasting credentials. `.env` remains ignored by Git and must never be committed.
