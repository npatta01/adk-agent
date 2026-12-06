from __future__ import annotations

import base64
import textwrap
from pathlib import Path

import nbformat


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_DIR = ROOT / "notebooks"
ASSET_DIR = NOTEBOOK_DIR / "assets"
FUNCTION_OUTPUT = NOTEBOOK_DIR / "02_product_function_tools_phoenix.ipynb"
SKILL_OUTPUT = NOTEBOOK_DIR / "03_product_agent_skill_phoenix.ipynb"

FIRST_PROMPT = (
    "Find two highly rated 55-inch 4K TVs under $400. Show me the two "
    "strongest matches, prioritizing rating and number of reviews."
)
SECOND_PROMPT = (
    "Compare those two using their full product details. Compare availability, "
    "seller, brand, and key specifications, then recommend one. Clearly identify "
    "any missing information."
)


def markdown(source: str) -> nbformat.NotebookNode:
    return nbformat.v4.new_markdown_cell(textwrap.dedent(source).strip())


def code(source: str) -> nbformat.NotebookNode:
    return nbformat.v4.new_code_cell(textwrap.dedent(source).strip())


def trace_screenshot_cell(
    heading: str,
    introduction: str,
    images: tuple[tuple[str, str, str], ...],
) -> nbformat.NotebookNode:
    """Create one Markdown cell with portable, inline PNG attachments."""
    sections = [f"### {heading}", "", introduction]
    attachments = {}
    for filename, alt_text, caption in images:
        sections.extend(("", f"![{alt_text}](attachment:{filename})", "", f"*{caption}*"))
        attachments[filename] = {
            "image/png": base64.b64encode((ASSET_DIR / filename).read_bytes()).decode()
        }

    cell = markdown("\n".join(sections))
    cell.attachments = attachments
    return cell


def embed_function_trace_screenshots(
    notebook: nbformat.NotebookNode,
) -> nbformat.NotebookNode:
    """Insert or refresh the screenshots while preserving executed outputs."""
    screenshot_cells = (
        (
            "FIRST_PROMPT =",
            trace_screenshot_cell(
                "Phoenix trace — Turn 1",
                "The first trace shows what the model knew about the tools, the search call it chose, and the candidate response it produced.",
                (
                    (
                        "turn-1-tool-definitions.png",
                        "Phoenix Tools tab showing the search and product-detail schemas",
                        "The function names, type hints, and docstrings become model-visible tool schemas.",
                    ),
                    (
                        "turn-1-tool-call.png",
                        "Phoenix trace showing the model calling search_products",
                        "The model translates the request into one `search_products` call.",
                    ),
                    (
                        "turn-1-output.png",
                        "Phoenix output showing the two selected television candidates",
                        "The first turn returns two candidates grounded in the search result.",
                    ),
                ),
            ),
        ),
        (
            "SECOND_PROMPT =",
            trace_screenshot_cell(
                "Phoenix trace — Turn 2",
                "The follow-up trace shows the retained conversation context, two detail lookups, and the grounded comparison.",
                (
                    (
                        "turn-2-detail-calls.png",
                        "Phoenix trace showing two get_product_details calls",
                        "The agent reuses both product IDs from Turn 1 and retrieves each full record.",
                    ),
                    (
                        "turn-2-output.png",
                        "Phoenix output showing the final product comparison",
                        "The final recommendation is synthesized from the two detailed records.",
                    ),
                ),
            ),
        ),
    )

    for marker, screenshot_cell in screenshot_cells:
        run_index = next(
            index
            for index, cell in enumerate(notebook.cells)
            if cell.cell_type == "code" and marker in cell.source
        )
        following_index = run_index + 1
        if (
            following_index < len(notebook.cells)
            and notebook.cells[following_index].cell_type == "markdown"
            and screenshot_cell.source.splitlines()[0]
            in notebook.cells[following_index].source
        ):
            notebook.cells[following_index] = screenshot_cell
        else:
            notebook.cells.insert(following_index, screenshot_cell)

    for index, cell in enumerate(notebook.cells):
        cell.id = f"cell-{index:02d}"
    return notebook


