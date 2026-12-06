"""Build the four canonical, learner-friendly ADK workshop notebooks."""

from __future__ import annotations

import base64
from pathlib import Path
from textwrap import dedent

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"
ASSETS = NOTEBOOKS / "assets" / "mcp-workshop"
FUNDAMENTALS_ASSETS = NOTEBOOKS / "assets" / "fundamentals"
ORDER_ASSETS = NOTEBOOKS / "assets" / "orders"
OPTIMIZATION_ASSETS = NOTEBOOKS / "assets" / "optimizations"
ARCHITECTURE_ASSETS = NOTEBOOKS / "assets" / "architectures"


def md(text: str):
    return new_markdown_cell(dedent(text).strip())


def code(text: str):
    return new_code_cell(dedent(text).strip())


def setup_note(text: str):
    return md(text + "\n\n" + dedent("""
        Open [the workshop Phoenix viewer](https://phoenix.np-training.dev) with the
        shared viewer login supplied by the instructor. Hosted tracing uses the configured
        workshop writer key; you do not need a Phoenix account or a key in a notebook cell.
        Use only the supplied examples: workshop traces are visible to the whole class.
        """).strip())


def setup_cell(workshop_imports: str, app_name: str, adk_imports: str = ""):
    import_block = dedent(workshop_imports).strip()
    adk_import_block = dedent(adk_imports).strip()
    adk_imports_source = f"{adk_import_block}\n" if adk_import_block else ""
    return code(
        "import helper\n"
        "helper.setup()\n\n"
        "from google.adk.agents import Agent\n"
        f"{adk_imports_source}"
        f"{import_block}\n\n"
        f'workshop = setup_workshop("{app_name}")'
    )


def attached_trace(title: str, image_path: Path, notes: str, takeaway: str):
    filename = image_path.name
    cell = md(
        f"""
        #### 🔎 {title} · reference trace

        ![{title}](attachment:{filename})

        **Reference capture:** This screenshot comes from the earlier Gemini run. Your OpenRouter run creates a new trace and may use different calls or token counts.

        **What to notice**

        {notes}

        **Takeaway:** {takeaway}
        """
    )
    if image_path.is_file():
        mime_type = (
            "image/svg+xml" if image_path.suffix.casefold() == ".svg" else "image/png"
        )
        cell.attachments = {
            filename: {
                mime_type: base64.b64encode(image_path.read_bytes()).decode("ascii")
            }
        }
    return cell


def notebook(cells):
    return new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.12"},
        },
    )


def fundamentals():
    return notebook(
        [
            md(
                """
                # 01 · ADK Fundamentals

                ## 🎯 Goal

                Build one small agent and watch the loop: the model reads the instruction,
                chooses a tool, sees the result, and answers.

                You do not need to understand every ADK feature today. We are learning one
                dependable pattern at a time.
                """
            ),
            setup_note("## 🧰 Setup\n\nOne import cell prepares OpenRouter and Phoenix tracing."),
            setup_cell(
                "from workshop import get_store_hours, run_agent, setup_workshop, show_json, show_source, show_text",
                "adk-fundamentals",
            ),
            md(
                """
                ## Scenario

                We will answer one concrete customer question with one focused instruction.
                """
            ),
            code(
                """
                STORE_PROMPT = "When does Seattle Downtown close on Saturday?"
                STORE_INSTRUCTION = (
                    "Help customers with store-hour questions. "
                    "Use the available tool and only report returned information."
                )
                show_text("Customer request", STORE_PROMPT)
                show_text("System instruction", STORE_INSTRUCTION)
                """
            ),
            md(
                """
                ## Mechanism: inspect the tool, then build the agent

                An agent needs a model, a clear instruction, and useful tools.
                """
            ),
            code(
                """
                from workshop.tools import _STORE_HOURS

                show_json(_STORE_HOURS)
                """
            ),
            code(
                """
                # Inspect the reusable procedure before connecting it to the agent.
                show_source(get_store_hours)
                """
            ),
            code(
                """
                store_agent = Agent(
                    name="store_agent",
                    model=workshop.model,
                    instruction=STORE_INSTRUCTION,
                    tools=[get_store_hours],
                )
                """
            ),
            md("## Run\n\n▶️ Send the shared Store request through the agent."),
            code(
                """
                fundamentals_result = await run_agent(
                    store_agent,
                    STORE_PROMPT,
                    session_id="01-adk-fundamentals",
                    trace_name="01-adk-fundamentals-store-hours",
                )
                """
            ),
            md(
                """
                ## 🔎 Inspect

                The run displays a clickable link to the exact Phoenix trace. Look for
                **model → tool → model**: that is the basic agent loop.
                """
            ),
            attached_trace(
                "Store agent tool call",
                FUNDAMENTALS_ASSETS / "phoenix-store-agent-loop.png",
                "Model call 1 returns a structured function-call request: it chooses `get_store_hours` and supplies structured arguments.",
                "The first LLM call decides what to do; it does not answer the customer yet.",
            ),
            attached_trace(
                "Store agent tool definition",
                FUNDAMENTALS_ASSETS / "phoenix-store-tool-definition.png",
                "The model context includes only the tool name, description, and JSON input schema before the model chooses how to call it.\n\nThe model does not know whether the tool uses an API, a database, or an internal lookup.",
                "Good tool names, descriptions, and schemas are the complete interface the model reasons over.",
            ),
            md(
                """
                The tool returns the store-hours record, which is appended to the message history before model call 2 reads it and writes the grounded answer.
                """
            ),
            attached_trace(
                "Store agent grounded answer",
                FUNDAMENTALS_ASSETS / "phoenix-store-grounded-answer.png",
                "Model call 2 reads the returned store hours and writes the grounded answer.",
                "The tool result becomes message history, allowing the second LLM call to answer from evidence.",
            ),
            md(
                """
                ## Trace-reading recap

                These counts describe the earlier reference screenshots. The live OpenRouter
                counts are printed by your run above.

                - **Calls:** 2 LLM calls and 1 tool call
                - **Model call 1:** 174 total tokens = 143 prompt + 31 completion
                - **Model call 2:** 249 total tokens = 236 prompt + 13 completion

                The tool call itself has no LLM prompt/completion split.
                """
            ),
            md(
                """

                ## ✅ Checkpoint

                Nice work—you built and traced a grounded ADK agent. That small loop is the
                foundation for everything that follows.
                """
            ),
        ]
    )


