"""Small, explicit checks used by the evaluation notebook."""

from __future__ import annotations

from typing import Any
from collections import Counter


def format_observation(value: dict[str, Any]) -> str:
    label = value.get("evidence_label", "UNLABELLED")
    status = value.get("status", "")
    reason = value.get("reason", "")
    suffix = f" | status={status}" if status else ""
    suffix += f" | {reason}" if reason else ""
    return f"[{label}]{suffix}"


def check_requested_coverage(answer: str, requested_field: str = "availability") -> dict[str, str]:
    """Run a transparent word-presence heuristic, not semantic coverage."""

    present = requested_field.lower() in answer.lower()
    return {
        "evidence_label": "TEACHING CHECK over supplied historical answer",
        "status": "FOUND" if present else "NOT_FOUND",
        "criterion": f"WORD-PRESENCE HEURISTIC: answer contains {requested_field}.",
        "reason": (
            f"The answer contains the word {requested_field!r}."
            if present
            else f"The literal word {requested_field!r} was not found. Semantic coverage remains unassessed by this heuristic."
        ),
    }


def check_detail_calls(detail_ids: list[str]) -> dict[str, Any]:
    """Check complete saved detail-call arguments without claiming search membership."""

    expected = ["14566603957", "19117160038"]
    actual = [str(value) for value in detail_ids]
    passed = Counter(actual) == Counter(expected)
    return {
        "evidence_label": "TEACHING CHECK over complete saved detail-call arguments",
        "status": "PASS" if passed else "FAIL",
        "criterion": "The comparison trajectory contains one detail call for each selected TV ID.",
        "reason": (
            "Both complete historical detail-call arguments are present; this does not prove "
            "that the abbreviated search payload contained those IDs."
            if passed
            else f"Expected detail IDs {expected}, observed {actual}."
        ),
        "detail_ids": actual,
    }


def check_detail_membership(search_payload: dict[str, Any], detail_ids: list[str]) -> dict[str, Any]:
    """Avoid pretending abbreviated search evidence proves ID membership."""

    products = search_payload.get("products")
    if not isinstance(products, list) or not products:
        return {
            "evidence_label": "TEACHING CHECK over supplied historical evidence",
            "status": "UNASSESSABLE",
            "criterion": "Each detail ID came from the preceding search.",
            "reason": "The saved search fixture contains only a count and shortlist summary, not candidate IDs.",
            "detail_ids": detail_ids,
        }
    returned = {str(item.get("product_id")) for item in products if isinstance(item, dict)}
    missing = [item for item in detail_ids if item not in returned]
    return {
        "evidence_label": "TEACHING CHECK over supplied search payload",
        "status": "PASS" if not missing else "FAIL",
        "criterion": "Each detail ID came from the preceding search.",
        "reason": "All IDs are present." if not missing else f"Missing IDs: {missing}",
        "detail_ids": detail_ids,
    }


def check_memory_retrieval(*, retrieval_enabled: bool, context: list[str], expected_fact: str) -> dict[str, str]:
    """Treat memory-off as not applicable, not as a failed retrieval."""

    if not retrieval_enabled:
        return {
            "evidence_label": "TEACHING CHECK over constructed memory control",
            "status": "NOT_APPLICABLE",
            "criterion": "Retrieved preference is visible to the model.",
            "reason": "Retrieval is intentionally disabled; the fact was not supplied.",
        }
    present = expected_fact.lower() in " ".join(context).lower()
    return {
        "evidence_label": "TEACHING CHECK over constructed memory control",
        "status": "PASS" if present else "FAIL",
        "criterion": "Retrieved preference is visible to the model.",
        "reason": "The fact appears in the model context." if present else "The fact is absent from the model context.",
    }
