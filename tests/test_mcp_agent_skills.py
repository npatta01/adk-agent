from __future__ import annotations

import re
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
ORDER_SKILL = ROOT / "skills" / "order-support"
PRODUCT_SKILL = ROOT / "future" / "product" / "skills" / "product-shopping-mcp"
STORE_SKILL = ROOT / "skills" / "store-information"
PRODUCT_SKILL_SCAFFOLD = (
    ROOT / "future" / "product" / "skills" / "product-shopping-code"
)


def _read_skill(path: Path) -> tuple[dict, str]:
    skill_file = path / "SKILL.md"
    assert skill_file.is_file(), f"missing {skill_file}"
    source = skill_file.read_text(encoding="utf-8")
    assert source.startswith("---\n")
    _, frontmatter_text, body = source.split("---", 2)
    frontmatter = yaml.safe_load(frontmatter_text)
    assert isinstance(frontmatter, dict)
    return frontmatter, body


def test_mcp_skills_are_script_free_directories() -> None:
    for skill_dir in (ORDER_SKILL, PRODUCT_SKILL, STORE_SKILL, PRODUCT_SKILL_SCAFFOLD):
        assert sorted(path.name for path in skill_dir.iterdir()) == ["SKILL.md"]
        frontmatter, _ = _read_skill(skill_dir)
        assert frontmatter["name"] == skill_dir.name


def test_order_skill_activates_only_order_tools() -> None:
    frontmatter, body = _read_skill(ORDER_SKILL)

    assert frontmatter == {
        "name": "order-support",
        "description": (
            "Use when answering questions about ecommerce order history, order status, "
            "totals, or item details."
        ),
        "metadata": {"adk_additional_tools": ["list_orders", "get_order"]},
    }
    for required in (
        "YYYY-MM-DD",
        "inclusive",
        "If the user supplies an order ID",
        "call `get_order` directly",
        "If the order ID is unknown",
        "Call `get_order`",
        "most recent",
        "missing",
        "Never invent",
    ):
        assert required in body
    assert "classroom orders" not in body


def test_product_skill_activates_only_product_tools() -> None:
    frontmatter, body = _read_skill(PRODUCT_SKILL)

    assert frontmatter == {
        "name": "product-shopping-mcp",
        "description": (
            "Use when finding, inspecting, comparing, or recommending products "
            "through the remote product catalog."
        ),
        "metadata": {
            "adk_additional_tools": ["execute"]
        },
    }
    for required in (
        "one sandboxed Python program",
        "`search_products`",
        "`product_details` twice",
        "rating",
        "review count",
        "returned fields",
        "missing",
        "Never invent",
    ):
        assert required in body


def test_product_skill_scaffold_is_complete_but_leaves_five_procedure_steps() -> None:
    frontmatter, body = _read_skill(PRODUCT_SKILL_SCAFFOLD)

    assert frontmatter == {
        "name": "product-shopping-code",
        "description": (
            "Use when finding, inspecting, comparing, or recommending products "
            "through the remote product catalog."
        ),
        "metadata": {
            "adk_additional_tools": [
                "search_products",
                "product_details",
            ]
        },
    }
    assert body.count("YOUR TURN") == 5
    assert "await call_tool" not in body
    assert "scripts/" not in body


def test_store_skill_activates_only_store_hours_tool() -> None:
    frontmatter, body = _read_skill(STORE_SKILL)

    assert frontmatter == {
        "name": "store-information",
        "description": (
            "Use when answering questions about store hours, locations, or "
            "time zones."
        ),
        "metadata": {"adk_additional_tools": ["get_store_hours"]},
    }
    for required in (
        "Call `get_store_hours`",
        "location",
        "day",
        "time zone",
        "Never invent",
    ):
        assert required in body


def test_mcp_skills_contain_no_credentials_or_http_fallbacks() -> None:
    secret_pattern = re.compile(r"(?:AIza|AQ\.)[A-Za-z0-9_-]{20,}")

    for skill_dir in (ORDER_SKILL, PRODUCT_SKILL, STORE_SKILL, PRODUCT_SKILL_SCAFFOLD):
        source = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        assert not secret_pattern.search(source)
        assert "http://" not in source
        assert "https://" not in source
        assert "requests." not in source
        assert "httpx." not in source
