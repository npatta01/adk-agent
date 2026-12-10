"""Shared Phoenix helpers for workshop evaluations."""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
import re
from typing import TYPE_CHECKING, Any, Iterable

import httpx
from google.adk.plugins.base_plugin import BasePlugin
from pydantic import BaseModel

if TYPE_CHECKING:
    from google.adk.agents.callback_context import CallbackContext
    from google.adk.events import Event
    from google.adk.models.llm_request import LlmRequest
    from phoenix.client import AsyncClient
    from phoenix.client.resources.datasets import Dataset


_CATALOG_FIELDS = {
    "product_id", "name", "price", "currency", "availability", "seller", "brand",
    "rating", "review_count", "specifications", "description", "error",
}
_ORDER_FIELDS = {"order_id", "status", "delivered_at", "estimated_arrival", "error"}


class ToolSchemaCapture(BasePlugin):
    """Collect the tool declarations offered to the model during a turn."""

    def __init__(self) -> None:
        super().__init__(name="capture_tool_schemas")
        self.declarations: dict[str, dict[str, Any]] = {}

    async def before_model_callback(
        self,
        *,
        callback_context: CallbackContext,
        llm_request: LlmRequest,
    ) -> None:
        for tool in llm_request.config.tools or []:
            for declaration in tool.function_declarations or []:
                if declaration.name:
                    self.declarations[declaration.name] = declaration.model_dump(
                        mode="json",
                        exclude_none=True,
                    )


async def get_or_create_case_dataset(
    client: AsyncClient, case_file: Path, *, base_url: str, name_prefix: str,
) -> Dataset:
    """Use one Phoenix dataset per version of a workshop case file.

    Each case has an ID, a name, prompts, a reference answer, and an expected
    tool path. A create-only upload handles simultaneous first runs.
    """
    cases = json.loads(case_file.read_text(encoding="utf-8"))
    inputs = [{key: case[key] for key in ("id", "name", "prompts")} for case in cases]
    references = [
        {"trajectory": " → ".join(case["expected_trajectory"]), "answer": case["expected_answer"]}
        for case in cases
    ]
    for case, example, reference in zip(cases, inputs, references):
        # Older lessons also supply an agent name.
        for field in ("agent", "previous_visit"):
            if field in case:
                example[field] = case[field]
        if "expected_search_brand" in case:
            reference["search_brand"] = case["expected_search_brand"]
    expected = {case["id"]: (case, reference) for case, reference in zip(inputs, references)}
    if not expected or len(expected) != len(cases):
        raise ValueError("The workshop case file needs at least one case and unique case IDs.")

    digest = sha256(json.dumps([inputs, references], sort_keys=True).encode()).hexdigest()[:12]
    name = f"{name_prefix}-{digest}"
    try:
        dataset = await client.datasets.get_dataset(dataset=name)
    except ValueError as error:
        if str(error) != f"Dataset not found: {name}":
            raise

        # The REST create action returns 409 if another attendee gets there first.
        api_key = os.getenv("PHOENIX_API_KEY", "").strip()
        async with httpx.AsyncClient(
            base_url=base_url,
            headers={"Authorization": f"Bearer {api_key}"} if api_key else None,
        ) as http:
            response = await http.post(
                "v1/datasets/upload", params={"sync": "true"},
                json={
                    "action": "create", "name": name,
                    "description": "Workshop evaluation cases.",
                    "inputs": inputs, "outputs": references,
                },
            )
            if response.status_code != 409:
                response.raise_for_status()
        dataset = await client.datasets.get_dataset(dataset=name)

    actual = {
        example["input"].get("id"): (example["input"], example["output"])
        for example in dataset.examples
    }
    if len(dataset.examples) != len(cases) or actual != expected:
        raise ValueError(f"Phoenix dataset {name} differs from the workshop case JSON.")
    return dataset


def show_cases(dataset: Dataset) -> None:
    """Show the prompts and references in a workshop evaluation dataset."""
    from rich.console import Console
    from rich.table import Table

    table = Table("Case", "Shopper request", "Expected tools", "Reference answer", show_lines=True)
    for example in dataset.examples:
        case, reference = example["input"], example["output"]
        request = "\n".join(case["prompts"])
        if previous_visit := case.get("previous_visit"):
            request = f"Earlier visit: {previous_visit}\nFresh chat: {request}"
        table.add_row(
            case["name"], request,
            reference["trajectory"] or "None", reference["answer"],
        )
    Console(force_jupyter=True, markup=False, highlight=False).print(table)


def _public_text(text: str) -> str:
    text = re.sub(r"https?://[^\s)>\]]+", "[link omitted]", text)
    text = re.sub(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", "[email omitted]", text)
    return re.sub(r"\b(?:sk-(?:proj-|or-v1-)?|AIza)[\w-]{15,}\b", "[token omitted]", text)


def _public(value: Any) -> Any:
    if isinstance(value, str):
        return _public_text(value)
    if isinstance(value, list):
        return [_public(item) for item in value]
    if isinstance(value, dict):
        return {_public_text(key): _public(item) for key, item in value.items()}
    return value


def _tool_facts(response: Any) -> dict[str, Any]:
    name = response.name
    payload = response.response or {}
    if payload.get("isError"):
        return {"name": name, "result": {"error": "mcp_tool_error"}}
    payload = payload.get("structuredContent") or payload
    if name == "search_products" and "error" not in payload:
        facts = {"products": [
            {key: value for key, value in product.items() if key in _CATALOG_FIELDS}
            for product in payload.get("products", [])
        ]}
    else:
        fields = _ORDER_FIELDS if name in ("get_order", "get_tracking") else _CATALOG_FIELDS
        facts = {key: value for key, value in payload.items() if key in fields}
    return {"name": name, "result": facts}


def evaluation_turn(prompt: str, turn: dict[str, Any]) -> dict[str, Any]:
    """Select and redact the evidence sent from one shopping turn to the graders."""
    return _public({
        "prompt": prompt,
        "tool_calls": turn["tool_calls"],
        "answer": turn["answer"],
        "tool_results": [
            _tool_facts(response)
            for event in turn["events"]
            for response in event.get_function_responses()
        ],
    })


def catalog_searches_with_memory(events: Iterable[Event]) -> list[dict[str, Any]]:
    """Pair each catalog query with shopper memories retrieved before that call."""
    searches = []
    memories = []
    for event in events:
        for call in event.get_function_calls():
            if call.name == "search_products":
                searches.append({
                    "query": (call.args or {}).get("query", ""),
                    "memories": memories.copy(),
                })
        for response in event.get_function_responses():
            if response.name != "load_memory":
                continue
            payload = response.response or {}
            result = payload.get("result", payload)
            # ADK can return a typed result in-process and a dict in serialized events.
            if isinstance(result, BaseModel):
                result = result.model_dump()
            if not isinstance(result, dict):
                continue
            for entry in result.get("memories", []):
                content = entry.get("content", {})
                if content.get("role") == "user":
                    memories.extend(part["text"] for part in content.get("parts", []) if part.get("text"))
    return _public(searches)
