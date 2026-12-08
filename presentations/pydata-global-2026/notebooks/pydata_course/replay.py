"""Load bounded offline fixtures and produce clearly labelled replay records."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


PACKAGE_DIR = Path(__file__).resolve().parent
COURSE_MODE = os.getenv("PYDATA_COURSE_MODE", "replay").strip().lower() or "replay"


def load_fixture(name: str) -> dict[str, Any]:
    """Load one JSON fixture without importing network or teaching dependencies."""

    path = PACKAGE_DIR / "fixtures" / f"{name}.json"
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def _record(label: str, **payload: Any) -> dict[str, Any]:
    return {"evidence_label": label, **payload}


def tv_fixture() -> dict[str, Any]:
    return load_fixture("tv_story")


def milk_fixture() -> dict[str, Any]:
    return load_fixture("milk_story")


def replay_agent_turns() -> list[dict[str, Any]]:
    """Return the historical ordinary-function-tool TV trajectory."""

    fixture = tv_fixture()["turns"]
    return [
        _record(
            "HISTORICAL REPLAY — saved ADK TV trajectory; not a live agent run",
            turn=1,
            prompt=fixture["turn1"]["prompt"],
            tool_calls=[
                {"name": "search_products", "arguments": fixture["turn1"]["tool_arguments"]}
            ],
            answer=fixture["turn1"]["answer"],
            session_id="product-function-tools-session",
        ),
        _record(
            "HISTORICAL REPLAY — saved ADK TV trajectory; not a live agent run",
            turn=2,
            prompt=fixture["turn2"]["prompt"],
            tool_calls=[
                {"name": "get_product_details", "arguments": item}
                for item in fixture["turn2"]["tool_arguments"]
            ],
            answer=fixture["turn2"]["answer"],
            session_id="product-function-tools-session",
        ),
    ]


def replay_mcp_turns() -> list[dict[str, Any]]:
    """Return the same TV task with the direct MCP operation names."""

    mapped: list[dict[str, Any]] = []
    for item in replay_agent_turns():
        calls = []
        for call in item["tool_calls"]:
            calls.append(
                {
                    **call,
                    "name": "product_details" if call["name"] == "get_product_details" else call["name"],
                }
            )
        mapped.append(
            _record(
                "CONSTRUCTED MCP MAPPING — historical Python calls renamed for illustration; no recorded MCP or Skill activation",
                turn=item["turn"],
                prompt=item["prompt"],
                tool_calls=calls,
                answer=item["answer"],
                session_id=item["session_id"],
            )
        )
    return mapped


def memory_case(*, retrieval_enabled: bool, shopper_id: str | None = None, retrieved_fact: str | None = None) -> dict[str, Any]:
    """Build a controlled memory comparison without implying causality."""

    fixture = milk_fixture()
    shopper = fixture["shopper_id"] if shopper_id is None else shopper_id
    context = [
        "Base instruction: choose an available oat-milk item for the current request.",
    ]
    if retrieval_enabled and retrieved_fact:
        context.append(f"Retrieved shopper fact: {retrieved_fact}.")
    return _record(
        "CONSTRUCTED CONTROL REPLAY — not a live model or catalog run",
        shopper_id=shopper,
        session_id="chat-with-memory" if retrieval_enabled else "chat-without-memory",
        retrieval_enabled=retrieval_enabled,
        request=fixture["request"],
        context=context,
        catalog=fixture["catalog"],
        selected_item="Oatly oat milk",
        note=(
            "Same illustrative selection in both controls; no winner flip or "
            "memory-caused decision is claimed."
        ),
    )
