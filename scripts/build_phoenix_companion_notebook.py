from __future__ import annotations

import base64
import copy
import textwrap
from pathlib import Path

import nbformat


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "notebooks" / "01_adk_fundamentals.ipynb"
OUTPUT = ROOT / "notebooks" / "01_adk_fundamentals_phoenix.ipynb"
ASSET_DIR = ROOT / "notebooks" / "assets" / "phoenix"


def markdown(source: str) -> nbformat.NotebookNode:
    return nbformat.v4.new_markdown_cell(textwrap.dedent(source).strip())


def markdown_with_png_attachments(
    source: str,
    filenames: tuple[str, ...],
) -> nbformat.NotebookNode:
    cell = markdown(source)
    cell.attachments = {
        filename: {
            "image/png": base64.b64encode(
                (ASSET_DIR / filename).read_bytes()
            ).decode("ascii")
        }
        for filename in filenames
    }
    return cell


def code(source: str) -> nbformat.NotebookNode:
    return nbformat.v4.new_code_cell(textwrap.dedent(source).strip())


def build_notebook() -> nbformat.NotebookNode:
    original = nbformat.read(SOURCE, as_version=4)

    cells = [
        markdown(
            """
            # From a Stateless LLM to a Grounded ADK Agent — Phoenix Companion

            This notebook follows the same shopping story as the original ADK fundamentals notebook, but sends OpenTelemetry traces to **Arize Phoenix**. All inference uses Google's native Gemini API with the cost-efficient stable **Gemini 2.5 Flash-Lite** model.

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
                openinference-instrumentation-google-adk \\
                openinference-instrumentation-google-genai google-genai python-dotenv nbformat
            """
        ),
        markdown(
            """
            ### 2. Create your local `.env`

            From the repository root, copy the safe template once:

            ```bash
            cp .env.example .env
            ```

            Fill in `GOOGLE_API_KEY` and `PHOENIX_API_KEY`. The Gemini model, Phoenix endpoint, and project already default to this study-group demo. The repository ignores `.env`; never commit it or paste credentials into notebook cells.
            """
        ),
        markdown(
            """
            ### 3. Load the environment and enable Phoenix tracing

            This cell reads `.env`, validates required values without printing them, and initializes one tracer provider plus the Google GenAI and Google ADK instrumentors. Rerunning the cell in the same kernel reuses the existing provider instead of double-instrumenting calls.
            """
        ),
        code(
            """
            import os

            from dotenv import load_dotenv
            from openinference.instrumentation.google_adk import GoogleADKInstrumentor
            from openinference.instrumentation.google_genai import GoogleGenAIInstrumentor
            from opentelemetry import trace
            from phoenix.otel import register

            load_dotenv()

            GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
            PHOENIX_API_KEY = os.getenv("PHOENIX_API_KEY", "").strip()
            PHOENIX_COLLECTOR_ENDPOINT = os.getenv(
                "PHOENIX_COLLECTOR_ENDPOINT",
                "https://app.phoenix.arize.com/s/adk-demo-search",
            ).strip()
            PHOENIX_PROJECT_NAME = os.getenv("PHOENIX_PROJECT_NAME", "npatta01").strip()
            GOOGLE_MODEL = os.getenv("GOOGLE_MODEL", "gemini-2.5-flash-lite").strip()

            required_values = {
                "GOOGLE_API_KEY": GOOGLE_API_KEY,
                "PHOENIX_API_KEY": PHOENIX_API_KEY,
            }
            missing = [name for name, value in required_values.items() if not value]
            if missing:
                raise ValueError(
                    "Copy .env.example to .env, fill the missing values, and rerun "
                    "this cell: " + ", ".join(missing)
                )

            # Phoenix's exporter reads these standard environment variables.
            os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY
            os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "FALSE"
            os.environ["PHOENIX_API_KEY"] = PHOENIX_API_KEY
            os.environ["PHOENIX_COLLECTOR_ENDPOINT"] = PHOENIX_COLLECTOR_ENDPOINT

            if "_PHOENIX_TRACER_PROVIDER" not in globals():
                _PHOENIX_TRACER_PROVIDER = register(
                    project_name=PHOENIX_PROJECT_NAME,
                    batch=True,
                )
                GoogleGenAIInstrumentor().instrument(
                    tracer_provider=_PHOENIX_TRACER_PROVIDER
                )
                GoogleADKInstrumentor().instrument(
                    tracer_provider=_PHOENIX_TRACER_PROVIDER
                )

            tracer_provider = _PHOENIX_TRACER_PROVIDER
            tracer = trace.get_tracer("adk-fundamentals-phoenix")

            print(
                "Environment loaded. Phoenix tracing enabled for "
                f"project={PHOENIX_PROJECT_NAME!r}, model={GOOGLE_MODEL!r}"
            )
            """
        ),
        copy.deepcopy(original.cells[6]),
        code(
            """
            from google import genai
            from google.genai import types

            gemini = genai.Client(api_key=GOOGLE_API_KEY)

            SYSTEM_INSTRUCTION = (
                "Answer concisely using only facts in the messages you receive. "
                "If an earlier preference is not included, say you do not know it. "
                "Never guess a product price."
            )


            def as_gemini_content(message: dict) -> types.Content:
                role = "model" if message["role"] == "assistant" else "user"
                return types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=message["content"])],
                )


            def ask_llm(messages: list[dict], trace_name: str) -> str:
                with tracer.start_as_current_span(trace_name):
                    response = gemini.models.generate_content(
                        model=GOOGLE_MODEL,
                        contents=[as_gemini_content(message) for message in messages],
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_INSTRUCTION,
                            temperature=0,
                        ),
                    )
                    return response.text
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
        code(
            """
            from google.adk.agents import Agent
            from google.adk.runners import InMemoryRunner

            shopping_agent = Agent(
                name="shopping_assistant",
                model=GOOGLE_MODEL,
                instruction=(
                    "You are a concise shopping assistant. Use this session's conversation "
                    "to recall preferences. Acknowledge a preference without using a tool. "
                    "You MUST call search_items before stating any catalog price, and base "
                    "prices only on returned rows. If no row matches, say so."
                ),
                tools=[search_items],
            )
            agent_runner = InMemoryRunner(
                agent=shopping_agent,
                app_name="04_agent_with_catalog",
            )
            """
        ),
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
            """
        ),
        markdown_with_png_attachments(
            """
            ### 1. Stateless request

            The `02 — Stateless question` trace proves that the second call receives only its own system instruction and user question. The model therefore answers that it does not know the earlier preference or a catalog price.

            The overview shows the named parent span, its `GenerateContent` child, the Gemini 2.5 Flash-Lite input messages, and the grounded refusal to invent missing context:

            ![Phoenix overview of the stateless trace with its input and output messages](attachment:phoenix-stateless-overview.png)

            The raw LLM input contains the new user question and system instruction, but no message saying “I like almond milk”:

            ![Phoenix JSON view of the stateless Gemini request](attachment:phoenix-stateless-input.png)

            The raw response says the model does not know the preference or cost. Phoenix also records 47 prompt tokens, 11 candidate tokens, and 58 total tokens for this call:

            ![Phoenix JSON view of the stateless Gemini response and token usage](attachment:phoenix-stateless-output.png)
            """,
            (
                "phoenix-stateless-overview.png",
                "phoenix-stateless-input.png",
                "phoenix-stateless-output.png",
            ),
        ),
        markdown_with_png_attachments(
            """
            ### 2. Model → tool → model

            The second ADK turn starts with the complete session history: the user's preference, the agent's acknowledgment, and the new price question. The first model call does not invent a price. Instead, it emits `search_items(query="almond milk")`:

            ![Phoenix agent trace showing session history and the model requesting search_items](attachment:phoenix-agent-tool-call.png)

            After ADK executes the tool, the next model call receives the returned catalog row—including `price: 3.49`—and produces the grounded final answer, “Almond milk costs $3.49.” The trace tree on the left makes the sequence visible: model → tool → model.

            ![Phoenix agent trace showing the tool result followed by the grounded final answer](attachment:phoenix-agent-grounded-answer.png)
            """,
            (
                "phoenix-agent-tool-call.png",
                "phoenix-agent-grounded-answer.png",
            ),
        ),
        markdown_with_png_attachments(
            """
            ### 3. Function call and tool definition

            The selected `execute_tool search_items` span separates the model-proposed argument from the deterministic Python result:

            - **Input:** `query` is `"almond milk"`.
            - **Output:** the matching catalog row contains the item ID, name, description, and `$3.49` price.
            - **Tool contract:** Phoenix displays the `search_items` description derived from the Python docstring alongside the call parameters.

            ![Phoenix tool span showing search_items input, output, description, and parameters](attachment:phoenix-tool-execution-schema.png)
            """,
            ("phoenix-tool-execution-schema.png",),
        ),
        markdown(
            """
            ### Review questions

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
            - [Gemini API models](https://ai.google.dev/gemini-api/docs/models)
            - [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing)
            - [Phoenix tracing documentation](https://arize.com/docs/phoenix/tracing/how-to-tracing/setup-tracing)
            - [Phoenix authentication](https://arize.com/docs/phoenix/learn/authentication)
            """
        ),
    ]

    notebook = nbformat.v4.new_notebook(
        cells=cells,
        metadata=copy.deepcopy(original.metadata),
    )
    for index, cell in enumerate(notebook.cells):
        cell.id = f"phoenix-{index:02d}"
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
