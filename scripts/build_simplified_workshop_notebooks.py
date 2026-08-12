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

ORDER_PROMPT = (
    "Find my most recent order from July 1 through July 31, 2026. "
    "Tell me its status, total, and every item's name and quantity."
)
BASE_INSTRUCTION = (
    "Help customers answer order questions using the available tools. "
    "Use only returned information, and clearly say when information is missing."
)
MIXED_PROMPT = (
    "When does Seattle Downtown close on Saturday? Also, find my most recent "
    "order from July 1 through July 31, 2026. Tell me its status, total, and "
    "every item's name and quantity."
)


def md(text: str):
    return new_markdown_cell(dedent(text).strip())


def code(text: str):
    return new_code_cell(dedent(text).strip())


def setup_cell(extra_imports: str = ""):
    return code(
        f"""
        import sys
        from pathlib import Path

        repo_root = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
        if str(repo_root) not in sys.path:
            sys.path.insert(0, str(repo_root))

        from google.adk.agents import Agent
        from workshop import MODEL, run_agent, setup_workshop{extra_imports}

        workshop = setup_workshop("adk-workshop")
        """
    )


def attached_trace(title: str, image_path: Path, notes: str):
    filename = image_path.name
    cell = md(
        f"""
        #### 🔎 {title}

        ![{title}](attachment:{filename})

        {notes}
        """
    )
    if image_path.is_file():
        cell.attachments = {
            filename: {
                "image/png": base64.b64encode(image_path.read_bytes()).decode("ascii")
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
            md("## 🧰 Setup\n\nOne import cell prepares Gemini and Phoenix tracing."),
            setup_cell(", get_store_hours"),
            md(
                """
                ## Build the agent

                An agent needs a model, a clear instruction, and useful tools.
                """
            ),
            code(
                """
                store_agent = Agent(
                    name="store_agent",
                    model=MODEL,
                    instruction=(
                        "Help customers with store-hour questions. "
                        "Use the available tool and only report returned information."
                    ),
                    tools=[get_store_hours],
                )
                """
            ),
            md("### ▶️ Run one request"),
            code(
                """
                fundamentals_result = await run_agent(
                    store_agent,
                    "When does Seattle Downtown close on Saturday?",
                    session_id="01-adk-fundamentals",
                    trace_name="01-adk-fundamentals-store-hours",
                )
                """
            ),
            md(
                """
                ### 🔎 Read the trace

                In Phoenix, look for **model → tool → model**. That is the basic agent loop.
                """
            ),
            attached_trace(
                "ADK tool call fallback trace",
                FUNDAMENTALS_ASSETS / "phoenix-agent-tool-call.png",
                "The model chooses `get_store_hours` and supplies structured arguments. The tool result then becomes evidence for the answer.",
            ),
            attached_trace(
                "Grounded answer fallback trace",
                FUNDAMENTALS_ASSETS / "phoenix-agent-grounded-answer.png",
                "The final model call uses the returned store hours. If Phoenix is unavailable, this captured trace still shows the complete loop.",
            ),
            md(
                """

                ### ✅ Checkpoint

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

                Build a useful Order agent with two ordinary Python functions. This is our
                clear baseline before we introduce MCP.
                """
            ),
            md("## 🧰 Setup\n\nThe workshop helper keeps credentials and tracing out of the lesson."),
            setup_cell(", get_order, list_orders, show_source"),
            md(
                """
                ## Meet the tools

                `list_orders` finds summaries. `get_order` retrieves the full record for one
                returned ID. The functions hide HTTP details, but we can still inspect their
                real source.
                """
            ),
            code("show_source(list_orders)\nshow_source(get_order)"),
            md("## Build the Order agent"),
            code(
                f"""
                ORDER_PROMPT = {ORDER_PROMPT!r}
                BASE_INSTRUCTION = {BASE_INSTRUCTION!r}

                order_agent = Agent(
                    name="order_agent",
                    model=MODEL,
                    instruction=BASE_INSTRUCTION,
                    tools=[list_orders, get_order],
                )
                """
            ),
            md("### ▶️ Run the shared Order request"),
            code(
                """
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
                ### 🔎 What to notice

                The agent calls `list_orders`, receives summaries, calls `get_order`, and then
                answers. Both intermediate tool results pass through the agent context.

                ### ✅ Checkpoint

                Great start—you now have a complete Order agent and a fair baseline for the
                next notebook.
                """
            ),
        ]
    )


