from pathlib import Path


def example_function(value: str) -> str:
    """Return one visible teaching value."""
    return value


def test_source_text_reads_the_real_function_source():
    from workshop.display import source_text

    rendered = source_text(example_function)

    assert "def example_function" in rendered
    assert "Return one visible teaching value" in rendered


def test_skill_text_separates_frontmatter_from_markdown(tmp_path):
    from workshop.display import skill_text

    skill = tmp_path / "SKILL.md"
    skill.write_text(
        "---\nname: order-support\ndescription: Help with orders.\n---\n"
        "# Order support\n\nCall `list_orders` first.\n",
        encoding="utf-8",
    )

    rendered = skill_text(Path(skill))

    assert rendered.startswith("# Order support")
    assert "name: order-support" not in rendered
    assert "list_orders" in rendered