def embed_skill_trace_screenshot(
    notebook: nbformat.NotebookNode,
) -> nbformat.NotebookNode:
    """Insert or refresh the skill-toolset screenshot after Turn 1."""
    screenshot_cell = trace_screenshot_cell(
        "Phoenix trace — Skill toolset",
        "The model receives framework-level tools for discovering, loading, reading, and running skills rather than the product functions directly.",
        (
            (
                "skill-toolset.png",
                "Phoenix Tools tab showing the skill discovery and loading schemas",
                "`list_skills` and `load_skill` expose the capability on demand; the loaded `SKILL.md` then guides script execution.",
            ),
        ),
    )
    run_index = next(
        index
        for index, cell in enumerate(notebook.cells)
        if cell.cell_type == "code" and "FIRST_PROMPT =" in cell.source
    )
    following_index = run_index + 1
    if (
        following_index < len(notebook.cells)
        and notebook.cells[following_index].cell_type == "markdown"
        and "### Phoenix trace — Skill toolset"
        in notebook.cells[following_index].source
    ):
        notebook.cells[following_index] = screenshot_cell
    else:
        notebook.cells.insert(following_index, screenshot_cell)

    for index, cell in enumerate(notebook.cells):
        cell.id = f"cell-{index:02d}"
    return notebook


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


def _setup_cells() -> list[nbformat.NotebookNode]:
    return [
        markdown(
            """
            ## Setup

            ### 1. Use the hosted workshop environment

            Hosted JupyterLab already contains the dependencies from
            notebooks/requirements.txt, including ADK 2.15.1 with MCP 2.3.0.
            Continue directly to the environment cell.
            """
        ),
        markdown(
            """
            ### 2. Load the environment

            Hosted notebooks use the operator-configured workshop writer key. For local use,
            configure credentials in a private `.env` file outside the notebook; this future
            Google-model example also needs its original `GOOGLE_API_KEY`. Never type real
            keys into a cell or a saved output.

            Open [the workshop Phoenix viewer](https://phoenix.np-training.dev) using the shared
            viewer login. It is separate from the MEMBER API key used to send traces. Workshop
            data is visible to the class; use only synthetic classroom prompts.
            """
        ),
        code(
            """
            import os
            from getpass import getuser
            from dotenv import load_dotenv

            load_dotenv(override=False)
            load_dotenv("/etc/skel/.env", override=False)
            os.environ.setdefault("PHOENIX_BASE_URL", "https://phoenix.np-training.dev")
            os.environ.setdefault("PHOENIX_COLLECTOR_ENDPOINT", os.environ["PHOENIX_BASE_URL"].rstrip("/") + "/v1/traces")
            os.environ.setdefault("PHOENIX_UI_URL", os.environ["PHOENIX_BASE_URL"])
            os.environ.setdefault("PHOENIX_PROJECT_NAME", os.getenv("JUPYTERHUB_USER") or getuser())
            if not os.getenv("PHOENIX_API_KEY", "").strip():
                raise RuntimeError("Ask the operator to configure the workshop MEMBER writer key outside this notebook.")
            if "app.phoenix.arize.com" in os.environ["PHOENIX_COLLECTOR_ENDPOINT"]:
                raise RuntimeError("Update the retired Phoenix Cloud endpoint using .env.example.")
            """
        ),
        markdown(
            """
            ### 3. Set the notebook values

            The notebook uses the credentials from the wiki cell and works when started from either the repository root or `notebooks/`.
            """
        ),
        code(
            """
            import os
            from pathlib import Path

            from dotenv import load_dotenv

            load_dotenv()


            REPOSITORY_ROOT = Path.cwd().resolve()
            if REPOSITORY_ROOT.name == "notebooks":
                REPOSITORY_ROOT = REPOSITORY_ROOT.parent

            PROJECT_NAME = os.environ["PHOENIX_PROJECT_NAME"]
            GOOGLE_MODEL = os.getenv("GOOGLE_MODEL", "gemini-3.1-flash-lite")
            print(f"Using {GOOGLE_MODEL} with Phoenix project {PROJECT_NAME!r}.")
            """
        ),
        markdown(
            """
            ### 4. Enable Phoenix tracing

            A **span** records one operation, such as a model request or tool execution. Related spans form a **trace**. The ADK instrumentor connects the agent's model and tool operations to Phoenix.

            Run this cell once per kernel. The guard prevents duplicate instrumentation when a cell is rerun.
            """
        ),
        code(
            """
            from openinference.instrumentation.google_adk import GoogleADKInstrumentor
            from phoenix.otel import register

            os.environ["PHOENIX_PROJECT_NAME"] = PROJECT_NAME
            os.environ.setdefault(
                "PHOENIX_COLLECTOR_ENDPOINT",
                "https://phoenix.np-training.dev/v1/traces",
            )
            os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "FALSE")

            if "_PHOENIX_TRACER_PROVIDER" not in globals():
                _PHOENIX_TRACER_PROVIDER = register(
                    project_name=PROJECT_NAME,
                    endpoint=os.environ["PHOENIX_COLLECTOR_ENDPOINT"],
                    api_key=os.environ["PHOENIX_API_KEY"],
                    protocol="http/protobuf",
                    verbose=False,
                    batch=True,
                )
                GoogleADKInstrumentor().instrument(
                    tracer_provider=_PHOENIX_TRACER_PROVIDER
                )

            tracer_provider = _PHOENIX_TRACER_PROVIDER
            print(f"Phoenix tracing enabled for project={PROJECT_NAME!r}.")
            """
        ),
    ]


