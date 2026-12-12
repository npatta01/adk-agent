import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest


def test_live_notebook_turn_can_run_with_tracing_off(monkeypatch):
    notebooks = Path(__file__).resolve().parents[1] / "presentations/pydata-global-2026/notebooks"
    monkeypatch.syspath_prepend(str(notebooks))
    from pydata_course.live import run_adk_turn_live

    class Runner:
        async def run_debug(self, prompt, *, session_id, quiet):
            assert (prompt, session_id, quiet) == ("Compare these TVs", "demo", True)
            return [SimpleNamespace(
                content=SimpleNamespace(role="model", parts=[SimpleNamespace(text="Fixture TV comparison")]),
                is_final_response=lambda: True,
            )]

    runtime = SimpleNamespace(tracer_provider=None, phoenix_url=None)
    turn = asyncio.run(run_adk_turn_live(
        runtime, Runner(), "Compare these TVs", session_id="demo", trace_name="local-turn"
    ))

    assert turn["answer"] == "Fixture TV comparison"
    assert turn["trace_url"] is None
    assert "Phoenix tracing is off" in turn["evidence_label"]


def test_local_launcher_reads_only_local_openrouter_settings(tmp_path):
    from workshop import local

    env_file = tmp_path / ".env.local"
    env_file.write_text(
        "OPENROUTER_API_KEY=local-key\n"
        "OPENROUTER_MODEL=google/gemini-3.1-flash-lite\n"
        "PHOENIX_BASE_URL=https://hosted.example\n"
        "ORDER_API_BASE_URL=https://catalog.example\n",
        encoding="utf-8",
    )

    assert local._read_local_env(env_file) == {
        "OPENROUTER_API_KEY": "local-key",
        "OPENROUTER_MODEL": "google/gemini-3.1-flash-lite",
    }


def test_local_child_environment_forces_loopback_routes(monkeypatch):
    from workshop import local

    monkeypatch.setenv("PHOENIX_BASE_URL", "https://stale-workshop.example")
    monkeypatch.setenv("MCP_ENDPOINT", "https://stale-workshop.example/mcp")
    monkeypatch.setenv("PHOENIX_API_KEY", "stale-member-key")
    child = local._local_environment(
        {"OPENROUTER_API_KEY": "own-key"},
        phoenix_url="http://127.0.0.1:6006",
        catalog_url="http://127.0.0.1:46108",
    )

    assert child["OPENROUTER_API_KEY"] == "own-key"
    assert child["PHOENIX_BASE_URL"] == "http://127.0.0.1:6006"
    assert child["PHOENIX_COLLECTOR_ENDPOINT"] == "http://127.0.0.1:6006/v1/traces"
    assert child["ORDER_API_BASE_URL"] == "http://127.0.0.1:46108"
    assert child["MCP_ENDPOINT"] == "http://127.0.0.1:46108/mcp"
    assert "PHOENIX_API_KEY" not in child


def test_missing_key_is_reported_before_any_child_starts(tmp_path, monkeypatch, capsys):
    from workshop import local

    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr(local.subprocess, "Popen", lambda *a, **k: pytest.fail("child started"))

    assert local.main(["--env-file", str(tmp_path / ".env.local")]) == 2
    assert "your own OpenRouter key" in capsys.readouterr().err


def test_shared_env_is_refused(tmp_path, capsys):
    from workshop import local

    assert local.main(["--env-file", str(tmp_path / ".env")]) == 2
    assert "Refusing the shared `.env`" in capsys.readouterr().err


def test_phoenix_child_environment_isolated_to_private_sqlite(tmp_path, monkeypatch):
    from workshop import local

    monkeypatch.setattr(local, "PHOENIX_DATA_DIR", tmp_path / "phoenix")
    monkeypatch.setattr(local, "PHOENIX_DATABASE", tmp_path / "phoenix" / "phoenix.db")
    monkeypatch.setenv("PHOENIX_SQL_DATABASE_URL", "postgresql://stale.example")
    monkeypatch.setenv("POSTGRES_HOST", "stale.example")
    monkeypatch.setenv("CLIENT_HEADERS", "stale")

    child = local._phoenix_environment()

    assert child["PHOENIX_HOST"] == "127.0.0.1"
    assert child["PHOENIX_GRPC_PORT"] == "0"
    assert child["PHOENIX_TELEMETRY_ENABLED"] == "false"
    assert child["PHOENIX_ALLOW_EXTERNAL_RESOURCES"] == "false"
    assert child["PHOENIX_SQL_DATABASE_URL"].startswith("sqlite:///")
    assert child["PHOENIX_SQL_DATABASE_URL"].endswith("/phoenix.db")
    assert "POSTGRES_HOST" not in child
    assert "CLIENT_HEADERS" not in child


def test_stop_process_falls_back_to_terminate_without_process_group():
    from workshop import local

    class Process:
        pid = None
        returncode = None
        terminated = False

        def poll(self):
            return None if not self.terminated else 0

        def terminate(self):
            self.terminated = True

        def wait(self, timeout=None):
            assert timeout == 10
            return 0

    process = Process()
    local._stop_process(process)
    assert process.terminated is True


def test_busy_default_phoenix_port_is_not_reused(monkeypatch):
    from workshop import local

    monkeypatch.setattr(local, "_port_available", lambda port: False)
    chosen = iter([64123])
    monkeypatch.setattr(local, "_local_port", lambda: next(chosen))

    assert local._choose_phoenix_port(6006) == 64123
