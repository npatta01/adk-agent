"""Product tool import and visit output for the Notebook 4 memory lesson."""

from base64 import b64encode
from pathlib import Path
from uuid import uuid4

from pydata_course.live import load_catalog_tools, summarize_adk_events


_catalog = load_catalog_tools()
# Allow a cold search to use the catalog service’s full request window.
_catalog.REQUEST_TIMEOUT_SECONDS = 660.0
search_products = _catalog.search_products


def photo_fallback_style():
    """Show the shared placeholder on failed image loads without an event handler."""
    placeholder = Path(__file__).parent / "assets/notebook_03/product-photo-placeholder.png"
    image = b64encode(placeholder.read_bytes()).decode("ascii")
    return f"""<style>
.shopping-view img.product-photo[data-fallback] {{ position: relative; }}
.shopping-view img.product-photo[data-fallback]::before {{
    content: "";
    position: absolute;
    inset: 0;
    background: #f5f7fb url("data:image/png;base64,{image}") center / contain no-repeat;
}}
</style>"""


async def run_visit(runtime, runner, prompt, *, user_id, visit, show_turn=None):
    """Run a fresh visit and display its response and Phoenix link."""
    session_id = f"{visit}-{uuid4().hex[:8]}"
    print("Session:", session_id)
    tracer = runtime.tracer_provider.get_tracer("pydata-course")
    trace_id = None
    try:
        with tracer.start_as_current_span(
            f"shopping-{visit}",
            attributes={
                "openinference.span.kind": "CHAIN",
                "session.id": session_id,
                "input.value": prompt,
            },
        ) as span:
            trace_id = format(span.get_span_context().trace_id, "032x")
            events = await runner.run_debug(prompt, user_id=user_id, session_id=session_id, quiet=True)
            observation = summarize_adk_events(events)
            answer = observation["answer"]
            span.set_attribute("output.value", answer)

        if show_turn is None:
            for call in observation["tool_calls"]:
                print("Tool call:", call["name"], call["arguments"])
            print("Answer:", answer)
        else:
            from IPython.display import HTML, display

            display(HTML(photo_fallback_style()))
            show_turn(events)
    finally:
        if trace_id is not None:
            print("Trace:", f"{runtime.phoenix_url.rstrip('/')}/redirects/traces/{trace_id}")
            if not runtime.tracer_provider.force_flush():
                print("The trace exporter reported a problem.")
    return session_id
