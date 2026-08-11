from __future__ import annotations

import ast
import base64
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import nbformat
from bs4 import BeautifulSoup
from nbconvert import HTMLExporter


ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "scripts" / "build_mcp_skill_workshop_notebooks.py"
ASSET_DIR = ROOT / "notebooks" / "assets" / "mcp-workshop"
NOTEBOOKS = {
    "orders_demo": ROOT
    / "notebooks"
    / "05_orders_mcp_skill_subagents_demo_phoenix.ipynb",
    "architecture_demo": ROOT
    / "notebooks"
    / "06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb",
    "product_exercise": ROOT
    / "notebooks"
    / "07_product_mcp_skill_takehome_exercise_phoenix.ipynb",
    "ecommerce_exercise": ROOT
    / "notebooks"
    / "08_ecommerce_composition_takehome_exercise_phoenix.ipynb",
}
OBSOLETE_ORDER_NOTEBOOKS = (
    ROOT / "notebooks" / "05_orders_mcp_skill_subagent_exercise_phoenix.ipynb",
    ROOT / "notebooks" / "05_orders_mcp_skill_subagent_solution_phoenix.ipynb",
)
GENERATED_NOTEBOOKS = (
    "orders_demo",
    "architecture_demo",
    "product_exercise",
    "ecommerce_exercise",
)
ADK_NOTEBOOKS = GENERATED_NOTEBOOKS

ORDER_PROMPT = (
    "Find my most recent order from July 1 through July 31, 2026. "
    "Tell me its status, total, and every item's name and quantity."
)
MIXED_PROMPT = (
    "When does Seattle Downtown close on Saturday? Also, find my most recent "
    "order from July 1 through July 31, 2026. Tell me its status, total, and "
    "every item's name and quantity."
)
PRODUCT_SOLUTION_PROMPT = (
    "Find two highly rated 55-inch 4K TVs under $400. Retrieve the full product "
    "details for both. Compare availability, seller, brand, and key "
    "specifications, then recommend one. Clearly identify any missing information."
)
REVEAL_LABEL = "I will sign up for 5K steps"


