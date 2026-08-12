from pathlib import Path

import nbformat


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"
ACTIVE = (
    "01_adk_fundamentals.ipynb",
    "02_order_agent_local_tools.ipynb",
    "03_order_agent_optimizations.ipynb",
    "04_agent_design_architectures.ipynb",
)
STORE_SCREENSHOTS = (
    ("phoenix-store-agent-loop.png", "Store agent tool call"),
    ("phoenix-store-tool-definition.png", "Store agent tool definition"),
    ("phoenix-store-grounded-answer.png", "Store agent grounded answer"),
)
ORDER_SCREENSHOTS = (
    ("phoenix-order-trace-overview.png", "Order trace overview"),
    ("phoenix-order-tool-definitions.png", "Order tool definitions"),
    ("phoenix-list-orders-result.png", "list_orders result"),
    ("phoenix-order-context-growth.png", "Order context growth"),
    ("phoenix-get-order-result.png", "get_order result"),
    ("phoenix-order-final-answer.png", "Order final answer"),
)


def read(name):
    return nbformat.read(NOTEBOOKS / name, as_version=4)


def source(notebook, kind=None):
    cells = notebook.cells
    if kind:
        cells = [cell for cell in cells if cell.cell_type == kind]
    return "\n".join(cell.source for cell in cells)


def assert_attached_screenshot_sequence(notebook, expected):
    screenshot_cells = [
        cell
        for cell in notebook.cells
        if cell.cell_type == "markdown" and cell.get("attachments")
    ]
    assert [next(iter(cell.attachments)) for cell in screenshot_cells] == [
        filename for filename, _ in expected
    ]
    for cell, (filename, alt_text) in zip(screenshot_cells, expected):
        assert f"![{alt_text}](attachment:{filename})" in cell.source
        assert "**What to notice**" in cell.source


def test_exactly_four_numbered_notebooks_are_active():
    actual = tuple(path.name for path in sorted(NOTEBOOKS.glob("0*.ipynb")))
    assert actual == ACTIVE


def test_all_notebooks_are_friendly_and_preinstalled():
    for name in ACTIVE:
        notebook = read(name)
        all_source = source(notebook)
        markdown = source(notebook, "markdown")
        code = source(notebook, "code")

        assert "%pip" not in code
        assert "langfuse" not in all_source.casefold()
        assert "setup_workshop(" in code
        assert "✅" in markdown
        assert "🎯" in markdown
        assert "▶️" in markdown
        assert "🔎" in markdown
        assert "TODO" not in all_source
        assert "FILL IN" not in all_source.upper()


def test_notebooks_keep_setup_clean_and_teaching_mechanisms_visible():
    for name in ACTIVE:
        code_sources = [
            cell.source for cell in read(name).cells if cell.cell_type == "code"
        ]
        assert all("repo_root" not in cell and "sys.path" not in cell for cell in code_sources)

    fundamentals = read("01_adk_fundamentals.ipynb")
    fundamentals_source = source(fundamentals)
    assert "show_source(get_store_hours)" in source(fundamentals, "code")
    assert "shopping_assistant" not in fundamentals_source
    assert "phoenix-store-agent-loop.png" in fundamentals_source
    assert "phoenix-store-grounded-answer.png" in fundamentals_source
    assert "phoenix-agent-tool-call.png" not in fundamentals_source
    assert "phoenix-agent-grounded-answer.png" not in fundamentals_source

    optimized = read("03_order_agent_optimizations.ipynb")
    optimized_cells = [cell.source for cell in optimized.cells]
    assert not any("setup_workshop" in cell and "ORDER_PROMPT" in cell for cell in optimized_cells)
    assert "McpToolset(" in source(optimized)
    assert "# Load the reusable procedures" in source(optimized, "code")
    assert "# Activate only the tools" in source(optimized, "code")

    architectures = read("04_agent_design_architectures.ipynb")
    assert "# Give the parent focused specialists" in source(architectures, "code")


