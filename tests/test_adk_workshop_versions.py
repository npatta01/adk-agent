from __future__ import annotations

from pathlib import Path

import nbformat


ROOT = Path(__file__).resolve().parents[1]

EXPECTED_WORKSHOP_PACKAGES = {
    "google-adk[mcp]": "2.6.3",
    "mcp": "1.29.0",
    "google-genai": "2.17.0",
    "arize-phoenix-otel": "0.17.0",
    "openinference-instrumentation-google-adk": "0.1.19",
    "openinference-instrumentation-google-genai": "1.4.0",
    "ipywidgets": "8.1.8",
}
HOSTED_NOTEBOOK_PACKAGES = (
    "langfuse>=3.0",
    "litellm>=1.84",
    "openai>=2.20,<3",
    "openinference-instrumentation-openai",
)


def _pin(package: str, version: str) -> str:
    return f"{package}=={version}"


def _notebook_source(path: Path) -> str:
    notebook = nbformat.read(path, as_version=4)
    return "\n".join(cell.source for cell in notebook.cells)


def test_shared_requirements_use_the_exact_workshop_baseline() -> None:
    source = (ROOT / "notebooks" / "requirements.txt").read_text(encoding="utf-8")

    for package, version in EXPECTED_WORKSHOP_PACKAGES.items():
        assert _pin(package, version) in source
    assert not any(line.startswith("google-adk==") for line in source.splitlines())
    assert "mcp==2." not in source
    for requirement in HOSTED_NOTEBOOK_PACKAGES:
        assert requirement in source


def test_fastmcp_code_mode_remains_a_server_only_dependency() -> None:
    notebook_requirements = (
        ROOT / "notebooks" / "requirements.txt"
    ).read_text(encoding="utf-8")
    tljh_bootstrap = (ROOT / "infra" / "tljh-gcp" / "create.sh").read_text(
        encoding="utf-8"
    )
    service_project = (
        ROOT / "services" / "walmart-demo-api" / "pyproject.toml"
    ).read_text(encoding="utf-8")

    assert "fastmcp" not in notebook_requirements.casefold()
    assert "fastmcp" not in tljh_bootstrap.casefold()
    assert '"fastmcp[code-mode]==3.4.6"' in service_project


def test_active_notebook_builder_does_not_manage_the_environment() -> None:
    source = (
        ROOT / "scripts" / "build_simplified_workshop_notebooks.py"
    ).read_text(encoding="utf-8")

    assert "google-adk[extensions]" not in source
    assert "%pip install" not in source


def test_active_generated_notebooks_use_the_preinstalled_environment() -> None:
    paths = (
        ROOT / "notebooks" / "01_adk_fundamentals.ipynb",
        ROOT / "notebooks" / "02_order_agent_local_tools.ipynb",
        ROOT / "notebooks" / "03_order_agent_optimizations.ipynb",
        ROOT / "notebooks" / "04_agent_design_architectures.ipynb",
    )

    for path in paths:
        source = _notebook_source(path)
        assert "%pip install" not in source
        assert "!pip install" not in source


def test_tljh_bootstrap_uses_the_exact_workshop_baseline() -> None:
    source = (ROOT / "infra" / "tljh-gcp" / "create.sh").read_text(
        encoding="utf-8"
    )

    assert (
        'workshop_requirements="$script_dir/../../notebooks/requirements.txt"'
        in source
    )
    assert 'cat "$workshop_requirements" >>"$startup_script"' in source
    assert (
        "/opt/tljh/user/bin/python -m pip install "
        "-r /tmp/workshop-requirements.txt nbgitpuller"
    ) in source
    assert 'cat >/tmp/workshop-requirements.txt <<\'REQUIREMENTS\'' in source
    assert "REQUIREMENTS" in source
    assert "google-adk[extensions]" not in source
    assert "mcp==2." not in source

    # The bootstrap must not maintain a second, drift-prone package list.
    for requirement in (
        *(_pin(package, version) for package, version in EXPECTED_WORKSHOP_PACKAGES.items()),
        *HOSTED_NOTEBOOK_PACKAGES,
        "httpx",
        "python-dotenv",
        "nbformat",
    ):
        assert f'  "{requirement}"' not in source


def test_tljh_readme_names_the_compatibility_boundary() -> None:
    source = (ROOT / "infra" / "tljh-gcp" / "README.md").read_text(
        encoding="utf-8"
    )

    assert "ADK 2.6.3" in source
    assert "MCP 1.29.0" in source
    assert "MCP 2.0" in source
    assert "requires MCP below 2.0" in source


def test_distributed_notebooks_and_builders_never_install_packages() -> None:
    forbidden = ("%pip install", "!pip install")
    paths = tuple(sorted((ROOT / "notebooks").glob("*.ipynb"))) + (
        ROOT / "scripts" / "build_simplified_workshop_notebooks.py",
    )

    for path in paths:
        source = path.read_text(encoding="utf-8")
        assert not any(command in source for command in forbidden), path
