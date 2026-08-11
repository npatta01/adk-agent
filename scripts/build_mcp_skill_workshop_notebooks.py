from __future__ import annotations

import base64
import textwrap
from pathlib import Path

import nbformat


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_DIR = ROOT / "notebooks"
ASSET_DIR = NOTEBOOK_DIR / "assets" / "mcp-workshop"
ORDER_SKILL = ROOT / "skills" / "order-support" / "SKILL.md"
PRODUCT_SKILL = ROOT / "skills" / "product-shopping-mcp" / "SKILL.md"

INSTRUCTOR_OUTPUT = NOTEBOOK_DIR / "05_mcp_under_the_hood_instructor.ipynb"
ORDERS_DEMO_OUTPUT = (
    NOTEBOOK_DIR / "05_orders_mcp_skill_subagents_demo_phoenix.ipynb"
)
ARCHITECTURE_DEMO_OUTPUT = (
    NOTEBOOK_DIR / "06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb"
)
PRODUCT_EXERCISE_OUTPUT = (
    NOTEBOOK_DIR / "07_product_mcp_skill_takehome_exercise_phoenix.ipynb"
)
ECOMMERCE_EXERCISE_OUTPUT = (
    NOTEBOOK_DIR / "08_ecommerce_composition_takehome_exercise_phoenix.ipynb"
)
PRODUCT_SOLUTION_OUTPUT = (
    NOTEBOOK_DIR / "07_product_mcp_skill_takehome_solution_phoenix.ipynb"
)

MCP_ENDPOINT = "https://walmart-demo-api-k2yx3oubha-ue.a.run.app/mcp"
REVEAL_LABEL = "I will sign up for 5K steps"
ORDER_PROMPT = (
    "Find my most recent order from July 1 through July 31, 2026. "
    "Tell me its status, total, and every item's name and quantity."
)
MIXED_PROMPT = (
    "When does Seattle Downtown close on Saturday? Also, find my most recent "
    "order from July 1 through July 31, 2026. Tell me its status, total, and "
    "every item's name and quantity."
)
PRODUCT_PROMPT = (
    "Find two highly rated 55-inch 4K TVs under $400. Retrieve the full product "
    "details for both. Compare availability, seller, brand, and key "
    "specifications, then recommend one. Clearly identify any missing information."
)
ECOMMERCE_PROMPT = (
    "Find two highly rated 55-inch 4K TVs under $400. Retrieve the full product "
    "details for both, compare availability, seller, brand, and key specifications, "
    "then recommend one. Also find my most recent order from July 1 through July "
    "31, 2026. Tell me its status, total, and every item's name and quantity. "
    "Clearly identify any missing information."
)
PRODUCT_SOLUTION_PROMPT = PRODUCT_PROMPT


def markdown(source: str) -> nbformat.NotebookNode:
    return nbformat.v4.new_markdown_cell(textwrap.dedent(source).strip())


def code(
    source: str,
    *,
    exercise_id: str | None = None,
    exercise_role: str | None = None,
    hidden: bool = False,
    hidden_tag: str = "solution-workspace",
) -> nbformat.NotebookNode:
    cell = nbformat.v4.new_code_cell(textwrap.dedent(source).strip())
    if exercise_id:
        cell.metadata["exercise_id"] = exercise_id
    if exercise_role:
        cell.metadata["exercise_role"] = exercise_role
    if hidden:
        cell.metadata["jupyter"] = {"source_hidden": True}
        cell.metadata["tags"] = [hidden_tag]
    return cell


def _finalize(cells: list[nbformat.NotebookNode]) -> nbformat.NotebookNode:
    for index, cell in enumerate(cells):
        cell.id = f"cell-{index:02d}"
    return nbformat.v4.new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.13"},
        },
    )


def _inspector_screenshot_cell() -> nbformat.NotebookNode:
    filename = "mcp-inspector-orders.png"
    cell = markdown(
        """
        ### Instructor MCP Inspector fallback

        This captured instructor view confirms the public server is connected
        and advertises five tools. During the live session, the instructor uses
        Inspector only for discovery; attendees do not install or run it.

        ![MCP Inspector showing the connected teaching server and its five tools](attachment:mcp-inspector-orders.png)
        """
    )
    cell.attachments = {
        filename: {
            "image/png": base64.b64encode((ASSET_DIR / filename).read_bytes()).decode()
        }
    }
    return cell


def _trace_review_cell(
    title: str,
    notes: str,
    images: tuple[tuple[str, str], ...],
) -> list[nbformat.NotebookNode]:
    if not images:
        raise ValueError("trace reviews require at least one image")

    normalized_notes = textwrap.dedent(notes).strip()
    first_filename, first_alt_text = images[0]
    cells = [
        markdown(
            "\n\n".join(
                (
                    f"#### 🔎 Trace review — {title}",
                    "**What to notice**",
                    normalized_notes,
                    f"![{first_alt_text}](attachment:{first_filename})",
                )
            )
        )
    ]
    for filename, alt_text in images[1:]:
        cells.append(markdown(f"![{alt_text}](attachment:{filename})"))

    for cell, (filename, _) in zip(cells, images):
        cell.attachments = {
            filename: {
                "image/png": base64.b64encode(
                    (ASSET_DIR / filename).read_bytes()
                ).decode()
            }
        }
    return cells


def _orders_setup_cells() -> list[nbformat.NotebookNode]:
    return [
        markdown(
            """
            ## Setup

            ### Connect the model and Phoenix

            Hosted JupyterLab already contains the dependencies from
            notebooks/requirements.txt. Run the one collapsed helper cell ▶️.
            The prepared library handles the environment, model connection, and
            Phoenix tracing. Your JupyterHub username becomes the Phoenix project
            name. Use only synthetic classroom examples.
            """
        ),
        code(
            """
            from mcp_workshop.workshop_helpers import (
                Agent,
                GOOGLE_MODEL,
                MCP_ENDPOINT,
                PROJECT_NAME,
                close_workshop_tools,
                load_order_code_tools,
                load_order_mcp_tools,
                load_order_skill,
                load_order_skill_tools,
                make_workshop_runner,
                repository_root,
                run_traced_turn,
                skill_preview_markdown,
                tracer_provider,
            )
            """,
            hidden=True,
            hidden_tag="workshop-setup",
        ),
    ]


def _architecture_demo_setup_cells() -> list[nbformat.NotebookNode]:
    return [
        markdown(
            """
            ## Setup

            ### Connect the model and Phoenix

            Hosted JupyterLab already contains the dependencies from
            notebooks/requirements.txt. Run the collapsed helper cell ▶️.
            It prepares the model, MCP connections, Skills, and Phoenix tracing.
            Use only synthetic classroom examples.
            """
        ),
        code(
            f"""
            from google.adk.tools.skill_toolset import SkillToolset
            from orders_workshop.tools_store import get_store_hours

            from mcp_workshop.workshop_helpers import (
                Agent,
                GOOGLE_MODEL,
                PROJECT_NAME,
                close_workshop_tools,
                load_order_mcp_tools,
                load_order_skill,
                load_order_skill_tools,
                load_store_skill,
                make_workshop_runner,
                run_traced_turn,
                tracer_provider,
            )

            MIXED_PROMPT = {MIXED_PROMPT!r}
            """,
            hidden=True,
            hidden_tag="workshop-setup",
        ),
    ]


