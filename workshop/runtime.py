"""Phoenix and ADK session plumbing kept out of teaching cells."""

from __future__ import annotations

import os
import warnings
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from dataclasses import dataclass
from getpass import getuser
from io import StringIO
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from google.adk.runners import InMemoryRunner
from google.adk.models.base_llm import BaseLlm

from .environment import (
    EnvironmentStatus,
    MissingWorkshopEnvironment,
    is_hosted_workshop,
    is_loopback_url,
    load_workshop_env,
)
from .models import DEFAULT_MODEL, create_model


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
MODEL = DEFAULT_MODEL
DEFAULT_PHOENIX_URL = "https://phoenix.np-training.dev"
DEFAULT_LOCAL_PHOENIX_URL = "http://127.0.0.1:6006"


@dataclass
class WorkshopRuntime:
    app_name: str
    project_name: str
    tracer_provider: object | None
    phoenix_url: str | None
    environment: EnvironmentStatus | None = None
    model: BaseLlm | None = None


@dataclass(frozen=True)
class RunResult:
    answer: str
    session_id: str
    trace_url: str | None = None
    model_calls: int | None = None
    tool_calls: int | None = None
    tool_names: tuple[str, ...] = ()
    tool_arguments: tuple[dict[str, object], ...] = ()
    tokens: int | None = None
    latency_seconds: float | None = None


_runtime_state: WorkshopRuntime | None = None


def _quiet_teaching_warnings() -> None:
    """Hide dependency experiments that do not require learner action."""

    warnings.filterwarnings("ignore", category=UserWarning, module=r"google\..*")


def _local_phoenix_url() -> str:
    """Resolve a loopback Phoenix viewer URL and reject remote overrides."""

    candidate = (
        os.getenv("PYDATA_LOCAL_PHOENIX_URL", "").strip()
        or os.getenv("PHOENIX_BASE_URL", "").strip()
        or DEFAULT_LOCAL_PHOENIX_URL
    ).rstrip("/")
    if not is_loopback_url(candidate):
        raise ValueError(
            "Local mode refuses a remote Phoenix endpoint. Start the local "
            "launcher or set PYDATA_LOCAL_PHOENIX_URL to a loopback URL "
            "such as http://127.0.0.1:6006."
        )
    return candidate


def _require_loopback_url(name: str, value: str) -> None:
    """Reject a stale hosted service route in local kernel mode."""

    if not is_loopback_url(value):
        if not value:
            raise ValueError(f"Local mode requires {name} to be a loopback HTTP URL.")
        raise ValueError(
            f"Local mode refuses the remote {name}={value!r}. "
            "Start workshop/local.py so the notebook gets loopback service URLs."
        )


def setup_workshop(app_name: str) -> WorkshopRuntime:
    """Load model settings and configure tracing once for this kernel."""

    global _runtime_state
    if _runtime_state is not None:
        return _runtime_state

    _quiet_teaching_warnings()
    local_mode = os.getenv("PYDATA_LOCAL_MODE") == "1"
    if not local_mode and not is_hosted_workshop():
        raise MissingWorkshopEnvironment(
            "This notebook is not connected to a configured workshop environment. "
            "For local self-study, run `uv run --python 3.12 workshop/local.py` "
            "with your own key in `.env.local`; Hub kernels provide JUPYTERHUB_USER."
        )

    required = (
        ("OPENROUTER_API_KEY",)
        if local_mode
        else ("OPENROUTER_API_KEY", "PHOENIX_API_KEY")
    )
    environment = load_workshop_env(
        repository_root=REPOSITORY_ROOT,
        required=required,
        local_only=local_mode,
    )
    project_name = os.getenv("JUPYTERHUB_USER") or getuser()
    tracer_provider = None
    viewer = None

    if local_mode:
        # Local mode is intentionally immune to stale hosted values inherited
        # from a shell, a copied `.env`, or a parent Jupyter process.  The
        # launcher supplies a dynamic loopback URL; direct local setup uses
        # the conventional Phoenix port.
        base = _local_phoenix_url()
        collector = f"{base}/v1/traces"
        viewer = base
        os.environ.pop("PHOENIX_API_KEY", None)
        for name in ("ORDER_API_BASE_URL", "MCP_ENDPOINT", "MCP_CODE_ENDPOINT"):
            if value := os.getenv(name, "").strip():
                _require_loopback_url(name, value)
    else:
        base = os.getenv("PHOENIX_BASE_URL", "").strip().rstrip("/")
        explicit_collector = os.getenv("PHOENIX_COLLECTOR_ENDPOINT", "").strip()
        collector = explicit_collector or f"{base or DEFAULT_PHOENIX_URL}/v1/traces"
        if "app.phoenix.arize.com" in collector:
            raise ValueError(
                "The old Phoenix Cloud endpoint is retired. "
                "Update PHOENIX_BASE_URL and PHOENIX_COLLECTOR_ENDPOINT using .env.example."
            )
        viewer = os.getenv("PHOENIX_UI_URL", "").strip() or base or collector.removesuffix("/v1/traces").rstrip("/")

    os.environ["PHOENIX_PROJECT_NAME"] = project_name
    os.environ["PHOENIX_COLLECTOR_ENDPOINT"] = collector
    os.environ["PHOENIX_BASE_URL"] = viewer
    os.environ["PHOENIX_UI_URL"] = viewer

    from openinference.instrumentation.google_adk import GoogleADKInstrumentor
    from phoenix.otel import register

    tracer_provider = register(
        endpoint=collector,
        api_key=None if local_mode else os.getenv("PHOENIX_API_KEY") or None,
        project_name=project_name,
        batch=True,
        protocol="http/protobuf",
        verbose=False,
    )
    # ADK's instrumentor already records model calls. Adding the LiteLLM
    # instrumentor here would emit each request twice.
    GoogleADKInstrumentor().instrument(tracer_provider=tracer_provider)

    _runtime_state = WorkshopRuntime(
        app_name=app_name,
        project_name=project_name,
        tracer_provider=tracer_provider,
        phoenix_url=viewer,
        environment=environment,
        model=create_model(),
    )
    tracing = "enabled" if tracer_provider is not None else "off"
    print(f"✅ Workshop ready · OpenRouter configured · Phoenix tracing {tracing}")
    return _runtime_state