def local_orders():
    return notebook(
        [
            md(
                """
                # 02 · Order Agent with Local Tools

                ## 🎯 Goal

                Build a useful Order agent with two ordinary Python functions and inspect how
                a multi-step request moves through the agent loop.
                """
            ),
            setup_note("## 🧰 Setup\n\nThe workshop helper keeps credentials and tracing out of the lesson."),
            setup_cell(
                "from workshop import get_order, list_orders, run_agent, setup_workshop, show_source, show_text",
                "order-agent-local-tools",
            ),
            md(
                """
                ## Scenario

                We will ask the same precise Order question in every comparison notebook.
                """
            ),
            code(
                """
                ORDER_PROMPT = (
                    "Find my most recent order from July 1 through July 31, 2026. "
                    "Tell me its status, total, and every item's name and quantity."
                )
                BASE_INSTRUCTION = (
                    "Help customers answer order questions using the available tools. "
                    "Use only returned information, and clearly say when information is missing."
                )
                show_text("Customer request", ORDER_PROMPT)
                show_text("System instruction", BASE_INSTRUCTION)
                """
            ),
            md(
                """
                ## Mechanism: meet the tools

                `list_orders` finds summaries. `get_order` retrieves the full record for one
                returned ID. The functions hide HTTP details, but we can still inspect their
                real source.
                """
            ),
            code("show_source(list_orders)"),
            code("show_source(get_order)"),
            code(
                """
                order_agent = Agent(
                    name="order_agent",
                    model=workshop.model,
                    instruction=BASE_INSTRUCTION,
                    tools=[list_orders, get_order],
                )
                """
            ),
            md("## Run\n\n▶️ Send the shared Order request through the local-tool baseline."),
            code(
                """
                show_text("Customer request", ORDER_PROMPT)
                local_result = await run_agent(
                    order_agent,
                    ORDER_PROMPT,
                    session_id="02-local-order-tools",
                    trace_name="02-order-local-tools",
                )
                """
            ),
            md(
                """
                ## 🔎 Inspect the five-boundary loop

                Follow the six captured views in order. The request crosses five boundaries:
                **LLM call → tool call → LLM call → tool call → LLM call**.
                """
            ),
            attached_trace(
                "Order trace overview",
                ORDER_ASSETS / "phoenix-order-trace-overview.png",
                "The complete trace makes the five-boundary sequence visible: 3 LLM calls and 2 tool calls, both ordinary Python functions.",
                "A two-tool workflow requires a new model decision after each intermediate result.",
            ),
            attached_trace(
                "Order tool definitions",
                ORDER_ASSETS / "phoenix-order-tool-definitions.png",
                "The model context contains the `list_orders` and `get_order` names, descriptions, and JSON input schemas.",
                "The model reasons from the published contracts—not from the Python implementation you inspected above.",
            ),
            attached_trace(
                "list_orders result",
                ORDER_ASSETS / "phoenix-list-orders-result.png",
                "The first tool call receives the requested date range and returns order summaries, including the ID needed for the next decision.",
                "The summary response is intermediate evidence: it identifies the order, but it is not detailed enough for the final answer.",
            ),
            attached_trace(
                "Order context growth",
                ORDER_ASSETS / "phoenix-order-context-growth.png",
                "Later model calls include the earlier tool results in message history, so context and prompt-token usage grow.",
                "With direct tool calls, each result returns through the agent and makes the next model prompt larger.",
            ),
            attached_trace(
                "get_order result",
                ORDER_ASSETS / "phoenix-get-order-result.png",
                "The second tool call receives the selected order ID and returns the full record.",
                "Only the full record provides the item-level evidence requested by the customer.",
            ),
            attached_trace(
                "Order final answer",
                ORDER_ASSETS / "phoenix-order-final-answer.png",
                "The final model call reads both tool results and writes the grounded answer.",
                "The answer is grounded because every reported status, total, name, and quantity came from tool output.",
            ),
            md(
                """
                The table describes the earlier reference capture; your live OpenRouter
                token counts can differ.

                | Step | Boundary | Evidence | Tokens |
                | --- | --- | --- | --- |
                | 1 | LLM call | Chooses `list_orders` | 283 total |
                | 2 | Tool call | Date range in; summaries out | Output becomes context for model call 2 |
                | 3 | LLM call | Reads summaries; chooses `get_order` | 567 total = 541 prompt + 26 completion |
                | 4 | Tool call | Order ID in; full record out | Output becomes context for model call 3 |
                | 5 | LLM call | Reads both results; writes answer | 1,206 total = 1,081 prompt + 125 completion |

                The later model calls include the earlier tool results in message history, so
                context and prompt-token usage grow. Tool output is not model completion text;
                it is evidence appended to the conversation before the next model call.

                ## ✅ Checkpoint

                Great start—you now have a complete Order agent and a fair baseline for the
                next notebook.
                """
            ),
        ]
    )