def test_store_notebook_teaches_the_full_loop():
    notebook = read("01_adk_fundamentals.ipynb")
    all_text = source(notebook)
    code = source(notebook, "code")

    assert "_STORE_HOURS" in code
    assert "show_json(_STORE_HOURS)" in code
    assert "pprint(_STORE_HOURS)" not in code
    assert "2 LLM calls" in all_text
    assert "1 tool call" in all_text
    assert "174 total tokens = 143 prompt + 31 completion" in all_text
    assert "249 total tokens = 236 prompt + 13 completion" in all_text
    assert "split not visible" not in all_text
    assert "phoenix-store-tool-definition.png" in all_text
    assert "appended to the message history" in all_text
    assert "If Phoenix is unavailable" not in all_text
    assert "The model does not know whether the tool uses an API" in all_text
    assert "- **Calls:** 2 LLM calls and 1 tool call" in all_text
    assert 'show_text("System instruction", STORE_INSTRUCTION)' in code
    assert 'show_text("Customer request", STORE_PROMPT)' in code
    assert_attached_screenshot_sequence(notebook, STORE_SCREENSHOTS)

    markdown_cells = [
        cell.source for cell in notebook.cells if cell.cell_type == "markdown"
    ]
    explanation_index = next(
        index
        for index, cell_source in enumerate(markdown_cells)
        if "appended to the message history" in cell_source
    )
    grounded_answer_index = next(
        index
        for index, cell_source in enumerate(markdown_cells)
        if "phoenix-store-grounded-answer.png" in cell_source
    )
    assert explanation_index < grounded_answer_index


def test_local_order_notebook_teaches_five_boundaries_without_reader_facing_mcp():
    notebook = read("02_order_agent_local_tools.ipynb")
    all_text = source(notebook)
    reader_facing_markdown = source(notebook, "markdown")

    assert "MCP" not in reader_facing_markdown
    assert "3 LLM calls" in all_text
    assert "2 tool calls" in all_text
    for value in ("283", "567", "1,206", "541", "26", "1,081", "125"):
        assert value in all_text
    for filename, _ in ORDER_SCREENSHOTS:
        assert filename in all_text
    assert_attached_screenshot_sequence(notebook, ORDER_SCREENSHOTS)
    assert "split not visible" not in all_text
    assert "not applicable" not in all_text
    assert "Tool output is not model completion text" in all_text

    code_cells = [
        cell.source for cell in notebook.cells if cell.cell_type == "code"
    ]
    assert sum(cell == "show_source(list_orders)" for cell in code_cells) == 1
    assert sum(cell == "show_source(get_order)" for cell in code_cells) == 1
    assert not any(
        "show_source(list_orders)" in cell and "show_source(get_order)" in cell
        for cell in code_cells
    )
    assert 'show_text("System instruction", BASE_INSTRUCTION)' in all_text
    assert 'show_text("Customer request", ORDER_PROMPT)' in all_text


def test_later_notebooks_keep_trace_reading_prompts_concise():
    optimized = source(read("03_order_agent_optimizations.ipynb"))
    architectures = source(read("04_agent_design_architectures.ipynb"))

    assert "LLM/tool boundaries" in optimized
    assert "tool schemas in context" in optimized
    assert "total tokens" in optimized
    assert "Skills or specialist contexts" in architectures
    assert "total-token comparison" in architectures


def test_skill_dependencies_are_imported_before_use():
    for name in (
        "03_order_agent_optimizations.ipynb",
        "04_agent_design_architectures.ipynb",
    ):
        notebook = read(name)
        code_cells = [
            (index, cell.source)
            for index, cell in enumerate(notebook.cells)
            if cell.cell_type == "code"
        ]
        setup_index, setup_source = next(
            (index, cell_source)
            for index, cell_source in code_cells
            if "setup_workshop" in cell_source
        )

        assert "from google.adk.skills import load_skill_from_dir" in setup_source
        assert "from google.adk.tools.skill_toolset import SkillToolset" in setup_source

        load_skill_index = next(
            index
            for index, cell_source in code_cells
            if "load_skill_from_dir(ORDER_SKILL.parent)" in cell_source
        )
        skill_toolset_index = next(
            index
            for index, cell_source in code_cells
            if "SkillToolset(" in cell_source
        )
        assert setup_index < load_skill_index
        assert setup_index < skill_toolset_index


