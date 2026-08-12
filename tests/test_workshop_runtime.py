import asyncio
import warnings
from types import SimpleNamespace

import pytest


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
                    parts=[
                        SimpleNamespace(
                            function_call=SimpleNamespace(
                                name="get_order",
                                args={"order_id": "WM-DEMO-1004"},
                            )
                        )
                    ]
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
    def __init__(self, *, flush_result=True):
        self.tracer = FakeTracer()
        self.flush_result = flush_result

    def get_tracer(self, name):
        assert name == "adk-workshop"
        return self.tracer

    def force_flush(self):
        return self.flush_result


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
        self.exit_args = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.exit_args = (exc_type, exc_value, traceback)
        return False

    def set_attribute(self, key, value):
        self.attributes[key] = value

    def get_span_context(self):
        return SimpleNamespace(trace_id=0x1234)


class SpanCreationFailureTracer:
    def start_as_current_span(self, name):
        raise RuntimeError("span offline")


class SpanCreationFailureProvider(FakeTracerProvider):
    def __init__(self):
        super().__init__()
        self.tracer = SpanCreationFailureTracer()


class FailingRunner:
    def __init__(self, *, agent, app_name):
        self.agent = agent
        self.app_name = app_name

    async def run_debug(self, prompt, *, session_id, verbose):
        raise RuntimeError("run failed")


def test_run_agent_sums_token_totals_across_model_calls(monkeypatch, capsys):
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
    assert result.tool_names == ("get_order",)
    assert result.tool_arguments == ({"order_id": "WM-DEMO-1004"},)
    assert result.tokens == 100 + 150 == 250
    assert result.latency_seconds is not None
    assert "Event(" not in result.answer
    captured = capsys.readouterr()
    assert captured.out.count("Your order is processing.") == 1
    assert "noisy internal ADK output" not in captured.out
    assert "experimental internal warning" not in captured.err


def test_run_agent_returns_clickable_exact_trace(monkeypatch):
    import workshop.runtime as runtime

    monkeypatch.setattr(runtime, "InMemoryRunner", FakeRunner)
    tracer_provider = FakeTracerProvider()
    monkeypatch.setattr(
        runtime,
        "_runtime_state",
        runtime.WorkshopRuntime(
            app_name="shared-notebook-name",
            project_name="learner",
            tracer_provider=tracer_provider,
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
    assert tracer_provider.tracer.last_name == "03-b-order-direct-mcp"
    assert tracer_provider.tracer.span.attributes == {
        "openinference.span.kind": "CHAIN",
        "session.id": "lesson-1",
    }


def test_actual_trace_render_failure_uses_project_url(monkeypatch):
    import IPython.display as ipython_display
    import workshop.runtime as runtime

    def fail_display(_):
        raise RuntimeError("display offline")

    monkeypatch.setattr(ipython_display, "display", fail_display)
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

    assert result.answer == "Your order is processing."
    assert result.trace_url == "https://app.phoenix.arize.com/s/adk-demo-search"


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


def test_span_creation_failure_keeps_successful_answer(monkeypatch):
    import workshop.runtime as runtime

    monkeypatch.setattr(runtime, "InMemoryRunner", FakeRunner)
    monkeypatch.setattr(
        runtime,
        "_runtime_state",
        runtime.WorkshopRuntime(
            app_name="shared-notebook-name",
            project_name="learner",
            tracer_provider=SpanCreationFailureProvider(),
            phoenix_url="https://app.phoenix.arize.com/s/adk-demo-search",
        ),
    )
    monkeypatch.setattr(runtime, "_display_trace_link", lambda url: None)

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


def test_false_force_flush_uses_project_url_fallback(monkeypatch):
    import workshop.runtime as runtime

    monkeypatch.setattr(runtime, "InMemoryRunner", FakeRunner)
    monkeypatch.setattr(
        runtime,
        "_runtime_state",
        runtime.WorkshopRuntime(
            app_name="shared-notebook-name",
            project_name="learner",
            tracer_provider=FakeTracerProvider(flush_result=False),
            phoenix_url="https://app.phoenix.arize.com/s/adk-demo-search",
        ),
    )
    monkeypatch.setattr(runtime, "_display_trace_link", lambda url: None)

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


def test_run_exception_reaches_span_exit(monkeypatch):
    import workshop.runtime as runtime

    monkeypatch.setattr(runtime, "InMemoryRunner", FailingRunner)
    tracer_provider = FakeTracerProvider()
    monkeypatch.setattr(
        runtime,
        "_runtime_state",
        runtime.WorkshopRuntime(
            app_name="shared-notebook-name",
            project_name="learner",
            tracer_provider=tracer_provider,
            phoenix_url="https://app.phoenix.arize.com/s/adk-demo-search",
        ),
    )

    with pytest.raises(RuntimeError, match="run failed"):
        asyncio.run(
            runtime.run_agent(
                SimpleNamespace(name="order_agent"),
                "Where is my order?",
                session_id="lesson-1",
                trace_name="03-b-order-direct-mcp",
            )
        )

    exc_type, exc_value, traceback = tracer_provider.tracer.span.exit_args
    assert exc_type is RuntimeError
    assert str(exc_value) == "run failed"
    assert traceback is not None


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