def _conversation_cells(runner_name: str, session_id: str) -> list[nbformat.NotebookNode]:
    return [
        markdown(
            """
            ### Run turn 1 — discover two candidates

            A **session** is the conversation record ADK carries across turns. The first request should search for candidates and preserve the selected product IDs in the conversation.

            Before running the cell, predict which capability the agent needs first.
            """
        ),
        code(
            f'''
            FIRST_PROMPT = {FIRST_PROMPT!r}

            await {runner_name}.run_debug(
                FIRST_PROMPT,
                session_id={session_id!r},
                verbose=True,
            )
            '''
        ),
        markdown(
            """
            ### Run turn 2 — retrieve details and compare

            “Those two” depends on the session history. Search results contain enough information to shortlist products, while the detail operation adds seller, availability, brand, description, and specifications.

            Before running the cell, predict how many detail lookups a grounded comparison requires.
            """
        ),
        code(
            f'''
            SECOND_PROMPT = {SECOND_PROMPT!r}

            await {runner_name}.run_debug(
                SECOND_PROMPT,
                session_id={session_id!r},
                verbose=True,
            )
            '''
        ),
    ]


def _flush_cells(trace_rows: str) -> list[nbformat.NotebookNode]:
    return [
        markdown(
            """
            ## Checks

            ### Flush the latest spans

            Phoenix batches telemetry in the background. Flushing ensures the latest model and tool spans leave the notebook process before you open the trace explorer.
            """
        ),
        code(
            """
            tracer_provider.force_flush()
            print(f"Traces flushed to Phoenix project {PROJECT_NAME!r}.")
            """
        ),
        markdown(
            f"""
            ### What to notice in Phoenix

            Open your configured Phoenix project and inspect the two ADK turns. Model behavior is nondeterministic, so treat the expected path as a hypothesis and verify the actual spans.

            | Evidence | What it demonstrates |
            | --- | --- |
            {trace_rows}
            | Second model response | The final recommendation is synthesized from returned data rather than invented facts. |

            Ask three questions while reading the trace:

            1. Which fields came from search, and which required full product details?
            2. Where did the product IDs move from one operation to the next?
            3. Did the final answer clearly identify missing data?
            """
        ),
    ]