def _product_exercise_setup_cells() -> list[nbformat.NotebookNode]:
    return [
        markdown(
            """
            ## Setup

            ### Connect the model and Phoenix

            Hosted JupyterLab already contains the dependencies from
            notebooks/requirements.txt. Run the one collapsed helper cell ▶️.
            The prepared library handles the environment, model connection, and
            Phoenix tracing. Your JupyterHub username becomes the Phoenix project
            name. Use only synthetic classroom examples.
            """
        ),
        code(
            f"""
            from mcp_workshop.workshop_helpers import (
                Agent,
                GOOGLE_MODEL,
                close_workshop_tools,
                load_product_mcp_tools,
                load_product_skill_tools,
                make_workshop_runner,
                repository_root,
                run_traced_turn,
            )

            PRODUCT_SKILL_DIR = (
                repository_root / "notebooks" / "product_takehome" / "product-shopping-code"
            )
            PRODUCT_PROMPT = {PRODUCT_PROMPT!r}
            """,
            hidden=True,
            hidden_tag="workshop-setup",
        ),
    ]


def _ecommerce_exercise_setup_cells() -> list[nbformat.NotebookNode]:
    return [
        markdown(
            """
            ## Setup

            ### Connect the model and Phoenix

            Hosted JupyterLab already contains the dependencies from
            notebooks/requirements.txt. Run the one collapsed helper cell ▶️.
            The prepared library handles the environment, model connection, and
            Phoenix tracing. Your JupyterHub username becomes the Phoenix project
            name. Use only synthetic classroom examples.
            """
        ),
        code(
            f"""
            from google.adk.skills import load_skill_from_dir
            from google.adk.tools.skill_toolset import SkillToolset

            from mcp_workshop.workshop_helpers import (
                Agent,
                GOOGLE_MODEL,
                close_workshop_tools,
                load_order_mcp_tools,
                load_order_skill,
                load_order_skill_tools,
                load_product_mcp_tools,
                make_order_agent,
                make_workshop_runner,
                repository_root,
                run_traced_turn,
                tracer_provider,
            )

            PRODUCT_SKILL_DIR = (
                repository_root / "notebooks" / "product_takehome" / "product-shopping-code"
            )
            ECOMMERCE_PROMPT = {ECOMMERCE_PROMPT!r}
            """,
            hidden=True,
            hidden_tag="workshop-setup",
        ),
    ]


def _legacy_product_setup_cells(*, product_solution: bool) -> list[nbformat.NotebookNode]:
    skill_path = (
        'repository_root / "skills" / "product-shopping-mcp"'
        if product_solution
        else 'repository_root / "notebooks" / "product_takehome" / "product-shopping-code"'
    )
    imports = f"""
    from mcp_workshop.workshop_helpers import (
        Agent,
        GOOGLE_MODEL,
        PRODUCT_SYSTEM_INSTRUCTIONS,
        PROJECT_NAME,
        close_product_skill_tools,
        load_product_skill_tools,
        make_product_runner,
        repository_root,
        run_traced_turn,
    )

    PRODUCT_SKILL_DIR = {skill_path}
    """

    return [
        markdown(
            """
            ## Setup

            ### Connect the model and Phoenix

            Hosted JupyterLab already contains the dependencies from
            notebooks/requirements.txt. Run the one collapsed helper cell ▶️.
            The prepared library handles the environment, model connection, and
            Phoenix tracing. Your JupyterHub username becomes the Phoenix project
            name. Use only synthetic classroom examples.
            """
        ),
        code(
            imports,
            hidden=True,
            hidden_tag="workshop-setup",
        ),
    ]


def _mcp_discovery_cells(*, include_inspector: bool) -> list[nbformat.NotebookNode]:
    cells: list[nbformat.NotebookNode] = []
    if include_inspector:
        cells.append(_inspector_screenshot_cell())
    cells.extend(
        [
            markdown(
                """
                ### Discover tools with the Python SDK

                Open the streamable HTTP transport, initialize the session, and
                list the tool catalog once. This is still instructor-only: the
                direct client inspects capabilities but does not call a tool.
                """
            ),
            code(
                f"""
                from mcp import ClientSession
                from mcp.client.streamable_http import streamable_http_client

                MCP_ENDPOINT = {MCP_ENDPOINT!r}


                async def discover_mcp_tools():
                    async with streamable_http_client(MCP_ENDPOINT) as (
                        read_stream,
                        write_stream,
                        _,
                    ):
                        async with ClientSession(read_stream, write_stream) as session:
                            await session.initialize()
                            result = await session.list_tools()
                            return [
                                {{"name": tool.name, "description": tool.description or ""}}
                                for tool in result.tools
                            ]


                discovered_tools = await discover_mcp_tools()
                discovered_tools
                """
            ),
        ]
    )
    return cells


def build_mcp_under_the_hood_notebook() -> nbformat.NotebookNode:
    cells = [
        markdown(
            """
            # MCP under the hood — instructor demonstration

            This short notebook is for the instructor's screen only. Attendees
            watch this notebook and do not run it.

            ## Goal

            Make the protocol boundary concrete before the ADK lesson: inspect
            the public server, initialize one direct Python session, and list its
            advertised tools without executing any tool.
            """
        ),
        markdown(
            """
            ## Setup

            ### Use the hosted MCP client

            Hosted JupyterLab already includes MCP 1.29.0 from
            notebooks/requirements.txt. Continue directly to discovery.
            """
        ),
        markdown(
            """
            ## Steps

            This lesson focuses on MCP tools. MCP servers may also advertise
            resources and prompts, but those are outside today's live path.
            """
        ),
        _inspector_screenshot_cell(),
        markdown(
            """
            ### Discover tools with the Python SDK

            Open the streamable HTTP transport, initialize the session, and ask
            for the tool catalog. The context managers close the connection when
            discovery finishes. There is deliberately no tool call.
            """
        ),
        code(
            f"""
            from mcp import ClientSession
            from mcp.client.streamable_http import streamable_http_client

            MCP_ENDPOINT = {MCP_ENDPOINT!r}


            async def discover_mcp_tools():
                async with streamable_http_client(MCP_ENDPOINT) as (
                    read_stream,
                    write_stream,
                    _,
                ):
                    async with ClientSession(read_stream, write_stream) as session:
                        await session.initialize()
                        result = await session.list_tools()
                        return [
                            {{"name": tool.name, "description": tool.description or ""}}
                            for tool in result.tools
                        ]


            discovered_tools = await discover_mcp_tools()
            discovered_tools
            """
        ),
        markdown(
            """
            ## Checks

            The catalog should contain five teaching tools: two order tools, two
            product tools, and one animal-fact tool. Stop here—ADK makes the first
            real order-tool call in the learner notebook.
            """
        ),
        markdown(
            """
            ## Next Steps

            Switch once to the cumulative Orders ADK notebook. From this point
            forward, learners see only ADK's MCP toolset, Skill, subagent, and the
            traces that compare those layers.
            """
        ),
    ]
    return _finalize(cells)


def _flush_cells(stage: str) -> list[nbformat.NotebookNode]:
    return [
        markdown(
            f"""
            #### Flush and inspect the {stage} trace

            Flush batching before opening Phoenix. In the trace, identify the
            model decision, every tool boundary, and the evidence returned to the
            final response.
            """
        ),
        code(
            f"""
            tracer_provider.force_flush()
            print("Flushed {stage} trace to Phoenix project", PROJECT_NAME)
            """
        ),
    ]


