"""Build the PyData Global attendee notebooks from readable cell sources.

Run from the repository root or this directory with a Python environment that
contains ``nbformat``. This command writes source notebooks.
The checked-in Notebook 1 also contains saved outputs from the Hub rehearsal.
"""

from __future__ import annotations

import argparse
from base64 import b64encode
from pathlib import Path

import nbformat as nbf


HERE = Path(__file__).resolve().parent


def md(text: str) -> nbf.NotebookNode:
    return nbf.v4.new_markdown_cell(text.strip())


def code(text: str) -> nbf.NotebookNode:
    return nbf.v4.new_code_cell(text.strip())


def notebook_01() -> nbf.NotebookNode:
    assets = HERE / "assets"
    initial_trace_image = assets / "01-phoenix-initial-request-messages-20261206.jpg"
    initial_usage_image = assets / "01-phoenix-initial-request-usage-20261206.jpg"
    trace_image = assets / "01-phoenix-follow-up-with-history-metadata-messages-20261206.jpg"
    cells = [
        md("""# Notebook 1 · Direct LLM calls and context

<img src="../part1/assets/fox-tv-request-v1.png" width="340" alt="A fox shopper asks a teal robot about a TV.">

A shopper asks, “What does 4K mean?” Then comes “How does that compare with 1080p?” Try the follow-up twice and see what the model has to go on.

Run the cells in order in the workshop Hub to get your own answers and trace links.

## What you’ll learn

- Send a system instruction and a question through LiteLLM.
- Carry a conversation forward by sending the earlier messages.
- Open a Phoenix trace to see what went into a call.

## Contents

1. [Load the workshop settings](#load-workshop)
2. [Send an initial request](#initial-request)
3. [Send a follow-up without history](#follow-up-without-history)
4. [Send a follow-up with history](#follow-up-with-history)
5. [Compare the two follow-ups](#compare-follow-ups)
6. [What we did](#what-we-did)"""),
        md("""<a id="load-workshop"></a>

## Load the workshop settings

Load the model and tracing settings you checked in Notebook 0. On the Hub, your Phoenix project has the same name as your workshop username."""),
        code(r'''
from pydata_course.live import load_workshop_settings

runtime, model_options = load_workshop_settings()
'''),
        md("""> **Takeaway**
>
> The setup cell shows which Phoenix project will receive your traces."""),
        md("""<a id="initial-request"></a>

## Send an initial request

Ask “What does 4K mean?” The system message tells the model to act as a shopping assistant. LiteLLM’s `completion()` sends both messages. The `with` block records the call in Phoenix."""),
        code(r'''
from litellm import completion
from pydata_course.live import show_direct_model_result, trace_litellm_call

system_message = {"role": "system", "content": "You are a helpful ecommerce assistant."}
first_messages = [
    system_message,
    {"role": "user", "content": "What does 4K mean?"},
]

with trace_litellm_call(runtime, first_messages, trace_name="pydata-01-llm-turn-1") as record:
    first_response = completion(
        model=runtime.model.model,
        messages=first_messages,
        **model_options,
    )
    first = record(first_response)

show_direct_model_result(first, "Open the initial request in Phoenix")
'''),
        md("""> **Takeaway**
>
> Open the trace under the answer. In **Input**, you can see the instruction and the question we sent."""),
        nbf.v4.new_markdown_cell(
            """### The initial request in Phoenix

In the December 6, 2026 Hub rehearsal, the first call used **25 input tokens** and **115 output tokens**. Phoenix estimated **$0.0002** for the call. [Open the rehearsal trace](https://phoenix.np-training.dev/redirects/traces/4d4e056ff9c666293647c5882008040b)

![Phoenix Messages view showing the system instruction, the question about 4K, and the model’s answer.](attachment:01-phoenix-initial-request-messages-20261206.jpg)

The **Tokens and cost** popover shows the input and output breakdown.

![Phoenix shows 25 input tokens, 115 output tokens, and an estimated total cost of $0.0002.](attachment:01-phoenix-initial-request-usage-20261206.jpg)""",
            attachments={
                image.name: {"image/jpeg": b64encode(image.read_bytes()).decode("ascii")}
                for image in (initial_trace_image, initial_usage_image)
            },
        ),
        md("""<a id="follow-up-without-history"></a>

## Send a follow-up without history

Now ask “How does that compare with 1080p?” Send just that question with the same system instruction."""),
        code(r'''
followup = {"role": "user", "content": "How does that compare with 1080p?"}
followup_messages = [system_message, followup]

with trace_litellm_call(
    runtime, followup_messages,
    trace_name="pydata-01-llm-turn-2-without-history",
) as record:
    response = completion(
        model=runtime.model.model,
        messages=followup_messages,
        **model_options,
    )
    without_history = record(response)

show_direct_model_result(without_history, "Open the follow-up without history in Phoenix")
'''),
        md("""> **Takeaway**
>
> The model has to make sense of “that” from this question alone. It might guess 4K or ask what you meant."""),
        md("""<a id="follow-up-with-history"></a>

## Send a follow-up with history

Start with the first request. Append the model’s reply and then the same follow-up. Send the full list again."""),
        code(r'''
first_answer = first_response.choices[0].message.content or ""
conversation = first_messages.copy()
conversation.append({"role": "assistant", "content": first_answer})
conversation.append(followup)

with trace_litellm_call(
    runtime, conversation,
    trace_name="pydata-01-llm-turn-2-with-history",
) as record:
    response = completion(
        model=runtime.model.model,
        messages=conversation,
        **model_options,
    )
    with_history = record(response)

show_direct_model_result(with_history, "Open the follow-up with history in Phoenix")
'''),
        md("""> **Takeaway**
>
> The earlier question and reply give the model the context for “that.”"""),
        md("""<a id="compare-follow-ups"></a>

## Compare the two follow-ups

Open both follow-up links in Phoenix. Under **Input**, choose **Messages** to see each message and its role. Both requests start with the same system message. Choose **Raw** to see the exact message list as JSON.

| Call | Messages after the system message |
| --- | --- |
| Follow-up without history | The follow-up question |
| Follow-up with history | The first question, the model’s reply, and the follow-up question |

Both answers might mention 4K. The traces show what each request actually included. If you see input token counts under the answers, compare them to see how many tokens the history adds.

> **Takeaway**
>
> Each model call starts fresh. Our code keeps the conversation and chooses which messages to send. That’s what *stateless* means here."""),
        nbf.v4.new_markdown_cell(
            """### A trace from a live run

This is the **Messages** view for the follow-up with history from the same Hub rehearsal. Look for the assistant’s earlier answer between the two user messages.

This call used **157 input tokens** and **241 output tokens**. Phoenix estimated **$0.0004** for the call. Open **Attributes** to see the model and why it stopped. [Open this trace in Phoenix](https://phoenix.np-training.dev/redirects/traces/89d7d222e82e51a284675842f7a47dfd)

![Phoenix Messages view showing the request settings, four input messages, and the assistant’s 4K and 1080p comparison.](attachment:01-phoenix-follow-up-with-history-metadata-messages-20261206.jpg)""",
            attachments={trace_image.name: {"image/jpeg": b64encode(trace_image.read_bytes()).decode("ascii")}},
        ),
        md("""<a id="what-we-did"></a>

## What we did

- We sent a question and a system instruction in a direct model call.
- We tried the same follow-up on its own and with the earlier exchange.
- We checked both requests in Phoenix to see what the model received.

Next, we’ll use an ADK agent with Python tools to search for and compare TVs."""),
    ]
    return nbf.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})


NOTEBOOKS = {
    "01_llm_calls.ipynb": notebook_01,
}


def build(notebook_name: str | None = None) -> None:
    filenames = NOTEBOOKS if notebook_name is None else (notebook_name,)
    for filename in filenames:
        path = HERE / filename
        notebook = NOTEBOOKS[filename]()
        notebook["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
        nbf.write(notebook, path)
        print(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--notebook", choices=NOTEBOOKS, help="Build only this notebook.")
    args = parser.parse_args()
    build(args.notebook)