def optimized_orders():
    direct_image = ASSETS / "05-order-mcp-context.png"
    code_image = ASSETS / "05-order-code-result.png"
    skill_image = ASSETS / "05-order-skill-sequence.png"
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
            md("## 🧰 Setup\n\nWe import the small pieces used in this comparison."),
            code(
                f"""
                import sys
                from pathlib import Path

                repo_root = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
                if str(repo_root) not in sys.path:
                    sys.path.insert(0, str(repo_root))

                from google.adk.agents import Agent
                from google.adk.skills import load_skill_from_dir
                from google.adk.tools.skill_toolset import SkillToolset
                from workshop import (
                    MODEL,
                    ORDER_SKILL,
                    close_mcp_tools,
                    get_order,
                    list_orders,
                    order_code_from_mcp,
                    order_tools_from_mcp,
                    run_agent,
                    setup_workshop,
                    show_comparison,
                    show_skill,
                    show_source,
                )

                workshop = setup_workshop("order-optimizations")
                ORDER_PROMPT = {ORDER_PROMPT!r}
                BASE_INSTRUCTION = {BASE_INSTRUCTION!r}
                """
            ),
            md("## 1 · Local Python tools\n\nThis is the baseline from Notebook 02. ▶️ Run the same request."),
            code(
                """
                local_agent = Agent(
                    name="local_order_agent",
                    model=MODEL,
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
            md("### ✅ Baseline captured\n\nOne familiar path is complete. Now we change only how tools are supplied."),
            md(
                """
                ## 2 · Direct MCP tools

                MCP lets the server publish tool names, descriptions, input schemas, and calls.
                Our agent can use the remote tools like normal ADK tools.
                """
            ),
            code("mcp_order_tools = order_tools_from_mcp()\nshow_source(order_tools_from_mcp)"),
            code(
                """
                direct_mcp_agent = Agent(
                    name="direct_mcp_order_agent",
                    model=MODEL,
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
                "Direct MCP fallback trace",
                direct_image,
                "The agent sees two remote tool schemas. Each returned result re-enters the agent context before the next decision.",
            ),
            md(
                """
                ## 3 · MCP Code

                For a multi-step task, one bounded program can call prepared tools internally.
                The agent sees one `execute` tool instead of every intermediate payload.
                """
            ),
            code("order_code_tools = order_code_from_mcp()\nshow_source(order_code_from_mcp)"),
            code(
                """
                code_agent = Agent(
                    name="order_code_agent",
                    model=MODEL,
                    instruction=BASE_INSTRUCTION,
                    tools=[order_code_tools],
                )
                code_result = await run_agent(
                    code_agent,
                    ORDER_PROMPT,
                    session_id="03-c-mcp-code",
                    trace_name="03-c-order-mcp-code",
                )
                """
            ),
            attached_trace(
                "MCP Code fallback trace",
                code_image,
                "One generated program performs the list-then-detail workflow. Only its final bounded result returns to the agent.",
            ),
            md(
                """
                ## 4 · MCP + Skill

                A Skill adds the reusable procedure: list first, preserve returned IDs, inspect
                details, and stay grounded. The agent loads that guidance when it needs it.
                """
            ),
            code("show_skill(ORDER_SKILL)"),
            code(
                """
                order_skill = load_skill_from_dir(ORDER_SKILL.parent)
                skill_order_tools = order_tools_from_mcp()
                order_skill_toolset = SkillToolset(
                    skills=[order_skill],
                    additional_tools=[skill_order_tools],
                )
                skill_agent = Agent(
                    name="skill_order_agent",
                    model=MODEL,
                    instruction=BASE_INSTRUCTION,
                    tools=[order_skill_toolset],
                )
                skill_result = await run_agent(
                    skill_agent,
                    ORDER_PROMPT,
                    session_id="03-d-order-skill",
                    trace_name="03-d-order-skill",
                )
                """
            ),
            attached_trace(
                "Skill fallback trace",
                skill_image,
                "The trace shows Skill discovery and loading before the focused Order workflow. Guidance arrives only when selected.",
            ),
            md("## 🔎 Comparison"),
            code(
                """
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
                        "Approach": "MCP Code", "Visible tools": 1,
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
                - **MCP Code** keeps intermediate multi-tool work bounded.
                - **Skills** package reusable guidance and load it when needed.

                ### ✅ You did it

                You compared four real designs with one fair request. There is no universal
                winner—the useful question is which design keeps the current job clearest.
                """
            ),
            code('await close_mcp_tools()\nprint("✅ MCP connections closed cleanly")'),
        ]
    )