def _orders_mcp_workspace() -> nbformat.NotebookNode:
    return code(
        """
        order_mcp_toolset = load_order_mcp_tools()
        order_mcp_agent = Agent(
            name="order_mcp_agent",
            model=GOOGLE_MODEL,
            instruction=(
                "Answer factual order questions with the available MCP tools. "
                "Use returned records only and state when data is missing."
            ),
            tools=[order_mcp_toolset],
        )
        order_mcp_runner = make_workshop_runner(
            order_mcp_agent,
            "orders_mcp_agent_workshop",
        )
        """
    )


def _orders_code_workspace() -> nbformat.NotebookNode:
    return code(
        """
        order_code_toolset = load_order_code_tools()
        order_code_agent = Agent(
            name="order_code_agent",
            model=GOOGLE_MODEL,
            instruction=(
                "Help customers answer questions about their orders. Use execute "
                "once with a short Python program. Inside the program, call "
                "list_orders first, select an ID only from those results, and call "
                "get_order for full details. End the program with return; never print. "
                "Report missing information plainly."
            ),
            tools=[order_code_toolset],
        )
        order_code_runner = make_workshop_runner(
            order_code_agent,
            "orders_code_mode_workshop",
        )
        """
    )


def _orders_skill_workspace() -> nbformat.NotebookNode:
    return code(
        """
        order_skill_toolset = load_order_skill_tools()
        order_skill_agent = Agent(
            name="order_skill_agent",
            model=GOOGLE_MODEL,
            instruction=(
                "Use the available order-support skill for order questions. "
                "Follow its procedure and ground every factual claim."
            ),
            tools=[order_skill_toolset],
        )
        order_skill_runner = make_workshop_runner(
            order_skill_agent,
            "orders_skill_mcp_workshop",
        )
        """
    )


def _architecture_skills_workspace() -> nbformat.NotebookNode:
    return code(
        """
        order_skill = load_order_skill()
        store_skill = load_store_skill()
        order_mcp_tools = load_order_mcp_tools()
        ecommerce_skill_toolset = SkillToolset(
            skills=[order_skill, store_skill],
            additional_tools=[order_mcp_tools, get_store_hours],
        )
        ecommerce_skill_agent = Agent(
            name="ecommerce_agent",
            model=GOOGLE_MODEL,
            instruction=(
                "Help with order and store-hours questions. Load the relevant "
                "Skill for each part, follow its procedure, and combine only "
                "facts returned by the activated tools."
            ),
            tools=[ecommerce_skill_toolset],
        )
        ecommerce_skill_runner = make_workshop_runner(
            ecommerce_skill_agent,
            "ecommerce_skills_instructor",
        )
        """
    )


def _architecture_subagents_workspace() -> nbformat.NotebookNode:
    return code(
        """
        order_skill_toolset = load_order_skill_tools()
        store_information_specialist = Agent(
            name="store_information_specialist",
            model=GOOGLE_MODEL,
            mode="single_turn",
            instruction=(
                "Answer the delegated store-hours question with get_store_hours. "
                "Return only grounded store, day, hours, and time-zone facts."
            ),
            tools=[get_store_hours],
        )
        order_specialist = Agent(
            name="order_specialist",
            model=GOOGLE_MODEL,
            mode="single_turn",
            instruction=(
                "Complete the delegated order question with the order-support "
                "Skill and return one concise grounded result to the parent."
            ),
            tools=[order_skill_toolset],
        )
        ecommerce_subagent_agent = Agent(
            name="ecommerce_agent",
            model=GOOGLE_MODEL,
            instruction=(
                "Delegate store-hours work to store_information_specialist and "
                "order work to order_specialist, then combine their returned facts."
            ),
            sub_agents=[store_information_specialist, order_specialist],
        )
        ecommerce_subagent_runner = make_workshop_runner(
            ecommerce_subagent_agent,
            "ecommerce_subagents_instructor",
        )
        """
    )


def _orders_subagents_workspace() -> nbformat.NotebookNode:
    return code(
        """
        from orders_workshop.tools_store import get_store_hours

        store_information_specialist = Agent(
            name="store_information_specialist",
            model=GOOGLE_MODEL,
            mode="single_turn",
            instruction=(
                "Answer delegated store-hours questions with get_store_hours. "
                "Return the store, weekday, closing time, and timezone."
            ),
            tools=[get_store_hours],
        )
        order_specialist = Agent(
            name="order_specialist",
            model=GOOGLE_MODEL,
            mode="single_turn",
            instruction=(
                "Complete delegated order tasks with the order-support skill. "
                "Return a concise grounded result to the parent."
            ),
            tools=[order_skill_toolset],
        )
        support_coordinator = Agent(
            name="support_coordinator",
            model=GOOGLE_MODEL,
            instruction=(
                "Route store-hours work to store_information_specialist and "
                "order work to order_specialist. For mixed requests, call both "
                "specialists and combine their grounded results."
            ),
            sub_agents=[store_information_specialist, order_specialist],
        )
        support_runner = make_workshop_runner(
            support_coordinator,
            "orders_two_specialists_workshop",
        )
        """
    )


