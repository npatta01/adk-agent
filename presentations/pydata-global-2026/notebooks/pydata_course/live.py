"""Optional live calls for prepared workshop environments.

Nothing in this module runs at import time. Replay notebooks do not import
Google ADK, MCP, LiteLLM, or Phoenix, which keeps offline verification honest.
"""

from __future__ import annotations

import json
import os
import sys
from contextlib import contextmanager, nullcontext
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator


def _workshop_model_options(runtime: Any) -> dict[str, Any]:
    # Match the endpoint and output limit of the pinned workshop LiteLlm adapter.
    adapter_options = runtime.model._additional_args
    return {name: adapter_options[name] for name in ("api_base", "max_tokens")}


def _workshop_root() -> Path:
    for directory in Path(__file__).resolve().parents:
        if (directory / "workshop" / "runtime.py").is_file():
            return directory
    raise RuntimeError("Open the notebook from the workshop checkout.")


def load_workshop_settings(app_name: str = "pydata-01-llm-calls") -> tuple[Any, dict[str, Any]]:
    """Load the shared model and configure the learner’s Phoenix project."""
    root = str(_workshop_root())
    if root not in sys.path:
        sys.path.insert(0, root)

    from workshop.runtime import setup_workshop

    runtime = setup_workshop(app_name)
    if runtime.tracer_provider is not None:
        print("Phoenix project ·", runtime.project_name)
    return runtime, _workshop_model_options(runtime)


def load_catalog_tools(*, timeout: float | None = None) -> Any:
    """Load the catalog tools with settings for this lesson."""
    from workshop.catalog import CatalogClient

    return CatalogClient(timeout=timeout, missing_product_as_result=True)


def _text_from_parts(parts: Iterable[Any]) -> str:
    return "".join(getattr(part, "text", "") or "" for part in parts)


@contextmanager
def _trace_model_request(
    runtime: Any, inputs: dict[str, Any], *, trace_name: str
) -> Iterator[tuple[dict[str, Any], Any]]:
    result: dict[str, Any] = {}
    provider = runtime.tracer_provider
    tracer = provider.get_tracer("pydata-course") if provider is not None else None
    span_context = tracer.start_as_current_span(trace_name) if tracer else nullcontext()
    with span_context as span:
        if span is not None:
            span.set_attribute("openinference.span.kind", "LLM")
            span.set_attribute("llm.model_name", runtime.model.model)
            span.set_attribute("input.value", json.dumps(inputs, ensure_ascii=False))
            span.set_attribute("input.mime_type", "application/json")
        yield result, span
        if span is not None:
            span.set_attribute("output.value", result["answer"])
            span.set_attribute("output.mime_type", "text/plain")
            for key, value in result["usage"].items():
                if value is not None:
                    token_name = {
                        "input_tokens": "prompt",
                        "output_tokens": "completion",
                        "total_tokens": "total",
                    }[key]
                    span.set_attribute(f"llm.token_count.{token_name}", value)
    flush_ok = False
    trace_status = "Phoenix tracing is off"
    if provider is not None:
        try:
            flush_ok = bool(provider.force_flush())
        except Exception:
            flush_ok = False
        trace_status = "Phoenix flush succeeded" if flush_ok else "Phoenix flush failed"
    trace_url = getattr(runtime, "phoenix_url", None)
    if span is not None:
        try:
            context = span.get_span_context()
            if context.is_valid:
                trace_id = format(context.trace_id, "032x")
                trace_url = f"{trace_url.rstrip('/')}/redirects/traces/{trace_id}"
        except Exception:
            pass
    result.update({
        "evidence_label": f"LIVE EXECUTION — configured OpenRouter model · {trace_status}",
        "trace_url": trace_url,
        "phoenix_flush_ok": flush_ok,
        "model": os.getenv("OPENROUTER_MODEL", "google/gemini-3.1-flash-lite"),
    })


def _record_message_attributes(span: Any, prefix: str, messages: list[dict[str, str]]) -> None:
    for index, message in enumerate(messages):
        key = f"{prefix}.{index}.message"
        span.set_attribute(f"{key}.role", message["role"])
        span.set_attribute(f"{key}.content", message["content"])


def _record_litellm_response_metadata(span: Any, response: Any, usage_counts: dict[str, Any]) -> None:
    usage = getattr(response, "usage", None)
    prompt_details = getattr(usage, "prompt_tokens_details", None)
    completion_details = getattr(usage, "completion_tokens_details", None)
    cached_tokens = getattr(prompt_details, "cached_tokens", None)
    reasoning_tokens = getattr(completion_details, "reasoning_tokens", None)
    response_model = getattr(response, "model", None)
    finish_reason = getattr(response.choices[0], "finish_reason", None)
    attributes = {
        "llm.response.model_name": response_model,
        "llm.finish_reason": finish_reason,
        "llm.token_count.prompt_details.cache_read": cached_tokens,
        "llm.token_count.completion_details.reasoning": reasoning_tokens,
        "gen_ai.response.model": response_model,
        "gen_ai.response.finish_reasons": [finish_reason] if finish_reason is not None else None,
        "gen_ai.usage.input_tokens": usage_counts["input_tokens"],
        "gen_ai.usage.output_tokens": usage_counts["output_tokens"],
        "gen_ai.usage.cache_read.input_tokens": cached_tokens,
    }
    span.set_attributes({key: value for key, value in attributes.items() if value is not None})