def optimized_orders():
    direct_image = ASSETS / "05-order-mcp-context.png"
    code_image = OPTIMIZATION_ASSETS / "03-code-mode-discovery-execution.svg"
    code_trace_image = OPTIMIZATION_ASSETS / "03-code-mode-trace-search-execute.png"
    code_tools_image = OPTIMIZATION_ASSETS / "03-code-mode-tools-and-answer.png"
    skill_image = ASSETS / "05-order-skill-sequence.png"
    local_flow_image = OPTIMIZATION_ASSETS / "03-local-flow-and-answer.png"
    local_tools_image = OPTIMIZATION_ASSETS / "03-local-tool-definitions.png"
    direct_schema_image = OPTIMIZATION_ASSETS / "03-direct-mcp-verbose-schema.png"
    skill_bootstrap_image = OPTIMIZATION_ASSETS / "03-skill-bootstrap-tools.png"
    skill_domain_image = OPTIMIZATION_ASSETS / "03-skill-domain-tools.png"
    return notebook(
        [
            md(
                """
                # 03 · Order Agent Optimizations

                ## 🎯 Goal

                Solve the same Order request four ways, then compare the traces. Nothing here
                changes the customer task—the architecture is the only variable.
                """
            ),
            setup_note("## 🧰 Setup\n\nWe import the small pieces used in this comparison."),
            setup_cell(
                "from workshop import (\n"
                "    ORDER_SKILL,\n"
                "    close_mcp_tools,\n"
                "    get_order,\n"
                "    list_orders,\n"
                "    order_code_from_mcp,\n"
                "    order_tools_from_mcp,\n"
                "    run_agent,\n"
                "    setup_workshop,\n"
                "    show_comparison,\n"
                "    show_skill,\n"
                "    show_source,\n"
                "    show_text,\n"
                ")",
                "order-agent-optimizations",
                adk_imports=(
                    "from google.adk.skills import load_skill_from_dir\n"
                    "from google.adk.tools.skill_toolset import SkillToolset"
                ),
            ),
            md(
                """
                ## Scenario

                Every path receives the same request and the same grounding instruction, so
                the comparison isolates architecture rather than customer intent.
                """
            ),
            code(
                """
                ORDER_PROMPT = (
                    "Find my most recent order from July 1 through July 31, 2026. "
                    "Tell me its status, total, and every item's name and quantity."
                )
                BASE_INSTRUCTION = (
                    "Help customers answer order questions using the available tools. "
                    "Use only returned information, and clearly say when information is missing."
                )
                show_text("Customer request", ORDER_PROMPT)
                show_text("System instruction", BASE_INSTRUCTION)
                """
            ),
            md(
                """
                ## 1 · Local Python tools

                This is the baseline from Notebook 02. The agent receives two ordinary Python
                functions before we introduce MCP. ▶️ Run the shared request.
                """
            ),
            code(
                """
                # Build the local baseline with the two focused Order procedures.
                local_agent = Agent(
                    name="local_order_agent",
                    model=workshop.model,
                    instruction=BASE_INSTRUCTION,
                    tools=[list_orders, get_order],
                )
                local_result = await run_agent(
                    local_agent,
                    ORDER_PROMPT,
                    session_id="03-a-local-tools",
                    trace_name="03-a-order-local-tools",
                )
                """
            ),
            md(
                """
                ## Inspect

                One familiar path is complete. The run above displays its exact Phoenix trace;
                now we change only how tools are supplied.
                """
            ),
            attached_trace(
                "Local tools: complete flow",
                local_flow_image,
                "The trace has three model calls and two tool calls: choose `list_orders`, choose `get_order`, then answer from the returned details.",
                "This is the reference workflow; the next designs should solve the same request without changing its meaning.",
            ),
            attached_trace(
                "Local tools: compact definitions",
                local_tools_image,
                "The model sees two compact Python-tool definitions. In this captured run, the three model calls used 285, 569, and 1,219 tokens.",
                "Small tool contracts leave more of the context window available for the customer's work.",
            ),
            md(
                """
                ## 2 · Direct MCP tools

                MCP lets the server publish tool names, descriptions, input schemas, and calls.
                The server advertises broader ecommerce capabilities, including Product and
                Order tools; `tool_filter` exposes only the two Order tools to this agent.
                """
            ),
            code(
                """
                # Activate only the tools this Order agent needs from the broader catalog.
                mcp_order_tools = order_tools_from_mcp()
                show_source(order_tools_from_mcp)
                """
            ),
            md(
                """
                The helper source makes the connection boundary explicit:

                ```python
                McpToolset(
                    connection_params=StreamableHTTPConnectionParams(url=MCP_ENDPOINT),
                    tool_filter=["list_orders", "get_order"],
                )
                ```
                """
            ),
            code(
                """
                # Build the agent around the filtered MCP toolset.
                direct_mcp_agent = Agent(
                    name="direct_mcp_order_agent",
                    model=workshop.model,
                    instruction=BASE_INSTRUCTION,
                    tools=[mcp_order_tools],
                )
                direct_mcp_result = await run_agent(
                    direct_mcp_agent,
                    ORDER_PROMPT,
                    session_id="03-b-direct-mcp",
                    trace_name="03-b-order-direct-mcp",
                )
                """
            ),
            attached_trace(
                "Direct MCP: same workflow",
                direct_image,
                "The agent sees two remote tool schemas. Each returned result re-enters the agent context before the next decision.",
                "MCP changes how tools are published and shared; it does not eliminate the model → tool → model loop.",
            ),
            attached_trace(
                "Direct MCP: verbose remote schemas",
                direct_schema_image,
                "The remote contract includes detailed parameter and response schemas. The answer uses the same three model calls and two tool calls, but the captured model calls grow to 1,023, 1,674, and 2,924 tokens because more schema text is carried in context.",
                "A richer reusable contract can cost more prompt tokens even when the workflow and final answer stay the same.",
            ),
            md(
                """
                **What changed?** The Local and Direct MCP agents perform the same work and
                return the same grounded answer. In the earlier reference captures, Local tools total
                **2,073 model tokens**, while Direct MCP totals **5,621**. MCP is reusable
                across clients; the trade-off here is that its richer remote schemas are more
                verbose than the small local function definitions.
                """
            ),
            md(
                """
                ## 3 · MCP Code

                The Code Mode server contains the full ecommerce catalog. This Order agent sees
                only two standard Code Mode tools: `search` and `execute`.

                1. Make **one detailed Order search** with the `orders` tag. It returns the names,
                   descriptions, and schemas for just the matching Order tools.
                2. Make **one bounded execution**. The generated program calls those discovered
                   tools internally, and only its final result returns to the agent.

                Product schemas stay out of this agent's active context because the search is
                filtered by tag. This is a **discovery filter, not an authorization boundary**:
                the model is instructed to use only the returned Order contracts. The underlying
                tools remain registered normally on the FastMCP server; Code Mode handles
                discovery and execution.
                """
            ),
            code(
                """
                # Expose the standard discovery and bounded-execution tools.
                order_code_tools = order_code_from_mcp()
                show_source(order_code_from_mcp)
                """
            ),
            md(
                """
                The ADK connection filters the Code Mode surface—not the server's full catalog:

                ```python
                McpToolset(
                    connection_params=StreamableHTTPConnectionParams(url=MCP_CODE_ENDPOINT),
                    tool_filter=["search", "execute"],
                )
                ```
                """
            ),
            code(
                """
                CODE_EXECUTION_GUIDANCE = (
                    'Discover the Order tools with one `search` call using tags=["orders"]. '
                    "Solve the request with `execute`. Follow the discovered schemas exactly. "
                    "Use only the discovered tools through `await call_tool(...)`. Return requested fields as one "
                    "JSON-serializable result; never `print`."
                )
                CODE_INSTRUCTION = BASE_INSTRUCTION + " " + CODE_EXECUTION_GUIDANCE
                show_text("MCP Code instruction", CODE_INSTRUCTION)
                """
            ),
            code(
                """
                # Build an agent that sees only search and execute—not the catalog tools directly.
                code_agent = Agent(
                    name="order_code_agent",
                    model=workshop.model,
                    instruction=CODE_INSTRUCTION,
                    tools=[order_code_tools],
                )
                code_result = await run_agent(
                    code_agent,
                    ORDER_PROMPT,
                    session_id="03-c-mcp-code",
                    trace_name="03-c-order-mcp-code",
                )
                assert 2 <= code_result.tool_calls <= 3, (
                    "MCP Code should use one search and one or two execute attempts."
                )
                assert code_result.tool_names[0] == "search"
                assert all(name == "execute" for name in code_result.tool_names[1:])
                search_arguments = code_result.tool_arguments[0]
                assert search_arguments.get("query"), "Code Mode search needs a query."
                assert search_arguments.get("tags") == ["orders"]
                """
            ),
            md(
                """
                ### Inspect the generated program

                The second model call writes a short Python program and sends it as the
                `code` argument to `execute`. This is model-generated code—not handwritten
                notebook code. We render the final execution attempt below so it is easy to
                read outside Phoenix too.
                """
            ),
            code(
                """
                # Extract the exact Python program the model sent to execute.
                generated_programs = [
                    arguments["code"]
                    for tool_name, arguments in zip(
                        code_result.tool_names,
                        code_result.tool_arguments,
                    )
                    if tool_name == "execute" and isinstance(arguments.get("code"), str)
                ]
                assert generated_programs, "MCP Code did not produce an execution program."
                show_text("Generated Python sent to execute", generated_programs[-1])
                """
            ),
            attached_trace(
                "MCP Code trace: search, then generated execution",
                code_trace_image,
                "The trace has three model calls and two visible MCP tool calls. The first model call requests a tagged `search`; the second writes the Python program rendered above and sends it to `execute`; the third turns the projected JSON result into the customer answer. The captured model calls report 487, 1,074, and 2,196 total tokens.",
                "Code Mode keeps the generated multi-tool workflow inside one bounded execution, while the agent conversation sees discovery and the final projected result.",
            ),
            attached_trace(
                "MCP Code tools and grounded answer",
                code_tools_image,
                "The agent-facing tool list contains only the standard `search` and `execute` contracts. The Order tools remain ordinary registered server tools, but their detailed contracts arrive only through the tagged search. The final response still contains the requested status, total, item names, and quantities.",
                "The model needs a small stable Code Mode interface; it does not need every ecommerce tool schema loaded before the request begins.",
            ),
            attached_trace(
                "MCP Code architecture: discover, then execute",
                code_image,
                "The first visible call searches the full catalog by the `orders` tag and returns detailed contracts for `list_orders` and `get_order`. The second visible call runs one bounded program; intermediate summaries and full order details stay inside execution, while only the final projected result enters the agent conversation.",
                "Observe the context boundary: the agent receives the discovery result and the final projected result—not every ecommerce schema or every intermediate payload. Tag filtering focuses discovery; it is not a security allowlist.",
            ),
            md(
                """
                ## 4 · MCP + Skill

                A Skill adds a reusable procedure for ecommerce shopping orders. If the user
                supplies an order ID, call `get_order` directly; otherwise it can
                discover the right ID, inspect details, and stay grounded. The agent loads
                that guidance when it needs it.
                """
            ),
            code(
                """
                # Load the reusable procedures for the Order workflow.
                order_skill = load_skill_from_dir(ORDER_SKILL.parent)
                show_skill(ORDER_SKILL)
                """
            ),
            code(
                """
                # Activate only the tools that the Skill may call.
                skill_order_tools = order_tools_from_mcp()

                # Combine procedural guidance with the focused MCP tools.
                order_skill_toolset = SkillToolset(
                    skills=[order_skill],
                    additional_tools=[skill_order_tools],
                )
                """
            ),
            code(
                """
                # Give the agent reusable guidance that it can load on demand.
                skill_agent = Agent(
                    name="skill_order_agent",
                    model=workshop.model,
                    instruction=BASE_INSTRUCTION,
                    tools=[order_skill_toolset],
                )
                """
            ),
            code(
                """
                # Run the same request through the Skill design.
                skill_result = await run_agent(
                    skill_agent,
                    ORDER_PROMPT,
                    session_id="03-d-order-skill",
                    trace_name="03-d-order-skill",
                )
                """
            ),
            attached_trace(
                "Skill: complete workflow",
                skill_image,
                "The trace adds discovery and loading before the familiar Order workflow. Those initial model turns explain why this captured run uses more tokens up front.",
                "Skills trade extra discovery and loading turns for reusable guidance that can be selected on demand.",
            ),
            attached_trace(
                "Skill: lightweight bootstrap tools",
                skill_bootstrap_image,
                "Before a Skill is selected, the model sees generic Skill tools such as `list_skills`, `load_skill`, resource loading, and script execution—not every domain tool.",
                "Skill discovery begins with a small generic interface instead of loading every domain procedure immediately.",
            ),
            attached_trace(
                "Skill: exact Order tools after loading",
                skill_domain_image,
                "After `order-support` is loaded, the exact Order tools `list_orders` and `get_order` join the generic Skill tools. The initial discovery turns produce higher token counts in the early turns, then the loaded procedure guides the normal list-then-detail workflow.",
                "Loading a Skill adds its detailed guidance and exact tools only when the current request needs that domain.",
            ),
            md("## 🔎 Comparison"),
            code(
                """
                # Compare the learner-useful signals from all four runs.
                show_comparison([
                    {
                        "Approach": "Local tools", "Visible tools": 2,
                        "Model calls": local_result.model_calls,
                        "Tool calls": local_result.tool_calls,
                        "Tokens": local_result.tokens,
                        "Latency": local_result.latency_seconds,
                    },
                    {
                        "Approach": "Direct MCP", "Visible tools": 2,
                        "Model calls": direct_mcp_result.model_calls,
                        "Tool calls": direct_mcp_result.tool_calls,
                        "Tokens": direct_mcp_result.tokens,
                        "Latency": direct_mcp_result.latency_seconds,
                    },
                    {
                        "Approach": "MCP Code", "Visible tools": 2,
                        "Model calls": code_result.model_calls,
                        "Tool calls": code_result.tool_calls,
                        "Tokens": code_result.tokens,
                        "Latency": code_result.latency_seconds,
                    },
                    {
                        "Approach": "MCP + Skill", "Visible tools": "On demand",
                        "Model calls": skill_result.model_calls,
                        "Tool calls": skill_result.tool_calls,
                        "Tokens": skill_result.tokens,
                        "Latency": skill_result.latency_seconds,
                    },
                ])
                """
            ),
            md(
                """
                ## Conclusion

                - **Local tools** are easy to start with, but each client owns the wrapper.
                - **Direct MCP** makes capabilities reusable across clients.
                - **MCP Code** discovers focused schemas, then keeps intermediate multi-tool work bounded.
                - **Skills** package reusable guidance and load it when needed.

                ## ✅ Checkpoint

                You compared four real designs with one fair request. There is no universal
                winner—the useful question is which design keeps the current job clearest.
                """
            ),
            md(
                """
                ## 🔎 Trace-reading prompt

                Across the four implementations, compare the **LLM/tool boundaries**, how
                **tool schemas in context** shape each trace, and the **total tokens**. What
                changes, and what stays constant?
                """
            ),
            code('await close_mcp_tools()\nprint("✅ MCP connections closed cleanly")'),
        ]
    )