def _build_orders_demo_notebook_legacy() -> nbformat.NotebookNode:
    cells = [
        markdown(
            """
            # Orders over MCP, a Skill, and Two Subagents — Instructor Demo

            This cumulative ADK lesson adds one layer at a time: remote MCP
            tools, an order procedure, and two single-turn ecommerce
            specialists. The instructor has already shown protocol discovery
            separately. Every teaching cell is complete and ready to run live.

            > **Tracing notice:** Phoenix receives prompts, model activity, tool
            arguments, and synthetic tool results. Never enter personal or real
            customer data.

            ## Goal

            By the end, you can explain:

            1. MCP connects an agent to remotely described capabilities;
            2. a Skill supplies procedure and activates only named MCP tools;
            3. single-turn subagents add isolated specialist model loops; and
            4. Phoenix makes those boundaries visible.

            Connection → procedure → isolation
            """
        ),
        *_orders_setup_cells(),
        markdown(
            """
            ## Steps

            ### Step 1 — let ADK make the first real MCP calls

            Build a canonical McpToolset and filter it to exactly list_orders and
            get_order. The connection owns capability access; the agent instruction
            remains intentionally short.
            """
        ),
        _orders_mcp_workspace(),
        markdown(
            """
            #### Run the fixed order task

            Predict the path before running: list summaries, choose the newest
            returned date, then retrieve the selected order's full record.
            """
        ),
        code(
            f"""
            ORDER_PROMPT = {ORDER_PROMPT!r}
            _ = await run_traced_turn(
                trace_name="05-01-order-mcp-agent",
                runner=order_mcp_runner,
                prompt=ORDER_PROMPT,
                session_id="05-order-mcp-agent",
            )
            """
        ),
        *_flush_cells("MCP-agent"),
        markdown(
            """
            ### Step 2 — move the operating procedure into a Skill

            The prepared order-support skill has no script. Display it and inspect
            the adk_additional_tools metadata plus its list-before-details,
            newest-order, missing-data, and grounding rules.
            """
        ),
        code(
            """
            from IPython.display import Markdown, display

            display(
                Markdown(
                    (repository_root / "skills" / "order-support" / "SKILL.md")
                    .read_text(encoding="utf-8")
                )
            )
            """
        ),
        markdown(
            """
            #### Connect SkillToolset to the MCP toolset

            Loading the skill adds procedure. Its metadata activates only the two
            order tools supplied through additional_tools.
            """
        ),
        _orders_skill_workspace(),
        markdown(
            """
            #### Run the same task through the skill-backed agent

            Keep the prompt unchanged. In Phoenix, compare skill discovery and
            activation with the direct MCP-agent trace.
            """
        ),
        code(
            f"""
            _ = await run_traced_turn(
                trace_name="05-02-order-skill-agent",
                runner=order_skill_runner,
                prompt=ORDER_PROMPT,
                session_id="05-order-skill-agent",
            )
            """
        ),
        *_flush_cells("skill-backed"),
        markdown(
            """
            ### Step 3 — route between two single-turn ecommerce specialists

            The store-information specialist owns one deterministic local tool.
            The order specialist owns the Skill-backed MCP path. Both use
            mode="single_turn", so ADK exposes them to a tool-free coordinator
            through sub_agents without manually constructed wrappers.

            This store-hours specialist is intentionally pedagogical: it makes
            the two-specialist routing boundary obvious. In production, a root
            agent might keep such a trivial lookup as a direct tool when a
            separate model loop does not justify its latency.
            """
        ),
        _orders_subagents_workspace(),
        markdown(
            """
            #### Run one mixed request

            The coordinator should delegate store hours and order work to their
            respective specialists, then synthesize one answer. The nested trace
            should make both specialist loops visible.
            """
        ),
        code(
            f"""
            MIXED_PROMPT = {MIXED_PROMPT!r}
            _ = await run_traced_turn(
                trace_name="05-03-two-specialist-coordinator",
                runner=support_runner,
                prompt=MIXED_PROMPT,
                session_id="05-two-specialist-coordinator",
            )
            """
        ),
        *_flush_cells("two-specialist coordinator"),
        markdown(
            """
            ## Checks

            Compare the three named traces:

            | Trace | Boundary to find |
            | --- | --- |
            | 05-01-order-mcp-agent | ADK model calls the two remote MCP tools. |
            | 05-02-order-skill-agent | Skill loading activates the same two tools and adds procedure. |
            | 05-03-two-specialist-coordinator | Tool-free root calls both isolated ecommerce specialists in one request. |

            If the answer is wrong, locate the first unsupported choice in the
            trace: connection/tool arguments, skill procedure, or delegation.
            """
        ),
        markdown(
            """
            ### Release the MCP connection

            Close the toolset after the final trace so the notebook releases its
            streamable HTTP session cleanly.
            """
        ),
        code(
            """
            if order_mcp_toolset is not None:
                await order_mcp_toolset.close()
            print("MCP connection closed.")
            """
        ),
        markdown(
            """
            ## Next Steps

            Continue to Notebook 06. The take-home applies MCP Code Mode plus a
            scaffolded product Skill to one search-and-details request.

            Boundary recap: MCP connects tools; a Skill adds procedure; each
            single-turn subagent adds a separate specialist loop.
            """
        ),
    ]
    return _finalize(cells)


def build_orders_demo_notebook() -> nbformat.NotebookNode:
    cells = [
        markdown(
            """
            # 📦 Orders: MCP → MCP Code → Skill

            **Instructor demo.** Everything here is complete and ready to run.
            We begin with one small protocol peek, then use ADK for the rest.

            > **Tracing notice:** Phoenix receives prompts, model activity, tool
            arguments, generated code, and synthetic results. Never enter real
            customer data.

            ## Goal

            1. Discover what the remote MCP server offers.
            2. Compare direct tools with one MCP Code execution.
            3. Move the Order procedure into a Skill.
            """
        ),
        *_orders_setup_cells(),
        markdown(
            """
            ## Steps

            ### 👀 Step 0 — discover the server's tools

            This is the only low-level MCP code we show. It initializes a client,
            lists tool names and descriptions, and closes without calling a tool.
            """
        ),
        *_mcp_discovery_cells(include_inspector=True),
        markdown(
            """
            ### 🔌 Step 1 — direct Order MCP tools

            Build a canonical order agent with the prepared helper. The visible
            part is small: instructions plus `list_orders` and `get_order`.
            """
        ),
        _orders_mcp_workspace(),
        markdown(
            """
            #### ▶️ Run the fixed Order request

            Predict two calls: list summaries, then retrieve the selected record.
            """
        ),
        code(
            f"""
            ORDER_PROMPT = {ORDER_PROMPT!r}
            _ = await run_traced_turn(
                trace_name="05-01-order-mcp-agent",
                runner=order_mcp_runner,
                prompt=ORDER_PROMPT,
                session_id="05-01-order-mcp-agent",
            )
            """
        ),
        *_flush_cells("direct Order MCP"),
        *_trace_review_cell(
            "Direct Order MCP",
            """
            - The agent sees `list_orders` and `get_order`, calls them in sequence, and makes another model decision after each tool result.
            - The intermediate results return through agent context before the final answer. In this captured run, the final call shows 2,920 tokens, about 3 seconds, and less than $0.01; treat these as one trace, not a benchmark.
            """,
            (
                ("05-order-mcp-tools.png", "Direct Order MCP tool calls"),
                ("05-order-mcp-context.png", "Direct Order MCP context"),
            ),
        ),
        markdown(
            """
            ### 🧑‍💻 Step 2 — Order MCP Code

            Run the same order task through one generated program. The agent sees
            one `execute` tool. Inside the bounded execution it calls
            `list_orders`, preserves a returned ID, and then calls `get_order`.
            Intermediate payloads stay inside execution; one final result returns.
            """
        ),
        _orders_code_workspace(),
        markdown(
            """
            #### ▶️ Run the same request through one execution tool

            Keep the user request unchanged so the trace comparison is fair.
            """
        ),
        code(
            """
            _ = await run_traced_turn(
                trace_name="05-02-order-code-agent",
                runner=order_code_runner,
                prompt=ORDER_PROMPT,
                session_id="05-02-order-code-agent",
            )
            """
        ),
        *_flush_cells("Order MCP Code"),
        *_trace_review_cell(
            "Order MCP Code",
            """
            - The agent sees one `execute` schema, writes one bounded program, and receives one final execution result instead of routing every internal payload through its own loop.
            - Fewer calls do not guarantee correctness. This generated program reads `product_name`, while the returned item field is `name`, so the answer misses item names. Clear schemas, instructions, traces, and evaluations still matter.
            The trace makes clear why fewer calls do not guarantee correctness: the field mismatch drops the item names.
            """,
            (
                ("05-order-code-tool.png", "Order MCP Code execute tool"),
                ("05-order-code-result.png", "Order MCP Code execution result"),
            ),
        ),
        markdown(
            """
            ### 📘 Step 3 — Order Skill

            Display the prepared order-support Skill. Its Markdown captures the
            reusable list-before-details procedure and grounding rules.
            """
        ),
        code(
            """
            from IPython.display import Markdown, display

            display(
                Markdown(skill_preview_markdown(
                    repository_root / "skills" / "order-support"
                ))
            )
            """
        ),
        markdown(
            """
            #### Connect the prepared Skill

            The helper supplies the Skill and its two activated Order tools.
            """
        ),
        _orders_skill_workspace(),
        markdown(
            """
            #### ▶️ Run the Skill-backed agent

            Look for Skill loading before the grounded Order tool calls.
            """
        ),
        code(
            """
            _ = await run_traced_turn(
                trace_name="05-03-order-skill-agent",
                runner=order_skill_runner,
                prompt=ORDER_PROMPT,
                session_id="05-03-order-skill-agent",
            )
            """
        ),
        *_flush_cells("Order Skill"),
        *_trace_review_cell(
            "Order Skill",
            """
            - The trace shows lightweight discovery with `list_skills`, on-demand activation with `load_skill`, and then the focused Order tools.
            - The procedure loads on demand, but first-time activation adds model and tool work. In this captured run, the final call reaches 4,322 tokens; compare behavior and context, not only the token total.
            """,
            (
                ("05-order-skill-tools.png", "Order Skill tool discovery"),
                ("05-order-skill-sequence.png", "Order Skill activation sequence"),
            ),
        ),
        markdown(
            """
            ## Checks

            | Trace | What to notice |
            | --- | --- |
            | `05-01-order-mcp-agent` | Two direct MCP tool schemas and calls. |
            | `05-02-order-code-agent` | One execute call and one returned result. |
            | `05-03-order-skill-agent` | Skill procedure plus activated Order tools. |

            Compare model calls, tool arguments, context growth, and token usage.
            """
        ),
        code(
            """
            await close_workshop_tools()
            print("🧹 Workshop MCP connections closed.")
            """
        ),
        markdown(
            """
            ## Next Steps

            Notebook 06 compares two ways to compose ecommerce capabilities:
            one agent with Skills and one parent with specialist subagents.
            """
        ),
    ]
    return _finalize(cells)


