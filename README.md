# Build, Trace, and Evaluate a Personalized Shopping Agent

Build a Python agent that compares TVs and remembers a shopper’s milk preference. Follow its model and tool calls in Phoenix, then grade how well it handles sample shopping requests.

## Workshop materials

- [Open the slides](https://npatta01.github.io/adk-agent/conferences/pydata-global-2026/slides/pydata-shopping-agent-preview.html#opening-title).
- [Notebooks](https://npatta01.github.io/adk-agent/conferences/pydata-global-2026/notebooks/)

## Join the live workshop

[PyData Global 2026 tutorial](https://pretalx.com/pydata-global-2026/talk/3BCZT7/) · Thursday, December 10, 2026 · 1:45–3:15 p.m. ET

- [Open JupyterHub](https://search-workshop.np-training.dev/). Run **Notebook 0 · Setup** first to check your environment.
- If JupyterLab is already open, follow the [notebook sync and reset steps](presentations/pydata-global-2026/notebooks/README.md#sync-or-reset-workshop-notebooks).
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

For live model calls, copy `.env.example` to `.env` in the repository root and
set `OPENROUTER_API_KEY`.

### Choose your starting notebook

- **Start with Notebook 0** if you’re using Phoenix. Set `PHOENIX_BASE_URL` in
  `.env` and add `PHOENIX_API_KEY` if your server requires authentication.
  Notebook 0 checks the catalog, OpenRouter, and a recorded Phoenix trace.
  After it passes, continue to Notebook 1.
- **Start with Notebook 1** if you’re working locally without Phoenix. The
  model calls run live and show answers without trace links.

Notebook 5’s evaluation experiments also require Phoenix.

[See the catalog fixture and API](services/ecommerce-demo-api/README.md) · [Workshop outline and source](presentations/pydata-global-2026/) · [Earlier presentations](presentations/README.md)
