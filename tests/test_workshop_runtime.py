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
    def __init__(self):
        self.tracer = FakeTracer()

    def get_tracer(self, name):
        assert name == "adk-workshop"
        return self.tracer

    def force_flush(self):
        return True


class FakeTracer:
    def __init__(self):
        self.span = FakeSpan()
        self.last_name = None

    def start_as_current_span(self, name):
        self.last_name = name
        return self.span


class FakeSpan:
    def __init__(self):
        self.attributes = {}

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def set_attribute(self, key, value):
        self.attributes[key] = value

    def get_span_context(self):
        return SimpleNamespace(trace_id=0x1234)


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


def test_run_agent_returns_clickable_exact_trace(monkeypatch):
    import workshop.runtime as runtime

    monkeypatch.setattr(runtime, "InMemoryRunner", FakeRunner)
    monkeypatch.setattr(
        runtime,
        "_runtime_state",
        runtime.WorkshopRuntime(
            app_name="shared-notebook-name",
            project_name="learner",
            tracer_provider=FakeTracerProvider(),
            phoenix_url="https://app.phoenix.arize.com/s/adk-demo-search",
        ),
    )

    result = asyncio.run(
        runtime.run_agent(
            SimpleNamespace(name="order_agent"),
            "Where is my order?",
            session_id="lesson-1",
            trace_name="03-b-order-direct-mcp",
        )
    )

    assert result.trace_url == (
        "https://app.phoenix.arize.com/s/adk-demo-search/"
        "redirects/traces/00000000000000000000000000001234"
    )


def test_trace_display_failure_keeps_successful_answer(monkeypatch):
    import workshop.runtime as runtime

    monkeypatch.setattr(runtime, "InMemoryRunner", FakeRunner)
    monkeypatch.setattr(
        runtime,
        "_runtime_state",
        runtime.WorkshopRuntime(
            app_name="shared-notebook-name",
            project_name="learner",
            tracer_provider=FakeTracerProvider(),
            phoenix_url="https://app.phoenix.arize.com/s/adk-demo-search",
        ),
    )
    monkeypatch.setattr(
        runtime,
        "_display_trace_link",
        lambda url: (_ for _ in ()).throw(RuntimeError("display offline")),
    )

    result = asyncio.run(
        runtime.run_agent(
            SimpleNamespace(name="order_agent"),
            "Where is my order?",
            session_id="lesson-1",
            trace_name="03-b-order-direct-mcp",
        )
    )

    assert result.answer == "Your order is processing."
    assert result.trace_url == "https://app.phoenix.arize.com/s/adk-demo-search"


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
