import asyncio
from types import SimpleNamespace


class FakeRunner:
    def __init__(self, *, agent, app_name):
        self.agent = agent
        self.app_name = app_name

    async def run_debug(self, prompt, *, session_id, verbose):
        assert prompt == "Where is my order?"
        assert session_id == "lesson-1"
        assert verbose is False
        return [
            SimpleNamespace(content=SimpleNamespace(parts=[])),
            SimpleNamespace(
                content=SimpleNamespace(
                    parts=[SimpleNamespace(text="Your order is processing.")]
                )
            ),
        ]


class FakeTracerProvider:
    def force_flush(self):
        return True


def test_run_agent_returns_clean_final_answer(monkeypatch):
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
    assert "Event(" not in result.answer