def _final_text(events) -> str:
    for event in reversed(events or []):
        content = getattr(event, "content", None)
        for part in reversed(getattr(content, "parts", None) or []):
            text = getattr(part, "text", None)
            if text:
                return text
    return "The agent finished without a text response. Please inspect the trace."


def _display_trace_link(url: str) -> None:
    try:
        from IPython.display import Markdown, display
    except ImportError:
        print(f"🔎 Phoenix trace: {url}")
        return
    display(Markdown(f"🔎 [Open this exact trace in Phoenix]({url})"))


async def run_agent(
    agent,
    prompt: str,
    *,
    session_id: str | None = None,
    trace_name: str | None = None,
) -> RunResult:
    """Run one isolated ADK turn in a fresh in-memory runner.

    Pass a non-empty ``session_id`` to choose the ADK session ID for this
    turn. Otherwise the helper generates a ``lesson-...`` ID. Tracing uses
    the same ID when enabled.

    Each call creates its own runner and starts with empty history, even
    if you pass the same ID again. To continue a conversation, call
    ``run_debug()`` on the same runner with the same session ID.
    """

    runtime = _runtime_state or setup_workshop("adk-workshop")
    selected_session = session_id or f"lesson-{uuid4().hex[:8]}"
    runner = InMemoryRunner(agent=agent, app_name=trace_name or runtime.app_name)
    started = perf_counter()
    trace_url = runtime.phoenix_url
    trace_failed = False
    events_completed = False
    events = None
    try:
        with ExitStack() as stack:
            trace_span = None
            if runtime.tracer_provider is not None:
                try:
                    tracer = runtime.tracer_provider.get_tracer("adk-workshop")
                    trace_span = stack.enter_context(
                        tracer.start_as_current_span(trace_name or runtime.app_name)
                    )
                except Exception:
                    trace_span = None

            with (
                redirect_stdout(StringIO()),
                redirect_stderr(StringIO()),
                warnings.catch_warnings(),
            ):
                warnings.simplefilter("ignore")
                if trace_span is not None:
                    try:
                        trace_span.set_attribute("openinference.span.kind", "CHAIN")
                        trace_span.set_attribute("session.id", selected_session)
                    except Exception:
                        trace_failed = True
                        trace_url = runtime.phoenix_url
                events = await runner.run_debug(
                    prompt,
                    session_id=selected_session,
                    verbose=False,
                )
                events_completed = True
            if trace_span is not None and not trace_failed:
                try:
                    trace_id = format(trace_span.get_span_context().trace_id, "032x")
                    trace_url = (
                        f"{runtime.phoenix_url.rstrip('/')}/redirects/traces/{trace_id}"
                    )
                except Exception:
                    trace_failed = True
                    trace_url = runtime.phoenix_url
    except Exception:
        if not events_completed:
            raise
        trace_failed = True
        trace_url = runtime.phoenix_url
    latency = perf_counter() - started
    if runtime.tracer_provider is not None:
        try:
            if not runtime.tracer_provider.force_flush():
                trace_url = runtime.phoenix_url
        except Exception:
            trace_url = runtime.phoenix_url
    answer = _final_text(events)
    usage = [
        getattr(event, "usage_metadata", None)
        for event in events or []
        if getattr(event, "usage_metadata", None) is not None
    ]
    token_counts = [
        getattr(item, "total_token_count", None)
        for item in usage
        if getattr(item, "total_token_count", None) is not None
    ]
    tool_invocations = tuple(
        (function_call.name, dict(function_call.args or {}))
        for event in events or []
        for part in (getattr(getattr(event, "content", None), "parts", None) or [])
        if (function_call := getattr(part, "function_call", None)) is not None
    )
    tool_names = tuple(name for name, _ in tool_invocations)
    tool_arguments = tuple(arguments for _, arguments in tool_invocations)
    print(answer)
    if trace_url:
        try:
            _display_trace_link(trace_url)
        except Exception:
            trace_url = runtime.phoenix_url
            print(f"🔎 Phoenix trace: {trace_url}")
    return RunResult(
        answer=answer,
        session_id=selected_session,
        trace_url=trace_url,
        model_calls=len(usage),
        tool_calls=len(tool_names),
        tool_names=tool_names,
        tool_arguments=tool_arguments,
        tokens=sum(token_counts) if token_counts else None,
        latency_seconds=round(latency, 2),
    )
