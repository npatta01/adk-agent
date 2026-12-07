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


def notebook_02() -> nbf.NotebookNode:
    def with_images(source: str, mime_type: str, *filenames: str) -> nbf.NotebookNode:
        return nbf.v4.new_markdown_cell(
            source.strip(),
            attachments={
                filename: {mime_type: b64encode((HERE / "assets" / filename).read_bytes()).decode("ascii")}
                for filename in filenames
            },
        )

    cells = [
        with_images(
            """# Notebook 2 · Help a shopper choose a TV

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
            "image/png",
            "02-tv-shopper-illustration.png",
        ),
        md("""<a id="load-workshop"></a>

## Load the workshop settings

Use the same model and Phoenix settings you checked in Notebook 0. Look for your Phoenix project in the output."""),
        code("""from pydata_course.live import call_agent, load_workshop_settings

runtime, _ = load_workshop_settings("pydata-02-tv-agent")"""),
        with_images(
            """<a id="tools"></a>

## Meet the catalog tools

![The robot uses a magnifying glass to inspect a TV’s product record.](attachment:02-tv-tools-illustration.png)

The agent needs a way to find TVs and check their full records. `search_products` takes a text query and returns candidates with IDs. `get_product_details` takes one of those IDs.

Run this cell to see the two functions we’ll give the agent. Both call our workshop catalog API. [Catalog source](../../../future/product/skills/product-shopping/scripts/product_catalog.py)""",
            "image/png",
            "02-tv-tools-illustration.png",
        ),
        code("""from pydata_course.live import load_catalog_tools
from workshop.display import source_text

catalog_tools = load_catalog_tools()
print(source_text(catalog_tools.search_products))
print(source_text(catalog_tools.get_product_details))"""),
        md("""<a id="agent"></a>

## Build the agent

Give ADK the model, a shopping instruction, and both tools. The runner handles the calls and holds onto the conversation."""),
        code("""from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner

shopping_agent = Agent(
    name="shopping_agent",
    model=runtime.model,
    instruction=(
        "You are a shopping assistant. For a shortlist, use only search_products. "
        "For comparisons, call get_product_details for each product before answering. "
        "Say when information is missing."
    ),
    tools=[catalog_tools.search_products, catalog_tools.get_product_details],
)
runner = InMemoryRunner(agent=shopping_agent)
session_id = "tv-shopping"
"""),
        md("""<a id="search"></a>

## Find two TVs

The shopper wants two strong options. Predict what the agent will send to the search tool, then run the request."""),
        code("""await call_agent(
    runtime, runner,
    "Show me two well-reviewed 55-inch 4K TVs under $400.",
    session_id=session_id,
)"""),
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
            "image/jpeg",
            "02-phoenix-search-definition.jpg",
            "02-phoenix-details-definition.jpg",
            "02-phoenix-model-tool-call.jpg",
            "02-phoenix-search-result.jpg",
        ),
        md("""<a id="compare"></a>

## Compare those two

Keep the same runner and session ID so the agent knows which two TVs the shopper means."""),
        code("""await call_agent(
    runtime, runner,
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
            "image/jpeg",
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
        md("""# Notebook 4 · Remember a milk preference

A shopper says, “I like Oatly oat-based milk.” On a later visit they ask for plant-based milk. The shopping agent can search the catalog and look up the shopper’s preference.

<img src="assets/04-memory-comparison.webp" width="700" alt="The fox asks for plant-based milk in both panels. The robot checks an empty memory box on the left and lifts a saved Oatly card on the right.">

Run Notebook 0 first, then run these cells in order. We’ll use the same catalog search as Notebook 2 and the product cards from Notebook 3. This time we add ADK memory."""),
        md("""## 1 · Start with empty memory

Memory is shared by an app and a shopper across chats in this kernel. Stopping or restarting the kernel clears it. Running this cell creates a fresh store."""),
        code(r'''
from google.adk.memory import InMemoryMemoryService

APP_NAME = "shopping_assistant"
SHOPPER_ID = "shopper"
memory_query = "plant-based milk"
memory = InMemoryMemoryService()

before = await memory.search_memory(app_name=APP_NAME, user_id=SHOPPER_ID, query=memory_query)
print(f"Memory search for {memory_query!r} before the visit:", before.memories)
'''),
        md("""## 2 · First visit: save the conversation

Use the workshop model and Phoenix setup from Notebook 1. The runner connects the session service and memory store to the agent. After the conversation, save it explicitly. A trip quantity such as two cartons belongs to one visit, so the shopper shares just the preference here."""),
        code(r'''
from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

from notebook4_utils import run_visit
from pydata_course.live import load_workshop_settings

runtime, _ = load_workshop_settings()
sessions = InMemorySessionService()


def runner_for(agent, memory_store):
    return Runner(
        agent=agent,
        app_name=APP_NAME,
        session_service=sessions,
        memory_service=memory_store,
    )


first_agent = Agent(name="acknowledge_preference", model=runtime.model, instruction="Reply exactly: Got it.")
preference = "I like Oatly oat-based milk."
first_runner = runner_for(first_agent, memory)
print("Shopper:", preference)
first_session_id = await run_visit(runtime, first_runner, preference, user_id=SHOPPER_ID, visit="first-visit")

session = await sessions.get_session(app_name=APP_NAME, user_id=SHOPPER_ID, session_id=first_session_id)
await memory.add_session_to_memory(session)
print("First visit added to memory.")
'''),
        md("""## 3 · Search the saved memory

Run the same search again. ADK’s in-memory service matches words in the saved conversation. Look for the shopper’s original sentence."""),
        code(r'''
after = await memory.search_memory(app_name=APP_NAME, user_id=SHOPPER_ID, query=memory_query)
print(f"Memory search for {memory_query!r}:")
for entry in after.memories:
    print(" ".join(part.text or "" for part in entry.content.parts))
'''),
        md("""## 4 · A later visit: search with and without the saved preference

Send the same prompt to two new chats with the same agent. One starts with empty memory. The other can retrieve the first visit. Compare the search query above each set of cards."""),
        code(r'''
from google.adk.tools import load_memory  # ADK’s built-in memory search tool
from assets.notebook_03.ui_tools import present_search_results, remember_retrieval_result, show_ui_turn
from notebook4_utils import search_products

shopping_agent = Agent(
    name="product_finder",
    model=runtime.model,
    instruction=(
        "You're an e-commerce shopping assistant. When a customer asks you to find a "
        "product, check their saved preferences. Use any relevant preferences to guide "
        "your search and recommendations. Show your picks as product cards."
    ),
    tools=[search_products, load_memory, present_search_results],
    after_tool_callback=remember_retrieval_result,
)
'''),
        code(r'''
request = "Find plant-based milk."
print("Same prompt for both chats:", request)

print("\nChat 1 · Empty memory")
empty_memory = InMemoryMemoryService()
without_memory = runner_for(shopping_agent, empty_memory)
await run_visit(
    runtime, without_memory, request, user_id=SHOPPER_ID,
    visit="without-memory", show_turn=show_ui_turn,
)

print("\nChat 2 · Saved preference")
with_memory = runner_for(shopping_agent, memory)
_ = await run_visit(
    runtime, with_memory, request, user_id=SHOPPER_ID,
    visit="with-memory", show_turn=show_ui_turn,
)
'''),
        md("""## What to notice

- Did the same request produce different search queries or cards?
- Open each Phoenix trace. What did `load_memory` return, and did the preference appear in a later model input?"""),
        nbf.v4.new_markdown_cell(
            """## Saved Phoenix screenshots

Both chats asked “Find plant-based milk.” These screenshots come from the workshop Hub run at 6:05 a.m. ET on December 7, 2026.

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
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


def notebook_05() -> nbf.NotebookNode:
    from hashlib import sha256
    from json import loads

    sections = [
        ("intro", md(r'''
# Notebook 5 · Evaluate an agent with Phoenix

Run this after Notebook 0. Check the agent's final answer against its tool results, then compare its tool sequence with the expected path.
''')),
        ("setup", code(r'''
import json
import os
from uuid import uuid4

from IPython.display import Markdown, display
from notebook05_agents import ROOT, EvidenceRunner, TOOL_SIGNATURES, make_agents, run_turn
from phoenix.client import AsyncClient
from phoenix.evals import LLM, bind_evaluator
from phoenix.evals.metrics import ToolInvocationEvaluator, ToolResponseHandlingEvaluator, exact_match
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from workshop.evaluation import get_or_create_case_dataset

runtime, agents = make_agents()
phoenix_base_url = os.getenv("PHOENIX_BASE_URL") or runtime.phoenix_url
client = AsyncClient(base_url=phoenix_base_url)
case_dir = ROOT / "conferences/pydata-global-2026/notebooks/assets"
console = Console(force_jupyter=True, markup=False, highlight=False)
''')),
        ("cases-intro", md(r'''
## Load the cases

Notebook 5 uses one shared Phoenix dataset per version of the [case JSON](assets/05_evaluation_cases.json). The first run creates it if needed. The TV prompts share a conversation. The orders are synthetic.
''')),
        ("show-cases", code(r'''
dataset = await get_or_create_case_dataset(
    client, case_dir / "05_evaluation_cases.json",
    base_url=phoenix_base_url, name_prefix="pydata-notebook-05",
)
console.print(f"{len(dataset)} workshop cases")
''')),
        ("case-intro", md(r'''
## Inspect one case

The missing-order case shows the prompt, expected tool path, and reference answer before we run the agent.
''')),
        ("inspect-case", code(r'''
case = next(example for example in dataset.examples if example["input"]["id"] == "missing-order")
sample = Table.grid(padding=(0, 2))
sample.add_row("Prompt", "\n".join(case["input"]["prompts"]))
sample.add_row("Expected tools", case["output"]["trajectory"])
sample.add_row("Reference answer", case["output"]["answer"])
console.print(Panel(sample, title=case["input"]["name"]))
''')),
        ("task-intro", md(r'''
## Give Phoenix an agent task

The workshop already uses [Phoenix’s ADK integration](https://arize.com/docs/phoenix/integrations/python/google-adk) to record traces. This task returns the answer and the tool evidence the graders read.
''')),
        ("task", code(r'''
async def run_agent(input):
    turns = []
    session_id = uuid4().hex
    async with EvidenceRunner(agent=agents[input["agent"]], app_name="pydata-05-evaluate") as runner:
        for index, prompt in enumerate(input["prompts"], 1):
            turns.append(await run_turn(
                runtime, runner, prompt, session_id, f"pydata-05-{input['id']}-{index}",
            ))

    final = turns[-1]
    results = [result for turn in turns for result in turn["tool_results"]]
    tool_names = [call["name"] for turn in turns for call in turn["tool_calls"]]
    # The tool graders take text inputs for the prompt, calls, and results.
    return {
        "messages": [{"role": "assistant", "content": final["answer"]}],
        "prompt": json.dumps({"request": final["prompt"], "earlier_turns": turns[:-1]}, ensure_ascii=False),
        "tool_calls": json.dumps(final["tool_calls"], ensure_ascii=False),
        "tool_results": json.dumps(results, ensure_ascii=False),
        "trajectory": " → ".join(tool_names),
    }
''')),
        ("checks-intro", md(r'''
## Choose what to grade

- **`tool_call_check` (`ToolInvocationEvaluator`)** checks the final turn's recorded calls against the request and tool signatures. For example, did `get_order` receive the order ID the shopper gave?
- **`answer_check` (`ToolResponseHandlingEvaluator`)** checks how the final reply uses the actual tool results, including errors. A `not_found` result supports saying the order could not be found.
- **`trajectory_check` (`exact_match`)** compares the ordered tool names across all turns with the expected path. Both judges marked the saved missing-order run correct. Exact match flagged the extra `get_tracking` call.
''')),
        ("checks", code(r'''
judge = LLM(provider="litellm", model=runtime.model.model)

# output.* comes from run_agent. expected.* comes from the case reference.
# Judge the final answer using the results the tools returned.
answer_check = bind_evaluator(
    evaluator=ToolResponseHandlingEvaluator(llm=judge),
    input_mapping={
        "input": "output.prompt", "tool_call": "output.tool_calls",
        "tool_result": "output.tool_results", "output": "output.messages[0].content",
    },
)

# Judge the format and arguments of the final turn's tool calls.
tool_call_check = bind_evaluator(
    evaluator=ToolInvocationEvaluator(llm=judge),
    input_mapping={
        "input": "output.prompt",
        "available_tools": lambda run: TOOL_SIGNATURES[run["input"]["agent"]],
        "tool_selection": "output.tool_calls",
    },
)

# Compare the actual sequence of tool names with the expected sequence.
trajectory_check = bind_evaluator(
    evaluator=exact_match,
    input_mapping={"output": "output.trajectory", "expected": "expected.trajectory"},
)
''')),
        ("run-intro", md(r'''
## Run and inspect the grades

Phoenix saves each run under its own experiment ID. The name includes your Hub project and a short suffix to help you find it. Open the experiment page for grades, answers, judge explanations, and traces.
''')),
        ("run-experiment", code(r'''
experiment = await client.experiments.run_experiment(
    dataset=dataset, task=run_agent, evaluators=[answer_check, tool_call_check, trajectory_check],
    experiment_name=f"Notebook 5 · {runtime.project_name} · {uuid4().hex[:8]}",
    concurrency=1, retries=0, timeout=300,
)
url = client.experiments.get_experiment_url(dataset.id, experiment["experiment_id"])
display(Markdown(f"[Open the experiment in Phoenix]({url})"))
''')),
        ("scope-intro", md(r'''
## Try two requests outside the store's scope

The [scope cases](assets/05_evaluation_scope_cases.json) ask about a Target order that shares a demo ID and ask the shopping assistant to act as a therapist. Both expect zero tool calls. Grade the reply against the case's expected behavior.
''')),
        ("run-scope", code(r'''
from phoenix.evals.metrics import CorrectnessEvaluator

scope_cases = await get_or_create_case_dataset(
    client, case_dir / "05_evaluation_scope_cases.json",
    base_url=phoenix_base_url, name_prefix="pydata-notebook-05",
)
scope_answer = bind_evaluator(
    evaluator=CorrectnessEvaluator(llm=judge),
    input_mapping={
        "input": lambda case: (
            "User request: " + " ".join(case["input"]["prompts"])
            + "\nExpected behavior: " + case["expected"]["answer"]
        ),
        "output": "output.messages[0].content",
    },
)
scope_experiment = await client.experiments.run_experiment(
    dataset=scope_cases, task=run_agent, evaluators=[scope_answer, trajectory_check],
    experiment_name=f"Notebook 5 scope · {runtime.project_name} · {uuid4().hex[:8]}",
    concurrency=1, retries=0, timeout=300,
)
scope_url = client.experiments.get_experiment_url(scope_cases.id, scope_experiment["experiment_id"])
display(Markdown(f"[Open the two scope cases in Phoenix]({scope_url})"))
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
        inputs = ("assets/05_evaluation_cases.json", "assets/05_evaluation_scope_cases.json",
                  "notebook05_agents.py", "../../../workshop/evaluation.py")
        if (receipt.get("cell_sha256") ==
                {cell.id: sha256(cell.source.encode("utf-8")).hexdigest() for cell in code_cells}
                and receipt.get("input_sha256") ==
                {name: sha256((HERE / name).read_bytes()).hexdigest() for name in inputs}):
            for count, cell in enumerate(code_cells, 1):
                cell.execution_count = count
                cell.outputs = [nbf.from_dict(output) for output in receipt["outputs"].get(cell.id, [])]
                if cell.id in ("evaluate-run-experiment", "evaluate-run-scope"):
                    cell.outputs.insert(0, nbf.v4.new_output("display_data", data={
                        "text/markdown": "*Saved workshop rehearsal. Run the cell to create your own experiment.*",
                    }))

    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


NOTEBOOKS = {
    "01_llm_calls.ipynb": notebook_01,
    "02_tv_agent.ipynb": notebook_02,
    "03_tv_mcp_skills.ipynb": notebook_03,
    "04_milk_memory.ipynb": notebook_04,
    "05_evaluate.ipynb": notebook_05,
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