def build_function_tools_notebook() -> nbformat.NotebookNode:
    cells = [
        markdown(
            """
            # Product Shopping Agent — Ordinary Function Tools

            This notebook implements a shopping assistant with two ordinary Google ADK function tools. One discovers product candidates, and the other retrieves authoritative details for one product ID.

            > **Tracing notice:** automatic instrumentation sends prompts, model activity, tool arguments, and tool results to the configured Arize Phoenix project. Use only the supplied product examples and classroom prompts.

            ## Goal

            By the end, you can explain:

            1. why search and product details are separate capabilities;
            2. how ADK turns typed Python functions and docstrings into model-visible tools;
            3. how one conversation can produce search → details → final answer; and
            4. how that trajectory appears in Phoenix.

            ```text
            User → ADK agent → search_products     → product service
                             → get_product_details → product service
                             → grounded comparison
            ```
            """
        ),
        *_setup_cells(),
        markdown(
            """
            ## Steps

            ### Step 1 — import the two ordinary Python capabilities

            A **function tool** is a normal typed Python function that ADK makes available to the model. The function does the real work; the model only proposes its name and arguments.

            To keep the comparison with the next notebook fair, both lessons use the same instructor-authored API client file. This notebook imports only its functions—it does not load the surrounding skill or read `SKILL.md`.
            """
        ),
        code(
            """
            import sys

            SKILL_SCRIPT_DIR = (
                REPOSITORY_ROOT / "skills" / "product-shopping" / "scripts"
            )
            if str(SKILL_SCRIPT_DIR) not in sys.path:
                sys.path.insert(0, str(SKILL_SCRIPT_DIR))

            from product_catalog import (
                get_product_details,
                search_products,
            )

            print("Imported:", search_products.__name__, "and", get_product_details.__name__)
            """
        ),
        markdown(
            """
            ### Step 2 — inspect the API boundary before adding an agent

            Search returns a bounded candidate list with IDs, prices, ratings, and review counts. Product details accepts one numeric ID and returns fields such as availability, seller, brand, and specifications.

            Running ordinary Python first separates API behavior from later model behavior. The first candidate is used only to demonstrate the detail response shape.
            """
        ),
        code(
            """
            preview_search = search_products("55-inch 4K TV under $400")
            preview_products = preview_search["products"]

            preview_rows = [
                {
                    key: product.get(key)
                    for key in ("product_id", "name", "price", "rating", "review_count")
                }
                for product in preview_products[:3]
            ]
            preview_rows
            """
        ),
        markdown(
            """
            #### Retrieve the full record for one qualifying candidate

            Use the first result's product ID to call the second function and inspect its richer response.
            """
        ),
        code(
            """
            preview_product_id = str(preview_products[0]["product_id"])
            preview_details = get_product_details(preview_product_id)
            {
                key: preview_details.get(key)
                for key in (
                    "product_id",
                    "name",
                    "brand",
                    "seller",
                    "availability",
                    "specifications",
                )
            }
            """
        ),
        markdown(
            """
            ### Step 3 — register both functions on an ADK agent

            The system instruction gives the agent a broad role. The tool names and docstrings provide the details it uses to decide what to call.

            The instruction is deliberately concise so you can observe the agent's choices rather than prescribe its path.
            """
        ),
        code(
            """
            from google.adk.agents import Agent
            from google.adk.runners import InMemoryRunner

            SYSTEM_INSTRUCTION = (
                "You are a helpful shopping assistant. "
                "Use the available tools when needed and base your answer on their results."
            )

            shopping_agent = Agent(
                name="product_function_tools_agent",
                model=GOOGLE_MODEL,
                instruction=SYSTEM_INSTRUCTION,
                tools=[search_products, get_product_details],
            )
            function_tools_runner = InMemoryRunner(
                agent=shopping_agent,
                app_name="product_function_tools_phoenix",
            )
            print("Function-tools agent ready.")
            """
        ),
        *_conversation_cells("function_tools_runner", "product-function-tools-session"),
        *_flush_cells(
            "| `search_products` span | The model translated the first request into a search query. |\n"
            "| Two `get_product_details` spans | The model reused product IDs from the session and retrieved both complete records. |"
        ),
        markdown(
            """
            ## Next Steps

            1. Change the budget and inspect how the selected candidates change.
            2. Ask about a specification absent from both detail records. Does the agent admit the gap?
            3. Run the follow-up with a new session ID. What does “those two” refer to now?
            4. Continue to Notebook 3 to package the same shopping capability as one Agent Skill.

            Primary references:

            - [Google ADK documentation](https://google.github.io/adk-docs/)
            - [Phoenix tracing documentation](https://arize.com/docs/phoenix/tracing/how-to-tracing/setup-tracing)
            """
        ),
    ]
    return embed_function_trace_screenshots(_finalize(cells))