def architectures():
    skills_image = ASSETS / "06-ecommerce-skills.png"
    subagents_image = ASSETS / "06-ecommerce-subagents.png"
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
            md("## 🧰 Setup\n\nThe same customer request will be used for both designs."),
            code(
                f"""
                import sys
                from pathlib import Path

                repo_root = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
                if str(repo_root) not in sys.path:
                    sys.path.insert(0, str(repo_root))

                from google.adk.agents import Agent
                from google.adk.skills import load_skill_from_dir
                from google.adk.tools.skill_toolset import SkillToolset
                from workshop import (
                    MODEL,
                    ORDER_SKILL,
                    STORE_SKILL,
                    close_mcp_tools,
                    get_store_hours,
                    order_tools_from_mcp,
                    run_agent,
                    setup_workshop,
                    show_comparison,
                )

                workshop = setup_workshop("agent-design-architectures")
                MIXED_PROMPT = {MIXED_PROMPT!r}
                """
            ),
            md(
                """
                ## Part A · One agent with Skills

                Skill discovery stays light. The agent loads full Order or Store guidance only
                when the request needs it. Everything still shares one agent context and loop.

                ▶️ Run the Skills design with the shared request.
                """
            ),
            code(
                """
                order_skill = load_skill_from_dir(ORDER_SKILL.parent)
                store_skill = load_skill_from_dir(STORE_SKILL.parent)
                skills_order_tools = order_tools_from_mcp()
                ecommerce_skill_tools = SkillToolset(
                    skills=[order_skill, store_skill],
                    additional_tools=[skills_order_tools, get_store_hours],
                )
                ecommerce_skills_agent = Agent(
                    name="ecommerce_skills_agent",
                    model=MODEL,
                    instruction=(
                        "Help with order and store questions. Use the relevant available "
                        "guidance and report only returned information."
                    ),
                    tools=[ecommerce_skill_tools],
                )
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
            ),
            md(
                """
                ### ✅ First architecture complete

                Nice work—you kept one agent and added reusable guidance only when needed.

                ## Part B · Parent with specialist subagents

                Each specialist gets its own prompt, tools, context, and loop. The parent owns
                the customer conversation and combines the bounded results.
                """
            ),
            code(
                """
                subagent_order_tools = order_tools_from_mcp()
                order_specialist = Agent(
                    name="order_specialist",
                    model=MODEL,
                    mode="single_turn",
                    instruction=(
                        "Complete the delegated Order task with the available tools. "
                        "Return one concise result using only returned information."
                    ),
                    tools=[subagent_order_tools],
                )
                store_information_specialist = Agent(
                    name="store_information_specialist",
                    model=MODEL,
                    mode="single_turn",
                    instruction=(
                        "Complete the delegated store-hours task with get_store_hours. "
                        "Return one concise grounded result."
                    ),
                    tools=[get_store_hours],
                )
                ecommerce_parent = Agent(
                    name="ecommerce_agent",
                    model=MODEL,
                    instruction=(
                        "Delegate Order work to order_specialist and store-hours work to "
                        "store_information_specialist, then combine their returned facts."
                    ),
                    sub_agents=[order_specialist, store_information_specialist],
                )
                subagent_result = await run_agent(
                    ecommerce_parent,
                    MIXED_PROMPT,
                    session_id="04-b-ecommerce-subagents",
                    trace_name="04-b-ecommerce-subagents",
                )
                """
            ),
            attached_trace(
                "Subagent architecture fallback trace",
                subagents_image,
                "The parent delegates two bounded jobs. Each specialist reasons in a separate context, then returns a concise result.",
            ),
            md("## 🔎 Benefits and Trade-offs"),
            code(
                """
                show_comparison([
                    {
                        "Design": "One agent + Skills",
                        "Context": "Shared",
                        "Extra model boundary": "No",
                        "Tokens": skills_result.tokens,
                        "Latency": skills_result.latency_seconds,
                        "Best when": "One agent can own the work",
                    },
                    {
                        "Design": "Parent + subagents",
                        "Context": "Separate",
                        "Extra model boundary": "Yes",
                        "Tokens": subagent_result.tokens,
                        "Latency": subagent_result.latency_seconds,
                        "Best when": "A domain needs isolation",
                    },
                ])
                """
            ),
            md(
                """
                ## Conclusion

                Choose **Skills** when one agent can own the conversation and needs focused
                procedures on demand. Choose **subagents** when a domain deserves its own
                prompt, tools, context, and loop—even though that adds another model boundary.

                ### ✅ Architecture win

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