def build_architecture_demo_notebook() -> nbformat.NotebookNode:
    cells = [
        markdown(
            f"""
            # 🏪 One Ecommerce Request, Two Architectures

            **Instructor comparison.** Run the same Order + Store request through
            one agent with Skills, then through a parent with two subagents.

            > **Tracing notice:** Phoenix receives prompts, model activity, tool
            arguments, and synthetic results. Never enter real customer data.

            ## Goal

            See where prompt, tools, context, and model loops live in each design.
            The fixed request is:

            > {MIXED_PROMPT}
            """
        ),
        *_architecture_demo_setup_cells(),
        markdown(
            """
            ## Steps

            ### 📚 Part A — one ecommerce agent with two Skills

            The agent discovers lightweight Skill summaries. For this mixed
            request it loads the Order and Store procedures and activates only
            their declared tools inside one agent context and one model loop.
            """
        ),
        _architecture_skills_workspace(),
        markdown(
            """
            #### ▶️ Run the Skill architecture

            In Phoenix, find Skill discovery, Skill loading, activated tools, and
            the single agent conversation that combines both results.
            """
        ),
        code(
            """
            _ = await run_traced_turn(
                trace_name="06-A-ecommerce-skills",
                runner=ecommerce_skill_runner,
                prompt=MIXED_PROMPT,
                session_id="06-A-ecommerce-skills",
            )
            """
        ),
        *_flush_cells("ecommerce Skills"),
        *_trace_review_cell(
            "Ecommerce Skills",
            """
            - One ecommerce agent loads the Store and Order Skills, uses their tools, and keeps both domains in one shared running context.
            - The captured final call shows 4,873 tokens. The trace makes accumulated shared context visible; use it to discuss whether one agent still owns a coherent job.
            """,
            (("06-ecommerce-skills.png", "Ecommerce Skills trace"),),
        ),
        markdown(
            """
            ### 🧑‍🤝‍🧑 Part B — one parent with two specialist subagents

            The parent owns the user conversation. It delegates bounded work to
            an Order specialist and a Store specialist. Each specialist has its
            own prompt, tools, context, and model loop, then returns a result.
            """
        ),
        _architecture_subagents_workspace(),
        markdown(
            """
            #### ▶️ Run the subagent architecture

            In Phoenix, find the parent delegation calls, both specialist loops,
            and the final parent synthesis.
            """
        ),
        code(
            """
            _ = await run_traced_turn(
                trace_name="06-B-ecommerce-subagents",
                runner=ecommerce_subagent_runner,
                prompt=MIXED_PROMPT,
                session_id="06-B-ecommerce-subagents",
            )
            """
        ),
        *_flush_cells("ecommerce subagents"),
        *_trace_review_cell(
            "Ecommerce subagents",
            """
            - The parent delegates two bounded jobs, and Phoenix shows separate `agent_run` spans for the Store and Order specialists before the parent combines their results.
            - Separate agent boundaries improve isolation and ownership, with the tradeoff of additional model boundaries, latency, and handoff.
            The trace makes separate agent boundaries visible before the parent combines the results.
            """,
            (("06-ecommerce-subagents.png", "Ecommerce subagents trace"),),
        ),
        markdown(
            """
            ## Checks

            Compare the two Phoenix traces:

            1. **How many model calls occurred in each architecture?**
            2. **Which architecture used more input and output tokens?**
            3. **Where did both domains share context?**
            4. **Where did delegation create separate specialist contexts?**
            5. **Which boundary is easier to explain for this small example?**
            """
        ),
        markdown(
            """
            ### 🧹 Clean up

            Close the shared MCP connections after both traces are flushed.
            """
        ),
        code(
            """
            await close_workshop_tools()
            print("🧹 Ecommerce instructor connections closed.")
            """
        ),
        markdown(
            """
            ## Next Steps

            Notebook 07 asks learners to build Product search with direct MCP
            tools and then with a Skill. Notebook 08 asks them to implement and
            compare both ecommerce composition patterns after the session.
            """
        ),
    ]
    return _finalize(cells)


def _reveal_cell(
    exercise_id: str,
    solution_source: str,
    *,
    language: str = "python",
) -> nbformat.NotebookNode:
    cell_source = f"""
    import ipywidgets as widgets
    from IPython.display import Code, display

    solution_source = {solution_source!r}
    solution_language = {language!r}
    reveal_button = widgets.Button(description={REVEAL_LABEL!r})
    reveal_output = widgets.Output()


    def reveal_solution(
        _,
        solution_source=solution_source,
        solution_language=solution_language,
        reveal_output=reveal_output,
    ):
        with reveal_output:
            reveal_output.clear_output()
            display(Code(data=solution_source, language=solution_language))


    reveal_button.on_click(reveal_solution)
    display(reveal_button, reveal_output)
    """
    return code(
        cell_source,
        exercise_id=exercise_id,
        exercise_role="reveal",
    )


def _code_mode_product_skill_task(
    solution: bool,
) -> list[nbformat.NotebookNode]:
    solution_source = PRODUCT_SKILL.read_text(encoding="utf-8")
    workspace_source = """
    skill_source = (PRODUCT_SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "YOUR TURN" not in skill_source, (
        "🧩 Skill not ready: open PRODUCT_SKILL_DIR / 'SKILL.md' and replace "
        "all five YOUR TURN lines."
    )
    print("🧩 Skill ready:", PRODUCT_SKILL_DIR / "SKILL.md")
    """
    cells = [
        markdown(
            """
            ### 🧩 Skill — complete the procedure

            **You only need to change:** the five `YOUR TURN` lines in
            `PRODUCT_SKILL_DIR / "SKILL.md"`. The metadata and tool name are ready.

            1. Open the file in JupyterLab's file browser.
            2. Replace each `YOUR TURN` line with a short instruction.
            3. Run the check below.

            **You are done when:** the check prints `🧩 Skill ready`.
            If it fails, revisit the exact Skill file named in the message.
            """
        ),
        code(
            workspace_source,
            exercise_id="product-skill",
            exercise_role="workspace",
            hidden=solution,
        ),
    ]
    if solution:
        cells.extend(
            [
                markdown(
                    """
                    #### Reveal the Skill solution

                    The button displays the complete Skill text but does not
                    execute or overwrite anything.
                    """
                ),
                _reveal_cell(
                    "product-skill",
                    solution_source,
                    language="markdown",
                ),
            ]
        )
    return cells


