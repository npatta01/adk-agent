"""Shared prompt and agent instructions for the two TV search paths."""

TV_SEARCH_PROMPT = "Show me two well-reviewed 55-inch 4K TVs under $400."

TV_AGENT_INSTRUCTION = (
    "You are a shopping assistant. Use only the search tool for a shortlist. "
    "For comparisons, fetch details for each product using its returned ID. "
    "Say when information is missing."
)
