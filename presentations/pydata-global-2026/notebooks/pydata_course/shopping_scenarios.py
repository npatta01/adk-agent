"""Run the capstone shopping scenarios from a notebook or a terminal."""

import asyncio

from .live import load_workshop_settings


SCENARIOS = {
    "order": "What is the status of demo order WM-DEMO-1004, and when will it arrive?",
    "produce": "Find up to two fresh Hass avocado listings in the store and give their listed prices in plain text.",
    "recipe": (
        "Give me a black bean taco recipe for four. Find corn tortillas and canned black beans "
        "in the store and list a matching product and its price for each ingredient."
    ),
}


async def run_scenario(agent, scenario):
    """Display one fresh shopper turn and report the tools the agent used."""
    from workshop import run_agent, show_text

    prompt = SCENARIOS[scenario]
    show_text("Shopper", prompt)
    result = await run_agent(agent, prompt, trace_name=f"pydata-shopping-{scenario}")
    show_scenario_tools(result)
    return result


def show_scenario_tools(result):
    """Show the actual tool names, including calls routed through a Skill."""
    tools = [
        arguments.get("tool_name", name) if name == "execute_tool" else name
        for name, arguments in zip(result.tool_names, result.tool_arguments, strict=True)
    ]
    print("Tool calls ·", " → ".join(tools) or "None")


async def main():
    runtime, _ = load_workshop_settings("pydata-shopping-scenarios")
    from .shopping_agent import build_shopping_agent

    agent, catalog = build_shopping_agent(runtime.model, include_recipe=True)
    try:
        for scenario in SCENARIOS:
            await run_scenario(agent, scenario)
    finally:
        await catalog.close()


if __name__ == "__main__":
    asyncio.run(main())
