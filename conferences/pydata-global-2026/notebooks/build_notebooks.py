"""Build the PyData Global attendee notebooks from readable cell sources.

Run from the repository root or this directory with a Python environment that
contains ``nbformat``. This command writes source notebooks.
The checked-in Notebooks 1 and 3 also contain outputs from their Hub rehearsals.
"""

from __future__ import annotations

import argparse
from base64 import b64encode
from pathlib import Path

import nbformat as nbf


HERE = Path(__file__).resolve().parent


def md(text: str) -> nbf.NotebookNode:
    return nbf.v4.new_markdown_cell(text.strip())


def code(text: str) -> nbf.NotebookNode:
    return nbf.v4.new_code_cell(text.strip())


def notebook_01() -> nbf.NotebookNode:
    assets = HERE / "assets"
    initial_trace_image = assets / "01-phoenix-initial-request-messages-20261206.jpg"
    initial_usage_image = assets / "01-phoenix-initial-request-usage-20261206.jpg"
    trace_image = assets / "01-phoenix-follow-up-with-history-metadata-messages-20261206.jpg"
    cells = [
        md("""# Notebook 1 · Direct LLM calls and context

<img src="../part1/assets/fox-tv-request-v1.png" width="340" alt="A fox shopper asks a teal robot about a TV.">

A shopper asks, “What does 4K mean?” Then comes “How does that compare with 1080p?” Try the follow-up twice and see what the model has to go on.

Run the cells in order in the workshop Hub to get your own answers and trace links.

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

Load the model and tracing settings you checked in Notebook 0. On the Hub, your Phoenix project has the same name as your workshop username."""),
        code(r'''
from pydata_course.live import load_workshop_settings

runtime, model_options = load_workshop_settings()
'''),
        md("""> **Takeaway**
>
> The setup cell shows which Phoenix project will receive your traces."""),
        md("""<a id="initial-request"></a>

## Send an initial request

Ask “What does 4K mean?” The system message tells the model to act as a shopping assistant. LiteLLM’s `completion()` sends both messages. The `with` block records the call in Phoenix."""),
        code(r'''
from litellm import completion
from pydata_course.live import show_direct_model_result, trace_litellm_call

system_message = {"role": "system", "content": "You are a helpful ecommerce assistant."}
first_messages = [
    system_message,
    {"role": "user", "content": "What does 4K mean?"},
]

with trace_litellm_call(runtime, first_messages, trace_name="pydata-01-llm-turn-1") as record:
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
    runtime, followup_messages,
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
    runtime, conversation,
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
        nbf.v4.new_markdown_cell(
            """### A trace from a live run

This is the **Messages** view for the follow-up with history from the same Hub rehearsal. Look for the assistant’s earlier answer between the two user messages.

This call used **157 input tokens** and **241 output tokens**. Phoenix estimated **$0.0004** for the call. Open **Attributes** to see the model and why it stopped. [Open this trace in Phoenix](https://phoenix.np-training.dev/redirects/traces/89d7d222e82e51a284675842f7a47dfd)

![Phoenix Messages view showing the request settings, four input messages, and the assistant’s 4K and 1080p comparison.](attachment:01-phoenix-follow-up-with-history-metadata-messages-20261206.jpg)""",
            attachments={trace_image.name: {"image/jpeg": b64encode(trace_image.read_bytes()).decode("ascii")}},
        ),
        md("""<a id="what-we-did"></a>

## What we did

- We sent a question and a system instruction in a direct model call.
- We tried the same follow-up on its own and with the earlier exchange.
- We checked both requests in Phoenix to see what the model received.

Next, we’ll use an ADK agent with Python tools to search for and compare TVs."""),
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


def notebook_03() -> nbf.NotebookNode:
    trace_assets = HERE / "assets" / "notebook_03"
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
- Give the agent a Skill with instructions for researching products.
- Inspect a live run to see the tools and Skill the agent used.

## Contents

1. [Load the workshop settings](#settings)
2. [Connect to MCP tools](#mcp)
3. [Add the product-research Skill](#skill)
4. [Find two TVs](#tv)
5. [Inspect the trace](#traces)
6. [What we did](#recap)"""),
        md("""<a id="settings"></a>
## Load the workshop settings

Load the model and tracing settings from Notebook 0. The output names your Phoenix project."""),
        code("""from pydata_course.live import load_workshop_settings

runtime, _ = load_workshop_settings()"""),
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
        md("""<a id="skill"></a>
## Add the product-research Skill

A Skill is a reusable set of instructions. Read the procedure from the `SKILL.md` file we’ll load. It starts with a broad query, keeps the shopper’s constraints, and explains when to refine the search."""),
        code("""from pathlib import Path
from workshop import show_skill

skill_dir = Path("assets/notebook_03/product-research")
show_skill(skill_dir / "SKILL.md")"""),
        md("""Give the agent the Skill. After the agent loads it, ADK offers the two MCP catalog tools and the tool that displays product cards."""),
        code("""from uuid import uuid4

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.adk.tools.skill_toolset import SkillToolset

from assets.notebook_03.ui_tools import (
    ShoppingRunner, present_search_results, remember_retrieval_result,
    run_adk_turn_live, show_shopping_turn,
)

mcp_tools = McpToolset(
    connection_params=StreamableHTTPConnectionParams(url=mcp_url),
    tool_filter=["search_products", "product_details"],
)
product_skill = load_skill_from_dir(skill_dir)
shopping_tools = SkillToolset(
    skills=[product_skill],
    additional_tools=[mcp_tools, present_search_results],
)
agent = Agent(
    name="shopping_agent", model=runtime.model,
    instruction="Help the shopper research products. Use the presentation tool to show a shortlist when useful.",
    tools=[shopping_tools], after_tool_callback=remember_retrieval_result,
)
runner = ShoppingRunner(agent=agent, app_name="pydata-tv-mcp-skill")"""),
        md("""> **Takeaway**
>
> MCP supplies the operations. The Skill gives the agent a procedure for using them."""),
        md("""<a id="tv"></a>
## Find two TVs

Start with Notebook 2’s TV search and ask the agent to fetch details for both matches before showing them."""),
        code("""tv_prompt = (
    "Find two highly rated 55-inch 4K TVs under $400. Show me the two strongest "
    "matches, prioritizing rating and number of reviews. "
    "Fetch details for both before showing them."
)
try:
    tv = await run_adk_turn_live(
        runtime, runner, tv_prompt, session_id=uuid4().hex, trace_name="pydata-03-tv-search",
    )
    show_shopping_turn(runner.events, tv)
finally:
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
- Loaded a product-research Skill that guides the agent’s use of those tools.
- Followed the TV search, the detail lookups, and the call that displayed the two cards in Phoenix.

Next, we’ll explore how an agent can remember a shopper’s preference across fresh chats."""),
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


NOTEBOOKS = {
    "01_llm_calls.ipynb": notebook_01,
    "03_tv_mcp_skills.ipynb": notebook_03,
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
