"""Phoenix and ADK session plumbing kept out of teaching cells."""

from __future__ import annotations

import os
from dataclasses import dataclass
from getpass import getuser
from pathlib import Path
from uuid import uuid4

from google.adk.runners import InMemoryRunner

from .environment import EnvironmentStatus, load_workshop_env


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
MODEL = os.getenv("GOOGLE_MODEL", "gemini-3.1-flash-lite")


@dataclass
class WorkshopRuntime:
    app_name: str
    project_name: str
    tracer_provider: object
    phoenix_url: str
    environment: EnvironmentStatus | None = None


@dataclass(frozen=True)
class RunResult:
    answer: str
    session_id: str
    trace_url: str | None = None
    model_calls: int | None = None
    tool_calls: int | None = None
    tokens: int | None = None
    latency_seconds: float | None = None


_runtime_state: WorkshopRuntime | None = None


def setup_workshop(app_name: str) -> WorkshopRuntime:
    """Load settings and enable Phoenix tracing once for this kernel."""

    global _runtime_state
    if _runtime_state is not None:
        return _runtime_state

    environment = load_workshop_env(repository_root=REPOSITORY_ROOT)
    project_name = os.getenv("JUPYTERHUB_USER") or getuser()
    collector = os.getenv(
        "PHOENIX_COLLECTOR_ENDPOINT",
        "https://app.phoenix.arize.com/s/adk-demo-search",
    )
    os.environ["PHOENIX_PROJECT_NAME"] = project_name
    os.environ["PHOENIX_COLLECTOR_ENDPOINT"] = collector
    os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "FALSE")

    from openinference.instrumentation.google_adk import GoogleADKInstrumentor
    from openinference.instrumentation.google_genai import GoogleGenAIInstrumentor
    from phoenix.otel import register

    tracer_provider = register(
        project_name=project_name,
        batch=True,
        protocol="http/protobuf",
        verbose=False,
    )
    GoogleGenAIInstrumentor().instrument(tracer_provider=tracer_provider)
    GoogleADKInstrumentor().instrument(tracer_provider=tracer_provider)
    _runtime_state = WorkshopRuntime(
        app_name=app_name,
        project_name=project_name,
        tracer_provider=tracer_provider,
        phoenix_url=os.getenv("PHOENIX_UI_URL", collector),
        environment=environment,
    )
    print("✅ Workshop ready · Gemini configured · Phoenix tracing enabled")
    return _runtime_state


def _final_text(events) -> str:
    for event in reversed(events or []):
        content = getattr(event, "content", None)
        for part in reversed(getattr(content, "parts", None) or []):
            text = getattr(part, "text", None)
            if text:
                return text
    return "The agent finished without a text response. Please inspect the trace."


async def run_agent(
    agent,
    prompt: str,
    *,
    session_id: str | None = None,
) -> RunResult:
    """Run one clean ADK turn and return only learner-useful information."""

    runtime = _runtime_state or setup_workshop("adk-workshop")
    selected_session = session_id or f"lesson-{uuid4().hex[:8]}"
    runner = InMemoryRunner(agent=agent, app_name=runtime.app_name)
    events = await runner.run_debug(
        prompt,
        session_id=selected_session,
        verbose=False,
    )
    runtime.tracer_provider.force_flush()
    answer = _final_text(events)
    print(answer)
    print(f"\n🔎 Phoenix trace: {runtime.phoenix_url}")
    return RunResult(
        answer=answer,
        session_id=selected_session,
        trace_url=runtime.phoenix_url,
    )
