# Build, Trace, and Evaluate a Personalized Shopping Agent

Build a Python agent that compares TVs and remembers a shopper’s milk preference. Follow its model and tool calls in Phoenix, then grade how well it handles sample shopping requests.

## Workshop materials

- [Run the workshop locally](#run-locally).
- [Open the slides](https://npatta01.github.io/adk-agent/presentations/pydata-global-2026/slides/pydata-shopping-agent.html#opening-title).
- [Notebook guide](presentations/pydata-global-2026/notebooks/README.md)
- [Browse saved Phoenix traces inside the notebooks](presentations/pydata-global-2026/notebooks/README.md#present-from-saved-traces).

<img src="presentations/pydata-global-2026/slides/sections/shared/assets/shopping-crew-associate-v4.png" alt="A fox shopper compares two TVs with a robot store associate." width="680">

## Run locally

Use the full course folder so Jupyter can find the helpers, Skills, and catalog data beside the notebooks. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and open a terminal in the folder containing this README. The launcher selects Python 3.12.

1. Check the local catalog. The first run downloads Python packages. A successful check prints a TV search result and its product details.

   ```bash
   uv run --python 3.12 workshop/local.py --check
   ```

2. Copy `.env.example` to `.env.local` in this folder and set `OPENROUTER_API_KEY` to your own key. The live exercises send their prompts and tool results to OpenRouter and use your account’s credits. Use the sample shopper and order data.

3. Start the course and open the JupyterLab URL printed in your terminal.

   ```bash
   uv run --python 3.12 workshop/local.py
   ```

4. Open **00_setup.ipynb**. If JupyterLab asks for a kernel, select **Python 3 (ipykernel)**. Choose **Run → Run All Cells**. You should see a TV listing, an agent reply, and a link to that run in your local Phoenix. Continue through **01–05**. Try **05b** for an interactive shopping chat or **05c** for the order, avocado, and taco scenarios. **06–07** are optional labs.

The notebooks include screenshots and saved outputs from the workshop. Use the trace links printed by your new run to inspect it in local Phoenix.

Keep the terminal open while you work. Press Ctrl+C there to stop JupyterLab, Phoenix, and the catalog. Your traces and evaluation grades stay in `.local/phoenix/` inside this course folder. Product search, order lookup, and both MCP tool endpoints use the bundled catalog. The TV and milk listings are saved workshop responses. The avocado, tortilla, and black bean listings use sample prices for the capstone. Try changing a prompt and inspect the tool arguments in Phoenix to see how the agent searched. An unrelated product can return an empty list.

[Notebook guide](presentations/pydata-global-2026/notebooks/README.md) · [Catalog fixture and API](services/ecommerce-demo-api/README.md) · [PyData Global 2026 tutorial](https://pretalx.com/pydata-global-2026/talk/3BCZT7/)
