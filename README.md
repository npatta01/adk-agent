# Build, Trace, and Evaluate a Personalized Shopping Agent

The PyData Global 2026 workshop follows one shopping agent from Python tools to MCP, Skills, memory, and evaluation in Phoenix.

- [Run the workshop notebooks](conferences/pydata-global-2026/notebooks/README.md). Start with Notebook 0 in the prepared Hub. Notebooks 6 and 7 are optional extensions.
- [Open the workshop slides](https://npatta01.github.io/adk-agent/conferences/pydata-global-2026/slides/pydata-shopping-agent-preview.html#opening-title).
- [Read the product search Skill](conferences/pydata-global-2026/notebooks/assets/skills/product-research/SKILL.md). Notebook 3 loads this procedure with the MCP catalog tools.
- [Find the proposal, reading list, and past editions](conferences/pydata-global-2026/README.md).

## Run locally

Use Python 3.12 and install the [workshop requirements](workshop/requirements.txt) in your environment. Copy [.env.example](.env.example) to a local .env file and provide the OpenRouter and Phoenix settings. Open the PyData notebook folder in JupyterLab and run Notebook 0 to confirm catalog, model, and trace access.

Use synthetic requests. Phoenix records the prompts, tool calls, and results and the workshop viewer can read shared projects.

## Maintain the workshop

- [Notebook source and verification](conferences/pydata-global-2026/notebooks/NOTEBOOKS-HANDOFF.md)
- [Editable slides and build](conferences/pydata-global-2026/slides/README.md)
- [Ecommerce teaching API](services/ecommerce-demo-api/README.md)
- [Hub setup](infra/tljh-gcp/README.md) and [Phoenix setup](infra/tljh-gcp/phoenix/README.md)
- [Earlier workshop presentations](presentations/README.md)