def architectures():
    skills_image = ASSETS / "06-ecommerce-skills.png"
    subagents_image = ASSETS / "06-ecommerce-subagents.png"
    skills_architecture_image = ARCHITECTURE_ASSETS / "04-skills-architecture.svg"
    subagents_architecture_image = ARCHITECTURE_ASSETS / "04-subagents-architecture.svg"
    parent_tools_image = ARCHITECTURE_ASSETS / "04-subagent-parent-tools.png"
    store_result_image = ARCHITECTURE_ASSETS / "04-store-specialist-result.png"
    store_tools_image = ARCHITECTURE_ASSETS / "04-store-specialist-tools.png"
    store_prompt_image = ARCHITECTURE_ASSETS / "04-store-specialist-prompt.png"
    store_answer_image = ARCHITECTURE_ASSETS / "04-store-specialist-grounded-answer.png"
    order_result_image = ARCHITECTURE_ASSETS / "04-order-specialist-result.png"
    order_prompt_image = ARCHITECTURE_ASSETS / "04-order-specialist-prompt.png"
    order_context_image = ARCHITECTURE_ASSETS / "04-order-specialist-context.png"
    parent_context_image = ARCHITECTURE_ASSETS / "04-parent-final-context.png"
    parallel_image = ARCHITECTURE_ASSETS / "04-parallel-delegation-and-answer.png"
    return notebook(
        [
            md(
                """
                # 04 · Agent Design Architectures

                ## 🎯 Goal

                Compare two ways to organize one ecommerce agent: load focused Skills inside
                one agent, or delegate work to specialist subagents.
                """
            ),
            setup_note("## 🧰 Setup\n\nThe same customer request will be used for both designs."),
            setup_cell(
                "from workshop import (\n"
                "    ORDER_SKILL,\n"
                "    STORE_SKILL,\n"
                "    close_mcp_tools,\n"
                "    get_store_hours,\n"
                "    order_tools_from_mcp,\n"
                "    run_agent,\n"
                "    setup_workshop,\n"
                "    show_comparison,\n"
                "    show_text,\n"
                ")",
                "agent-design-architectures",
                adk_imports=(
                    "from google.adk.skills import load_skill_from_dir\n"
                    "from google.adk.tools.skill_toolset import SkillToolset"
                ),
            ),
            md(
                """
                ## Scenario

                The customer asks one mixed question with two independent jobs: look up Store
                hours and inspect an Order. We will answer it first with one shared Skills
                context, then with a parent that delegates to focused specialists.
                """
            ),
            code(
                """
                MIXED_PROMPT = (
                    "When does Seattle Downtown close on Saturday?\\n\\n"
                    "Also, find my most recent order from July 1 through July 31, 2026. "
                    "Tell me its status, total, and "
                    "every item's name and quantity."
                )
                show_text("Customer request", MIXED_PROMPT)
                """
            ),
            md(
                """
                The customer does not ask for an architecture. Both implementations below
                receive this exact same prompt so we can compare only how the work is organized.
                """
            ),
            code(
                """
                SKILLS_INSTRUCTION = (
                    "Help with order and store questions. Use the relevant available guidance "
                    "and report only returned information."
                )
                ORDER_SPECIALIST_INSTRUCTION = (
                    "Complete the delegated Order task with the available tools. "
                    "Return one concise result using only returned information."
                )
                STORE_SPECIALIST_INSTRUCTION = (
                    "Complete the delegated store-hours task with get_store_hours. "
                    "Return one concise grounded result."
                )
                PARENT_INSTRUCTION = (
                    "Delegate Order work to order_specialist and store-hours work to "
                    "store_information_specialist, then combine their returned facts."
                )
                """
            ),
            md(
                """
                ## Part A · One agent with Skills

                Skill discovery stays light. The agent loads full Order or Store guidance only
                when the request needs it. Everything still shares one agent context and loop.

                ▶️ Run the Skills design with the shared request. The design keeps one context
                and adds reusable guidance on demand.
                """
            ),
            attached_trace(
                "Skills architecture",
                skills_architecture_image,
                "One ecommerce agent owns the prompt, conversation history, and model loop. It starts with lightweight Skill descriptions and loads the selected Order or Store procedure and tools into that same context.",
                "Choose Skills when one agent can own the work and should load detailed guidance only for the domains the current request needs.",
            ),
            code(
                """
                # Load both reusable procedures for the mixed request.

                order_skill = load_skill_from_dir(ORDER_SKILL.parent)
                store_skill = load_skill_from_dir(STORE_SKILL.parent)
                """
            ),
            code(
                """
                # Connect the focused Order MCP tools used by the Order Skill.

                skills_order_tools = order_tools_from_mcp()
                """
            ),
            code(
                """
                # Put both Skills and their domain tools behind one on-demand Skill interface.

                ecommerce_skill_tools = SkillToolset(
                    skills=[order_skill, store_skill],
                    additional_tools=[skills_order_tools, get_store_hours],
                )
                """
            ),
            code(
                """
                # Give one agent ownership of the conversation and both procedures.
                ecommerce_skills_agent = Agent(
                    name="ecommerce_skills_agent",
                    model=workshop.model,
                    instruction=SKILLS_INSTRUCTION,
                    tools=[ecommerce_skill_tools],
                )
                """
            ),
            code(
                """
                # Run the shared request through the Skills architecture.
                skills_result = await run_agent(
                    ecommerce_skills_agent,
                    MIXED_PROMPT,
                    session_id="04-a-ecommerce-skills",
                    trace_name="04-a-ecommerce-skills",
                )
                """
            ),
            attached_trace(
                "Skills architecture fallback trace",
                skills_image,
                "One agent owns the conversation and loads both procedures. The selected guidance and tool results share its context.",
                "Skills focus one agent without creating another model boundary, but loaded guidance and results still accumulate in one shared context.",
            ),
            md(
                """
                ## ✅ Checkpoint

                Nice work—you kept one agent and added reusable guidance only when needed.

                """
            ),
            md(
                """

                ## Part B · Parent with specialist subagents

                Each specialist gets its own prompt, tools, context, and loop. The parent owns
                the customer conversation and combines the bounded results.
                """
            ),
            attached_trace(
                "Subagent architecture",
                subagents_architecture_image,
                "The parent sees the Order and Store specialists as two callable tools. Each specialist receives only its delegated question and runs with its own instruction, focused tools, context, and model loop.",
                "Choose subagents when a domain benefits from an isolated working context and the extra model boundary is worth the ownership and separation.",
            ),
            code(
                """
                # Give the parent focused specialists, starting with the Order domain.
                # Build the Order specialist with only the Order MCP tools.
                subagent_order_tools = order_tools_from_mcp()
                order_specialist = Agent(
                    name="order_specialist",
                    model=workshop.model,
                    mode="single_turn",
                    instruction=ORDER_SPECIALIST_INSTRUCTION,
                    tools=[subagent_order_tools],
                )
                """
            ),
            code(
                """
                # Build the Store specialist with only the local store-hours tool.
                store_information_specialist = Agent(
                    name="store_information_specialist",
                    model=workshop.model,
                    mode="single_turn",
                    instruction=STORE_SPECIALIST_INSTRUCTION,
                    tools=[get_store_hours],
                )
                """
            ),
            code(
                """
                # Give the parent both specialists; ADK exposes each one as a callable tool.
                ecommerce_parent = Agent(
                    name="ecommerce_agent",
                    model=workshop.model,
                    instruction=PARENT_INSTRUCTION,
                    sub_agents=[order_specialist, store_information_specialist],
                )
                """
            ),
            code(
                """
                # Run the same request through the parent and its specialists.
                subagent_result = await run_agent(
                    ecommerce_parent,
                    MIXED_PROMPT,
                    session_id="04-b-ecommerce-subagents",
                    trace_name="04-b-ecommerce-subagents",
                )
                """
            ),
            attached_trace(
                "Subagents: compact overview",
                subagents_image,
                "The parent delegates two bounded jobs. Each specialist reasons in a separate context, then returns a concise result.",
                "The parent receives compact domain answers instead of inheriting both specialists' full working histories.",
            ),
            attached_trace(
                "Parent tool definitions",
                parent_tools_image,
                "The parent sees each subagent as a tool with one bounded `request` argument. It does not receive the specialists' internal Order or Store tools.",
                "A subagent is a callable model boundary: the parent chooses the specialist, while the specialist chooses its own internal tools.",
            ),
            attached_trace(
                "Two calls emitted together",
                parallel_image,
                "The parent's first model response contains both specialist calls. Because the Store and Order jobs are independent and appear in the same model response, ADK can execute them concurrently before the parent combines their results.",
                "Parallel delegation can reduce elapsed time when the two jobs do not depend on each other's output.",
            ),
            md(
                """
                Each specialist has its own instruction, tools, context, and model loop. The
                next views open those two bounded calls so we can see the isolation clearly.
                """
            ),
            attached_trace(
                "Store specialist boundary",
                store_result_image,
                "The parent sends only the Store portion of the request. The specialist returns one concise result to the parent.",
                "Delegation narrows the job before the specialist starts reasoning.",
            ),
            attached_trace(
                "Store specialist tools",
                store_tools_image,
                "Inside its own context, the Store specialist sees `get_store_hours` plus ADK's transfer tool—not the Order tools.",
                "Focused tool access reduces irrelevant schemas and makes domain ownership explicit.",
            ),
            attached_trace(
                "Store specialist instruction",
                store_prompt_image,
                "The Store specialist receives a focused system instruction and only the delegated Store question.",
                "The specialist does not need the customer's unrelated Order request in its working context.",
            ),
            attached_trace(
                "Store specialist grounded result",
                store_answer_image,
                "Its tool result is appended to the specialist's message history, then its second model call writes the bounded answer returned to the parent.",
                "The familiar model → tool → model loop happens inside the specialist boundary.",
            ),
            attached_trace(
                "Order specialist boundary",
                order_result_image,
                "The parent sends only the Order portion of the request. The specialist performs the full Order workflow and returns a bounded answer.",
                "The parent gets the answer it needs without carrying the specialist's intermediate order summaries and details.",
            ),
            attached_trace(
                "Order specialist instruction",
                order_prompt_image,
                "The Order specialist gets its own grounding instruction and the delegated Order question.",
                "A separate instruction lets the Order domain evolve without expanding the parent's prompt.",
            ),
            attached_trace(
                "Order specialist working context",
                order_context_image,
                "Within its isolated context, the specialist calls `list_orders`, preserves a returned ID, calls `get_order`, and writes its own grounded result.",
                "All multi-step Order evidence stays inside the Order specialist until its concise result is ready.",
            ),
            attached_trace(
                "Parent receives the bounded results",
                parent_context_image,
                "The parent receives concise Store and Order results instead of inheriting either specialist's full working history.",
                "Context separation reduces what the parent must read, at the cost of additional specialist model calls.",
            ),
            md("## 🔎 Trace flow by boundary"),
            code(
                """
                # Read the captured subagent trace as four distinct reasoning stages.
                show_comparison([
                    {
                        "Stage": "Parent routing",
                        "LLM calls": 1,
                        "Tool calls": "two specialist calls",
                        "Context": "Customer request",
                    },
                    {
                        "Stage": "Store specialist",
                        "LLM calls": 2,
                        "Tool calls": "get_store_hours",
                        "Context": "Store job only",
                    },
                    {
                        "Stage": "Order specialist",
                        "LLM calls": 3,
                        "Tool calls": "list_orders → get_order",
                        "Context": "Order job only",
                    },
                    {
                        "Stage": "Parent synthesis",
                        "LLM calls": 1,
                        "Tool calls": "—",
                        "Context": "Two bounded results",
                    },
                ])
                """
            ),
            md(
                """
                The counts above describe the captured trace. Live model behavior can vary,
                but the boundary remains the same: parent routing, isolated specialist work,
                then parent synthesis.
                """
            ),
            md("## 🔎 Benefits and Trade-offs"),
            code(
                """
                # Compare shared context with separated specialist contexts.
                show_comparison([
                    {
                        "Design": "One agent + Skills",
                        "Context": "Shared",
                        "Extra model boundary": "No",
                        "LLM calls": skills_result.model_calls,
                        "Tool calls": skills_result.tool_calls,
                        "Tokens": skills_result.tokens,
                        "Latency": skills_result.latency_seconds,
                        "Best when": "One agent can own the work",
                    },
                    {
                        "Design": "Parent + subagents",
                        "Context": "Separate",
                        "Extra model boundary": "Yes",
                        "LLM calls": subagent_result.model_calls,
                        "Tool calls": subagent_result.tool_calls,
                        "Tokens": subagent_result.tokens,
                        "Latency": subagent_result.latency_seconds,
                        "Best when": "A domain needs isolation",
                    },
                ])
                """
            ),
            md(
                """
                ## 🔎 Trace-reading prompt

                Compare which **Skills or specialist contexts** are loaded in each architecture,
                then use the existing **total-token comparison** to discuss the trade-off.
                """
            ),
            md(
                """
                ## Conclusion

                Choose **Skills** when one agent can own the conversation and needs focused
                procedures on demand. Choose **subagents** when a domain deserves its own
                prompt, tools, context, and loop—even though that adds another model boundary.

                ## ✅ Checkpoint

                You can now explain not only *how* to build both designs, but *why* you would
                choose one. That is the real architectural skill.
                """
            ),
            code('await close_mcp_tools()\nprint("✅ MCP connections closed cleanly")'),
        ]
    )


def main() -> None:
    NOTEBOOKS.mkdir(parents=True, exist_ok=True)
    built = {
        "01_adk_fundamentals.ipynb": fundamentals(),
        "02_order_agent_local_tools.ipynb": local_orders(),
        "03_order_agent_optimizations.ipynb": optimized_orders(),
        "04_agent_design_architectures.ipynb": architectures(),
    }
    for name, built_notebook in built.items():
        nbformat.write(built_notebook, NOTEBOOKS / name)
        print(f"built {name}")


if __name__ == "__main__":
    main()
