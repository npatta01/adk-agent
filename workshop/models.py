"""Configure the workshop's OpenRouter model after loading its environment."""

import os

from google.adk.models.lite_llm import LiteLlm


DEFAULT_MODEL = "google/gemini-3.1-flash-lite"


def create_model() -> LiteLlm:
    """Use OpenRouter credentials from the environment without embedding them."""
    model_name = os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
    model_name = model_name.removeprefix("openrouter/")
    return LiteLlm(
        model=f"openrouter/{model_name}",
        api_base="https://openrouter.ai/api/v1",
        max_tokens=2048,
    )