@contextmanager
def trace_litellm_call(
    runtime: Any, messages: list[dict[str, str]], *, trace_name: str
) -> Iterator[Callable[[Any], dict[str, Any]]]:
    """Capture a LiteLLM request and response in the workshop's Phoenix project."""
    from opentelemetry.trace import StatusCode

    with _trace_model_request(runtime, {"messages": messages}, trace_name=trace_name) as (result, span):
        if span is not None:
            requested_model = runtime.model.model
            max_tokens = _workshop_model_options(runtime)["max_tokens"]
            span.set_attributes({
                "llm.provider": "openrouter",
                "llm.system": "openrouter",
                "llm.request.model_name": requested_model,
                "llm.invocation_parameters": json.dumps({"model": requested_model, "max_tokens": max_tokens}),
                "gen_ai.operation.name": "chat",
                "gen_ai.provider.name": "openrouter",
                "gen_ai.request.model": requested_model,
                "gen_ai.request.max_tokens": max_tokens,
            })
            _record_message_attributes(span, "llm.input_messages", messages)

        def record_response(response: Any) -> dict[str, Any]:
            usage = getattr(response, "usage", None)
            result["answer"] = response.choices[0].message.content or ""
            result["usage"] = {
                "input_tokens": getattr(usage, "prompt_tokens", None),
                "output_tokens": getattr(usage, "completion_tokens", None),
                "total_tokens": getattr(usage, "total_tokens", None),
            }
            if span is not None:
                _record_message_attributes(
                    span, "llm.output_messages", [{"role": "assistant", "content": result["answer"]}]
                )
                _record_litellm_response_metadata(span, response, result["usage"])
            return result

        yield record_response
        if span is not None and "answer" in result:
            span.set_status(StatusCode.OK)


async def direct_model_call(
    runtime: Any, conversation: list[dict[str, str]], *, system_instruction: str, trace_name: str
) -> dict[str, Any]:
    """Call the configured shared LiteLlm adapter and summarize usage."""
    from google.adk.models.llm_request import LlmRequest
    from google.genai import types

    contents = [
        types.Content(
            role="model" if item["role"] == "assistant" else item["role"],
            parts=[types.Part.from_text(text=item["content"])],
        )
        for item in conversation
    ]
    request = LlmRequest(
        model=runtime.model.model,
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=system_instruction),
    )
    inputs = {"system_instruction": system_instruction, "messages": conversation}
    with _trace_model_request(runtime, inputs, trace_name=trace_name) as (result, _):
        responses = [
            response
            async for response in runtime.model.generate_content_async(request, stream=False)
        ]
        response = responses[-1]
        result["answer"] = _text_from_parts(getattr(getattr(response, "content", None), "parts", None) or [])
        usage = getattr(response, "usage_metadata", None)
        result["usage"] = {
            "input_tokens": getattr(usage, "prompt_token_count", None),
            "output_tokens": getattr(usage, "candidates_token_count", None),
            "total_tokens": getattr(usage, "total_token_count", None),
        }
    return result


def show_direct_model_result(result: dict[str, Any], trace_label: str) -> None:
    """Show the answer, token counts and exact trace link in Notebook 1."""
    from IPython.display import Markdown, display

    print(result["answer"])
    usage = result["usage"]
    counts = [
        f"{usage[key]} {label}"
        for key, label in (("input_tokens", "input"), ("output_tokens", "output"))
        if usage[key] is not None
    ]
    if counts:
        print("Tokens · " + " · ".join(counts))

    trace_url = result["trace_url"]
    if not trace_url or "/redirects/traces/" not in trace_url:
        print("Phoenix link unavailable for this call.")
        return
    if not result["phoenix_flush_ok"]:
        print("The trace exporter reported a problem.")
    display(Markdown(f"[{trace_label}]({trace_url})"))


async def run_adk_turn_live(
    runtime: Any,
    runner: Any,
    prompt: str,
    *,
    session_id: str,
    trace_name: str,
    user_id: str | None = None,
) -> dict[str, Any]:
    """Run one turn on the supplied runner and return its events and trace."""

    session = {"session_id": session_id}
    if user_id is not None:
        session["user_id"] = user_id
    provider = runtime.tracer_provider
    tracer = provider.get_tracer("pydata-course") if provider is not None else None
    span_context = tracer.start_as_current_span(trace_name) if tracer else nullcontext()
    trace_url = None
    with span_context as span:
        if span is not None:
            span.set_attribute("openinference.span.kind", "CHAIN")
            span.set_attribute("input.value", prompt)
            span.set_attribute("input.mime_type", "text/plain")
            span.set_attribute("session.id", session_id)
        events = await runner.run_debug(prompt, quiet=True, **session)
        observation = summarize_adk_events(events)
        if span is not None:
            span.set_attribute("output.value", observation.get("answer", ""))
            span.set_attribute("output.mime_type", "text/plain")
            trace_id = format(span.get_span_context().trace_id, "032x")
            trace_url = f"{runtime.phoenix_url.rstrip('/')}/redirects/traces/{trace_id}"
    flush_ok = False
    trace_status = "Phoenix tracing is off"
    if provider is not None:
        try:
            flush_ok = bool(provider.force_flush())
        except Exception:
            flush_ok = False
        trace_status = "Phoenix flush succeeded" if flush_ok else "Phoenix flush failed"
    observation["trace_url"] = trace_url
    observation["phoenix_flush_ok"] = flush_ok
    observation["events"] = events
    observation["evidence_label"] = f"LIVE EXECUTION — configured ADK run · {trace_status}"
    return observation


