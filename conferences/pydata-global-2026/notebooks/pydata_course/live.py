"""Use the workshop model and record direct LiteLLM calls in Phoenix."""

from __future__ import annotations

import json
import os
import sys
from contextlib import contextmanager, nullcontext
from pathlib import Path
from typing import Any, Callable, Iterator


def _workshop_model_options(runtime: Any) -> dict[str, Any]:
    # Match the endpoint and output limit of the pinned workshop LiteLlm adapter.
    adapter_options = runtime.model._additional_args
    return {name: adapter_options[name] for name in ("api_base", "max_tokens")}


def load_workshop_settings() -> tuple[Any, dict[str, Any]]:
    """Start Notebook 1 with the shared model and the learner’s Phoenix project."""
    for directory in Path(__file__).resolve().parents:
        if (directory / "workshop" / "runtime.py").is_file():
            if str(directory) not in sys.path:
                sys.path.insert(0, str(directory))
            break
    else:
        raise RuntimeError("Open Notebook 1 from the workshop checkout.")

    from workshop.runtime import setup_workshop

    runtime = setup_workshop("pydata-01-llm-calls")
    print("Phoenix project ·", runtime.project_name)
    return runtime, _workshop_model_options(runtime)


@contextmanager
def _trace_model_request(
    runtime: Any, inputs: dict[str, Any], *, trace_name: str
) -> Iterator[tuple[dict[str, Any], Any]]:
    result: dict[str, Any] = {}
    tracer = runtime.tracer_provider.get_tracer("pydata-course")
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
    try:
        flush_ok = bool(runtime.tracer_provider.force_flush())
    except Exception:
        flush_ok = False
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
        "evidence_label": (
            "LIVE EXECUTION — configured OpenRouter model; Phoenix flush succeeded"
            if flush_ok
            else "LIVE EXECUTION — configured OpenRouter model; Phoenix flush failed"
        ),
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
