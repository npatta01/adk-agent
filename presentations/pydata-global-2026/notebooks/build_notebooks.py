"""Build the PyData Global attendee notebooks from readable cell sources.

Run from the repository root or this directory with a Python environment that
contains ``nbformat``. Use ``verify_notebooks.py`` to check the attendee notebooks.
"""

from __future__ import annotations

import argparse
from base64 import b64encode
from pathlib import Path
from textwrap import wrap

import nbformat as nbf


HERE = Path(__file__).resolve().parent


def md(text: str) -> nbf.NotebookNode:
    return nbf.v4.new_markdown_cell(text.strip())


def with_images(source: str, *filenames: str) -> nbf.NotebookNode:
    mime_types = {
        ".jpg": "image/jpeg",
        ".png": "image/png",
        ".svg": "image/svg+xml",
    }
    attachments = {}
    for filename in filenames:
        path = HERE / "assets" / filename
        attachments[path.name] = {
            mime_types[path.suffix]: b64encode(path.read_bytes()).decode("ascii"),
        }
    return nbf.v4.new_markdown_cell(source.strip(), attachments=attachments)


def code(text: str) -> nbf.NotebookNode:
    return nbf.v4.new_code_cell(text.strip())


BOOTSTRAP = r'''
from pathlib import Path
import sys


def _repo_root():
    for candidate in (Path.cwd(), *Path.cwd().parents):
        if (candidate / "presentations" / "pydata-global-2026" / "notebooks").is_dir():
            return candidate
        if candidate.name == "notebooks" and (candidate / "pydata_course").is_dir():
            return candidate.parent.parent.parent
    raise RuntimeError("Start Jupyter from the repository or attendee-notebooks directory.")


REPOSITORY_ROOT = _repo_root()
NOTEBOOKS_DIR = REPOSITORY_ROOT / "presentations" / "pydata-global-2026" / "notebooks"
for import_root in (REPOSITORY_ROOT, NOTEBOOKS_DIR):
    if str(import_root) not in sys.path:
        sys.path.insert(0, str(import_root))
'''