def build_skill_notebook() -> nbformat.NotebookNode:
    cells = [
        markdown(
            """
            # Product Shopping Agent — One Self-Contained Agent Skill

            This notebook solves the same shopping task as Notebook 2, but the agent receives one directory-backed capability: `product-shopping`. The directory contains both the procedure and the executable product client.

            > **Tracing notice:** automatic instrumentation sends prompts, model activity, skill arguments, and script results to the configured Arize Phoenix project. Use only the supplied product examples and classroom prompts.

            ## Goal

            By the end, you can explain:

            1. how an Agent Skill packages instructions and supporting resources;
            2. how ADK discovers and loads `SKILL.md` only when relevant;
            3. why a host needs an explicit executor for bundled scripts; and
            4. how the skill trajectory differs from direct function tools in Phoenix.

            ```text
            User → ADK agent → load product-shopping
                             → run bundled search operation
                             → run bundled details operation
                             → grounded comparison
            ```
            """
        ),
        *_setup_cells(),
        markdown(
            """
            ## Steps

            ### Step 1 — inspect the skill as a directory

            A **skill** is a directory containing a required `SKILL.md` plus optional references, assets, and scripts. Its short description supports discovery; its full instructions load only when the skill is relevant.

            This skill has one cohesive CLI with two operations rather than two separately registered agent tools.
            """
        ),
        code(
            """
            SKILL_DIR = REPOSITORY_ROOT / "skills" / "product-shopping"
            SKILL_MD = SKILL_DIR / "SKILL.md"
            SKILL_SCRIPT = SKILL_DIR / "scripts" / "product_catalog.py"

            print("product-shopping/")
            print("├── SKILL.md")
            print("└── scripts/")
            print("    └── product_catalog.py")
            """
        ),
        markdown(
            """
            ### Step 2 — read the procedure the model will load

            `SKILL.md` explains when the skill applies, the exact script interface, the search-then-details sequence, and the grounding rules. Displaying it makes the agent's operating procedure inspectable rather than hidden in framework code.
            """
        ),
        code(
            """
            from IPython.display import Markdown, display

            display(Markdown(SKILL_MD.read_text(encoding="utf-8")))
            """
        ),
        markdown(
            """
            ### Step 3 — load the skill and choose its executor

            `load_skill_from_dir` reads `SKILL.md` and bundles the files under `scripts/`. `SkillToolset` exposes discovery, loading, resource access, and script execution to the agent.

            > **Trusted-code boundary:** this lesson uses `UnsafeLocalCodeExecutor` only because `product_catalog.py` is a trusted, instructor-authored file committed with the notebook. Never use this executor for unknown or user-supplied skills. Production systems should use a container or managed sandbox.
            """
        ),
        code(
            """
            from google.adk.code_executors import UnsafeLocalCodeExecutor
            from google.adk.skills import load_skill_from_dir
            from google.adk.tools.skill_toolset import SkillToolset

            product_shopping_skill = load_skill_from_dir(SKILL_DIR)
            trusted_local_executor = UnsafeLocalCodeExecutor(timeout_seconds=45)
            product_shopping_toolset = SkillToolset(
                skills=[product_shopping_skill],
                code_executor=trusted_local_executor,
                script_timeout=40,
            )

            print("Loaded skill:", product_shopping_skill.name)
            print("Bundled scripts:", product_shopping_skill.resources.list_scripts())
            """
        ),
        markdown(
            """
            ### Step 4 — give the agent the skill toolset

            The agent receives the skill toolset instead of separately registered product functions. The instruction stays concise so you can observe how the skill guides the agent.
            """
        ),
        code(
            """
            from google.adk.agents import Agent
            from google.adk.runners import InMemoryRunner

            SYSTEM_INSTRUCTION = (
                "You are a helpful shopping assistant. "
                "Use the available skill when needed and base your answer on its results."
            )

            shopping_agent = Agent(
                name="product_skill_agent",
                model=GOOGLE_MODEL,
                instruction=SYSTEM_INSTRUCTION,
                tools=[product_shopping_toolset],
            )
            skill_runner = InMemoryRunner(
                agent=shopping_agent,
                app_name="product_agent_skill_phoenix",
            )
            print("Skill-based agent ready.")
            """
        ),
        *_conversation_cells("skill_runner", "product-agent-skill-session"),
        *_flush_cells(
            "| `list_skills` / `load_skill` spans | The model discovered the directory capability and loaded its full procedure. |\n"
            "| `run_skill_script` spans | The model ran the bundled search and detail operations instead of receiving direct product function tools. |"
        ),
        markdown(
            """
            ### Compare the two implementations

            | Ordinary function tools | Self-contained Agent Skill |
            | --- | --- |
            | Two Python functions are always registered on the agent. | One directory is discovered and loaded when relevant. |
            | Tool docstrings describe each operation. | `SKILL.md` describes the complete multi-step procedure. |
            | Trace names the product functions directly. | Trace shows skill loading and `run_skill_script`. |
            | No general code executor is required. | The host explicitly chooses how trusted scripts execute. |

            Neither architecture is universally better. Function tools are simpler for stable application APIs. A skill becomes valuable when the procedure, supporting files, and executable helpers should travel together as one reusable capability.
            """
        ),
        markdown(
            """
            ## Next Steps

            1. Add a grounding rule to `SKILL.md` and rerun without changing the agent definition.
            2. Ask for three products and inspect whether the agent retrieves all three detail records.
            3. Break the script path deliberately and observe the skill error in Phoenix.
            4. Discuss which executor boundary would be appropriate for an untrusted third-party skill.

            Primary references:

            - [Google ADK documentation](https://google.github.io/adk-docs/)
            - [Agent Skills specification](https://agentskills.io/specification)
            - [Phoenix tracing documentation](https://arize.com/docs/phoenix/tracing/how-to-tracing/setup-tracing)
            """
        ),
    ]
    return embed_skill_trace_screenshot(_finalize(cells))


def write_notebooks() -> None:
    NOTEBOOK_DIR.mkdir(parents=True, exist_ok=True)
    nbformat.write(build_function_tools_notebook(), FUNCTION_OUTPUT)
    nbformat.write(build_skill_notebook(), SKILL_OUTPUT)
    print(FUNCTION_OUTPUT)
    print(SKILL_OUTPUT)


if __name__ == "__main__":
    write_notebooks()
