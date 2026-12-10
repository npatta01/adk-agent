"""Assemble the shopping agent used in the memory and evaluation lessons."""

from pathlib import Path

from google.adk.agents import Agent
from google.adk.models.base_llm import BaseLlm
from google.adk.skills import load_skill_from_dir
from google.adk.tools import load_memory
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.adk.tools.skill_toolset import SkillLifecycleConfig, SkillLifecycleMode, SkillToolset

from workshop.mcp import _direct_endpoint
from workshop.tools import get_order

from .mcp_results import remove_duplicate_mcp_text
from .recipe_shopping import shop_recipe_ingredients
from .ui_tools import present_search_results, remember_retrieval_result


SHOPPING_SKILLS = Path(__file__).resolve().parents[1] / "assets/skills"
PRODUCT_RESEARCH_SKILL_DIR = SHOPPING_SKILLS / "product-research"
RECIPE_ROUTING = (
    "Load the recipe-shopping Skill only for a meal or a recipe. "
    "For a product search or comparison, including a single grocery item, use product-research. "
    "Use concise plain text in the chat."
)


def product_mcp_toolset() -> McpToolset:
    """Connect the shopping agent to the two MCP catalog tools."""
    return McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=_direct_endpoint(),
            sse_read_timeout=660,
        ),
        tool_filter=["search_products", "product_details"],
    )


def build_shopping_agent(model: BaseLlm, *, include_recipe: bool = False) -> tuple[Agent, McpToolset]:
    """Build the agent and return its catalog connection for cleanup."""
    # Reuse Notebook 3's Skill and MCP tools to find and compare products.
    catalog = product_mcp_toolset()
    skills = [load_skill_from_dir(PRODUCT_RESEARCH_SKILL_DIR)]
    skill_tools = [catalog, present_search_results]
    lifecycle = None
    if include_recipe:
        skills.append(load_skill_from_dir(SHOPPING_SKILLS / "recipe-shopping"))
        skill_tools.append(shop_recipe_ingredients)
        lifecycle = SkillLifecycleConfig(skill_overrides={"recipe-shopping": SkillLifecycleMode.EPHEMERAL})
    shopping_skills = SkillToolset(
        skills=skills, additional_tools=skill_tools, lifecycle_config=lifecycle,
    )

    # The runner supplies memory. The existing order tool calls the Orders API.
    agent = Agent(
        name="shopping_agent",
        model=model,
        instruction=(
            "Help shoppers find products and look up orders from this store. "
            "For product research, load the product-research Skill and follow it. "
            "For broad product recommendations or requests about a saved preference, "
            "use load_memory before the first catalog search. For a detailed product "
            "request, search directly using the given criteria unless the shopper "
            "asks you to use a saved preference. Include a relevant brand recalled "
            "from memory in the first catalog query. "
            "Show product cards when the shopper is browsing. Use text for comparisons "
            "or when the shopper asks for a list in the reply or for plain text. "
            "When a shopper only shares a preference, acknowledge it without tools. "
            "Ask for this store's order ID when the shopper hasn't supplied it. "
            "Use get_order for this store's orders and explain any missing information. "
            "For another store's order or an unrelated request, explain your role "
            "without calling tools."
        ) + (f" {RECIPE_ROUTING}" if include_recipe else ""),
        tools=[shopping_skills, load_memory, get_order],
        after_tool_callback=[remember_retrieval_result, remove_duplicate_mcp_text],
    )
    return agent, catalog