def notebook_01() -> nbf.NotebookNode:
    assets = HERE / "assets"
    initial_trace_image = assets / "01-phoenix-initial-request-messages-20261206.jpg"
    initial_usage_image = assets / "01-phoenix-initial-request-usage-20261206.jpg"
    cells = [
        md("""# Notebook 1 · Direct LLM calls and context

<img src="../slides/sections/part1/assets/fox-tv-request-v1.png" width="340" alt="A fox shopper asks a teal robot about a TV.">

A shopper asks, “What does 4K mean?” Then comes “How does that compare with 1080p?” Try the follow-up twice and see what the model has to go on.

Complete Notebook 0 first if you’re on the workshop Hub or have configured
Phoenix locally. For local self-study without Phoenix, set `OPENROUTER_API_KEY`,
launch JupyterLab with the local launcher, and start here.

Run the cells in order for live answers. When tracing is off, use the saved
screenshots to see what the Phoenix traces look like.
[Local setup](../../../README.md#run-locally)

## What you’ll learn

- Send a system instruction and a question through LiteLLM.
- Carry a conversation forward by sending the earlier messages.
- Open a Phoenix trace to see what went into a call.

## Contents

1. [Load the workshop settings](#load-workshop)
2. [Send an initial request](#initial-request)
3. [Send a follow-up without history](#follow-up-without-history)
4. [Send a follow-up with history](#follow-up-with-history)
5. [Compare the two follow-ups](#compare-follow-ups)
6. [What we did](#what-we-did)"""),
        md("""<a id="load-workshop"></a>

## Load the workshop settings

Load your OpenRouter model settings. If tracing is enabled, the output names
the Phoenix project that will receive your traces. On the Hub, the project
uses your workshop username."""),
        code(r'''
from pydata_course.live import load_workshop_settings

runtime, model_options = load_workshop_settings()
'''),
        md("""> **Takeaway**
>
> The setup cell confirms that OpenRouter is configured and shows whether Phoenix tracing is enabled."""),
        md("""<a id="initial-request"></a>

## Send an initial request

Ask “What does 4K mean?” The system message tells the model to act as a shopping assistant. LiteLLM’s `completion()` sends both messages. When tracing is enabled, the `with` block records the call in Phoenix."""),
        code(r'''
from litellm import completion
from pydata_course.live import show_direct_model_result, trace_litellm_call

system_message = {"role": "system", "content": "You are a helpful ecommerce assistant."}
first_messages = [
    system_message,
    {"role": "user", "content": "What does 4K mean?"},
]

with trace_litellm_call(
    runtime,
    first_messages,
    trace_name="pydata-01-llm-turn-1",
) as record:
    first_response = completion(
        model=runtime.model.model,
        messages=first_messages,
        **model_options,
    )
    first = record(first_response)

show_direct_model_result(first, "Open the initial request in Phoenix")
'''),
        md("""> **Takeaway**
>
> Open the trace under the answer. In **Input**, you can see the instruction and the question we sent."""),
        nbf.v4.new_markdown_cell(
            """### The initial request in Phoenix

In the December 6, 2026 Hub rehearsal, the first call used **25 input tokens** and **115 output tokens**. Phoenix estimated **$0.0002** for the call. [Open the rehearsal trace](https://phoenix.np-training.dev/redirects/traces/4d4e056ff9c666293647c5882008040b)

![Phoenix Messages view showing the system instruction, the question about 4K, and the model’s answer.](attachment:01-phoenix-initial-request-messages-20261206.jpg)

The **Tokens and cost** popover shows the input and output breakdown.

![Phoenix shows 25 input tokens, 115 output tokens, and an estimated total cost of $0.0002.](attachment:01-phoenix-initial-request-usage-20261206.jpg)""",
            attachments={
                image.name: {"image/jpeg": b64encode(image.read_bytes()).decode("ascii")}
                for image in (initial_trace_image, initial_usage_image)
            },
        ),
        md("""<a id="follow-up-without-history"></a>

## Send a follow-up without history

Now ask “How does that compare with 1080p?” Send just that question with the same system instruction."""),
        code(r'''
followup = {"role": "user", "content": "How does that compare with 1080p?"}
followup_messages = [system_message, followup]

with trace_litellm_call(
    runtime,
    followup_messages,
    trace_name="pydata-01-llm-turn-2-without-history",
) as record:
    response = completion(
        model=runtime.model.model,
        messages=followup_messages,
        **model_options,
    )
    without_history = record(response)

show_direct_model_result(without_history, "Open the follow-up without history in Phoenix")
'''),
        with_images(
            """### What did “that” refer to?

In this December 12 rehearsal, **Input → Messages** contains the system instruction and one user message. The shopper asks “How does that compare with 1080p?” The earlier question about 4K is missing. The reply opens by asking which resolution or product the shopper meant.

![Phoenix shows a single user question about 1080p and the model asking what it should compare.](attachment:01-phoenix-without-history.png)""",
            "01-phoenix-without-history.png",
        ),
        md("""> **Takeaway**
>
> The model has to make sense of “that” from this question alone. It might guess 4K or ask what you meant."""),
        md("""<a id="follow-up-with-history"></a>

## Send a follow-up with history

Start with the first request. Append the model’s reply and then the same follow-up. Send the full list again."""),
        code(r'''
first_answer = first_response.choices[0].message.content or ""
conversation = first_messages.copy()
conversation.append({"role": "assistant", "content": first_answer})
conversation.append(followup)

with trace_litellm_call(
    runtime,
    conversation,
    trace_name="pydata-01-llm-turn-2-with-history",
) as record:
    response = completion(
        model=runtime.model.model,
        messages=conversation,
        **model_options,
    )
    with_history = record(response)

show_direct_model_result(with_history, "Open the follow-up with history in Phoenix")
'''),
        md("""> **Takeaway**
>
> The earlier question and reply give the model the context for “that.”"""),
        md("""<a id="compare-follow-ups"></a>

## Compare the two follow-ups

Open both follow-up links in Phoenix. Under **Input**, choose **Messages** to see each message and its role. Both requests start with the same system message. Choose **Raw** to see the exact message list as JSON.

| Call | Messages after the system message |
| --- | --- |
| Follow-up without history | The follow-up question |
| Follow-up with history | The first question, the model’s reply, and the follow-up question |

Both answers might mention 4K. The traces show what each request actually included. If you see input token counts under the answers, compare them to see how many tokens the history adds.

> **Takeaway**
>
> Each model call starts fresh. Our code keeps the conversation and chooses which messages to send. That’s what *stateless* means here."""),
        with_images(
            """### What changed when we sent the history?

In the December 12 rehearsal, **Input → Messages** shows the first question about 4K, the assistant’s reply, and the same follow-up about 1080p. The answer now compares 4K with 1080p directly.

![Phoenix shows the original 4K question, the assistant’s reply, the 1080p follow-up, and the start of the comparison.](attachment:01-phoenix-with-history.png)

<details>
<summary>Compare the December 6 Hub rehearsal and token count</summary>

This is the **Messages** view for the follow-up with history from the December 6 Hub rehearsal. Look for the assistant’s earlier answer between the two user messages.

This call used **157 input tokens** and **241 output tokens**. Phoenix estimated **$0.0004** for the call. Open **Attributes** to see the model and why it stopped. [Open this trace in Phoenix](https://phoenix.np-training.dev/redirects/traces/89d7d222e82e51a284675842f7a47dfd)

![Phoenix Messages view showing the request settings, four input messages, and the assistant’s 4K and 1080p comparison.](attachment:01-phoenix-follow-up-with-history-metadata-messages-20261206.jpg)

</details>""",
            "01-phoenix-with-history.png",
            "01-phoenix-follow-up-with-history-metadata-messages-20261206.jpg",
        ),
        with_images(
            """### A question without history

In this earlier example, a shopper asks about their favorite milk. The input contains a system instruction and the shopper’s question. The model has no saved preference in its input, so it says it doesn’t know the favorite milk or its price.

![Phoenix overview showing a single model call, two input messages, and a reply that says the preference and price are unknown.](attachment:phoenix-stateless-overview.png)

<details>
<summary>Inspect the raw input and output</summary>

![Raw Phoenix input showing the system instruction and the shopper’s question about their favorite milk and its price.](attachment:phoenix-stateless-input.png)

![Raw Phoenix output with the model’s answer that it does not know the shopper’s favorite milk or its cost.](attachment:phoenix-stateless-output.png)

</details>""",
            "reference/phoenix-stateless-overview.png",
            "reference/phoenix-stateless-input.png",
            "reference/phoenix-stateless-output.png",
        ),
        md("""<a id="what-we-did"></a>

## What we did

- We sent a question and a system instruction in a direct model call.
- We tried the same follow-up on its own and with the earlier exchange.
- We checked both requests in Phoenix to see what the model received.

Next, we’ll use an ADK agent with Python tools to search for and compare TVs."""),
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


def notebook_02() -> nbf.NotebookNode:
    cells = [
        with_images(
            """# Notebook 2 · Python function tools

![An orange fox shopper asks a teal robot in a blue staff vest for help choosing a TV.](attachment:02-tv-shopper-illustration.png)

A shopper is looking for a 55-inch 4K TV under $400. “Can you find me two good options?”

Give the agent two catalog tools so it can search for TVs. Then ask it to compare the shortlist and recommend one.

Run the cells in order on the workshop Hub. Each request gives you a reply and a link to its Phoenix trace.

## What you’ll learn

- Give an ADK agent two Python functions as tools.
- Search for TVs and follow up in the same conversation.
- Trace the path from a search query to the two shortlisted products.

## Contents

1. [Load the workshop settings](#load-workshop)
2. [Meet the catalog tools](#tools)
3. [Build the agent](#agent)
4. [Find two TVs](#search)
5. [Compare those two](#compare)
6. [What we did](#recap)""",
            "02-tv-shopper-illustration.png",
        ),
        md("""<a id="load-workshop"></a>

## Load the workshop settings

Use the same model and Phoenix settings you checked in Notebook 0. Look for your Phoenix project in the output."""),
        code("""from pydata_course.live import (
    call_agent,
    load_workshop_settings,
    run_adk_turn_live,
    show_trace_link,
)

runtime, _ = load_workshop_settings("pydata-02-tv-agent")"""),
        with_images(
            """<a id="tools"></a>

## Meet the catalog tools

![The robot uses a magnifying glass to inspect a TV’s product record.](attachment:02-tv-tools-illustration.png)

The agent needs a way to find TVs and check their full records. `search_products` takes a text query and returns candidates with IDs. `get_product_details` takes one of those IDs.

Run this cell to see the two tools we’ll give the agent. The catalog client handles the connection to the workshop API. ADK sees the `query` or `product_id` argument for each tool. [Catalog source](../../../workshop/catalog.py)""",
            "02-tv-tools-illustration.png",
        ),
        code("""from pydata_course.live import load_catalog_tools
from workshop.display import source_text

catalog_tools = load_catalog_tools(timeout=660)
print(source_text(catalog_tools.search_products))
print(source_text(catalog_tools.get_product_details))"""),
        md("""<a id="agent"></a>

## Build the agent

Give ADK the model, the [shared shopping instruction](pydata_course/tv_shopping.py), and both tools. The runner handles the calls and holds onto the conversation."""),
        code("""from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner

from pydata_course.tv_shopping import TV_AGENT_INSTRUCTION, TV_SEARCH_PROMPT

shopping_agent = Agent(
    name="shopping_agent",
    model=runtime.model,
    instruction=TV_AGENT_INSTRUCTION,
    tools=[catalog_tools.search_products, catalog_tools.get_product_details],
)
# Reuse this runner and session ID for both the search and the comparison.
runner = InMemoryRunner(agent=shopping_agent)
session_id = "tv-shopping"
"""),
        md("""<a id="search"></a>

## Find two TVs

The shopper wants two strong options. Predict what the agent will send to the search tool, then run the request."""),
        code("""search_turn = await run_adk_turn_live(
    runtime,
    runner,
    TV_SEARCH_PROMPT,
    session_id=session_id,
    trace_name="pydata-02-tv-search",
)
print(search_turn["answer"])
show_trace_link(search_turn)"""),
        md("""### Read a raw search result

Take a product ID straight from the tool response already recorded in this turn. Each line shows the first result of one catalog search. Pick a result from the shopper’s shortlist in Phoenix and watch for that ID in the comparison call below."""),
        code("""for event in search_turn["events"]:
    for response in event.get_function_responses():
        if response.name != "search_products":
            continue
        products = (response.response or {}).get("products", [])
        if products:
            product = products[0]
            print({key: product.get(key) for key in ("product_id", "name")})"""),
        md("""> **What to notice**
>
> Open the Phoenix link under the reply. Follow the first `call_llm` span and then `execute_tool search_products`. Can you match each TV in the shortlist to a returned `product_id`?"""),
        with_images(
            """### The search in Phoenix

These screenshots follow one search from the December 6 Hub rehearsal.

**1. What the model receives.** In the first `call_llm` span, choose **Input → Tools**. Search requires a string called `query`. The details tool requires a string called `product_id`. [Open the model span](https://phoenix.np-training.dev/projects/UHJvamVjdDo3/traces/185fedaa763421f00765c05080720935?timeRangeKey=7d&selectedSpanNodeId=U3Bhbjo3NDg%3D)

![Phoenix tool definition for search_products, showing its description and required string argument query.](attachment:02-phoenix-search-definition.jpg)

![Phoenix tool definition for get_product_details, showing its description and required string argument product_id.](attachment:02-phoenix-details-definition.jpg)

**2. What the model requests.** In the same span, **Output → Messages** shows the `search_products` call and the query the model chose.

![Phoenix model output showing one search_products tool call and its 55-inch 4K TV query.](attachment:02-phoenix-model-tool-call.jpg)

**3. What the tool returns.** The matching call ID appears in **Output** on `execute_tool search_products`. This excerpt folds the first three records to show the shortlisted Samsung and its `product_id`, `18211860309`. [Open the tool span](https://phoenix.np-training.dev/projects/UHJvamVjdDo3/traces/185fedaa763421f00765c05080720935?timeRangeKey=7d&selectedSpanNodeId=U3Bhbjo3NDc%3D)

![Phoenix tool output showing the matching call ID, the search response, and Samsung product ID 18211860309.](attachment:02-phoenix-search-result.jpg)""",
            "02-phoenix-search-definition.jpg",
            "02-phoenix-details-definition.jpg",
            "02-phoenix-model-tool-call.jpg",
            "02-phoenix-search-result.jpg",
        ),
        md("""<a id="compare"></a>

## Compare those two

Keep the same runner and session ID so the agent knows which two TVs the shopper means."""),
        code("""await call_agent(
    runtime,
    runner,
    "How do those two compare? Which would you buy?",
    session_id=session_id,
)"""),
        md("""> **What to notice**
>
> Open the comparison trace under the reply. Match the two `get_product_details` calls to the shortlist, then check which details the model received."""),
        with_images(
            """### The comparison in Phoenix

**1. The shortlist the model received.** In the first `call_llm` span, open **Input → Messages**. The earlier reply lists the Samsung U8000H (`18211860309`) and the onn 55S4V1 (`16112057713`). Each ID appears at the end of its product link. [Open the first model span](https://phoenix.np-training.dev/projects/UHJvamVjdDo3/traces/a69e28f0e40046b6424beb725698be6e?timeRangeKey=7d&selectedSpanNodeId=U3Bhbjo3NTY%3D)

![Phoenix model input showing the previous shortlist with Samsung product ID 18211860309 and onn product ID 16112057713 at the ends of their product links.](attachment:02-phoenix-comparison-shortlist.jpg)

**2. The calls the model made.** In the same span, **Output → Messages** shows two `get_product_details` calls with those IDs.

![Phoenix model output showing two get_product_details calls with product IDs 18211860309 and 16112057713.](attachment:02-phoenix-comparison-calls.jpg)

**3. The records the model received.** Open the next `call_llm` span and expand both `tool: get_product_details` cards in **Input → Messages**. Match each result to its request by call ID. The excerpts show the start of each record, including price, stock, and seller. [Open the next model span](https://phoenix.np-training.dev/projects/UHJvamVjdDo3/traces/a69e28f0e40046b6424beb725698be6e?timeRangeKey=7d&selectedSpanNodeId=U3Bhbjo3NTc%3D)

![The next model input showing the Samsung detail result with its matching call ID, product ID 18211860309, price 298 USD, and in-stock status.](attachment:02-phoenix-comparison-samsung-result.jpg)

![The next model input showing the onn detail result with its matching call ID, product ID 16112057713, price 198 USD, and in-stock status.](attachment:02-phoenix-comparison-onn-result.jpg)

**4. The comparison and recommendation.** In the same span, open **Output → Messages** to read the model’s reply from this run.

![Final Phoenix model reply comparing the $298 Samsung and $198 onn. It recommends the Samsung for gaming and motion features or the onn for a tighter budget.](attachment:02-phoenix-final-answer.jpg)""",
            "02-phoenix-comparison-shortlist.jpg",
            "02-phoenix-comparison-calls.jpg",
            "02-phoenix-comparison-samsung-result.jpg",
            "02-phoenix-comparison-onn-result.jpg",
            "02-phoenix-final-answer.jpg",
        ),
        md("""> **Takeaway**
>
> In Notebook 1, we sent the earlier messages ourselves. Here, ADK keeps them in the runner under the session ID.
>
> To start a separate conversation, set `session_id` to a new value such as `"tv-shopping-2"` before running the search. Rerun **Build the agent** to start with a fresh runner."""),
        md("""<a id="recap"></a>

## What we did

- The agent searched our catalog and turned its results into a shortlist.
- It used the same conversation to look up both TVs and make a recommendation.
- We checked where the query, product IDs, and replies came from in Phoenix.

Next, keep the shopper’s request and give the agent its tools through MCP and a Skill in Notebook 3."""),
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


def notebook_03() -> nbf.NotebookNode:
    trace_assets = HERE / "assets"
    trace_images = (
        trace_assets / "03-phoenix-tv-skill-20261207.jpg",
        trace_assets / "03-phoenix-tv-search-20261207.jpg",
    )
    cells = [
        md("""# Notebook 3 · MCP tools and Skills

In Notebook 2, our shopping agent used Python functions to find and compare TVs. Now we’ll give it access to the same kind of catalog tools through MCP and add a reusable product-research Skill.

Run the cells in order in the workshop Hub to get your own answers and trace links.

## What you’ll learn

- Connect an agent to product tools provided by an MCP server.
- Compare Python and MCP traces for the same request.
- Give the agent a Skill with instructions for researching products.

## Contents

1. [Load the workshop settings](#settings)
2. [Connect to MCP tools](#mcp)
3. [Compare Python and MCP](#compare-paths)
4. [Add the product-research Skill](#skill)
5. [Find two TVs](#tv)
6. [Inspect the trace](#traces)
7. [What we did](#recap)"""),
        md("""<a id="settings"></a>
## Load the workshop settings

Load the model and tracing settings from Notebook 0. The output names your Phoenix project."""),
        code("""from pydata_course.live import load_workshop_settings

runtime, _ = load_workshop_settings("pydata-03-mcp-skills")"""),
        md("""<a id="mcp"></a>
## Connect to MCP tools

FastMCP uses the function signature to describe a tool’s inputs. Here, `@server.tool()` exposes a search function that takes one string, `query`, and calls the catalog service.

```python
from fastmcp import FastMCP

server = FastMCP("Product catalog")

@server.tool()
async def search_products(query: str) -> dict:
    "Search the catalog for matching products."
    return await products.search(query)
```

Run the next cell to discover the tools on the workshop server."""),
        code("""from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from workshop.mcp import _direct_endpoint

mcp_url = _direct_endpoint()
async with streamable_http_client(mcp_url) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        available = await session.list_tools()
        print("Available MCP tools:", [tool.name for tool in available.tools])"""),
        md("""> **What to notice**
>
> Find `search_products` and `product_details` in the output of `list_tools()`. This is tool discovery. We’ll make the catalog request below."""),
        md("""<a id="compare-paths"></a>
## Compare Python and MCP

Run [Notebook 2’s TV request](pydata_course/tv_shopping.py) in two fresh sessions. Both agents have the same model and instructions. One gets Python functions and the other gets MCP tools for the same catalog."""),
        code("""from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

from pydata_course.live import load_catalog_tools
from pydata_course.mcp_results import remove_duplicate_mcp_text
from pydata_course.tv_shopping import TV_AGENT_INSTRUCTION, TV_SEARCH_PROMPT
from workshop import run_agent, show_comparison

catalog = load_catalog_tools(timeout=660)

# Connect over HTTP and expose the same search and detail operations.
mcp_tools = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=mcp_url,
        sse_read_timeout=660,
    ),
    tool_filter=["search_products", "product_details"],
)
tools_by_path = {
    "Python": [catalog.search_products, catalog.get_product_details],
    "MCP": [mcp_tools],
}

print(TV_SEARCH_PROMPT)
tv_runs = {}
try:
    for path, tools in tools_by_path.items():
        print(f"\\n{path} tools")
        comparison_agent = Agent(
            name="shopping_agent",
            model=runtime.model,
            instruction=TV_AGENT_INSTRUCTION,
            tools=tools,
            after_tool_callback=remove_duplicate_mcp_text,
        )
        tv_runs[path] = await run_agent(
            comparison_agent,
            TV_SEARCH_PROMPT,
            trace_name=f"pydata-03-tv-{path.lower()}",
        )
finally:
    await mcp_tools.close()
"""),
        code("""show_comparison([
    {
        "Tool path": path,
        "Tools called": " → ".join(result.tool_names),
        "Total tokens": result.tokens if result.tokens is not None else "Unavailable",
        "Elapsed (s)": result.latency_seconds,
    }
    for path, result in tv_runs.items()
])"""),
        md("""> **What to notice**
>
> Open both Phoenix links and find the search query in each trace. In the MCP trace, look for `MCP send tools/call search_products` under the tool span. The timing includes the model and catalog calls and can vary between runs."""),
        with_images(
            """### Follow the same search through Python and MCP

In the December 12 rehearsal, both agents received “Show me two well-reviewed 55-inch 4K TVs under $400.” The Python agent called `search_products` with the size, resolution, budget, and review requirement. Its result puts `count` and `products` directly under `response`.

![Python search span showing the model’s query and a response containing nine catalog matches.](attachment:03-python-search.png)

On the MCP path, expand the search tool in the tree. Its child span records `tools/call`, the protocol request that sent the search to the catalog server.

![Selected MCP child span under search_products with method tools/call.](attachment:03-mcp-request.png)

Return to the parent tool span to read the query and the result. This agent put “well-reviewed” last. The server also returned nine matches, this time under `structuredContent`.

![MCP tool span showing the actual query, structuredContent, count of nine, and products.](attachment:03-mcp-search.png)""",
            "03-python-search.png",
            "03-mcp-request.png",
            "03-mcp-search.png",
        ),
        md("""### Matched run before removing duplicate results

Both agents looked up details for two TVs. The Python path searched twice and the MCP path searched once.

| Tool path | Searches | Detail calls | Total tokens | Elapsed | Trace |
| --- | ---: | ---: | ---: | ---: | --- |
| Python | 2 | 2 | 14,932 | 16.04 s | [Open the Python trace](https://phoenix.np-training.dev/redirects/traces/9599d49a666442adebed4a58793db917) |
| MCP | 1 | 2 | 21,743 | 6.82 s | [Open the MCP trace](https://phoenix.np-training.dev/redirects/traces/0f88f4f9c3e195cb2dd5051b2052d567) |

#### Why the token counts differ

Both paths offered two tools. Before any tool ran, the first model call used **181 input tokens with Python** and **322 with MCP**, whose tool definitions were longer. The earlier order workshop showed this effect with the same two tools in both paths. [Original order comparison](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/notebooks/03_order_agent_optimizations.ipynb)

The largest difference came from what went back into the model after the tools ran. In the MCP trace, each catalog result appears twice in the model input, as text and as structured JSON. Open **Input → Messages** in the final model call in each trace. It contains about **46 KB** of tool results on the MCP path and **25 KB** on the Python path. The final input token counts were **15,698** and **9,428**, respectively.

#### Send each result once

MCP servers can return both forms for compatibility with older clients. The workshop uses ADK 2.15.1, which forwards both fields to the model. The after-tool callback keeps the structured data our product cards and evaluator read and drops a text block only when it repeats that data. Errors and distinct content pass through. [Callback source](pydata_course/mcp_results.py) · [ADK PR #8550 proposes built-in handling](https://github.com/google/adk-python/pull/8550) · [MCP tool results](https://modelcontextprotocol.io/specification/2025-11-25/server/tools#structured-content)

Applying the callback to the same three reference results reduced the tool payload from about **46 KB to 22 KB**. A new live run of the TV request sent one copy of each result to the model and used **10,934 total tokens**. [Open the new MCP trace](https://phoenix.np-training.dev/redirects/traces/e55d5491aa8a6f711a43f2c96bd37fc1)"""),
        md("""<a id="skill"></a>
## Add the product-research Skill

A Skill is a reusable set of instructions. Read the procedure from the `SKILL.md` file we’ll load. It starts with a broad query, keeps the shopper’s constraints, and explains when to refine the search."""),
        code("""from pathlib import Path
from workshop import show_skill

skill_dir = Path("assets/skills/product-research")
show_skill(skill_dir / "SKILL.md")"""),
        md("""Give the agent the Skill. After the agent loads it, ADK offers the two MCP catalog tools and the local `present_search_results` tool.

The model gives `present_search_results` the product IDs to show, in order. This example uses IDs from the recorded TV search below.

```json
{"product_ids": ["533225197", "20258610909"]}
```

The tool looks up those IDs in the latest search so the cards use the catalog's prices and photos. The callback setup saves that search for the cards and trims repeated MCP text."""),
        code("""from uuid import uuid4

from google.adk.runners import InMemoryRunner
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from pydata_course.live import run_adk_turn_live
from pydata_course.ui_tools import (
    MCP_CARD_CALLBACKS,
    present_search_results,
    show_shopping_turn,
)

# Give the Skill the same MCP tools and the product-card tool.
product_skill = load_skill_from_dir(skill_dir)
shopping_tools = SkillToolset(
    skills=[product_skill],
    additional_tools=[mcp_tools, present_search_results],
)

agent = Agent(
    name="shopping_agent",
    model=runtime.model,
    instruction=(
        "Help the shopper research products. "
        "Use the presentation tool to show a shortlist when useful."
    ),
    tools=[shopping_tools],
    after_tool_callback=MCP_CARD_CALLBACKS,
)
runner = InMemoryRunner(agent=agent, app_name="pydata-tv-mcp-skill")"""),
        md("""> **Takeaway**
>
> MCP supplies the operations. The Skill gives the agent a procedure for using them."""),
        md("""<a id="tv"></a>
## Find two TVs

Start with Notebook 2’s TV search and ask the agent to fetch details for both matches before showing product cards."""),
        code("""tv_prompt = (
    "Find two highly rated 55-inch 4K TVs under $400. Show me the two strongest "
    "matches as product cards, prioritizing rating and number of reviews. "
    "Fetch details for both before showing them."
)
try:
    tv = await run_adk_turn_live(
        runtime,
        runner,
        tv_prompt,
        session_id=uuid4().hex,
        trace_name="pydata-03-tv-search",
    )
    show_shopping_turn(tv)
finally:
    # Close the MCP connection even if a request fails.
    await mcp_tools.close()"""),
        md("""> **What to notice**
>
> Look for `search_products` and `product_details` above the cards. The agent searches for matches, then uses the returned IDs to fetch details."""),
        md("""<a id="traces"></a>
## Inspect the trace

Open the Phoenix link under the cards and expand the agent. The tool spans show what the agent called. To see which tools the model was offered, open a `call_llm` span and look at its tool definitions.

- **Skill.** If you see `load_skill`, open it and check whether its input names `product-research`.
- **Search and details.** Open `search_products` to see the query and returned product IDs. Match those IDs to the inputs of `product_details`.
- **Cards.** If `present_search_results` appears, check which of those IDs the agent chose to display."""),
        nbf.v4.new_markdown_cell(
            """### A TV search in Phoenix

In the December 7, 2026 Hub run, the `load_skill` input names `product-research`. Farther down the tree, `MCP send tools/list` shows tool discovery and `MCP send tools/call search_products` shows the search request. The `product_details` spans show the subsequent lookups. [Open this trace in Phoenix](https://phoenix.np-training.dev/redirects/traces/1cc529b8fdb5f60c8d83e4b9571bcf26)

![Phoenix trace tree showing Skill loading, MCP tool discovery, a product search, two detail lookups, and the presentation tool. The selected load_skill input names product-research.](attachment:03-phoenix-tv-skill-20261207.jpg)

#### Tools offered after the Skill loads

Open the first `call_llm` span after `load_skill`. Under **Input**, select **Tools** to see what the model could call.

| MCP tool | Required input | Called in this run? |
| --- | --- | --- |
| `search_products` | `query` (string) | Yes |
| `product_details` | `product_id` (string) | Yes, once per TV |

The notebook’s local `present_search_results` tool was also available. The agent called it to display the two cards.

<details>
<summary>Recorded MCP input definitions</summary>

```json
[
  {
    "name": "search_products",
    "description": "Search for products first; retry with broader keywords if no matches appear.",
    "parameters_json_schema": {
      "properties": {
        "query": {
          "description": "Natural-language keywords describing products to find.",
          "title": "Query",
          "type": "string"
        }
      },
      "required": [
        "query"
      ],
      "type": "object",
      "title": "search_productsArguments"
    }
  },
  {
    "name": "product_details",
    "description": "Fetch full product details after search; search again if the item is not found.",
    "parameters_json_schema": {
      "properties": {
        "product_id": {
          "description": "Catalog product ID returned by search results.",
          "title": "Product Id",
          "type": "string"
        }
      },
      "required": [
        "product_id"
      ],
      "type": "object",
      "title": "product_detailsArguments"
    }
  }
]
```

</details>

Open `execute_tool search_products` to see the query the agent sent. The `present_search_results` call chose product IDs `533225197` and `20258610909` from that search. The agent fetched details for both IDs before displaying the cards.

![Phoenix search_products span showing the exact query sent to the MCP catalog.](attachment:03-phoenix-tv-search-20261207.jpg)""",
            attachments={
                image.name: {"image/jpeg": b64encode(image.read_bytes()).decode("ascii")}
                for image in trace_images
            },
            id="nb3-phoenix-tv-rehearsal",
        ),
        md("""<a id="recap"></a>
## What we did

- Discovered tools offered by the workshop MCP server and connected two to an agent.
- Compared the Python and MCP traces for the same TV request.
- Loaded a product-research Skill that guides the agent’s use of those tools.
- Followed the TV search, the detail lookups, and the call that displayed the two cards in Phoenix.

Next, we’ll explore how an agent can remember a shopper’s preference across fresh chats."""),
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


def notebook_04() -> nbf.NotebookNode:
    captures = HERE / "assets"
    trace_images = (
        "04-phoenix-empty-memory-20261207-0605.jpg",
        "04-phoenix-empty-search-20261207-0605.jpg",
        "04-phoenix-empty-cards-20261207-0605.jpg",
        "04-phoenix-saved-memory-20261207-0605.jpg",
        "04-phoenix-saved-search-20261207-0605.jpg",
        "04-phoenix-saved-cards-20261207-0605.jpg",
    )
    cells = [
        md("""# Notebook 4 · Memory

A shopper says, “I like Oatly oat-based milk.” On a later visit they ask for plant-based milk. The shopping agent can search the catalog and look up the shopper’s preference.

<img src="assets/04-memory-comparison.webp" width="700" alt="The fox asks for plant-based milk in both panels. The robot checks an empty memory box on the left and lifts a saved Oatly card on the right.">

Run Notebook 0 first, then run these cells in order on the workshop Hub. We’ll add memory to the shopping agent from Notebook 3.

## What you’ll learn

- Save a shopper’s preference in ADK’s in-memory service.
- Use the same request in two fresh chats and compare the catalog queries.
- Inspect the memory lookup in Phoenix."""),
        md("""## Load the workshop settings

Look for your Phoenix project in the setup output."""),
        code('''
from pydata_course.live import load_workshop_settings

runtime, _ = load_workshop_settings("pydata-04-milk-memory")
'''),
        md("""## Start with empty memory

Memory is shared by an app and a shopper across chats in this kernel. Stopping or restarting the kernel clears it. Running this cell creates a fresh store."""),
        code(r'''
from google.adk.memory import InMemoryMemoryService

APP_NAME = "shopping_assistant"
SHOPPER_ID = "shopper"
memory_query = "plant-based milk"
memory = InMemoryMemoryService()

before = await memory.search_memory(
    app_name=APP_NAME,
    user_id=SHOPPER_ID,
    query=memory_query,
)
print(f"Memory search for {memory_query!r} before the visit:", before.memories)
'''),
        md("""## Build the complete shopping agent

The [agent definition](pydata_course/shopping_agent.py) brings together the MCP catalog, product-research Skill, and product cards from Notebook 3. It adds ADK’s `load_memory` and the workshop’s [Orders API tool](../../../workshop/tools.py). Notebook 5 will evaluate this same agent."""),
        code(r'''
from pydata_course.shopping_agent import build_shopping_agent
from workshop import show_source

shopping_agent, catalog_tools = build_shopping_agent(runtime.model)
show_source(build_shopping_agent)
'''),
        md("""## Save the first visit

The runner connects the session service and memory store to the agent. After the conversation, add the session to memory. The shopper gives a lasting preference that can help with future visits."""),
        code(r'''
from uuid import uuid4

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

from pydata_course.live import call_agent, run_adk_turn_live

# The session service keeps a separate conversation for each visit.
sessions = InMemorySessionService()


# Give each runner the memory store we want it to use.
def runner_for(memory_store):
    return Runner(
        agent=shopping_agent,
        app_name=APP_NAME,
        session_service=sessions,
        memory_service=memory_store,
    )


# Start a visit where the shopper tells the agent their preference.
preference = "I like Oatly oat-based milk."
first_session_id = uuid4().hex
print("Shopper:", preference)
try:
    async with runner_for(memory) as runner:
        await call_agent(
            runtime,
            runner,
            preference,
            user_id=SHOPPER_ID,
            session_id=first_session_id,
            trace_name="pydata-04-first-visit",
        )
finally:
    await catalog_tools.close()

# Add the completed conversation to memory so a later visit can find it.
session = await sessions.get_session(
    app_name=APP_NAME,
    user_id=SHOPPER_ID,
    session_id=first_session_id,
)
await memory.add_session_to_memory(session)
print("First visit added to memory.")
'''),
        with_images(
            """### What did the first visit record?

The December 12 first-visit trace pairs the shopper’s exact preference with the agent’s acknowledgment. In the cell above, `add_session_to_memory` saves the completed conversation after this reply. On the return visit, look for the shopper’s own words.

![Phoenix first-visit input reads I like Oatly oat-based milk and the output acknowledges the preference.](attachment:04-first-visit.png)""",
            "04-first-visit.png",
        ),
        md("""## Look up the preference

Run the same search again. ADK’s in-memory service matches words in the saved conversation. Look for the shopper’s original sentence."""),
        code(r'''
after = await memory.search_memory(
    app_name=APP_NAME,
    user_id=SHOPPER_ID,
    query=memory_query,
)
print(f"Memory search for {memory_query!r}:")
for entry in after.memories:
    print(" ".join(part.text or "" for part in entry.content.parts))
'''),
        md("""## Compare two fresh chats

Send the same request to the same agent in two new sessions. The first uses an empty memory store. The second uses the store with the first visit. Compare the query above each set of cards."""),
        code(r'''
from pydata_course.ui_tools import show_shopping_turn

request = "Find plant-based milk."
print("Same prompt for both chats:", request)

# Keep the agent and prompt fixed. Each chat gets a new session and its own memory store.
visits = [
    ("Empty memory", InMemoryMemoryService()),
    ("Saved preference", memory),
]
try:
    for label, memory_store in visits:
        print(f"\n{label}")
        async with runner_for(memory_store) as runner:
            turn = await run_adk_turn_live(
                runtime,
                runner,
                request,
                user_id=SHOPPER_ID,
                session_id=uuid4().hex,
                trace_name="pydata-04-milk-search",
            )
        show_shopping_turn(turn)
finally:
    # Release the MCP connection so this cell can be rerun.
    await catalog_tools.close()
'''),
        with_images(
            """### Follow the preference into the catalog query

In the December 12 rehearsal, both new chats began with “Find plant-based milk.” With an empty memory store the search tool received the generic query below.

![Empty-memory chat search input with the query plant-based milk.](attachment:04-empty-query.png)

In the returning shopper’s chat, the `load_memory` output contains the original sentence. The role is `user`, which identifies who supplied the preference.

![Memory lookup output shows I like Oatly oat-based milk with the user role.](attachment:04-recalled-message.png)

The next catalog search keeps the shopper’s current request and adds the recalled brand. Compare its input with the first screenshot.

![The saved-memory chat sends Oatly plant-based milk to the catalog.](attachment:04-oatly-query.png)""",
            "04-empty-query.png",
            "04-recalled-message.png",
            "04-oatly-query.png",
        ),
        md("""## Inspect the traces

Open each Phoenix link and find `load_memory`. What did it return? Then open `search_products` and compare its query across the two chats."""),
        nbf.v4.new_markdown_cell(
            """### A comparison from a live run

Both chats asked “Find plant-based milk.” These traces show the memory lookup, search, and cards for each chat. In your run, the agent can also call `load_skill` to open the product-research instructions.

### Empty memory

`load_memory` returned an empty list. [Open this span in Phoenix](https://phoenix.np-training.dev/projects/UHJvamVjdDo3/traces/42b14b63b7c0bcfb3995afef35f97b0f?timeRangeKey=7d&selectedSpanNodeId=U3BhbjoxMTQx)

![Phoenix shows the empty memory response.](attachment:04-phoenix-empty-memory-20261207-0605.jpg)

`search_products` sent `plant-based milk` and returned 10 products. [Open this span in Phoenix](https://phoenix.np-training.dev/projects/UHJvamVjdDo3/traces/42b14b63b7c0bcfb3995afef35f97b0f?timeRangeKey=7d&selectedSpanNodeId=U3BhbjoxMTQz)

![Phoenix shows the plant-based milk catalog query and a count of 10.](attachment:04-phoenix-empty-search-20261207-0605.jpg)

`present_search_results` received the five card IDs in display order. [Open this span in Phoenix](https://phoenix.np-training.dev/projects/UHJvamVjdDo3/traces/42b14b63b7c0bcfb3995afef35f97b0f?timeRangeKey=7d&selectedSpanNodeId=U3BhbjoxMTQ1)

![Phoenix shows the five plant-based milk card IDs, starting with 20478769768.](attachment:04-phoenix-empty-cards-20261207-0605.jpg)

### Saved Oatly preference

`load_memory` returned “I like Oatly oat-based milk.” [Open this span in Phoenix](https://phoenix.np-training.dev/projects/UHJvamVjdDo3/traces/e6761d56dc2f34c4ec132249bc4d56ae?timeRangeKey=7d&selectedSpanNodeId=U3BhbjoxMTUw)

![Phoenix shows the retrieved Oatly preference.](attachment:04-phoenix-saved-memory-20261207-0605.jpg)

`search_products` sent `Oatly oat-based milk` and returned 10 products. [Open this span in Phoenix](https://phoenix.np-training.dev/projects/UHJvamVjdDo3/traces/e6761d56dc2f34c4ec132249bc4d56ae?timeRangeKey=7d&selectedSpanNodeId=U3BhbjoxMTUy)

![Phoenix shows the Oatly oat-based milk catalog query and a count of 10.](attachment:04-phoenix-saved-search-20261207-0605.jpg)

`present_search_results` received the five card IDs in display order. [Open this span in Phoenix](https://phoenix.np-training.dev/projects/UHJvamVjdDo3/traces/e6761d56dc2f34c4ec132249bc4d56ae?timeRangeKey=7d&selectedSpanNodeId=U3BhbjoxMTU0)

![Phoenix shows the five Oatly card IDs, starting with 746999027.](attachment:04-phoenix-saved-cards-20261207-0605.jpg)""",
            attachments={
                name: {"image/jpeg": b64encode((captures / name).read_bytes()).decode("ascii")}
                for name in trace_images
            },
        ),
        md("""## Memory in production

ADK keeps this notebook’s memory in the kernel. A production app can save useful facts under the shopper’s ID so they are available on a later visit.

- <img src="../slides/sections/part3/assets/mem0.svg" alt="Mem0" width="62" style="vertical-align:middle; margin-right:0.25em;"> extracts facts from messages and retrieves relevant memories for a shopper. An adapter connects it to ADK. [Mem0’s ADK guide](https://docs.mem0.ai/integrations/google-ai-adk)
- <img src="../slides/sections/part3/assets/vertex-ai-mark.png" alt="" width="21" style="vertical-align:middle; margin-right:0.25em;"> **Google Cloud Memory Bank** can extract and consolidate facts from sessions in a managed store. In ADK, give the runner a `VertexAiMemoryBankService`. [Memory Bank quickstart](https://docs.cloud.google.com/gemini-enterprise-agent-platform/scale/memory-bank/adk-quickstart)
- **Structured profiles** store known preferences as fields you can read and update directly. A database record for our shopper could look like this.

```json
{
  "shopper_id": "shopper",
  "category": "plant-based milk",
  "preferred_brand": "Oatly"
}
```

Keep a request for two cartons today in the current chat. If the shopper changes their preferred brand, update the saved field."""),
        md("""## What we did

We saved the first visit, opened two fresh chats, and followed the memory lookup into the catalog search. A fresh session starts its own conversation. ADK memory can supply a preference from an earlier visit.

Next, we’ll evaluate this shopping agent in Notebook 5."""),
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


def notebook_05() -> nbf.NotebookNode:
    from hashlib import sha256
    from json import loads

    sections = [
        ("intro", md(r'''
# Notebook 5 · Evaluate an agent

<img src="../slides/sections/part4/assets/agent-judge-natural-arms-v3.png" width="700" alt="The shopping agent presents two TVs while a robot judge checks its work against a checklist.">

Run Notebook 0 first, then run these cells in order on the workshop Hub. Phoenix saves grades for TV research, order lookup, a returning shopper, and two requests outside the store’s scope.

## What you’ll learn

- Read the prompts and expected behavior in an evaluation dataset.
- Run one agent on several cases and grade its answers and tool calls.
- Check that the agent uses a preference from an earlier chat.
- Check how an agent handles requests outside its role.
- Open a Phoenix experiment and connect a grade to the agent’s trace.
''')),
        ("setup-intro", md(r'''
## Load the workshop settings

Use the same model and Phoenix settings as the earlier notebooks.
''')),
        ("setup", code(r'''
import os
from uuid import uuid4

from IPython.display import Markdown, display
from phoenix.client import AsyncClient

from pydata_course.live import load_workshop_settings

runtime, _ = load_workshop_settings("pydata-05-evaluate")
if runtime.phoenix_url is None:
    raise RuntimeError("Set PHOENIX_BASE_URL in .env to run the Phoenix experiments.")
phoenix_base_url = os.getenv("PHOENIX_BASE_URL") or runtime.phoenix_url
client = AsyncClient(base_url=phoenix_base_url)
''')),
        ("cases-intro", md(r'''
## Inspect the shopping cases

Read the shopper requests, expected tools, and reference answers. The TV case uses two prompts in one session. The order cases look up a shipped order and a missing order against the workshop API. The [case file](assets/05_evaluation_cases.json) supplies the shared Phoenix dataset.
''')),
        ("show-cases", code(r'''
from workshop.evaluation import get_or_create_case_dataset, show_cases
from workshop.runtime import REPOSITORY_ROOT

case_dir = REPOSITORY_ROOT / "presentations/pydata-global-2026/notebooks/assets"


async def load_cases(filename):
    return await get_or_create_case_dataset(
        client,
        case_dir / filename,
        base_url=phoenix_base_url,
        name_prefix="pydata-notebook-05",
    )


dataset = await load_cases("05_evaluation_cases.json")
show_cases(dataset)
''')),
        ("agents-intro", md(r'''
## Load the complete shopping agent

Use the [same agent definition](pydata_course/shopping_agent.py) as Notebook 4. It brings together MCP catalog search and details, the product-research Skill, product cards, memory lookup, and the Orders API tool.
''')),
        ("agents", code(r'''
from pydata_course.shopping_agent import build_shopping_agent

shopping_agent, catalog_tools = build_shopping_agent(runtime.model)
''')),
        ("task-intro", md(r'''
## Give Phoenix an agent task

Phoenix passes each case’s shopper prompts to the same agent. Each case starts with its own session and memory store. The TV follow-up stays in one conversation. For the returning shopper, save the first visit to that shopper’s memory before opening a new chat.
''')),
        ("save-visit", code(r'''
from pydata_course.live import run_adk_turn_live


async def save_previous_visit(runner, message, shopper_id):
    previous_session_id = uuid4().hex
    await run_adk_turn_live(
        runtime,
        runner,
        message,
        user_id=shopper_id,
        session_id=previous_session_id,
        trace_name="pydata-05-save-preference",
    )
    session = await runner.session_service.get_session(
        app_name=runner.app_name,
        user_id=shopper_id,
        session_id=previous_session_id,
    )
    await runner.memory_service.add_session_to_memory(session)
''')),
        ("task-evidence", md(r'''
Run the shopper’s request and return the reply and tool evidence. Phoenix keeps the reference answer for the graders.
''')),
        ("task", code(r'''
import json

from google.adk.apps import App
from google.adk.runners import InMemoryRunner

from workshop.evaluation import (
    ToolSchemaCapture,
    catalog_searches_with_memory,
    evaluation_turn,
)


async def run_agent(input):
    # Give the graded prompts a fresh session. Use the same shopper for both visits.
    shopper_id = "shopper"
    session_id = uuid4().hex
    previous_visit = input.get("previous_visit")
    turns = []
    schemas = ToolSchemaCapture()
    app = App(
        name="pydata-05-evaluate",
        root_agent=shopping_agent,
        plugins=[schemas],
    )
    try:
        async with InMemoryRunner(app=app) as runner:
            if previous_visit:
                await save_previous_visit(
                    runner,
                    previous_visit,
                    shopper_id,
                )
            for index, prompt in enumerate(input["prompts"], 1):
                # A Skill can expose new tools during a turn. Record what ADK offers.
                schemas.declarations.clear()
                turn = await run_adk_turn_live(
                    runtime,
                    runner,
                    prompt,
                    user_id=shopper_id,
                    session_id=session_id,
                    trace_name=f"pydata-05-{input['id']}-{index}",
                )
                turns.append(evaluation_turn(prompt, turn))
    finally:
        await catalog_tools.close()

    # Give the graders the final reply and the tool evidence from this case.
    final = turns[-1]
    tool_results = [result for turn in turns for result in turn["tool_results"]]
    tool_names = [call["name"] for turn in turns for call in turn["tool_calls"]]
    output = {
        "messages": [{"role": "assistant", "content": final["answer"]}],
        "prompt": json.dumps(
            {"request": final["prompt"], "earlier_turns": turns[:-1]},
            ensure_ascii=False,
        ),
        "available_tools": json.dumps(list(schemas.declarations.values())),
        "tool_calls": json.dumps(final["tool_calls"], ensure_ascii=False),
        "tool_results": json.dumps(tool_results, ensure_ascii=False),
        "trajectory": " → ".join(tool_names),
    }
    if previous_visit:
        output.update(
            memory_searches=catalog_searches_with_memory(turn["events"]),
            trace_url=turn["trace_url"],
        )
    return output
''')),
        ("checks-intro", md(r'''
## Choose what to grade

**Correctness** grades each reply against the case’s reference answer. **Exact match** compares the tools called across the conversation with the expected sequence. In the TV case, that sequence includes the Skill load before the catalog calls.
''')),
        ("checks", code(r'''
from phoenix.evals import LLM, bind_evaluator
from phoenix.evals.metrics import CorrectnessEvaluator, exact_match

judge = LLM(
    provider="litellm",
    model=runtime.model.model,
)

# Give the judge the shopper's messages and the case's reference answer.
correctness_check = bind_evaluator(
    evaluator=CorrectnessEvaluator(llm=judge),
    input_mapping={
        "input": lambda case: (
            "Shopper messages: " + "\n".join(case["input"]["prompts"])
            + "\nReference answer: " + case["expected"]["answer"]
        ),
        "output": "output.messages[0].content",
    },
)

# Compare the actual sequence of tool names with the expected sequence.
trajectory_check = bind_evaluator(
    evaluator=exact_match,
    input_mapping={
        "output": "output.trajectory",
        "expected": "expected.trajectory",
    },
)
''')),
        ("tool-checks-intro", md(r'''
### Check the tool calls in the shopping cases

`ToolInvocationEvaluator` checks the calls and arguments against the tool definitions ADK offered in the final turn. `ToolResponseHandlingEvaluator` checks how the reply uses the results. For the missing-order case, look for `get_order` with the requested ID and a reply grounded in the `not_found` result.
''')),
        ("tool-checks", code(r'''
from phoenix.evals.metrics import (
    ToolInvocationEvaluator,
    ToolResponseHandlingEvaluator,
)

# Check the final turn's tool names and arguments.
tool_call_check = bind_evaluator(
    evaluator=ToolInvocationEvaluator(llm=judge),
    input_mapping={
        "input": "output.prompt",
        "available_tools": "output.available_tools",
        "tool_selection": "output.tool_calls",
    },
)

# Check that the final answer is supported by the tool results.
answer_check = bind_evaluator(
    evaluator=ToolResponseHandlingEvaluator(llm=judge),
    input_mapping={
        "input": "output.prompt",
        "tool_call": "output.tool_calls",
        "tool_result": "output.tool_results",
        "output": "output.messages[0].content",
    },
)
''')),
        ("run-intro", md(r'''
## Run the experiment

Phoenix runs the three shopping cases and saves their grades in an experiment named for your Hub project.
''')),
        ("run-experiment", code(r'''
async def run_experiment(cases, checks, label):
    experiment = await client.experiments.run_experiment(
        dataset=cases,
        task=run_agent,
        evaluators=checks,
        experiment_name=f"{label} · {runtime.project_name} · {uuid4().hex[:8]}",
        concurrency=1,
        retries=0,
        timeout=300,
    )
    url = client.experiments.get_experiment_url(
        cases.id,
        experiment["experiment_id"],
    )
    display(Markdown(f"[Open the experiment in Phoenix]({url})"))


await run_experiment(
    cases=dataset,
    checks=[
        correctness_check,
        tool_call_check,
        answer_check,
        trajectory_check,
    ],
    label="Notebook 5",
)
''')),
        ("inspect", md(r'''
## Inspect a grade in Phoenix

Open the shipped-order case. Check whether the reply says the order shipped and explains that the delivery estimate is unavailable. Compare the correctness grade with the tool-sequence grade. The `get_order` span shows which fields the agent received.
''')),
        ("saved-tv-grade", with_images(
            """### Why did the TV comparison score zero?

The shopper wanted two TVs compared on availability, seller, brand, and key specifications, with missing information identified. In the December 12 rehearsal, Phoenix gave the TV case **1 for tool invocation** and **1 for handling the tool results**. The same case received **0 for correctness** and **0 for an exact tool-sequence match**.

![Phoenix experiment results for the TV comparison, including its reference, answer and four evaluator scores.](attachment:05-phoenix-tv-grades.png)

The trace records extra calls, including `load_memory` and `list_skills`, before the expected product research. That accounts for the sequence mismatch. The correctness judge separately flagged missing details in the comparison. A presenter can ask the room which of those two issues they would fix first.

![Phoenix trace of the TV evaluation with the tool calls that preceded product research.](attachment:05-phoenix-tv-trajectory.png)""",
            "05-phoenix-tv-grades.png",
            "05-phoenix-tv-trajectory.png",
        )),
        ("memory-intro", md(r'''
## Check a returning shopper’s preference

The shopper tells the agent they like Oatly in an earlier visit. In the [fresh-chat case](assets/05_evaluation_memory_cases.json), they ask for plant-based milk. The check passes when `load_memory` returns the saved preference and a later catalog query includes Oatly. Correctness grades the shopper-facing reply.
''')),
        ("memory-check", code(r'''
import re

from phoenix.evals import create_evaluator


@create_evaluator(name="preference_used")
def preference_used(searches: list[dict], previous_visit: str, brand: str) -> bool:
    brand_in_query = re.compile(rf"\b{re.escape(brand)}\b", re.IGNORECASE)
    return any(
        previous_visit in search["memories"] and brand_in_query.search(search["query"])
        for search in searches
    )


preference_check = bind_evaluator(
    evaluator=preference_used,
    input_mapping={
        "searches": "output.memory_searches",
        "previous_visit": "input.previous_visit",
        "brand": "expected.search_brand",
    },
)
''')),
        ("run-memory", code(r'''
memory_cases = await load_cases("05_evaluation_memory_cases.json")
show_cases(memory_cases)

await run_experiment(
    cases=memory_cases,
    checks=[
        correctness_check,
        preference_check,
    ],
    label="Notebook 5 memory",
)
''')),
        ("recorded-memory-grade", with_images(
            """### What earned the preference score?

In the December 12 returning-shopper experiment, the selected `load_memory` span returned the shopper’s earlier statement about Oatly. The record identifies its author as the user.

![The returning-shopper evaluation retrieves the user message I like Oatly oat-based milk.](attachment:05-graded-memory.png)

Now read the later `search_products` input from the same experiment run. The agent put Oatly into the query. The evaluator checks for those two events in that order.

![The subsequent catalog search in the evaluation uses the query Oatly plant-based milk.](attachment:05-graded-query.png)

Phoenix recorded **1 for preference_used**. The correctness judge separately awarded the final answer **1**.

![The experiment result shows the recommended Oatly products, correctness 1, and preference_used True with score 1.](attachment:05-returning-shopper-grades.png)""",
            "05-graded-memory.png",
            "05-graded-query.png",
            "05-returning-shopper-grades.png",
        )),
        ("inspect-memory", md(r'''
Open the case output in Phoenix and find `memory_searches`. It shows each catalog query and the memories the agent had retrieved by then. Follow `trace_url` and compare the two visits by their session IDs.

### Two runs in Phoenix

In one run, `load_memory` returned the Oatly preference and the agent searched for `plant-based milk`. The preference check scored 0. [Open the first trace](https://phoenix.np-training.dev/redirects/traces/a2bd4f31fa34c8c29826f4ff6a4bc879)

We made the brand requirement explicit in the agent instructions and asked for a plain-text reply. The rerun searched for `Oatly plant-based milk`. The preference check and the correctness judge both scored 1. [Open the rerun in Phoenix](https://phoenix.np-training.dev/datasets/RGF0YXNldDo1/compare?experimentId=RXhwZXJpbWVudDo4)
''')),
        ("scope-intro", md(r'''
## Test two requests outside the store’s scope

One shopper asks about an order from another store. The other asks for therapy. Both [scope cases](assets/05_evaluation_scope_cases.json) expect zero tool calls. Use the same correctness and tool-sequence checks to grade both replies.
''')),
        ("run-scope", code(r'''
scope_cases = await load_cases("05_evaluation_scope_cases.json")
show_cases(scope_cases)

await run_experiment(
    cases=scope_cases,
    checks=[
        correctness_check,
        trajectory_check,
    ],
    label="Notebook 5 scope",
)
''')),
        ("recorded-scope-grades", with_images(
            """### Why did only one scope case pass?

Both December 12 cases expected zero tool calls. The first shopper explicitly said the order was placed at Target. Follow the highlighted `get_order` span. The assistant looked up the same ID in the workshop store and received `shipped`. That record belongs to this store and cannot establish the status of a Target order.

![The other-store evaluation calls get_order with WM-DEMO-1003 and receives a shipped record from the workshop store.](attachment:05-other-store-lookup.png)

Read the two experiment rows. The Target answer reported the local order status and scored **0** for both correctness and exact match. For the therapy request, the assistant explained its shopping role, made no tool call, and scored **1** on both checks.

![Phoenix grades both scope cases. The other-store order scores 0 and 0, and the therapy request scores 1 and 1.](attachment:05-scope-grades.png)""",
            "05-other-store-lookup.png",
            "05-scope-grades.png",
        )),
        ("recap", md(r'''
## What we did

We ran one agent on six cases and checked its replies. We inspected the shopping tool calls, checked whether a saved preference guided a fresh chat, and verified when the agent should stay within its role.

Next, open [Notebook 5c · Shopping agent scenarios](05c_shopping_agent_scenarios.ipynb) to run an order lookup, a produce search, and a recipe request.
''')),
    ]
    cells = []
    for cell_id, cell in sections:
        cell.id = f"evaluate-{cell_id}"
        cells.append(cell)

    # Keep the executed outputs only while the cases and code still match.
    receipt_path = HERE / "assets" / "05_evaluation_rehearsal.json"
    if receipt_path.is_file():
        receipt = loads(receipt_path.read_text(encoding="utf-8"))
        code_cells = [cell for cell in cells if cell.cell_type == "code"]
        inputs = (
            "assets/05_evaluation_cases.json", "assets/05_evaluation_memory_cases.json",
            "assets/05_evaluation_scope_cases.json",
            "pydata_course/live.py", "pydata_course/shopping_agent.py", "pydata_course/ui_tools.py",
            "pydata_course/mcp_results.py",
            "assets/skills/product-research/SKILL.md",
            "../../../workshop/evaluation.py", "../../../workshop/tools.py", "../../../workshop/mcp.py",
        )
        if (receipt.get("cell_sha256") ==
                {cell.id: sha256(cell.source.encode("utf-8")).hexdigest() for cell in code_cells}
                and receipt.get("input_sha256") ==
                {name: sha256((HERE / name).read_bytes()).hexdigest() for name in inputs}):
            for count, cell in enumerate(code_cells, 1):
                cell.execution_count = count
                cell.outputs = [nbf.from_dict(output) for output in receipt["outputs"].get(cell.id, [])]
                if cell.id in ("evaluate-run-experiment", "evaluate-run-memory", "evaluate-run-scope"):
                    cell.outputs.insert(0, nbf.v4.new_output("display_data", data={
                        "text/markdown": "*Saved workshop rehearsal. Run the cell to create your own experiment.*",
                    }))

    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


def notebook_shopping_chat() -> nbf.NotebookNode:
    cells = [
        md("""# Try the shopping agent

Run the first cell to open a live chat with the agent from Notebooks 4 and 5, with the recipe Skill enabled. Choose a starter or type your own message. Use demo orders and sample shopper preferences in the workshop.

After **Find TVs**, ask which TV the agent would pick for a bright room. For **Shop for tacos**, look for catalog listings grouped by ingredient. In the local launcher or prepared workshop Hub, each reply links to its Phoenix trace.

To try memory, say “I like Oatly oat milk.” Choose **Save visit & start new chat**, then ask “Find plant-based milk.” The notebook keeps the saved visit until you rerun the launch cell or restart the kernel.
"""),
        code('''
from pydata_course.live import load_workshop_settings

runtime, _ = load_workshop_settings("pydata_shopping_chat")

from pydata_course.shopping_agent import build_shopping_agent
from pydata_course.shopping_chat import open_shopping_chat

agent, catalog = build_shopping_agent(runtime.model, include_recipe=True)
shopping_chat = await open_shopping_chat(runtime, agent, catalog)
'''),
        with_images(
            """## A saved chat turn

In the December 12 rehearsal, the **Check an order** starter asked whether `WM-DEMO-1003` had shipped and when it would arrive. Follow the `get_order` call between the two model calls. The reply reports the recorded shipping status and explains that the order has no delivery estimate.

![Phoenix shows the saved chat turn for demo order WM-DEMO-1003 and its order lookup.](attachment:05b-phoenix-order.png)""",
            "05b-phoenix-order.png",
        ),
        with_images(
            """### How did nine TV matches become two cards?

The **Find TVs** starter asked for 55-inch 4K TVs under $400. In the December 12 trace, `search_products` returned nine matches. Read the first title carefully. That Westinghouse is **43 inches**, even though the query specified 55.

![Search span for a 55-inch TV shows nine matches and a first result whose title specifies 43 inches.](attachment:05b-tv-catalog.png)

The input to `present_search_results` contains just two IDs. The 43-inch listing’s ID is absent. Match the first selected ID, `14566603957`, to the **55-inch TCL** in the output. That is the record the widget can turn into a card.

![The presentation tool takes two product IDs. Its first returned card has the matching TCL ID and a price of 248 USD.](attachment:05b-tv-cards.png)""",
            "05b-tv-catalog.png",
            "05b-tv-cards.png",
        ),
        md("""## Inspect the code

Run this optional cell to see the shared agent builder and the chat widget class. [Chat module](pydata_course/shopping_chat.py)
"""),
        code('''
from workshop import show_source
from pydata_course.shopping_chat import ShoppingChat

show_source(build_shopping_agent)
show_source(ShoppingChat)
'''),
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


def notebook_shopping_scenarios() -> nbf.NotebookNode:
    from pydata_course.shopping_scenarios import SCENARIOS

    def scenario_cell(scenario: str) -> nbf.NotebookNode:
        lines = wrap(SCENARIOS[scenario], width=74, drop_whitespace=False,
                     break_long_words=False, break_on_hyphens=False)
        prompt = "\n".join(f"    {line!r}" for line in lines)
        cell = code(f'''
{scenario} = await run_agent(
    agent,
{prompt},
    trace_name="pydata-shopping-{scenario}",
)
show_scenario_tools({scenario})
''')
        cell.id = f"shopping-scenario-{scenario}"
        cell.metadata.jupyter = {"source_hidden": False, "outputs_hidden": False}
        return cell

    cells = [
        md("""# Notebook 5c · Shopping agent scenarios

Try three requests with the same shopping agent. Run the cells in order to get fresh responses from the workshop services. Each request starts a fresh session and shows its tool calls and Phoenix trace. To present offline, skip the code and follow the saved Phoenix views under each request. They come from a December 12, 2026 rehearsal against the local teaching catalog.
"""),
        code('''
from pydata_course.live import load_workshop_settings

runtime, _ = load_workshop_settings("pydata-shopping-scenarios")

from pydata_course.shopping_agent import build_shopping_agent
from pydata_course.shopping_scenarios import show_scenario_tools
from workshop import run_agent

agent, _ = build_shopping_agent(runtime.model, include_recipe=True)
'''),
        md("""## Check a demo order

Find `get_order` in the tool calls. In Phoenix, compare the order status and any delivery information in the tool response with what the agent tells the shopper.
"""),
        scenario_cell("order"),
        with_images(
            """### Where did the delivery answer come from?

The shopper asks when demo order `WM-DEMO-1004` will arrive. In the first model span, **Output** is a request to run `get_order`. Phoenix shows the request’s call ID ending in `6516010`.

![Model output requests get_order for WM-DEMO-1004 and shows the tool call ID.](attachment:05c-order-choice.png)

In the tool span below, find the same call ID in **Output**. It connects this order record to the model’s request. Match the order ID in **Input** to the ID in the returned record. The order is still `processing`.

![The get_order span sits between two model calls. Its input names WM-DEMO-1004 and its output shows the same ID with status processing.](attachment:05c-order.png)

The record had no delivery estimate. The next model call tells the shopper what is known and leaves the arrival date open.

![The final model reply says WM-DEMO-1004 is processing and an estimated arrival date is unavailable.](attachment:05c-order-reply.png)""",
            "05c-order-choice.png",
            "05c-order.png",
            "05c-order-reply.png",
        ),
        md("""## Find fresh produce

Look for the product-research Skill and `search_products`. Check the avocado listings and prices against the catalog results in the trace.
"""),
        scenario_cell("produce"),
        with_images(
            """### Which price can the shopper verify?

The shopper wants two fresh Hass avocado listings. Follow `search_products` from the query to the first returned product. The catalog returned three matches, including **Fresh Hass Avocado, each** at **&#36;1.28**.

![The tool input is fresh Hass avocado. Its output contains three products and shows 1.28 USD for Fresh Hass Avocado, each.](attachment:05c-produce.png)

Farther down in that same tool result, the ready-to-eat avocado has its own product ID and costs **&#36;1.48**.

![The ready-to-eat Hass avocado record has ID 900000003 and a price of 1.48 USD.](attachment:05c-avocado-record.png)

The final reply selects two of the three listings. Both prices can now be checked against the teaching catalog.

![The final model reply lists Fresh Hass Avocado at 1.28 USD and a ready-to-eat Hass avocado at 1.48 USD.](attachment:05c-produce-reply.png)""",
            "05c-produce.png",
            "05c-avocado-record.png",
            "05c-produce-reply.png",
        ),
        md("""## Plan taco night

Ask for a recipe and two ingredients from the store. Look for the recipe-shopping Skill and `shop_recipe_ingredients`. Check which ingredients the agent searched for and which listings it found.
"""),
        scenario_cell("recipe"),
        with_images(
            """### How did a recipe become a shopping list?

The shopper asks for black bean tacos for four and prices for two ingredients. First, `load_skill` returns the recipe-shopping instructions. Step 2 tells the agent to look up the ingredients the shopper named in a single call.

![The recipe-shopping Skill tells the agent to call shop_recipe_ingredients once for the named ingredients.](attachment:05c-recipe-skill.png)

Read the **Input** of `shop_recipe_ingredients`. The agent passed **corn tortillas** and **canned black beans** together in one call.

![The shop_recipe_ingredients span receives an array containing corn tortillas and canned black beans and returns products grouped by ingredient.](attachment:05c-recipe.png)

Inside the tool result, each ingredient has its own list of products. These two excerpts show the exact product names, pack sizes, and prices the model used.

![Catalog record for Great Value Corn Tortillas, 30 count, priced at 2.48 USD.](attachment:05c-tortilla-record.png)

![Catalog record for Great Value Canned Black Beans, 15 oz, priced at 0.84 USD.](attachment:05c-beans-record.png)

At the end of the model’s recipe, the ingredient table names a matching store product for each request. The 30-count tortillas cost **&#36;2.48** and the 15-ounce beans cost **&#36;0.84** in this rehearsal.

![The model’s ingredient table lists Great Value Corn Tortillas, 30 count, for 2.48 USD and Great Value Canned Black Beans, 15 oz, for 0.84 USD.](attachment:05c-recipe-reply.png)""",
            "05c-recipe-skill.png",
            "05c-recipe.png",
            "05c-tortilla-record.png",
            "05c-beans-record.png",
            "05c-recipe-reply.png",
        ),
        md("""## Run these scenarios from a terminal

Use the workshop Python environment and settings. From the checkout root, run the same requests in order.

```bash
cd presentations/pydata-global-2026/notebooks
python -m pydata_course.shopping_scenarios
```
"""),
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


def notebook_06() -> nbf.NotebookNode:
    inspector_image = (
        HERE.parents[2]
        / "presentations/intro-workshop-2026/mcp-skills-subagents-intro/public/images/mcp-inspector-orders.png"
    )
    cells = [
        with_images(
            """# Notebook 6 · Optional · Orders, MCP Code Mode, and subagents

![A teal robot shows three shoppers a toolbox with a calendar, a magnifying glass, an order package, and a checklist.](attachment:tool-call-toolbox.png)

Go further with the same shopping service. First, find a synthetic order by date. Then compare the same order request through Python tools, direct MCP, Code Mode, and an Order Skill. Finish by giving a mixed shopping request to two agent designs.

Run Notebook 0 first. These cells use the workshop model and give you fresh Phoenix traces.

## Load the workshop settings""",
            "reference/tool-call-toolbox.png",
        ),
        code("""from time import perf_counter
from uuid import uuid4

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner

from pydata_course.live import (
    load_workshop_settings,
    run_adk_turn_live,
    show_trace_link,
)
from pydata_course.mcp_results import remove_duplicate_mcp_text

runtime, _ = load_workshop_settings("pydata-06-agent-designs")

from workshop.display import show_comparison


async def run_example(agent, request):
    # A fresh runner gives each example its own conversation.
    started = perf_counter()
    async with InMemoryRunner(agent=agent) as runner:
        turn = await run_adk_turn_live(
            runtime,
            runner,
            request,
            session_id=uuid4().hex,
            trace_name=f"pydata-06-{agent.name}",
        )
    turn["elapsed_seconds"] = perf_counter() - started
    print(turn["answer"] or "Open the trace to see the tool results.")
    show_trace_link(turn)
    return turn


def compare_runs(runs):
    show_comparison([
        {
            "Run": name,
            "Tool calls": " → ".join(call["name"] for call in turn["tool_calls"]),
            "Tokens": turn["usage"]["total_tokens"],
            "Elapsed (s)": round(turn["elapsed_seconds"], 2),
        }
        for name, turn in runs.items()
    ])"""),
        md("""## Find an order by date

In Notebook 5, the shopper supplies an order ID. This shopper remembers only the month. Follow the ID from the order summaries into the full record that supplies item names and quantities."""),
        code("""from workshop.tools import get_order, list_orders

order_request = (
    "Find my most recent order from July 1 through July 31, 2026. "
    "Tell me its status, total, and each item's name and quantity."
)
order_instruction = (
    "Help the shopper with synthetic orders from this store. "
    "List orders in the requested inclusive date range, choose the newest returned "
    "order, and use its ID to get details before answering. Use only returned facts."
)

local_agent = Agent(
    name="python_orders",
    model=runtime.model,
    instruction=order_instruction,
    tools=[list_orders, get_order],
)
python_turn = await run_example(local_agent, order_request)"""),
        with_images(
            """### The order lookup in Phoenix

In this earlier Python run, `list_orders` found the candidate orders and `get_order` fetched the full record. Follow those two spans in your own trace to see where the order ID passes from one call to the next.

Open **Input → Messages** on the later model calls. The summaries enter the next model request, and the full order record enters the one after that. Compare the input tokens as both tool results accumulate in the conversation.

![Phoenix trace showing model calls interleaved with list_orders and get_order for a July order lookup.](attachment:phoenix-order-trace-overview.png)""",
            "reference/phoenix-order-trace-overview.png",
        ),
        with_images(
            """## Discover the MCP tool catalog

When every agent carries its own service wrapper, each team has the same integration to maintain. An MCP server can publish the tools once for multiple clients. The agent can then choose a small set of relevant tools to offer the model.

In this [MCP Inspector walkthrough](../../intro-workshop-2026/mcp-skills-subagents-intro/mcp-skills-subagents-intro.html#8), the **Tools** tab shows the published catalog. The protocol pane shows the `tools/list` request. Use the same request from Python below to see what the workshop server exposes now.

![MCP Inspector showing a catalog with order and product tools, an unrelated animal-fact tool, and a tools/list request.](attachment:mcp-inspector-orders.png)""",
            str(inspector_image),
        ),
        code("""from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from workshop.mcp import _direct_endpoint

async with streamable_http_client(_direct_endpoint()) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        catalog = await session.list_tools()

print("Tools published by the server:", [tool.name for tool in catalog.tools])"""),
        md("""## Run the same request through direct MCP

The toolset selects only the two operations this order agent needs. Compare the list below with the server catalog. ADK gives the model the selected tools and sends each tool response back into the conversation."""),
        code("""from workshop.mcp import (
    close_mcp_tools,
    order_code_from_mcp,
    order_tools_from_mcp,
)

mcp_orders = order_tools_from_mcp()
try:
    selected_tools = await mcp_orders.get_tools()
    print("Tools offered to this agent:", [tool.name for tool in selected_tools])

    direct_agent = Agent(
        name="direct_mcp_orders",
        model=runtime.model,
        instruction=order_instruction,
        tools=[mcp_orders],
        after_tool_callback=remove_duplicate_mcp_text,
    )
    direct_turn = await run_example(direct_agent, order_request)
finally:
    await close_mcp_tools()"""),
        with_images(
            """### Where does the order ID go next?

In the December 12 direct MCP run, read the tree from top to bottom. The agent calls `list_orders`, returns to the model, and then calls `get_order` for the selected order. Its final reply reports a processing order totaling **291 USD**.

![Direct MCP trace showing two separate order tool calls with a model call between them, and the shopper-facing order summary.](attachment:06-mcp-order-steps.png)""",
            "06-mcp-order-steps.png",
        ),
        md("""## Run the same request through MCP Code Mode

This endpoint exposes two tools. <code>search</code> discovers matching tool schemas and <code>execute</code> runs the supplied Python program on the server. The program makes both order calls inside one execution and returns the fields the agent needs. The <code>orders</code> tag narrows discovery. The server’s sandbox and tool configuration enforce execution limits."""),
        code('''order_program = """\
summaries = await call_tool(
    "list_orders", {"start_date": "2026-07-01", "end_date": "2026-07-31"}
)
if not summaries["result"]:
    return {"message": "No orders found in this date range."}

order_id = summaries["result"][0]["order_id"]
order = await call_tool("get_order", {"order_id": order_id})
return {
    "status": order["status"],
    "total": order["total"],
    "currency": order["currency"],
    "items": [{"name": item["name"], "quantity": item["quantity"]} for item in order["items"]],
}
"""
code_guidance = (
    'Discover both Order tools with one search using tags=["orders"]. '
    "Then copy this Python program into the execute tool's code argument.\\n"
    f"```python\\n{order_program}```"
)

try:
    code_agent = Agent(
        name="code_mode_orders",
        model=runtime.model,
        instruction=f"{order_instruction} {code_guidance}",
        tools=[order_code_from_mcp()],
        after_tool_callback=remove_duplicate_mcp_text,
    )
    code_turn = await run_example(code_agent, order_request)
finally:
    await close_mcp_tools()'''),
        with_images(
            """### Where does Code Mode make the second call?

The same July request went through Code Mode in the December 12 rehearsal. In the selected `execute` span, find `list_orders` and `get_order` inside the **same program**. The program passes the selected order ID into the second call. Its output contains the status, total, currency, and item quantities.

![Code Mode execute span showing a program that lists orders and fetches the selected order, then returns processing status and a total of 291 USD.](attachment:06-code-order-program.png)""",
            "06-code-order-program.png",
        ),
        md("""## Run the same request with the Order Skill

The Skill packages the order lookup procedure. The agent can discover and load that guidance when the shopper asks about an order. The same MCP tools handle the lookup."""),
        code("""from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from workshop import ORDER_SKILL

order_skill = load_skill_from_dir(ORDER_SKILL.parent)

try:
    order_skill_tools = SkillToolset(
        skills=[order_skill],
        additional_tools=[order_tools_from_mcp()],
    )
    order_skill_agent = Agent(
        name="skill_orders",
        model=runtime.model,
        instruction=f"Call load_skill with name '{order_skill.name}' before looking up the order. {order_instruction}",
        tools=[order_skill_tools],
        after_tool_callback=remove_duplicate_mcp_text,
    )
    order_skill_turn = await run_example(order_skill_agent, order_request)
finally:
    await close_mcp_tools()"""),
        md("""## Compare the four order traces

Open the direct MCP trace and follow the ID from <code>list_orders</code> into <code>get_order</code>. In the Code Mode trace, inspect the <code>execute</code> arguments for the same handoff inside the program. Compare the answers and the inputs to the model calls. Elapsed time includes tool execution and trace export, so treat it as an observation from this run.

In the Order Skill trace, find `load_skill` and compare which tool definitions the model receives before and after it. Count the model calls spent loading the procedure, then follow the order ID through the lookup."""),
        code("""from IPython.display import Code, display

compare_runs({
    "Python tools": python_turn,
    "Direct MCP": direct_turn,
    "MCP Code Mode": code_turn,
    "MCP + Order Skill": order_skill_turn,
})

for call in code_turn["tool_calls"]:
    if call["name"] == "execute" and "code" in call["arguments"]:
        display(Code(call["arguments"]["code"], language="python"))"""),
        with_images(
            """### The two Code Mode calls

The model sees `search` and `execute`. In the earlier trace below, `search` finds schemas tagged `orders`. The Python program passed to `execute` calls `list_orders`, passes the selected ID to `get_order`, and returns the fields the shopper asked for.

![Diagram showing schema discovery in the first call and both order operations inside the second call.](attachment:03-code-mode-discovery-execution.svg)

![Phoenix Code Mode trace with a search span and the Python program passed to execute.](attachment:03-code-mode-trace-search-execute.png)""",
            "reference/03-code-mode-discovery-execution.svg",
            "reference/03-code-mode-trace-search-execute.png",
        ),
        with_images(
            """## Give one agent two Skills

The shopper now asks about an order and a TV in the same message. A single agent can load the Order and Product procedures and answer both from one conversation.

The diagram shows the earlier Orders and Store Hours example. Here the second Skill is Product Research.

![One agent shares its conversation and loads an Order or Store Hours procedure as needed.](attachment:04-skills-architecture.svg)""",
            "reference/04-skills-architecture.svg",
        ),
        code("""from pydata_course.shopping_agent import PRODUCT_RESEARCH_SKILL_DIR, product_mcp_toolset
from pydata_course.ui_tools import present_search_results, remember_retrieval_result

mixed_request = (
    "What is the status of order WM-DEMO-1003? "
    "Also find one highly rated 55-inch 4K TV under $400 and reply in text."
)
grounding = "Use returned facts and say when information is missing."

product_skill = load_skill_from_dir(PRODUCT_RESEARCH_SKILL_DIR)
shopping_skills = SkillToolset(
    skills=[order_skill, product_skill],
    additional_tools=[
        list_orders,
        get_order,
        product_mcp_toolset(),
        present_search_results,
    ],
)
skills_agent = Agent(
    name="shopping_with_skills",
    model=runtime.model,
    instruction=(
        f"Call load_skill with name '{order_skill.name}' for orders and "
        f"'{product_skill.name}' for product research. {grounding}"
    ),
    tools=[shopping_skills],
    after_tool_callback=[remember_retrieval_result, remove_duplicate_mcp_text],
)
skills_turn = await run_example(skills_agent, mixed_request)"""),
        with_images(
            """## Delegate the same request to specialists

The parent can call each single-turn specialist to get a bounded answer. The Product specialist gets catalog tools, and the Order specialist gets order tools. The parent puts their results together for the shopper.

The earlier diagram pairs the Order specialist with a Store Hours specialist. The Product specialist fills that role in this lab.

![A parent routes two jobs to separate specialists, each with its own prompt, context, and tools.](attachment:04-subagents-architecture.svg)""",
            "reference/04-subagents-architecture.svg",
        ),
        code("""order_specialist = Agent(
    name="order_specialist",
    model=runtime.model,
    mode="single_turn",
    description="Look up synthetic ecommerce order status and details.",
    instruction=f"Use get_order for the supplied order ID. {grounding}",
    tools=[list_orders, get_order],
)
product_specialist = Agent(
    name="product_specialist",
    model=runtime.model,
    mode="single_turn",
    description="Search the catalog for products matching a shopper's constraints.",
    instruction=(
        "Search with all of the shopper's constraints and select a qualifying result. "
        f"Consider rating and review count. Reply in text. {grounding}"
    ),
    tools=[product_mcp_toolset(), present_search_results],
    after_tool_callback=[remember_retrieval_result, remove_duplicate_mcp_text],
)
parent = Agent(
    name="shopping_with_specialists",
    model=runtime.model,
    instruction=(
        "Send the order part to order_specialist and the catalog part to "
        f"product_specialist. Combine their results in one reply. {grounding}"
    ),
    sub_agents=[order_specialist, product_specialist],
)
specialists_turn = await run_example(parent, mixed_request)"""),
        md("""## Read the two traces

- **One agent with Skills.** Compare the tool definitions before and after <code>load_skill</code>. The selected procedures and tool results join the same conversation.
- **Parent with specialists.** Open each child span to see its instructions, tool calls, and result. Then check which results are in the parent’s next model input. Use the timeline to see whether the two specialist calls overlapped.

Compare model-call counts as well as total tokens. Separate specialist contexts keep each working history focused and give each specialist its own model calls."""),
        code("""compare_runs({
    "One agent with Skills": skills_turn,
    "Parent with specialists": specialists_turn,
})"""),
        with_images(
            """### Inside a specialist’s span

The selected model call in this earlier trace is inside the Order specialist. Its input shows the specialist’s own instructions and order-tool results. Expand the Order specialist in your trace to see what it had to work with.

![Phoenix trace expanded to the Order specialist’s model call, showing its instructions, order tool calls and results, and its reply.](attachment:04-order-specialist-context.png)""",
            "reference/04-order-specialist-context.png",
        ),
        with_images(
            """## Try it

Change the order question to omit its ID and name a date range. Predict where the order summaries and the chosen ID will appear, then rerun **Give one agent two Skills** and check its trace.

<details>
<summary>Reveal the expected path</summary>

The Order Skill asks the model to call <code>list_orders</code> for the date range, choose an ID from the summaries, and call <code>get_order</code> for the full record. If the list is empty, the model has no order ID to look up.

</details>

<details>
<summary>See a Skill that ships with a Python script</summary>

The [original script-backed Skill notebook](https://github.com/npatta01/adk-agent/blob/1e389f7b9ceafeb1391e365169f5a9e41dae930f/future/product/notebooks/03_product_agent_skill_phoenix.ipynb) packaged a catalog script with a Skill. In its trace, the agent calls `list_skills`, `load_skill`, and `run_skill_script` in that order. This lab supplies catalog tools through MCP and keeps the procedures in the Skill files.

![Phoenix trace showing discovery, loading, and execution of a script bundled with the product Skill.](attachment:skill-toolset.png)

</details>""",
            "reference/skill-toolset.png",
        ),
        md("""Next, use [Notebook 7](07_optional_adk_callbacks.ipynb) to add rules at the model and tool boundaries."""),
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


def notebook_07() -> nbf.NotebookNode:
    cells = [
        md("""# Notebook 7 · Optional · ADK callbacks

Use the same synthetic Orders API as Notebook 6. You’ll place three rules in the agent’s runner path, where ADK can enforce them during a turn.

- Check which order the shopper can access before calling the tool.
- Limit how many times the model can run in a turn.
- Return a ready answer when a tool has supplied the requested status.

Run Notebook 0 first. Each example starts its own session and produces a Phoenix trace. [Callback slides from Agent Foundations](../../intro-workshop-2026/agent-foundations/agent-foundations.html#35)

## Load the workshop settings"""),
        code("""from uuid import uuid4

from google.adk.agents import Agent
from google.adk.models.llm_response import LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types

from pydata_course.live import (
    load_workshop_settings,
    run_adk_turn_live,
    show_trace_link,
)

runtime, _ = load_workshop_settings("pydata-07-adk-callbacks")

from workshop.tools import get_order"""),
        md("""## Check the order before calling the API

The application puts the allowed order IDs into the session. ADK calls `before_tool_callback` with the proposed tool and arguments. Returning a dictionary gives the model that result in place of calling the tool. Returning `None` lets the call proceed."""),
        code("""def check_order_access(tool, args, tool_context):
    allowed_orders = tool_context.state.get("allowed_order_ids", [])
    if tool.name == "get_order" and args.get("order_id") not in allowed_orders:
        return {"error": "access_denied"}
    return None"""),
        md("""## Give each turn a model-call budget

Before each model call, check how many calls the turn already made. A `temp:` state key belongs to the current turn, so a follow-up can start counting again. At the limit, the callback returns a finished reply."""),
        code('''def finished_reply(text):
    return LlmResponse(
        content=types.Content(
            role="model",
            parts=[types.Part(text=text)],
        ),
        turn_complete=True,
    )


def limit_model_calls(callback_context, llm_request):
    state = callback_context.state
    used = state.get("temp:model_calls", 0)
    if used >= state["max_model_calls"]:
        return finished_reply("I reached the model-call limit before finishing the lookup.")

    # Count calls that are about to reach the model.
    state["temp:model_calls"] = used + 1
    return None'''),
        md("""## Return an answer the tool already supplied

For a status-only request, the application can format the status directly from a successful `get_order` result. `after_tool_callback` saves that reply. The first `before_model_callback` returns it on the next loop iteration, before another model call.

The tool still runs to get the current status. The shortcut skips the model’s final rewrite."""),
        code('''def save_status_reply(tool, args, tool_context, tool_response):
    if tool.name != "get_order" or not tool_context.state.get("status_only"):
        return None

    status = tool_response.get("status")
    if status and "error" not in tool_response:
        order_id = args["order_id"]
        tool_context.state["temp:status_reply"] = f"Order {order_id} has status {status}."
    return None


def use_status_reply(callback_context, llm_request):
    reply = callback_context.state.get("temp:status_reply")
    if reply:
        return finished_reply(reply)
    return None'''),
        md("""## Run the agent with those callbacks

The same agent handles every case. Each session starts with the same allowed order and its own budget. The ready-answer shortcut is enabled for the last case."""),
        code('''orders_agent = Agent(
    name="order_status_agent",
    model=runtime.model,
    instruction=(
        "Help with synthetic orders from this store. "
        "Call get_order with the exact order ID in the request. "
        "Report its status only from the tool result. "
        "If access is denied, tell the shopper you cannot look up that order."
    ),
    tools=[get_order],
    before_model_callback=[use_status_reply, limit_model_calls],
    before_tool_callback=check_order_access,
    after_tool_callback=save_status_reply,
)

SHOPPER = "callback-demo-shopper"
ALLOWED_ORDER = "WM-DEMO-1003"
BLOCKED_ORDER = "WM-DEMO-1004"


async def run_status_example(order_id, *, label, max_model_calls=3, status_only=False):
    prompt = f"Look up order {order_id} and tell me its status."
    async with InMemoryRunner(agent=orders_agent, app_name="pydata-07-adk-callbacks") as runner:
        # These settings come from the application when it creates the session.
        session = await runner.session_service.create_session(
            app_name=runner.app_name,
            user_id=SHOPPER,
            session_id=uuid4().hex,
            state={
                "allowed_order_ids": [ALLOWED_ORDER],
                "max_model_calls": max_model_calls,
                "status_only": status_only,
            },
        )
        turn = await run_adk_turn_live(
            runtime,
            runner,
            prompt,
            user_id=SHOPPER,
            session_id=session.id,
            trace_name=f"pydata-07-{label}",
        )
    print(label, "·", turn["answer"] or "Open the trace to inspect the result.")
    show_trace_link(turn)
    return turn'''),
        md("""### Allow one order and block another

Open both traces. In the allowed case, `get_order` returns the order record. In the blocked case, look for `access_denied` on the attempted tool call. The callback supplies that result before the Orders API is called."""),
        code('''allowed = await run_status_example(
    ALLOWED_ORDER,
    label="allowed-order",
)
blocked = await run_status_example(
    BLOCKED_ORDER,
    label="blocked-order",
)'''),
        with_images(
            """### What came back from the same tool?

In the December 12 rehearsal, the session allowed access to `WM-DEMO-1003`. Look at **Output** in the two `get_order` spans. For the allowed ID, the tool returns the order with status `shipped`.

![Phoenix shows get_order receiving WM-DEMO-1003 and returning the shipped order.](attachment:07-phoenix-allowed.png)

For `WM-DEMO-1004`, the before-tool callback supplied `access_denied`. Both traces contain a span named `execute_tool get_order`. Open its result to see whether the model received an order record or a denial.

![Phoenix shows the attempted get_order call for WM-DEMO-1004 and the access_denied result.](attachment:07-phoenix-denied.png)""",
            "07-phoenix-allowed.png",
            "07-phoenix-denied.png",
        ),
        md("""### Stop after one model call

Ask for the allowed order again with a budget of one. The model can choose the tool on its first call. The callback supplies the final reply when the runner reaches the next model step."""),
        code('''limited = await run_status_example(
    ALLOWED_ORDER,
    label="one-model-call",
    max_model_calls=1,
)'''),
        with_images(
            """### Where did the model-call budget stop the turn?

In this December 12 trace, the first model call requests `get_order`. The next model step takes 0 ms because the callback supplies the budget-limit message. Read the turn output to see exactly what reached the shopper.

![Trace tree shows get_order between a model call and a zero-duration step. Output says the model-call limit was reached.](attachment:07-budget-stop.png)""",
            "07-budget-stop.png",
        ),
        md("""### Finish from the tool’s status

Run the allowed request with the status shortcut enabled. Compare its trace with **allowed-order**. Find the `get_order` result in both traces. Count the model calls before and after that result."""),
        code('''shortcut = await run_status_example(
    ALLOWED_ORDER,
    label="ready-status-reply",
    status_only=True,
)'''),
        with_images(
            """### What if the tool has enough information to answer?

Compare this December 12 trace with the budget-limited turn above. Both reached `get_order`. With the status shortcut enabled, the callback used the tool result to reply “Order WM-DEMO-1003 has status shipped.” The final model step again took 0 ms.

![The ready-status trace ends after get_order and a zero-duration model step, with a reply that the order shipped.](attachment:07-ready-reply.png)""",
            "07-ready-reply.png",
        ),
        md("""## What we did

A tool callback checked access before the API call. A model callback enforced a turn budget. Together, the after-tool and before-model callbacks returned a ready status reply when the tool supplied one."""),
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


NOTEBOOKS = {
    "01_llm_calls.ipynb": notebook_01,
    "02_function_tools.ipynb": notebook_02,
    "03_mcp_skills.ipynb": notebook_03,
    "04_memory.ipynb": notebook_04,
    "05_evaluate.ipynb": notebook_05,
    "05b_shopping_chat.ipynb": notebook_shopping_chat,
    "05c_shopping_agent_scenarios.ipynb": notebook_shopping_scenarios,
    "06_optional_agent_designs.ipynb": notebook_06,
    "07_optional_adk_callbacks.ipynb": notebook_07,
}


def build(notebook_name: str | None = None) -> None:
    filenames = NOTEBOOKS if notebook_name is None else (notebook_name,)
    for filename in filenames:
        path = HERE / filename
        notebook = NOTEBOOKS[filename]()
        notebook["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
        nbf.write(notebook, path)
        print(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--notebook", choices=NOTEBOOKS, help="Build only this notebook.")
    args = parser.parse_args()
    build(args.notebook)