def _code_mode_product_prompt_task(
    solution: bool,
) -> list[nbformat.NotebookNode]:
    solution_source = f"PRODUCT_PROMPT = {PRODUCT_SOLUTION_PROMPT!r}"
    if solution:
        workspace_source = f"""
        {solution_source}
        assert PRODUCT_PROMPT.strip(), "💬 Prompt not ready: complete the Prompt cell."
        print("💬 Prompt ready.")
        """
    else:
        workspace_source = """
        PRODUCT_PROMPT = ""  # YOUR TURN: write one complete product request.
        assert PRODUCT_PROMPT.strip(), "💬 Prompt not ready: complete the Prompt cell."
        print("💬 Prompt ready.")
        """
    cells = [
        markdown(
            """
            ### 💬 Prompt — write one useful request

            **You only need to change:** the empty `PRODUCT_PROMPT` string.

            1. Ask for two products and include a concrete budget or feature.
            2. Request full details for both and name the fields to compare.
            3. Ask for one evidence-based recommendation.

            **You are done when:** the cell prints `💬 Prompt ready`.
            If it fails, revisit the Prompt cell and add text between the quotes.
            """
        ),
        code(
            workspace_source,
            exercise_id="product-prompt",
            exercise_role="workspace",
            hidden=solution,
        ),
    ]
    if solution:
        cells.extend(
            [
                markdown(
                    """
                    #### Reveal the Prompt solution

                    The button displays one complete request but does not run it.
                    """
                ),
                _reveal_cell("product-prompt", solution_source),
            ]
        )
    return cells


def _code_mode_product_agent_solution() -> str:
    return textwrap.dedent(
        """
        product_skill_tools = load_product_skill_tools(PRODUCT_SKILL_DIR)
        product_agent = Agent(
            name="product_code_mode_agent",
            model=GOOGLE_MODEL,
            instruction=PRODUCT_SYSTEM_INSTRUCTIONS,
            tools=[product_skill_tools],
        )
        product_runner = make_product_runner(product_agent)
        print("🤖 Agent ready.")
        """
    ).strip()


def _code_mode_product_agent_task(
    solution: bool,
) -> list[nbformat.NotebookNode]:
    solution_source = _code_mode_product_agent_solution()
    if solution:
        workspace_source = solution_source
    else:
        workspace_source = """
        product_skill_tools = load_product_skill_tools(PRODUCT_SKILL_DIR)

        # YOUR TURN: uncomment these four prepared Agent arguments.
        product_agent = Agent(
            # name="product_code_mode_agent",
            # model=GOOGLE_MODEL,
            # instruction=PRODUCT_SYSTEM_INSTRUCTIONS,
            # tools=[product_skill_tools],
        )
        product_runner = make_product_runner(product_agent)
        print("🤖 Agent ready.")
        """
    cells = [
        markdown(
            """
            ### 🤖 Agent — assemble the small visible part

            **You only need to change:** the four commented arguments inside
            `Agent(...)`. Remove each leading `#`.

            1. Keep the prepared name and model.
            2. Use the supplied `PRODUCT_SYSTEM_INSTRUCTIONS` exactly as written.
            3. Give the agent the prepared `product_skill_tools`.

            The supplied system instruction says: use the product Skill for every
            request; run one sandboxed program that searches first and retrieves
            both full records; compare only returned fields; identify missing data;
            and never invent product facts.

            **You are done when:** the cell prints `🤖 Agent ready`.
            If it fails, revisit the Agent cell and uncomment all four arguments.
            """
        ),
        code(
            workspace_source,
            exercise_id="product-agent",
            exercise_role="workspace",
            hidden=solution,
        ),
    ]
    if solution:
        cells.extend(
            [
                markdown(
                    """
                    #### Reveal the Agent solution

                    The button displays the complete Agent code but does not run it.
                    """
                ),
                _reveal_cell("product-agent", solution_source),
            ]
        )
    return cells


def _build_product_notebook_legacy(*, solution: bool) -> nbformat.NotebookNode:
    variant = "Reveal-Only Solution" if solution else "Exercise"
    cells = [
        markdown(
            f"""
            # Product Agent with MCP + Skill — Take-Home {variant}

            Build one product agent with a reusable shopping Skill and a prepared
            MCP Code Mode connection.

            > **Tracing notice:** Phoenix receives prompts, model activity, tool
            arguments, generated code, and product results. Use only the fixed
            classroom scenario.

            ## Goal

            Complete three friendly tasks, then run one request:

            1. complete the external Skill procedure;
            2. write one user prompt; and
            3. assemble one ADK Agent.

            Everything else—MCP transport, Phoenix, runner setup, and cleanup—is
            prepared for you.
            """
        ),
        *_legacy_product_setup_cells(product_solution=solution),
        markdown(
            """
            ## Steps

            The agent writes a tiny, sandboxed Python program that can call the two MCP product tools. Only the program's final result comes back to the agent.

            That is Code Mode. You still write ordinary Skill instructions,
            one user prompt, and one small `Agent(...)` definition.
            """
        ),
        *_code_mode_product_skill_task(solution),
        *_code_mode_product_prompt_task(solution),
        *_code_mode_product_agent_task(solution),
        markdown(
            """
            ### ▶️ Run — let the agent orchestrate the tools

            This prepared cell sends your prompt once. Code Mode can search and
            fetch both detail records inside one bounded program.
            """
        ),
        code(
            """
            _ = await run_traced_turn(
                trace_name="07-product-code-mode",
                runner=product_runner,
                prompt=PRODUCT_PROMPT,
                session_id="product-code-mode-takehome",
            )
            """
        ),
        markdown(
            """
            ## Checks

            ### 🔎 Inspect the Phoenix trace

            Open the Phoenix project named in the setup output. Find one `execute`
            call: its argument contains the generated sandboxed Python and its
            result contains the grounded product data. The server's internal
            product-tool calls do not appear as separate ADK spans.
            """
        ),
        markdown(
            """
            ### 🧹 Clean up the prepared connection

            Run this once when you are finished with the notebook.
            """
        ),
        code(
            """
            await close_product_skill_tools()
            print("🧹 Product MCP connection closed.")
            """
        ),
        markdown(
            """
            ## Next Steps

            You built the three pieces participants usually control: procedure,
            request, and agent. The prepared library owns the intimidating setup.
            """
        ),
    ]
    return _finalize(cells)