def _load_builder():
    assert BUILDER.is_file(), f"missing builder: {BUILDER}"
    spec = importlib.util.spec_from_file_location("mcp_workshop_builder", BUILDER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _read(name: str) -> nbformat.NotebookNode:
    path = NOTEBOOKS[name]
    assert path.is_file(), f"missing notebook: {path}"
    return nbformat.read(path, as_version=4)


def _source(notebook: nbformat.NotebookNode) -> str:
    return "\n".join(cell.source for cell in notebook.cells)


def test_trace_review_builder_embeds_ordered_png_attachments() -> None:
    builder = _load_builder()
    cells = builder._trace_review_cell(
        "Example",
        "One concise note.",
        (
            ("05-order-mcp-tools.png", "Direct Order MCP trace"),
            ("05-order-mcp-context.png", "Direct Order MCP context"),
        ),
    )
    assert isinstance(cells, list)
    assert len(cells) == 2
    cell = cells[0]
    assert "#### 🔎 Trace review — Example" in cell.source
    assert "**What to notice**" in cell.source
    assert "attachment:05-order-mcp-tools.png" in cell.source
    assert set(cell.attachments) == {"05-order-mcp-tools.png"}
    assert cells[1].source == (
        "![Direct Order MCP context](attachment:05-order-mcp-context.png)"
    )
    assert set(cells[1].attachments) == {"05-order-mcp-context.png"}


def _exercise_ids(notebook: nbformat.NotebookNode) -> list[str]:
    return [
        cell.metadata["exercise_id"]
        for cell in notebook.cells
        if cell.metadata.get("exercise_id")
        and cell.metadata.get("exercise_role") == "workspace"
    ]


def _agent_keywords(source: str, variable_name: str) -> set[str]:
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        if not any(
            isinstance(target, ast.Name) and target.id == variable_name
            for target in node.targets
        ):
            continue
        assert isinstance(node.value, ast.Call)
        return {keyword.arg for keyword in node.value.keywords if keyword.arg}
    raise AssertionError(f"missing assignment for {variable_name}")


def test_builder_writes_workshop_notebooks_and_is_deterministic(
    monkeypatch,
) -> None:
    builder = _load_builder()
    expected_builds = {
        "orders_demo": builder.build_orders_demo_notebook(),
        "architecture_demo": builder.build_architecture_demo_notebook(),
        "product_exercise": builder.build_product_notebook(solution=False),
        "ecommerce_exercise": builder.build_ecommerce_notebook(),
    }

    for name, built in expected_builds.items():
        saved = _read(name)
        nbformat.validate(built)
        nbformat.validate(saved)
        assert nbformat.writes(built) == nbformat.writes(saved)

        rebuilt = (
            builder.build_orders_demo_notebook()
            if name == "orders_demo"
            else (builder.build_architecture_demo_notebook()
            if name == "architecture_demo" else (
                builder.build_product_notebook(solution=False)
                if name == "product_exercise"
                else builder.build_ecommerce_notebook()
            ))
        )
        assert nbformat.writes(built) == nbformat.writes(rebuilt)

    written_paths: list[Path] = []

    def record_write(notebook: nbformat.NotebookNode, path: Path) -> None:
        nbformat.validate(notebook)
        written_paths.append(Path(path))

    monkeypatch.setattr(builder.nbformat, "write", record_write)
    builder.write_notebooks()
    assert written_paths == [NOTEBOOKS[name] for name in GENERATED_NOTEBOOKS]

    assert all(not path.exists() for path in OBSOLETE_ORDER_NOTEBOOKS)


def test_notebooks_follow_the_tutorial_section_order_and_use_hosted_setup() -> None:
    for name in NOTEBOOKS:
        source = _source(_read(name))
        positions = [
            source.index("## Goal"),
            source.index("## Setup"),
            source.index("## Steps"),
            source.index("## Checks"),
            source.index("## Next Steps"),
        ]
        assert positions == sorted(positions), name
        assert "%pip install" not in source
        assert "!pip install" not in source
        assert "Hosted JupyterLab" in source
        if name in ADK_NOTEBOOKS:
            assert "Tracing notice" in source


def test_every_code_cell_has_an_explanation_and_compiles() -> None:
    for name, path in NOTEBOOKS.items():
        notebook = _read(name)
        for index, cell in enumerate(notebook.cells):
            if cell.cell_type != "code":
                continue
            assert index > 0
            assert notebook.cells[index - 1].cell_type == "markdown", (
                f"{name} code cell {index} lacks preceding explanation"
            )
            if not cell.source.strip() or cell.source.lstrip().startswith(("%", "!")):
                continue
            compile(
                cell.source,
                f"{path.name}-cell-{index}",
                "exec",
                flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT,
            )


def test_orders_demo_contains_discovery_then_three_named_traces() -> None:
    notebook = _read("orders_demo")
    source = _source(notebook)

    assert "from mcp import ClientSession" in source
    assert "streamable_http_client" in source
    assert "await session.initialize()" in source
    assert "await session.list_tools()" in source
    assert ".call_tool(" not in source
    assert ORDER_PROMPT in source
    for trace_name in (
        "05-01-order-mcp-agent",
        "05-02-order-code-agent",
        "05-03-order-skill-agent",
    ):
        assert trace_name in source
    assert source.count("tracer_provider.force_flush()") >= 3
    assert "# YOUR TURN" not in source
    assert "exercise_role" not in nbformat.writes(notebook)
    assert REVEAL_LABEL not in source


def test_orders_demo_uses_helper_toolsets_and_keeps_inspector_instructor_only() -> None:
    notebook = _read("orders_demo")
    source = _source(notebook)
    code_source = "\n".join(
        cell.source for cell in notebook.cells if cell.cell_type == "code"
    )
    cells = [
        cell
        for cell in notebook.cells
        if cell.cell_type == "markdown"
        and "### Instructor MCP Inspector fallback" in cell.source
    ]

    assert len(cells) == 1
    cell = cells[0]
    filename = "mcp-inspector-orders.png"
    assert set(cell.attachments) == {filename}
    assert f"attachment:{filename}" in cell.source
    image = base64.b64decode(cell.attachments[filename]["image/png"])
    assert image.startswith(b"\x89PNG\r\n\x1a\n")

    assert "load_order_mcp_tools()" in source
    assert "load_order_code_tools()" in source
    assert "load_order_skill_tools()" in source
    assert "make_workshop_runner(" in source
    assert 'name="order_code_agent"' in source
    assert "tools=[order_skill_toolset]" in source
    assert "await close_workshop_tools()" in source
    assert "McpToolset" not in source
    assert "StreamableHTTPConnectionParams" not in source
    assert "SkillToolset" not in source
    assert "AgentTool" not in source

    assert "MCP Inspector" not in _source(_read("product_exercise"))


def test_instructor_notebooks_embed_trace_review_screenshots() -> None:
    expected = {
        "orders_demo": (
            ("direct Order MCP", "Direct Order MCP", (
                ("05-order-mcp-tools.png", "Direct Order MCP tool calls"),
                ("05-order-mcp-context.png", "Direct Order MCP context"),
            )),
            ("Order MCP Code", "Order MCP Code", (
                ("05-order-code-tool.png", "Order MCP Code execute tool"),
                ("05-order-code-result.png", "Order MCP Code execution result"),
            )),
            ("Order Skill", "Order Skill", (
                ("05-order-skill-tools.png", "Order Skill tool discovery"),
                ("05-order-skill-sequence.png", "Order Skill activation sequence"),
            )),
        ),
        "architecture_demo": (
            ("ecommerce Skills", "Ecommerce Skills", (
                ("06-ecommerce-skills.png", "Ecommerce Skills trace"),
            )),
            ("ecommerce subagents", "Ecommerce subagents", (
                ("06-ecommerce-subagents.png", "Ecommerce subagents trace"),
            )),
        ),
    }
    for notebook_name, reviews in expected.items():
        notebook = _read(notebook_name)
        for stage, title, images in reviews:
            review_cells = _review_cells_after_flush(notebook, stage)
            assert len(review_cells) == len(images)
            assert review_cells[0].source.startswith(
                f"#### 🔎 Trace review — {title}"
            )
            assert all(len(cell.attachments) == 1 for cell in review_cells)
            assert [
                filename
                for cell in review_cells
                for filename in cell.attachments
            ] == [filename for filename, _ in images]
            assert [
                match.group(1)
                for cell in review_cells
                for match in re.finditer(
                    r"!\[([^]]+)\]\(attachment:([^)]+)\)", cell.source
                )
            ] == [alt for _, alt in images]
            assert all(
                len(re.findall(r"!\[[^]]+\]\(attachment:[^)]+\)", cell.source))
                == 1
                for cell in review_cells
            )
            assert all(
                (ASSET_DIR / filename).read_bytes()
                == base64.b64decode(
                    cell.attachments[filename]["image/png"]
                )
                for cell in review_cells
                for filename in cell.attachments
            )


def _review_cells_after_flush(
    notebook: nbformat.NotebookNode,
    stage: str,
) -> list[nbformat.NotebookNode]:
    flush_index = next(
        index
        for index, cell in enumerate(notebook.cells)
        if cell.cell_type == "code"
        and f'print("Flushed {stage} trace' in cell.source
    )
    review_cells: list[nbformat.NotebookNode] = []
    for cell in notebook.cells[flush_index + 1 :]:
        if cell.cell_type != "markdown" or not cell.get("attachments"):
            break
        review_cells.append(cell)
    assert review_cells, f"no trace review immediately follows {stage} flush"
    return review_cells


def test_each_trace_review_stays_adjacent_to_its_matching_flush() -> None:
    expected = {
        "orders_demo": {
            "direct Order MCP": "Direct Order MCP",
            "Order MCP Code": "Order MCP Code",
            "Order Skill": "Order Skill",
        },
        "architecture_demo": {
            "ecommerce Skills": "Ecommerce Skills",
            "ecommerce subagents": "Ecommerce subagents",
        },
    }
    for notebook_name, stages in expected.items():
        notebook = _read(notebook_name)
        for stage, title in stages.items():
            flush_index = next(
                index
                for index, cell in enumerate(notebook.cells)
                if cell.cell_type == "code"
                and f'print("Flushed {stage} trace' in cell.source
            )
            first_review = notebook.cells[flush_index + 1]
            assert first_review.cell_type == "markdown"
            assert first_review.source.startswith(
                f"#### 🔎 Trace review — {title}"
            )
            assert first_review.get("attachments")


def test_rendered_trace_review_notes_are_two_item_lists_without_code_blocks() -> None:
    expected_titles = (
        "Direct Order MCP",
        "Order MCP Code",
        "Order Skill",
        "Ecommerce Skills",
        "Ecommerce subagents",
    )
    exporter = HTMLExporter(template_name="lab")
    for notebook_name in ("orders_demo", "architecture_demo"):
        html, _ = exporter.from_notebook_node(_read(notebook_name))
        soup = BeautifulSoup(html, "html.parser")
        for title in expected_titles[:3] if notebook_name == "orders_demo" else expected_titles[3:]:
            heading = next(
                heading
                for heading in soup.find_all("h4")
                if "Trace review" in heading.get_text(" ", strip=True)
                and title in heading.get_text(" ", strip=True)
            )
            section = heading.parent
            assert section.name == "div"
            assert "jp-RenderedMarkdown" in section.get("class", [])
            lists = section.find_all("ul", recursive=False)
            assert len(lists) == 1
            assert len(lists[0].find_all("li", recursive=False)) == 2
            assert section.find("pre") is None


def test_trace_review_copy_teaches_architecture_tradeoffs() -> None:
    orders_notebook = _read("orders_demo")
    architecture_notebook = _read("architecture_demo")
    orders = _source(orders_notebook)
    architecture = _source(architecture_notebook)
    for phrase in (
        "intermediate results return through agent context",
        "fewer calls do not guarantee correctness",
        "loads on demand",
    ):
        assert phrase in orders
    code_review_cells = [
        cell
        for cell in orders_notebook.cells
        if cell.cell_type == "markdown"
        and "Trace review" in cell.source
        and "MCP Code" in cell.source
    ]
    assert len(code_review_cells) == 1
    code_review = code_review_cells[0].source
    assert "`product_name`" in code_review
    assert "field mismatch" in code_review
    assert "correctness" in code_review
    for phrase in (
        "shared running context",
        "separate agent boundaries",
        "additional model boundaries",
    ):
        assert phrase in architecture
    attachment_cells = [
        cell
        for notebook in (orders_notebook, architecture_notebook)
        for cell in notebook.cells
        if cell.cell_type == "markdown" and cell.get("attachments")
    ]
    image_urls = [
        url
        for cell in attachment_cells
        for url in re.findall(r"!\[[^]]*\]\(([^)]+)\)", cell.source)
    ]
    assert image_urls
    assert all(url.startswith("attachment:") for url in image_urls)
    assert not any(url.startswith(("http://", "https://")) for url in image_urls)
    assert not any(
        not url.startswith("attachment:") for url in image_urls
    )


def test_adk_notebook_setup_is_one_collapsed_setup_import() -> None:
    for name in ADK_NOTEBOOKS:
        notebook = _read(name)
        steps_index = next(
            index
            for index, cell in enumerate(notebook.cells)
            if cell.cell_type == "markdown" and cell.source.startswith("## Steps")
        )
        setup_code = [
            cell for cell in notebook.cells[:steps_index] if cell.cell_type == "code"
        ]
        assert len(setup_code) == 1, name
        assert setup_code[0].metadata.get("jupyter", {}).get("source_hidden") is True
        setup_source = setup_code[0].source
        assert "from mcp_workshop.workshop_helpers import" in setup_source
        assert "register(" not in setup_source
        assert "GoogleADKInstrumentor" not in setup_source
        assert "load_dotenv" not in setup_source


def test_prepared_helper_package_exposes_the_runtime_contract() -> None:
    program = """
import asyncio
import importlib
from pathlib import Path
from types import SimpleNamespace
import mcp_workshop.workshop_helpers as helpers
from mcp_workshop.workshop_helpers import (
    Agent,
    GOOGLE_MODEL,
    InMemoryRunner,
    MCP_ENDPOINT,
    PRODUCT_CODE_MCP_ENDPOINT,
    PRODUCT_SYSTEM_INSTRUCTIONS,
    PROJECT_NAME,
    close_workshop_tools,
    close_product_skill_tools,
    load_order_code_tools,
    load_order_mcp_tools,
    load_order_skill,
    load_order_skill_tools,
    load_product_mcp_tools,
    load_product_skill_tools,
    load_store_skill,
    make_order_agent,
    make_workshop_runner,
    make_product_runner,
    repository_root,
    run_traced_turn,
    skill_preview_markdown,
    tracer_provider,
)
assert Agent is not None
assert InMemoryRunner is not None
assert GOOGLE_MODEL
assert MCP_ENDPOINT.endswith('/mcp')
assert PRODUCT_CODE_MCP_ENDPOINT == MCP_ENDPOINT.removesuffix('/mcp') + '/mcp-code'
assert 'search_products' in PRODUCT_SYSTEM_INSTRUCTIONS
assert 'product_details' in PRODUCT_SYSTEM_INSTRUCTIONS
assert PROJECT_NAME
assert repository_root.is_dir()
assert callable(load_order_mcp_tools)
assert callable(load_order_code_tools)
assert callable(load_product_mcp_tools)
assert callable(load_order_skill)
assert callable(load_order_skill_tools)
assert callable(load_product_skill_tools)
assert callable(load_store_skill)
assert callable(skill_preview_markdown)
assert callable(make_order_agent)
assert callable(make_workshop_runner)
assert callable(make_product_runner)
assert callable(close_workshop_tools)
assert callable(close_product_skill_tools)
assert callable(run_traced_turn)
assert tracer_provider is not None
preview = skill_preview_markdown(repository_root / 'skills' / 'order-support')
assert preview.startswith('## Order Support')
assert 'name: order-support' not in preview
assert 'metadata:' not in preview
assert '## Procedure' in preview
store_skill = load_store_skill()
assert store_skill.frontmatter.name == 'store-information'
assert store_skill.frontmatter.metadata['adk_additional_tools'] == ['get_store_hours']
reloaded = importlib.reload(helpers)
assert reloaded.tracer_provider is tracer_provider

captured = {}

class FakeConnectionParams:
    def __init__(self, *, url):
        self.url = url

class FakeMcpToolset:
    def __init__(self, *, connection_params, tool_filter):
        captured['connection_url'] = connection_params.url
        captured['tool_filter'] = tool_filter
        self.close_count = 0

    async def close(self):
        self.close_count += 1

class FakeSkillToolset:
    def __init__(self, *, skills, additional_tools):
        self.skills = skills
        self.additional_tools = additional_tools

class FakeRunner:
    def __init__(self, *, agent, app_name):
        self.agent = agent
        self.app_name = app_name

class FakeSkill:
    frontmatter = SimpleNamespace(
        metadata={'adk_additional_tools': ['execute']}
    )

helpers.StreamableHTTPConnectionParams = FakeConnectionParams
helpers.McpToolset = FakeMcpToolset
helpers.SkillToolset = FakeSkillToolset
helpers.InMemoryRunner = FakeRunner
helpers.load_skill_from_dir = lambda path: FakeSkill()
helpers._order_mcp_toolset = None
helpers._product_mcp_toolset = None
helpers._code_mcp_toolset = None
helpers._order_code_mcp_toolset = None
helpers._product_code_mcp_toolset = None

skill_tools = helpers.load_product_skill_tools(Path('/tmp/product-shopping-code'))
assert captured == {
    'connection_url': PRODUCT_CODE_MCP_ENDPOINT,
    'tool_filter': ['execute'],
}
assert len(skill_tools.skills) == 1
assert skill_tools.additional_tools == [helpers._code_mcp_toolset]
runner = helpers.make_product_runner('agent')
assert runner.agent == 'agent'
assert runner.app_name == 'product_code_mode_takehome'
asyncio.run(helpers.close_workshop_tools())
assert helpers._code_mcp_toolset is None
assert helpers._product_code_mcp_toolset is None
print('mcp-workshop-helper-ready')
"""
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(ROOT / "notebooks")
    result = subprocess.run(
        [sys.executable, "-c", program],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "mcp-workshop-helper-ready" in result.stdout


def test_prepared_workshop_helpers_expose_exact_cached_tool_contract() -> None:
    program = """
import asyncio
import tempfile
from pathlib import Path
from types import SimpleNamespace

import mcp_workshop.workshop_helpers as helpers
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.base_toolset import BaseToolset


class FakeTool(BaseTool):
    def __init__(self, name):
        super().__init__(name=name, description=name)


class FakeMcpToolset(BaseToolset):
    instances = []

    def __init__(self, *, connection_params, tool_filter):
        super().__init__(tool_filter=tool_filter)
        self.url = connection_params.url
        self.requested_filter = tool_filter
        self.close_count = 0
        self.fail_on_close = False
        type(self).instances.append(self)

    async def get_tools(self, readonly_context=None):
        advertised = {
            helpers.MCP_ENDPOINT: [
                "list_orders",
                "get_order",
                "search_products",
                "product_details",
                "execute",
            ],
            helpers.PRODUCT_CODE_MCP_ENDPOINT: ["execute"],
        }[self.url]
        return [
            FakeTool(name)
            for name in advertised
            if name in self.requested_filter
        ]

    async def close(self):
        self.close_count += 1
        if self.fail_on_close:
            raise RuntimeError("synthetic close failure")


class FakeAgent:
    def __init__(self, *, name, model, mode=None, instruction, tools=None):
        self.name = name
        self.model = model
        self.mode = mode
        self.instruction = instruction
        self.tools = tools


class FakeRunner:
    def __init__(self, *, agent, app_name):
        self.agent = agent
        self.app_name = app_name


class FakeConnectionParams:
    def __init__(self, *, url):
        self.url = url


helpers.StreamableHTTPConnectionParams = FakeConnectionParams
helpers.McpToolset = FakeMcpToolset
helpers.Agent = FakeAgent
helpers.InMemoryRunner = FakeRunner


async def main():
    order_direct = helpers.load_order_mcp_tools()
    order_code = helpers.load_order_code_tools()
    product_direct = helpers.load_product_mcp_tools()
    assert order_direct is helpers.load_order_mcp_tools()
    assert order_code is helpers.load_order_code_tools()
    assert product_direct is helpers.load_product_mcp_tools()
    assert {tool.name for tool in await order_direct.get_tools()} == {
        "list_orders",
        "get_order",
    }
    assert {tool.name for tool in await order_code.get_tools()} == {"execute"}
    assert {tool.name for tool in await product_direct.get_tools()} == {
        "search_products",
        "product_details",
    }

    with tempfile.TemporaryDirectory() as tmp:
        direct_skill_dir = Path(tmp) / "product-shopping-code"
        direct_skill_dir.mkdir()
        (direct_skill_dir / "SKILL.md").write_text(
            "---\\n"
            "name: product-shopping-code\\n"
            "description: direct product fixture\\n"
            "metadata:\\n"
            "  adk_additional_tools:\\n"
            "    - search_products\\n"
            "    - product_details\\n"
            "---\\n\\n"
            "# Product fixture\\n",
            encoding="utf-8",
        )
        direct_skill_tools = helpers.load_product_skill_tools(direct_skill_dir)
        inactive_names = {
            tool.name for tool in await direct_skill_tools.get_tools()
        }
        assert not {
            "search_products",
            "product_details",
        } & inactive_names
        direct_context = SimpleNamespace(
            agent_name="product_agent",
            invocation_id="direct-skill",
            state={
                "_adk_activated_skill_product_agent": [
                    "product-shopping-code"
                ]
            },
        )
        active_names = {
            tool.name
            for tool in await direct_skill_tools.get_tools(direct_context)
        }
        assert {
            "search_products",
            "product_details",
        } <= active_names

        code_skill_dir = Path(tmp) / "product-shopping-code-deferred"
        code_skill_dir.mkdir()
        (code_skill_dir / "SKILL.md").write_text(
            "---\\n"
            "name: product-shopping-code-deferred\\n"
            "description: deferred product fixture\\n"
            "metadata:\\n"
            "  adk_additional_tools:\\n"
            "    - execute\\n"
            "---\\n\\n"
            "# Deferred fixture\\n",
            encoding="utf-8",
        )
        deferred_skill_tools = helpers.load_product_skill_tools(code_skill_dir)
        deferred_context = SimpleNamespace(
            agent_name="deferred_agent",
            invocation_id="deferred-skill",
            state={
                "_adk_activated_skill_deferred_agent": [
                    "product-shopping-code-deferred"
                ]
            },
        )
        deferred_names = {
            tool.name
            for tool in await deferred_skill_tools.get_tools(deferred_context)
        }
        assert "execute" in deferred_names
        assert not {
            "search_products",
            "product_details",
        } & deferred_names

    order_skill = helpers.load_order_skill()
    assert order_skill.frontmatter.name == "order-support"
    order_skill_tools = helpers.load_order_skill_tools()
    assert order_skill_tools.skills[0].frontmatter.name == "order-support"
    order_agent = helpers.make_order_agent()
    assert order_agent.name == "order_agent"
    assert order_agent.mode == "single_turn"
    assert order_agent.tools == [order_direct]
    assert "list_orders" in order_agent.instruction
    assert "get_order" in order_agent.instruction

    runner = helpers.make_workshop_runner(order_agent, "orders-demo")
    assert runner.agent is order_agent
    assert runner.app_name == "orders-demo"

    await helpers.close_workshop_tools()
    assert all(toolset.close_count == 1 for toolset in FakeMcpToolset.instances)
    assert helpers._order_mcp_toolset is None
    assert helpers._order_code_mcp_toolset is None
    assert helpers._product_mcp_toolset is None
    assert helpers._product_code_mcp_toolset is None

    failing = FakeMcpToolset(
        connection_params=FakeConnectionParams(url=helpers.MCP_ENDPOINT),
        tool_filter=["list_orders"],
    )
    remaining = FakeMcpToolset(
        connection_params=FakeConnectionParams(url=helpers.MCP_ENDPOINT),
        tool_filter=["get_order"],
    )
    failing.fail_on_close = True
    helpers._order_mcp_toolset = failing
    helpers._product_mcp_toolset = remaining
    helpers._code_mcp_toolset = remaining
    try:
        await helpers.close_workshop_tools()
    except RuntimeError as error:
        assert str(error) == "synthetic close failure"
    else:
        raise AssertionError("cleanup should re-raise after all closes")
    assert failing.close_count == 1
    assert remaining.close_count == 1
    assert helpers._order_mcp_toolset is None
    assert helpers._product_mcp_toolset is None
    assert helpers._code_mcp_toolset is None


asyncio.run(main())
print("prepared-workshop-helper-contract-ready")
"""
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(ROOT / "notebooks")
    result = subprocess.run(
        [sys.executable, "-c", program],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "prepared-workshop-helper-contract-ready" in result.stdout


def test_product_helper_builds_an_adk_agent_without_a_model_call() -> None:
    program = """
import asyncio
from google.adk.tools.base_toolset import BaseToolset
import mcp_workshop.workshop_helpers as helpers
from mcp_workshop.workshop_helpers import (
    Agent,
    GOOGLE_MODEL,
    PRODUCT_SYSTEM_INSTRUCTIONS,
    close_product_skill_tools,
    load_product_skill_tools,
    repository_root,
)

class FakeConnectionParams:
    def __init__(self, *, url):
        self.url = url


class FakeMcpToolset(BaseToolset):
    def __init__(self, *, connection_params, tool_filter):
        super().__init__(tool_filter=tool_filter)
        self.url = connection_params.url
        self.requested_filter = tool_filter
        self.close_count = 0

    async def get_tools(self, readonly_context=None):
        return []

    async def close(self):
        self.close_count += 1


helpers.StreamableHTTPConnectionParams = FakeConnectionParams
helpers.McpToolset = FakeMcpToolset
helpers._product_mcp_toolset = None
helpers._code_mcp_toolset = None
helpers._product_code_mcp_toolset = None

skill_tools = load_product_skill_tools(
    repository_root / 'notebooks' / 'product_takehome' / 'product-shopping-code'
)
agent = Agent(
    name='product_code_mode_agent',
    model=GOOGLE_MODEL,
    instruction=PRODUCT_SYSTEM_INSTRUCTIONS,
    tools=[skill_tools],
)
assert agent.tools == [skill_tools]
assert skill_tools.skills[0].frontmatter.name == 'product-shopping-code'
assert helpers._product_mcp_toolset.url == helpers.MCP_ENDPOINT
assert helpers._product_mcp_toolset.requested_filter == [
    'search_products',
    'product_details',
]
asyncio.run(close_product_skill_tools())
assert helpers._product_mcp_toolset is None
print('product-code-mode-agent-ready')
"""
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(ROOT / "notebooks")
    result = subprocess.run(
        [sys.executable, "-c", program],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "product-code-mode-agent-ready" in result.stdout


def test_orders_demo_ends_after_order_skill_and_hides_raw_runtime_output() -> None:
    source = _source(_read("orders_demo"))
    code_source = "\n".join(
        cell.source for cell in _read("orders_demo").cells if cell.cell_type == "code"
    )

    assert "Build a canonical order agent with the prepared helper." in source
    assert "Run the same order task through one generated program" in source
    assert "Display the prepared order-support Skill" in source
    assert "Step 4" not in source
    assert "support_coordinator" not in source
    assert "order_skill = load_order_skill()" not in source
    assert "skill_preview_markdown" in source
    assert source.count("_ = await run_traced_turn(") == 3
    assert "never print" in source.casefold()
    assert "End the program with return" in source


def test_architecture_demo_compares_skills_and_subagents_with_same_prompt() -> None:
    notebook = _read("architecture_demo")
    source = _source(notebook)
    code_source = "\n".join(
        cell.source for cell in notebook.cells if cell.cell_type == "code"
    )

    assert MIXED_PROMPT in source
    assert "load_order_skill()" in source
    assert "load_store_skill()" in source
    assert "SkillToolset(" in source
    assert "additional_tools=[order_mcp_tools, get_store_hours]" in source
    assert "sub_agents=[store_information_specialist, order_specialist]" in source
    assert _agent_keywords(code_source, "store_information_specialist") >= {"mode", "tools"}
    assert _agent_keywords(code_source, "order_specialist") >= {"mode", "tools"}
    coordinator_keywords = _agent_keywords(code_source, "ecommerce_subagent_agent")
    assert "sub_agents" in coordinator_keywords
    assert "tools" not in coordinator_keywords
    assert source.count("prompt=MIXED_PROMPT") == 2
    assert "06-A-ecommerce-skills" in source
    assert "06-B-ecommerce-subagents" in source
    assert source.count("_ = await run_traced_turn(") == 2
    assert "Which architecture used more input and output tokens?" in source


def test_adk_exposes_both_single_turn_subagents_as_coordinator_tools() -> None:
    program = """
from google.adk.agents import Agent
from orders_workshop.tools_store import get_store_hours

def lookup_order(order_id: str) -> dict[str, str]:
    return {"order_id": order_id}

store_information_specialist = Agent(
    name="store_information_specialist",
    model="gemini-3.1-flash-lite-preview",
    mode="single_turn",
    instruction="Return store hours.",
    tools=[get_store_hours],
)
order_specialist = Agent(
    name="order_specialist",
    model="gemini-3.1-flash-lite-preview",
    mode="single_turn",
    instruction="Return order facts.",
    tools=[lookup_order],
)
support_coordinator = Agent(
    name="support_coordinator",
    model="gemini-3.1-flash-lite-preview",
    instruction="Route each part and combine the results.",
    sub_agents=[store_information_specialist, order_specialist],
)
assert support_coordinator.sub_agents == [
    store_information_specialist,
    order_specialist,
]
assert [type(tool).__name__ for tool in support_coordinator.tools] == [
    "_SingleTurnAgentTool",
    "_SingleTurnAgentTool",
]
assert [tool.name for tool in support_coordinator.tools] == [
    "store_information_specialist",
    "order_specialist",
]
print("two-single-turn-subagents-ready")
"""
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(ROOT / "notebooks")
    result = subprocess.run(
        [sys.executable, "-c", program],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "two-single-turn-subagents-ready" in result.stdout


def test_product_exercise_uses_fixed_prompt_and_four_editable_cells() -> None:
    notebook = _read("product_exercise")
    source = _source(notebook)
    workspaces = [
        cell
        for cell in notebook.cells
        if cell.metadata.get("exercise_role") == "workspace"
    ]

    assert PRODUCT_SOLUTION_PROMPT in source
    assert "PRODUCT_PROMPT = \"\"" not in source
    assert "write one user prompt" not in source.casefold()
    assert _exercise_ids(notebook) == [
        "product-direct-instructions",
        "product-direct-agent",
        "product-skill-instructions",
        "product-skill-agent",
    ]
    assert len(workspaces) == 4
    assert 'PRODUCT_DIRECT_INSTRUCTIONS = ""  # YOUR TURN' in source
    assert 'PRODUCT_SKILL_INSTRUCTIONS = ""  # YOUR TURN' in source
    assert 'name="",  # YOUR TURN: use product_agent' in source
    assert 'name="",  # YOUR TURN: use product_skill_agent' in source
    assert "PRODUCT_SYSTEM_INSTRUCTIONS" not in source
    assert REVEAL_LABEL not in source
    assert all(
        cell.metadata.get("jupyter", {}).get("source_hidden") is not True
        for cell in workspaces
    )


def test_product_exercise_uses_direct_tools_then_skill_tools_without_code_mode() -> None:
    source = _source(_read("product_exercise"))
    scaffold_source = (
        ROOT
        / "notebooks"
        / "product_takehome"
        / "product-shopping-code"
        / "SKILL.md"
    ).read_text(encoding="utf-8")

    for heading in ("🛍️ Task 1", "🧩 Task 2", "📝 Trace notes"):
        assert heading in source
    for trace_name in (
        "07-01-product-direct-mcp-agent",
        "07-02-product-skill-agent",
    ):
        assert trace_name in source
    assert "load_product_mcp_tools()" in source
    assert "tools=[product_mcp_tools]" in source
    assert "load_product_skill_tools(PRODUCT_SKILL_DIR)" in source
    assert "tools=[product_skill_tools]" in source
    assert "execute" not in source
    assert "/mcp-code" not in source
    assert "💬 Prompt" not in source
    assert "close_product_skill_tools" not in source
    assert "await close_workshop_tools()" in source
    for hidden_detail in (
        "McpToolset",
        "StreamableHTTPConnectionParams",
        "SkillToolset",
        "GoogleADKInstrumentor",
        "GoogleGenAIInstrumentor",
        "load_dotenv",
        "tracer_provider.force_flush",
    ):
        assert hidden_detail not in source
    assert "adk_additional_tools:" in scaffold_source
    assert "search_products" in scaffold_source
    assert "product_details" in scaffold_source


def test_product_setup_selects_the_external_skill_scaffold() -> None:
    exercise = _source(_read("product_exercise"))

    assert (
        'repository_root / "notebooks" / "product_takehome" / '
        '"product-shopping-code"'
    ) in exercise
    assert "product-shopping-mcp" not in exercise


def test_ecommerce_exercise_contains_both_composition_workspaces() -> None:
    notebook = _read("ecommerce_exercise")
    source = _source(notebook)
    code_source = "\n".join(
        cell.source for cell in notebook.cells if cell.cell_type == "code"
    )

    assert "order_agent = make_order_agent()" in source
    assert "order_skill = load_order_skill()" in source
    assert "order_skill_tools = load_order_skill_tools()" in source
    assert "load_order_mcp_tools()" in source
    assert "load_product_mcp_tools()" in source
    assert "SkillToolset" in source

    workspace_ids = _exercise_ids(notebook)
    assert workspace_ids == [
        "product-agent-instructions",
        "product-agent",
        "ecommerce-subagents-instructions",
        "ecommerce-subagents-agent",
        "product-skill",
        "ecommerce-skills-instructions",
        "ecommerce-skills-agent",
    ]
    assert "PRODUCT_INSTRUCTIONS = \"\"  # YOUR TURN" in source
    assert "ECOMMERCE_SUBAGENT_INSTRUCTIONS = \"\"  # YOUR TURN" in source
    assert "ECOMMERCE_SKILL_INSTRUCTIONS = \"\"  # YOUR TURN" in source

    assert 'name="",  # YOUR TURN: product_agent' in code_source
    assert 'name="order_agent"' not in code_source
    assert code_source.count('mode="single_turn"') >= 1
    assert "sub_agents=[],  # YOUR TURN: add order_agent and product_agent" in code_source
    assert "sub_agents == [order_agent, product_agent]" in code_source
    assert "ecommerce_subagent_agent" in code_source
    assert "product_agent.tools == [product_mcp_tools]" in code_source

    assert "order_skill_tools = load_order_skill_tools()" in source
    assert "ECOMMERCE_SKILLS = []  # YOUR TURN" in code_source
    assert "ECOMMERCE_ADDITIONAL_TOOLS = []  # YOUR TURN" in code_source
    assert "ECOMMERCE_SKILLS == [order_skill, product_skill]" in code_source
    assert "ECOMMERCE_ADDITIONAL_TOOLS == [order_mcp_tools, product_mcp_tools]" in code_source
    assert "ecommerce_skill_toolset = SkillToolset" in code_source
    assert code_source.count('name="",  # YOUR TURN: ecommerce_agent') == 2
    assert "ecommerce_skill_agent.tools == [ecommerce_skill_toolset]" in code_source

    assert "ECOMMERCE_PROMPT" in code_source
    assert code_source.count("prompt=ECOMMERCE_PROMPT") == 2
    for trace_name in (
        "08-A-ecommerce-subagent-agent",
        "08-B-ecommerce-skill-agent",
    ):
        assert trace_name in source
    assert "08-A-ecommerce-subagent-agent" != "08-B-ecommerce-skill-agent"

    approved_questions = (
        "How many model calls occurred in each architecture?",
        "Where did delegation appear in the subagent trace?",
        "Which instructions and tools entered each context?",
        "Which architecture used more input and output tokens?",
        "Did Product context enter Order specialist work, or vice versa?",
        "Did the parent combine grounded results without inventing fields?",
        "Which architecture would the learner choose for a small stable agent?",
        "Which architecture would the learner choose as more domains and domain-specific policies are added?",
    )
    assert all(question in source for question in approved_questions)
    assert sum(source.count(question) for question in approved_questions) == 8

    assert "%pip install" not in source
    assert "!pip install" not in source
    assert REVEAL_LABEL not in source
    assert "solution" not in source.casefold()


def test_new_notebooks_are_clean_and_contain_no_secret_shaped_values() -> None:
    secret_patterns = (
        re.compile(r"AIza[A-Za-z0-9_-]{20,}"),
        re.compile(r"AQ\.[A-Za-z0-9_-]{20,}"),
        re.compile(
            r"[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\."
            r"[A-Za-z0-9_-]{20,}"
        ),
    )

    for name, path in NOTEBOOKS.items():
        notebook = _read(name)
        for cell in notebook.cells:
            if cell.cell_type == "code":
                assert cell.execution_count is None
                assert cell.outputs == []
        text = path.read_text(encoding="utf-8")
        assert not any(pattern.search(text) for pattern in secret_patterns), name


def test_readme_links_the_demo_takehome_pair_and_skills() -> None:
    source = (ROOT / "README.md").read_text(encoding="utf-8")

    for path in (
        "05_orders_mcp_skill_subagents_demo_phoenix.ipynb",
        "06_ecommerce_skills_vs_subagents_instructor_phoenix.ipynb",
        "07_product_mcp_skill_takehome_exercise_phoenix.ipynb",
        "08_ecommerce_composition_takehome_exercise_phoenix.ipynb",
        "notebooks/product_takehome/product-shopping-code/SKILL.md",
        "skills/order-support/SKILL.md",
    ):
        assert path in source
    for obsolete in (
        "05_mcp_under_the_hood_instructor.ipynb",
        "05_orders_mcp_skill_subagent_exercise_phoenix.ipynb",
        "05_orders_mcp_skill_subagent_solution_phoenix.ipynb",
        "07_product_mcp_skill_takehome_solution_phoenix.ipynb",
    ):
        assert obsolete not in source
    assert "ADK 2.6.3" in source
    assert "MCP 1.29.0" in source
    assert "Notebook 05" in source
    assert "Instructor" in source
    assert "Notebook 06" in source
    assert "Learner" in source
    assert "Notebook 07" in source
    assert "After-session" in source
    assert "Notebook 08" in source
    assert "Skills and subagents" in source
    assert "one collapsed setup cell" in source
    assert "two direct Product MCP tools" in source
    assert "fixed prompt" in source
