# Build, Trace, and Evaluate a Personalized Shopping Agent

Build a Python agent that compares TVs and remembers a shopper’s milk preference. Follow its model and tool calls in Phoenix, then grade how well it handles sample shopping requests.

## Workshop materials

- [Open the slides](https://npatta01.github.io/adk-agent/conferences/pydata-global-2026/slides/pydata-shopping-agent-preview.html#opening-title).
- [Notebooks](https://npatta01.github.io/adk-agent/conferences/pydata-global-2026/notebooks/)

## Join the live workshop

[PyData Global 2026 tutorial](https://pretalx.com/pydata-global-2026/talk/3BCZT7/) · Thursday, December 10, 2026 · 1:45–3:15 p.m. ET

- [Open JupyterHub](https://search-workshop.np-training.dev/). Run **Notebook 0 · Setup** first to check your environment.
- [Open Phoenix](https://phoenix.np-training.dev/login). Use the workshop sign-in instructions to view the traces and evaluation results.

Use sample shopping requests in the shared workshop. Traces record prompts and tool results.

<img src="presentations/pydata-global-2026/slides/sections/shared/assets/shopping-crew-associate-v4.png" alt="A fox shopper compares two TVs with a robot store associate." width="680">

## Run locally

From the checkout root, use [uv](https://docs.astral.sh/uv/) to try the saved workshop catalog. This checks a TV search and its product details with zero setup files or API keys.

```bash
uv run --python 3.12 workshop/local.py --check
```

Start JupyterLab with the same local REST and MCP catalog. Open the URL printed in the terminal.

```bash
uv run --python 3.12 workshop/local.py
```

For live model cells, copy `.env.example` to `.env`, set `OPENROUTER_API_KEY`, and start with Notebook 1. Phoenix tracing is off by default. To run Notebook 0’s trace check or Notebook 5’s saved evaluations, set `PHOENIX_BASE_URL` to your local or hosted Phoenix instance and add its API key if required, all in the same file.

[See the catalog fixture and API](services/ecommerce-demo-api/README.md) · [Workshop outline and source](presentations/pydata-global-2026/) · [Earlier presentations](presentations/README.md)