def build_product_notebook(*, solution: bool) -> nbformat.NotebookNode:
    if solution:
        return _build_product_notebook_legacy(solution=True)

    cells = [
        markdown(
            f"""
            # 🛍️ Product Agent: MCP first, then a Skill

            **Learner notebook.** The connection, Phoenix setup, fixed user
            request, and cleanup are prepared. You write the system instructions
            and assemble each small ADK agent.

            > **Tracing notice:** Phoenix receives prompts, model activity, tool
            arguments, and synthetic catalog results. Use only this classroom
            scenario.

            ## Goal

            Build the same Product capability two ways and compare the traces:

            1. direct Product MCP tools;
            2. the same tools activated through your Product Skill.

            The fixed request is:

            > {PRODUCT_PROMPT}
            """
        ),
        *_product_exercise_setup_cells(),
        markdown(
            """
            ## Steps

            ### 🛍️ Task 1 — build a direct MCP Product agent

            Start with system instructions. Tell the agent to search first,
            preserve returned IDs, fetch full details before comparing, use only
            returned fields, and explain missing data. Your wording is your own.
            """
        ),
        code(
            """
            PRODUCT_DIRECT_INSTRUCTIONS = ""  # YOUR TURN
            assert PRODUCT_DIRECT_INSTRUCTIONS.strip(), (
                "✍️ Add direct Product system instructions before continuing."
            )
            """,
            exercise_id="product-direct-instructions",
            exercise_role="workspace",
        ),
        markdown(
            """
            #### 🤖 Assemble the direct MCP agent

            The two Product tools are prepared. Complete the agent name and keep
            the supplied model, your instructions, and the prepared toolset.
            """
        ),
        code(
            """
            product_mcp_tools = load_product_mcp_tools()
            product_agent = Agent(
                name="",  # YOUR TURN: use product_agent
                model=GOOGLE_MODEL,
                instruction=PRODUCT_DIRECT_INSTRUCTIONS,
                tools=[product_mcp_tools],
            )
            assert product_agent.name == "product_agent", (
                "🤖 Name this agent product_agent."
            )
            product_runner = make_workshop_runner(
                product_agent,
                "07-product-direct-mcp",
            )
            """,
            exercise_id="product-direct-agent",
            exercise_role="workspace",
        ),
        markdown(
            """
            #### ▶️ Run Task 1

            Use the provided request unchanged so the two architectures are easy
            to compare later.
            """
        ),
        code(
            """
            _ = await run_traced_turn(
                trace_name="07-01-product-direct-mcp-agent",
                runner=product_runner,
                prompt=PRODUCT_PROMPT,
                session_id="07-01-product-direct-mcp-agent",
            )
            """
        ),
        markdown(
            """
            ### 🧩 Task 2 — add a Product Skill

            Open `PRODUCT_SKILL_DIR / "SKILL.md"` in JupyterLab. Replace its five
            friendly `YOUR TURN` procedure lines. The metadata already declares
            `search_products` and `product_details`.

            Then write short system instructions that tell the agent when to use
            the Product Skill and to follow its grounded procedure.
            """
        ),
        code(
            """
            skill_source = (PRODUCT_SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
            assert "YOUR TURN" not in skill_source, (
                "📘 Finish the five procedure lines in the Product Skill file."
            )
            print("📘 Product Skill ready.")
            """
        ),
        markdown(
            """
            #### ✍️ Write Skill-aware system instructions

            Keep these instructions short; the detailed procedure belongs in the Skill.
            """
        ),
        code(
            """
            PRODUCT_SKILL_INSTRUCTIONS = ""  # YOUR TURN
            assert PRODUCT_SKILL_INSTRUCTIONS.strip(), (
                "✍️ Add Skill-aware system instructions before continuing."
            )
            """,
            exercise_id="product-skill-instructions",
            exercise_role="workspace",
        ),
        markdown(
            """
            #### 🤖 Assemble the Skill-backed agent

            Load the scaffolded Skill and complete the second Agent definition.
            """
        ),
        code(
            """
            product_skill_tools = load_product_skill_tools(PRODUCT_SKILL_DIR)
            product_skill_agent = Agent(
                name="",  # YOUR TURN: use product_skill_agent
                model=GOOGLE_MODEL,
                instruction=PRODUCT_SKILL_INSTRUCTIONS,
                tools=[product_skill_tools],
            )
            assert product_skill_agent.name == "product_skill_agent", (
                "🤖 Name this agent product_skill_agent."
            )
            product_skill_runner = make_workshop_runner(
                product_skill_agent,
                "07-product-skill",
            )
            """,
            exercise_id="product-skill-agent",
            exercise_role="workspace",
        ),
        markdown(
            """
            #### ▶️ Run Task 2

            Keep the user request identical. Only the architecture changes.
            """
        ),
        code(
            """
            _ = await run_traced_turn(
                trace_name="07-02-product-skill-agent",
                runner=product_skill_runner,
                prompt=PRODUCT_PROMPT,
                session_id="07-02-product-skill-agent",
            )
            """
        ),
        markdown(
            """
            ## Checks

            ### 📝 Trace notes

            Compare the two Phoenix traces:

            - Which tool schemas were visible before the first model call?
            - When did the Skill procedure and Product tools enter context?
            - Did both runs search first and preserve returned product IDs?
            - Which run used fewer input tokens, and why?

            Write two or three sentences here before discussing with a partner.

            **Your notes:**

            _..._
            """
        ),
        markdown(
            """
            ### 🧹 Clean up

            Close the prepared connections when both traces are complete.
            """
        ),
        code(
            """
            await close_workshop_tools()
            print("🧹 Product MCP connections closed.")
            """
        ),
        markdown(
            """
            ## Next Steps

            After the session, use Notebook 08 to combine the completed Order
            capability with your Product implementation in two architectures.
            """
        ),
    ]
    return _finalize(cells)


