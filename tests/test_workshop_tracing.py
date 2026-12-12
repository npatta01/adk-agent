import asyncio

import litellm
from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from openinference.instrumentation.google_adk import GoogleADKInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter


def test_one_model_request_is_counted_once_in_the_workshop_trace(monkeypatch):
    import phoenix.otel
    import workshop.runtime as runtime

    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    monkeypatch.setattr(phoenix.otel, "register", lambda **kwargs: provider)
    monkeypatch.setattr(runtime, "_runtime_state", None)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("PHOENIX_API_KEY", "test-member-key")
    monkeypatch.setenv("PYDATA_HUB_MODE", "1")

    async def complete(**kwargs):
        return litellm.ModelResponse(
            model="google/gemini-3.1-flash-lite",
            choices=[{"message": {"role": "assistant", "content": "Hello"}}],
            usage={"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
        )

    monkeypatch.setattr(litellm, "acompletion", complete)
    workshop = runtime.setup_workshop("trace-count-regression")

    async def run():
        runner = InMemoryRunner(
            agent=Agent(name="trace_check", model=workshop.model),
            app_name="trace-count-regression",
        )
        try:
            return await runner.run_debug("Say hello", quiet=True)
        finally:
            await runner.close()

    try:
        events = asyncio.run(run())
        assert any(
            part.text == "Hello"
            for event in events
            if event.content
            for part in event.content.parts or []
        )
        spans = [
            span for span in exporter.get_finished_spans()
            if span.attributes.get("openinference.span.kind") == "LLM"
        ]
        assert len(spans) == 1
        assert sum(span.attributes["llm.token_count.total"] for span in spans) == 15
    finally:
        GoogleADKInstrumentor().uninstrument()
        try:
            from openinference.instrumentation.litellm import LiteLLMInstrumentor
            if LiteLLMInstrumentor().is_instrumented_by_opentelemetry:
                LiteLLMInstrumentor().uninstrument()
        except ImportError:
            pass
        finally:
            provider.shutdown()
