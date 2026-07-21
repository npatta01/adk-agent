from __future__ import annotations

import copy
import textwrap
from pathlib import Path

import nbformat


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "notebooks" / "01_adk_fundamentals.ipynb"
OUTPUT = ROOT / "notebooks" / "01_adk_fundamentals_phoenix.ipynb"


def markdown(source: str) -> nbformat.NotebookNode:
    return nbformat.v4.new_markdown_cell(textwrap.dedent(source).strip())


def code(source: str) -> nbformat.NotebookNode:
    return nbformat.v4.new_code_cell(textwrap.dedent(source).strip())


def build_notebook() -> nbformat.NotebookNode:
    original = nbformat.read(SOURCE, as_version=4)

    cells = [
        markdown(
            """
            # From a Stateless LLM to a Grounded ADK Agent — Phoenix Companion

            This notebook follows the same shopping story as the original ADK fundamentals notebook, but sends OpenTelemetry traces to **Arize Phoenix**. All inference uses **OpenRouter**.

            > **Tracing notice:** automatic tracing sends model and agent activity to the configured Phoenix project. Use only the synthetic demo data supplied here; never enter secrets, personal data, or real customer information.

            ## Goal

            By the end, you can explain why:

            1. independent LLM calls do not remember each other;
            2. resending messages can make a call appear to remember;
            3. an ADK session carries conversation history across turns;
            4. a tool supplies facts that are not present in the conversation; and
            5. Phoenix represents each of those operations as related spans in a trace.
            """
        ),
        copy.deepcopy(original.cells[1]),
        code(
            """
            %pip install -q "google-adk[extensions]>=1.26.0" "arize-phoenix-otel>=0.16.0" \\
                openinference-instrumentation-google-adk openinference-instrumentation-openai \\
                openai python-dotenv nbformat
            """
        ),
        markdown(
            """
            ### 2. Create your local `.env`

            From the repository root, copy the safe template once:

            ```bash
            cp .env.example .env
            ```

            Fill in `OPENROUTER_API_KEY` and `PHOENIX_API_KEY`. The endpoint and project already default to this study-group demo. The repository ignores `.env`; never commit it or paste credentials into notebook cells.
            """
        ),
        markdown(
            """
            ### 3. Load the environment and enable Phoenix tracing

            This cell reads `.env`, validates required values without printing them, and initializes one tracer provider plus the OpenAI and Google ADK instrumentors. Rerunning the cell in the same kernel reuses the existing provider instead of double-instrumenting calls.
            """
        ),
        code(
            """
            import os

            from dotenv import load_dotenv
            from openinference.instrumentation.google_adk import GoogleADKInstrumentor
            from openinference.instrumentation.openai import OpenAIInstrumentor
            from opentelemetry import trace
            from phoenix.otel import register

            load_dotenv()

            OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
            PHOENIX_API_KEY = os.getenv("PHOENIX_API_KEY", "").strip()
            PHOENIX_COLLECTOR_ENDPOINT = os.getenv(
                "PHOENIX_COLLECTOR_ENDPOINT",
                "https://app.phoenix.arize.com/s/adk-demo-search",
            ).strip()
            PHOENIX_PROJECT_NAME = os.getenv("PHOENIX_PROJECT_NAME", "npatta01").strip()
            OPENROUTER_MODEL = os.getenv(
                "OPENROUTER_MODEL", "openai/gpt-4.1-mini"
            ).strip()

            required_values = {
                "OPENROUTER_API_KEY": OPENROUTER_API_KEY,
                "PHOENIX_API_KEY": PHOENIX_API_KEY,
            }
            missing = [name for name, value in required_values.items() if not value]
            if missing:
                raise ValueError(
                    "Copy .env.example to .env, fill the missing values, and rerun "
                    "this cell: " + ", ".join(missing)
                )

            # Phoenix's exporter reads these standard environment variables.
            os.environ["PHOENIX_API_KEY"] = PHOENIX_API_KEY
            os.environ["PHOENIX_COLLECTOR_ENDPOINT"] = PHOENIX_COLLECTOR_ENDPOINT

            if "_PHOENIX_TRACER_PROVIDER" not in globals():
                _PHOENIX_TRACER_PROVIDER = register(
                    project_name=PHOENIX_PROJECT_NAME,
                    endpoint=PHOENIX_COLLECTOR_ENDPOINT,
                    batch=True,
                )
                OpenAIInstrumentor().instrument(
                    tracer_provider=_PHOENIX_TRACER_PROVIDER
                )
                GoogleADKInstrumentor().instrument(
                    tracer_provider=_PHOENIX_TRACER_PROVIDER
                )

            tracer_provider = _PHOENIX_TRACER_PROVIDER
            tracer = trace.get_tracer("adk-fundamentals-phoenix")

            print(
                "Environment loaded. Phoenix tracing enabled for "
                f"project={PHOENIX_PROJECT_NAME!r}, model={OPENROUTER_MODEL!r}"
            )
            """
        ),
        copy.deepcopy(original.cells[6]),
        code(
            """
            from openai import OpenAI

            openrouter = OpenAI(
                api_key=OPENROUTER_API_KEY,
                base_url="https://openrouter.ai/api/v1",
            )

            SYSTEM_INSTRUCTION = (
                "Answer concisely using only facts in the messages you receive. "
                "If an earlier preference is not included, say you do not know it. "
                "Never guess a product price."
            )


            def ask_llm(messages: list[dict], trace_name: str) -> str:
                with tracer.start_as_current_span(trace_name):
                    response = openrouter.chat.completions.create(
                        model=OPENROUTER_MODEL,
                        messages=[
                            {"role": "system", "content": SYSTEM_INSTRUCTION},
                            *messages,
                        ],
                    )
                    return response.choices[0].message.content
            """
        ),
        code(
            """
            preference_messages = [
                {"role": "user", "content": "I like almond milk."}
            ]
            preference_answer = ask_llm(
                preference_messages,
                "01 — State preference",
            )

            print(preference_answer)
            """
        ),
        copy.deepcopy(original.cells[9]),
        code(
            """
            independent_messages = [
                {
                    "role": "user",
                    "content": "What is my favorite milk, and how much does it cost?",
                }
            ]
            independent_answer = ask_llm(
                independent_messages,
                "02 — Stateless question",
            )

            print(independent_answer)
            """
        ),
        copy.deepcopy(original.cells[11]),
        copy.deepcopy(original.cells[12]),
        code(
            """
            bridge_messages = preference_messages + [
                {"role": "assistant", "content": preference_answer},
                {
                    "role": "user",
                    "content": "What is my favorite milk, and how much does it cost?",
                },
            ]
            bridge_answer = ask_llm(
                bridge_messages,
                "03 — Resend history",
            )

            print(bridge_answer)
            """
        ),
        copy.deepcopy(original.cells[14]),
        copy.deepcopy(original.cells[15]),
        copy.deepcopy(original.cells[16]),
        copy.deepcopy(original.cells[17]),
        copy.deepcopy(original.cells[18]),
        copy.deepcopy(original.cells[19]),
        copy.deepcopy(original.cells[20]),
        markdown(
            """
            ## Checks

            Flush buffered telemetry before opening Phoenix. This ensures the latest spans have left the notebook process.
            """
        ),
        code(
            """
            flush_ok = tracer_provider.force_flush()
            if not flush_ok:
                raise RuntimeError("Phoenix telemetry did not flush before the timeout.")
            print(f"Traces flushed to Phoenix project {PHOENIX_PROJECT_NAME!r}.")
            """
        ),
        markdown(
            """
            Open the configured Phoenix project and inspect these traces:

            | Example | What to inspect |
            | --- | --- |
            | `01 — State preference` | The request includes almond milk |
            | `02 — Stateless question` | The request contains no earlier preference |
            | `03 — Resend history` | The application resends the earlier messages |
            | First ADK turn | The preference enters `shopping-session` |
            | Second ADK turn | Model → `search_items` → model trajectory |

            ### Read the traces

            Capture three Phoenix views for the study-group walkthrough:

            1. **Stateless request:** show that `02 — Stateless question` contains only the new question.
            2. **Model → tool → model:** show the second ADK turn selecting `search_items`, receiving the catalog row, and generating the grounded answer.
            3. **Function call and tool schema:** show the model-generated arguments separately from the function definition ADK derived from the Python signature and docstring.

            Questions:

            1. Which request first contains enough context to identify almond milk?
            2. Why can the bridge call identify the preference but not verify a price?
            3. In the final agent trace, which information came from the session and which came from the tool?
            """
        ),
        markdown(
            """
            ## Next Steps

            Try these small exercises:

            1. Search for `cereal` or `apples` to confirm the tool is not milk-specific.
            2. Ask the price question with a new session ID. What context disappears?
            3. Add one synthetic catalog item, then ask the agent about it.
            4. Compare this notebook's Phoenix span tree with the original Langfuse companion.

            Primary references:

            - [Google ADK documentation](https://google.github.io/adk-docs/)
            - [OpenRouter API](https://openrouter.ai/docs/api/reference/overview)
            - [OpenRouter tool calling](https://openrouter.ai/docs/guides/features/tool-calling)
            - [Phoenix tracing documentation](https://arize.com/docs/phoenix/tracing/how-to-tracing/setup-tracing)
            - [Phoenix authentication](https://arize.com/docs/phoenix/learn/authentication)
            """
        ),
    ]

    notebook = nbformat.v4.new_notebook(
        cells=cells,
        metadata=copy.deepcopy(original.metadata),
    )
    for cell in notebook.cells:
        if cell.cell_type == "code":
            cell.execution_count = None
            cell.outputs = []
    return notebook


def main() -> None:
    notebook = build_notebook()
    nbformat.validate(notebook)
    nbformat.write(notebook, OUTPUT)
    print(f"Wrote {OUTPUT.relative_to(ROOT)} with {len(notebook.cells)} cells")


if __name__ == "__main__":
    main()