def build_ecommerce_notebook() -> nbformat.NotebookNode:
    cells = [
        markdown(
            """
            # 🏪 Ecommerce Agent: Skills or Subagents?

            **After-session learner exercise.** Build both architectures, run
            the same mixed Product+Order request, and compare their Phoenix traces.

            > **Tracing notice:** Phoenix receives prompts, model activity, tool
            arguments, and synthetic results. Never enter real customer data.

            ## Goal

            - **Part A:** one parent with Product and Order specialist subagents.
            - **Part B:** one agent with Product and Order Skills.

            There is no universal winner. Use the traces to decide where each
            boundary is helpful.
            """
        ),
        *_ecommerce_exercise_setup_cells(),
        markdown(
            """
            ## Steps

            ### 🧑‍🤝‍🧑 Part A — specialist subagents

            The Order specialist is provided and already uses `mode="single_turn"`
            with the two direct Order MCP tools. Confirm it, then build the matching
            Product specialist from your Notebook 07 work.
            """
        ),
        code(
            """
            order_agent = make_order_agent()
            assert order_agent.name == "order_agent"
            assert order_agent.mode == "single_turn"
            print("📦 Provided Order specialist ready.")
            """
        ),
        markdown(
            """
            #### ✍️ Product specialist instructions

            Copy or adapt your grounded direct-MCP instructions from Notebook 07.
            """
        ),
        code(
            """
            PRODUCT_INSTRUCTIONS = ""  # YOUR TURN
            assert PRODUCT_INSTRUCTIONS.strip(), "Add Product specialist instructions."
            """,
            exercise_id="product-agent-instructions",
            exercise_role="workspace",
        ),
        markdown(
            """
            #### 🤖 Build the Product specialist

            Keep it single-turn so the ecommerce parent can delegate one bounded job.
            """
        ),
        code(
            """
            product_mcp_tools = load_product_mcp_tools()
            product_agent = Agent(
                name="",  # YOUR TURN: product_agent
                model=GOOGLE_MODEL,
                mode="single_turn",
                instruction=PRODUCT_INSTRUCTIONS,
                tools=[],  # YOUR TURN: add product_mcp_tools
            )
            assert product_agent.name == "product_agent"
            assert product_agent.tools == [product_mcp_tools]
            """,
            exercise_id="product-agent",
            exercise_role="workspace",
        ),
        markdown(
            """
            #### ✍️ Parent instructions

            Tell the parent to delegate Order and Product work to the matching
            specialist and combine only grounded returned results.
            """
        ),
        code(
            """
            ECOMMERCE_SUBAGENT_INSTRUCTIONS = ""  # YOUR TURN
            assert ECOMMERCE_SUBAGENT_INSTRUCTIONS.strip(), "Add parent instructions."
            """,
            exercise_id="ecommerce-subagents-instructions",
            exercise_role="workspace",
        ),
        markdown(
            """
            #### 🏗️ Build the parent ecommerce agent

            The parent owns the conversation; specialists own their tools and loops.
            """
        ),
        code(
            """
            ecommerce_subagent_agent = Agent(
                name="",  # YOUR TURN: ecommerce_agent
                model=GOOGLE_MODEL,
                instruction=ECOMMERCE_SUBAGENT_INSTRUCTIONS,
                sub_agents=[],  # YOUR TURN: add order_agent and product_agent
            )
            assert ecommerce_subagent_agent.name == "ecommerce_agent"
            assert ecommerce_subagent_agent.sub_agents == [order_agent, product_agent]
            ecommerce_subagent_runner = make_workshop_runner(
                ecommerce_subagent_agent,
                "08-ecommerce-subagents",
            )
            """,
            exercise_id="ecommerce-subagents-agent",
            exercise_role="workspace",
        ),
        markdown(
            """
            #### ▶️ Run Part A

            Keep this prepared mixed request unchanged for both architectures.
            """
        ),
        code(
            """
            _ = await run_traced_turn(
                trace_name="08-A-ecommerce-subagent-agent",
                runner=ecommerce_subagent_runner,
                prompt=ECOMMERCE_PROMPT,
                session_id="08-A-ecommerce-subagent-agent",
            )
            """
        ),
        markdown(
            """
            ### 📚 Part B — one agent with two Skills

            The complete Order Skill and Order MCP wiring are provided. Finish the
            Product Skill from Notebook 06, then place both procedures inside one
            agent boundary.
            """
        ),
        code(
            """
            order_skill = load_order_skill()
            order_skill_tools = load_order_skill_tools()
            order_mcp_tools = load_order_mcp_tools()
            assert order_skill.frontmatter.name == "order-support"
            print("📦 Provided Order Skill and tools ready.")
            """
        ),
        markdown(
            """
            #### 📘 Finish and load your Product Skill

            Open `PRODUCT_SKILL_DIR / "SKILL.md"`, replace all five `YOUR TURN`
            lines, and rerun this check.
            """
        ),
        code(
            """
            product_skill_source = (
                PRODUCT_SKILL_DIR / "SKILL.md"
            ).read_text(encoding="utf-8")
            assert "YOUR TURN" not in product_skill_source, "Finish the Product Skill."
            product_skill = load_skill_from_dir(PRODUCT_SKILL_DIR)
            product_mcp_tools = load_product_mcp_tools()
            print("🛍️ Product Skill ready.")
            """,
            exercise_id="product-skill",
            exercise_role="workspace",
        ),
        markdown(
            """
            #### ✍️ One-agent instructions

            Explain when to use each Skill and require grounded synthesis. Keep
            domain procedures in the Skills instead of duplicating them here.
            """
        ),
        code(
            """
            ECOMMERCE_SKILL_INSTRUCTIONS = ""  # YOUR TURN
            assert ECOMMERCE_SKILL_INSTRUCTIONS.strip(), "Add ecommerce Skill instructions."
            """,
            exercise_id="ecommerce-skills-instructions",
            exercise_role="workspace",
        ),
        markdown(
            """
            #### 🏗️ Build one ecommerce agent with both Skills

            This architecture shares one prompt, one conversation context, and
            one model loop. Skill activation controls which procedure and declared
            tools enter the active work.
            """
        ),
        code(
            """
            ECOMMERCE_SKILLS = []  # YOUR TURN: add order_skill and product_skill
            ECOMMERCE_ADDITIONAL_TOOLS = []  # YOUR TURN: add both MCP toolsets
            assert ECOMMERCE_SKILLS == [order_skill, product_skill]
            assert ECOMMERCE_ADDITIONAL_TOOLS == [order_mcp_tools, product_mcp_tools]
            ecommerce_skill_toolset = SkillToolset(
                skills=ECOMMERCE_SKILLS,
                additional_tools=ECOMMERCE_ADDITIONAL_TOOLS,
            )
            ecommerce_skill_agent = Agent(
                name="",  # YOUR TURN: ecommerce_agent
                model=GOOGLE_MODEL,
                instruction=ECOMMERCE_SKILL_INSTRUCTIONS,
                tools=[],  # YOUR TURN: add ecommerce_skill_toolset
            )
            assert ecommerce_skill_agent.name == "ecommerce_agent"
            assert ecommerce_skill_agent.tools == [ecommerce_skill_toolset]
            ecommerce_skill_runner = make_workshop_runner(
                ecommerce_skill_agent,
                "08-ecommerce-skills",
            )
            """,
            exercise_id="ecommerce-skills-agent",
            exercise_role="workspace",
        ),
        markdown(
            """
            #### ▶️ Run Part B

            Use the identical Product+Order request.
            """
        ),
        code(
            """
            _ = await run_traced_turn(
                trace_name="08-B-ecommerce-skill-agent",
                runner=ecommerce_skill_runner,
                prompt=ECOMMERCE_PROMPT,
                session_id="08-B-ecommerce-skill-agent",
            )
            """
        ),
        markdown(
            """
            ## Checks

            ### 🔎 Compare the two Phoenix traces

            Write a short answer under every question.

            1. **How many model calls occurred in each architecture?**
               _Your answer:_
            2. **Where did delegation appear in the subagent trace?**
               _Your answer:_
            3. **Which instructions and tools entered each context?**
               _Your answer:_
            4. **Which architecture used more input and output tokens?**
               _Your answer:_
            5. **Did Product context enter Order specialist work, or vice versa?**
               _Your answer:_
            6. **Did the parent combine grounded results without inventing fields?**
               _Your answer:_
            7. **Which architecture would the learner choose for a small stable agent?**
               _Your answer:_
            8. **Which architecture would the learner choose as more domains and domain-specific policies are added?**
               _Your answer:_
            """
        ),
        markdown(
            """
            ### 🧹 Clean up

            Close all shared MCP connections after both traces are flushed.
            """
        ),
        code(
            """
            await close_workshop_tools()
            print("🧹 Ecommerce workshop connections closed.")
            """
        ),
        markdown(
            """
            ## Next Steps

            Prefer one agent with Skills when shared context stays safe and simple.
            Prefer specialist subagents when domains need isolated prompts, tools,
            context, policies, or independent reasoning loops.
            """
        ),
    ]
    return _finalize(cells)


def write_notebooks() -> None:
    NOTEBOOK_DIR.mkdir(parents=True, exist_ok=True)
    notebooks = (
        (ORDERS_DEMO_OUTPUT, build_orders_demo_notebook()),
        (ARCHITECTURE_DEMO_OUTPUT, build_architecture_demo_notebook()),
        (PRODUCT_EXERCISE_OUTPUT, build_product_notebook(solution=False)),
        (ECOMMERCE_EXERCISE_OUTPUT, build_ecommerce_notebook()),
    )
    for path, notebook in notebooks:
        nbformat.validate(notebook)
        nbformat.write(notebook, path)
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    write_notebooks()