def test_local_order_notebook_has_no_mcp():
    notebook = read("02_order_agent_local_tools.ipynb")
    code = source(notebook, "code")

    assert "tools=[list_orders, get_order]" in code
    assert "McpToolset" not in code
    assert "order_tools_from_mcp" not in code
    assert "show_source(list_orders)" in code
    assert "ORDER_PROMPT = (" in code
    assert '"Find my most recent order from July 1 through July 31, 2026. "' in code
    assert '"Tell me its status, total, and every item\'s name and quantity."' in code


def test_intro_notebooks_use_distinct_trace_names():
    fundamentals_code = source(read("01_adk_fundamentals.ipynb"), "code")
    local_order_code = source(read("02_order_agent_local_tools.ipynb"), "code")

    assert 'trace_name="01-adk-fundamentals-store-hours"' in fundamentals_code
    assert 'trace_name="02-order-local-tools"' in local_order_code


def test_order_optimization_notebook_compares_four_paths_fairly():
    notebook = read("03_order_agent_optimizations.ipynb")
    all_source = source(notebook)
    code = source(notebook, "code")

    assert code.count("ORDER_PROMPT = (") == 1
    assert code.count("BASE_INSTRUCTION = (") == 1
    assert '"Find my most recent order from July 1 through July 31, 2026. "' in code
    assert '"Tell me its status, total, and every item\'s name and quantity."' in code
    assert '"Help customers answer order questions using the available tools. "' in code
    assert '"Use only returned information, and clearly say when information is missing."' in code
    assert "order_tools_from_mcp()" in code
    assert "order_code_from_mcp()" in code
    assert "SkillToolset(" in code
    assert "load_skill_from_dir(" in code
    assert "show_source(order_tools_from_mcp)" in code
    assert "show_source(order_code_from_mcp)" in code
    assert "await close_mcp_tools()" in code
    assert "Comparison" in all_source
    assert "Conclusion" in all_source
    assert '"Tokens": local_result.tokens' in code
    assert '"Tokens": direct_mcp_result.tokens' in code
    assert '"Tokens": code_result.tokens' in code
    assert '"Tokens": skill_result.tokens' in code
    assert '"Latency": local_result.latency_seconds' in code
    for trace_name in (
        "03-a-order-local-tools",
        "03-b-order-direct-mcp",
        "03-c-order-mcp-code",
        "03-d-order-skill",
    ):
        assert f'trace_name="{trace_name}"' in code
    assert sum(len(cell.get("attachments", {})) for cell in notebook.cells) >= 8
    assert "same three model calls and two tool calls" in all_source
    assert "verbose remote schemas" in all_source
    assert "one detailed Order search" in all_source
    assert "one bounded execution" in all_source
    assert "generic Skill tools" in all_source
    assert "exact Order tools" in all_source
    assert "higher token counts in the early turns" in all_source
    assert "Discover the Order tools with one `search` call" in code
    assert 'tags=["orders"]' in code
    assert "Solve the request with `execute`" in code
    assert "2 <= code_result.tool_calls <= 3" in code
    assert 'code_result.tool_names[0] == "search"' in code
    assert 'all(name == "execute" for name in code_result.tool_names[1:])' in code
    assert 'assert search_arguments.get("query")' in code
    assert 'search_arguments.get("tags") == ["orders"]' in code
    guidance_cell = next(
        cell.source
        for cell in notebook.cells
        if cell.cell_type == "code" and "CODE_EXECUTION_GUIDANCE = (" in cell.source
    )
    assert 'query="customer orders"' not in guidance_cell
    assert 'tags=["orders"]' in guidance_cell
    assert "Use only the discovered tools" in guidance_cell
    assert "Follow the discovered schemas exactly" in guidance_cell
    assert len(guidance_cell.split()) < 70
    assert 'tool_filter=["search", "execute"]' in all_source
    assert "Product schemas stay out of this agent's active context" in all_source
    assert "discovery filter, not an authorization boundary" in all_source
    assert "Return requested fields" in code
    assert "final projected result" in all_source
    assert "ecommerce shopping orders" in all_source
    assert "call `get_order` directly" in all_source


