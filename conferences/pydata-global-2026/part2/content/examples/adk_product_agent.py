"""Teaching source for direct MCP tools composed with a Skill in ADK.

Adapted from workshop/mcp.py and Order notebook cells 28–30. Pass the workshop's
configured model and MCP URL, plus the sibling product-research directory.
No model/catalog call runs on import. Product execution remains unverified.
The caller must await mcp_tools.close() when finished with the returned agent.
"""
from pathlib import Path

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.adk.tools.skill_toolset import SkillToolset


def build_shopping_agent(model, mcp_url: str, skill_dir: Path):
    connection = StreamableHTTPConnectionParams(url=mcp_url)
    mcp_tools = McpToolset(
        connection_params=connection,
        tool_filter=["search_products", "product_details"],
    )
    skill = load_skill_from_dir(skill_dir)

    shopping_tools = SkillToolset(
        skills=[skill],
        additional_tools=[mcp_tools],
    )
    agent = Agent(name="shopping_agent", model=model,
                  tools=[shopping_tools])
    return agent, mcp_tools