def show_trace_link(turn: dict[str, Any]) -> None:
    from IPython.display import Markdown, display

    if not turn["trace_url"]:
        print("Phoenix tracing is off.")
        return
    display(Markdown(f'[Open this turn in Phoenix]({turn["trace_url"]})'))
    if not turn["phoenix_flush_ok"]:
        print("The trace may be unavailable in Phoenix.")


async def call_agent(
    runtime: Any, runner: Any, prompt: str, *, session_id: str,
    user_id: str | None = None, trace_name: str | None = None,
) -> None:
    """Send a message and display the response and Phoenix link."""
    turn = await run_adk_turn_live(
        runtime,
        runner,
        prompt,
        session_id=session_id,
        trace_name=trace_name or runtime.app_name,
        user_id=user_id,
    )
    print(turn["answer"] or "The agent returned no text response. Inspect the trace for tool results.")
    show_trace_link(turn)


def summarize_adk_events(events: Iterable[Any]) -> dict[str, Any]:
    """Join the final model response; retain per-call usage and explicit turn totals."""

    calls: list[dict[str, Any]] = []
    final_texts: list[str] = []
    usage: list[dict[str, Any]] = []
    for event in events or []:
        content = getattr(event, "content", None)
        visible_text = []
        for part in getattr(content, "parts", None) or []:
            text = getattr(part, "text", None)
            if text and not getattr(part, 'thought', False):
                visible_text.append(text)
            call = getattr(part, "function_call", None)
            if call is not None:
                calls.append({"name": call.name, "arguments": dict(call.args or {})})
        final = getattr(event, 'is_final_response', None)
        is_final = bool(final()) if callable(final) else False
        if is_final and getattr(content, 'role', None) == 'model' and visible_text:
            final_texts.append(''.join(visible_text))
        metadata = getattr(event, "usage_metadata", None)
        if metadata is not None:
            usage.append(
                {
                    "input_tokens": getattr(metadata, "prompt_token_count", None),
                    "output_tokens": getattr(metadata, "candidates_token_count", None),
                    "total_tokens": getattr(metadata, "total_token_count", None),
                }
            )
    return {
        "evidence_label": "LIVE EXECUTION — configured ADK run; inspect Phoenix for full trace",
        "tool_calls": calls,
        "answer": final_texts[-1] if final_texts else "",
        "usage": {key: sum(v[key] for v in usage if v.get(key) is not None) if any(v.get(key) is not None for v in usage) else None for key in ('input_tokens', 'output_tokens', 'total_tokens')},
        "usage_scope": "Sum of provider-reported model-call usage for this turn",
        "model_call_usage": usage,
    }


def parse_judge_response(raw: str) -> dict[str, str]:
    """Treat invalid output as unassessable, never as an empty successful verdict."""
    text = raw.strip()
    if text.startswith('```') and text.endswith('```'):
        text = text.split('\n', 1)[-1].rsplit('```', 1)[0].strip()
    try:
        value = json.loads(text)
    except (TypeError, ValueError):
        value = None
    if isinstance(value, dict):
        verdict, reason = value.get('verdict'), value.get('reason')
        if isinstance(verdict, str) and verdict.upper() in {'PASS', 'FAIL', 'NOT_APPLICABLE', 'UNASSESSABLE'} and isinstance(reason, str) and reason.strip():
            return {'verdict': verdict.upper(), 'reason': reason.strip()}
    return {'verdict': 'UNASSESSABLE', 'reason': 'Evaluator output did not contain an allowed verdict and a nonempty reason. Inspect the raw answer.'}


async def live_judge(runtime: Any, rubric: str, case: dict[str, Any]) -> dict[str, Any]:
    """Run a configurable JSON LLM rubric with the shared model."""

    prompt = (
        "Return JSON with keys verdict and reason only. verdict must be PASS, FAIL, NOT_APPLICABLE or UNASSESSABLE.\n"
        f"Rubric: {rubric}\n"
        f"Case JSON: {json.dumps(case, ensure_ascii=False)}"
    )
    result = await direct_model_call(
        runtime,
        [{"role": "user", "content": prompt}],
        system_instruction="You are a careful evaluator. Judge only the supplied case evidence.",
        trace_name="pydata-course-llm-judge",
    )
    parsed = parse_judge_response(result['answer'])
    return {**result, "rubric": rubric, "judge": parsed}
