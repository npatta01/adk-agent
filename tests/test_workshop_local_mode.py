import asyncio
from pathlib import Path
from types import SimpleNamespace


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
