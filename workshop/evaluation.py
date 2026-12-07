"""Shared Phoenix helpers for workshop evaluations."""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
from typing import TYPE_CHECKING

import httpx

if TYPE_CHECKING:
    from phoenix.client import AsyncClient
    from phoenix.client.resources.datasets import Dataset


async def get_or_create_case_dataset(
    client: AsyncClient, case_file: Path, *, base_url: str, name_prefix: str,
) -> Dataset:
    """Use one Phoenix dataset per version of a workshop case file.

    Each case has an ID, an agent name, prompts, a reference answer, and an
    expected tool path. A create-only upload handles simultaneous first runs.
    """
    cases = json.loads(case_file.read_text(encoding="utf-8"))
    inputs = [{key: case[key] for key in ("id", "name", "agent", "prompts")} for case in cases]
    references = [
        {"trajectory": " → ".join(case["expected_trajectory"]), "answer": case["expected_answer"]}
        for case in cases
    ]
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
        async with httpx.AsyncClient(
            base_url=base_url,
            headers={"Authorization": f"Bearer {os.environ['PHOENIX_API_KEY']}"},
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