def test_order_code_mode_shows_generated_program_and_captured_trace():
    notebook = read("03_order_agent_optimizations.ipynb")
    code = source(notebook, "code")
    attachment_names = {
        name
        for cell in notebook.cells
        for name in cell.get("attachments", {})
    }

    assert "generated_programs = [" in code
    assert 'arguments["code"]' in code
    assert 'show_text("Generated Python sent to execute"' in code
    assert "03-code-mode-trace-search-execute.png" in attachment_names
    assert "03-code-mode-tools-and-answer.png" in attachment_names


def test_architecture_notebook_shows_skills_and_subagents():
    notebook = read("04_agent_design_architectures.ipynb")
    all_source = source(notebook)
    code = source(notebook, "code")

    assert "SkillToolset(" in code
    assert "sub_agents=[" in code
    assert "await close_mcp_tools()" in code
    assert "order_specialist" in code
    assert "store_information_specialist" in code
    assert "Benefits" in all_source
    assert "Trade-offs" in all_source
    assert '"Tokens": skills_result.tokens' in code
    assert '"Tokens": subagent_result.tokens' in code
    assert 'trace_name="04-a-ecommerce-skills"' in code
    assert 'trace_name="04-b-ecommerce-subagents"' in code
    assert sum(len(cell.get("attachments", {})) for cell in notebook.cells) >= 14
    assert "04-skills-architecture.svg" in all_source
    assert "04-subagents-architecture.svg" in all_source
    assert "The parent sees each subagent as a tool" in all_source
    assert "same model response" in all_source
    assert "execute them concurrently" in all_source
    assert "Each specialist has its own instruction, tools, context, and model loop" in all_source
    assert 'show_text("Customer request", MIXED_PROMPT)' in code
    assert '"LLM calls": skills_result.model_calls' in code
    assert '"LLM calls": subagent_result.model_calls' in code
    assert '"Tool calls": skills_result.tool_calls' in code
    assert '"Tool calls": subagent_result.tool_calls' in code
    assert "Parent routing" in code
    assert "two specialist calls" in code

    prompt_cells = [
        cell for cell in notebook.cells
        if cell.cell_type == "code" and "MIXED_PROMPT = (" in cell.source
    ]
    assert len(prompt_cells) == 1
    assert "SKILLS_INSTRUCTION" not in prompt_cells[0].source

    subagent_cells = [
        cell for cell in notebook.cells
        if cell.cell_type == "code"
        and any(
            marker in cell.source
            for marker in (
                'name="order_specialist"',
                'name="store_information_specialist"',
                'name="ecommerce_agent"',
            )
        )
    ]
    assert len(subagent_cells) == 3

    skill_wiring_cells = [
        cell.source
        for cell in notebook.cells
        if cell.cell_type == "code"
    ]
    assert any(
        "skills_order_tools = order_tools_from_mcp()" in cell
        and "SkillToolset(" not in cell
        for cell in skill_wiring_cells
    )
    assert any(
        "ecommerce_skill_tools = SkillToolset(" in cell
        and "load_skill_from_dir" not in cell
        for cell in skill_wiring_cells
    )


def test_every_embedded_image_teaches_an_observation_and_takeaway():
    for name in ACTIVE:
        notebook = read(name)
        image_cells = [
            cell
            for cell in notebook.cells
            if cell.cell_type == "markdown" and cell.get("attachments")
        ]
        for cell in image_cells:
            assert "**What to notice**" in cell.source
            assert "**Takeaway:**" in cell.source


def test_notebook_outputs_never_dump_raw_adk_events():
    for name in ACTIVE:
        notebook = read(name)
        output_text = ""
        for cell in notebook.cells:
            for output in cell.get("outputs", []):
                output_text += str(output.get("text", ""))
                output_text += str(output.get("data", {}).get("text/plain", ""))
        assert "Event(model_version=" not in output_text
        assert "thought_signature=" not in output_text
        assert "UserWarning:" not in output_text
        assert "/tmp/adk-workshop" not in output_text
        assert "Traceback (most recent call last)" not in output_text
