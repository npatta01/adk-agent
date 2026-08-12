import asyncio
import warnings
from types import SimpleNamespace


class FakeRunner:
    last_app_name = None

    def __init__(self, *, agent, app_name):
        self.agent = agent
        self.app_name = app_name
        FakeRunner.last_app_name = app_name

    async def run_debug(self, prompt, *, session_id, verbose):
        assert prompt == "Where is my order?"
        assert session_id == "lesson-1"
        assert verbose is False
        print("noisy internal ADK output")
        warnings.warn("experimental internal warning", UserWarning)
        return [
            SimpleNamespace(
                content=SimpleNamespace(
                    parts=[SimpleNamespace(function_call=SimpleNamespace(name="get_order"))]
                ),
                usage_metadata=SimpleNamespace(total_token_count=100),
            ),
            SimpleNamespace(
                content=SimpleNamespace(
                    parts=[SimpleNamespace(text="Your order is processing.")]
                ),
                usage_metadata=SimpleNamespace(total_token_count=150),
            ),
        ]


class FakeTracerProvider:
    def force_flush(self):
        return True


def test_run_agent_returns_clean_final_answer(monkeypatch, capsys):
    import workshop.runtime as runtime

    monkeypatch.setattr(runtime, "InMemoryRunner", FakeRunner)
    monkeypatch.setattr(
        runtime,
        "_runtime_state",
        runtime.WorkshopRuntime(
            app_name="orders-demo",
            project_name="learner",
            tracer_provider=FakeTracerProvider(),
            phoenix_url="https://app.phoenix.arize.com",
        ),
    )

    result = asyncio.run(
        runtime.run_agent(
            SimpleNamespace(name="order_agent"),
            "Where is my order?",
            session_id="lesson-1",
        )
    )

    assert result.answer == "Your order is processing."
    assert result.session_id == "lesson-1"
    assert result.model_calls == 2
    assert result.tool_calls == 1
    assert result.tokens == 150
    assert result.latency_seconds is not None
    assert "Event(" not in result.answer
    captured = capsys.readouterr()
    assert captured.out.count("Your order is processing.") == 1
    assert "noisy internal ADK output" not in captured.out
    assert "experimental internal warning" not in captured.err


def test_run_agent_uses_specific_trace_name(monkeypatch):
    import workshop.runtime as runtime

    monkeypatch.setattr(runtime, "InMemoryRunner", FakeRunner)
    monkeypatch.setattr(
        runtime,
        "_runtime_state",
        runtime.WorkshopRuntime(
            app_name="shared-notebook-name",
            project_name="learner",
            tracer_provider=FakeTracerProvider(),
            phoenix_url="https://app.phoenix.arize.com",
        ),
    )

    asyncio.run(
        runtime.run_agent(
            SimpleNamespace(name="order_agent"),
            "Where is my order?",
            session_id="lesson-1",
            trace_name="03-b-order-direct-mcp",
        )
    )

    assert FakeRunner.last_app_name == "03-b-order-direct-mcp"


def test_teaching_warning_filter_hides_google_experimental_noise():
    import workshop.runtime as runtime

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        runtime._quiet_teaching_warnings()
        warnings.warn_explicit(
            "experimental internal warning",
            UserWarning,
            filename="google/adk/features/example.py",
            lineno=1,
            module="google.adk.features.example",
        )

    assert caught == []
