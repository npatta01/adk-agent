# Part 0 — slide text outline

**Status:** five-frame Part 0 preview with four LLM/context teaching slides followed by an LLM-only notebook handoff. The user explicitly moved the former agent overview and detailed tool exchange (slides 6 and 7) to Part 1. Their preserved source is in `../../part0/transfers/`. Visual review and actual notebook implementation remain separate.

**Role:** establish direct LLM calls, system/user input, retained conversation history, separate input/output tokens and trace inspection. Part 1 introduces the agent loop and the first ADK agent with ordinary function tools. The separate no-tool ADK exercise is omitted from Part 0.

**Audience:** knows basic Python and how to call an LLM. Participants run complete supplied notebook cells and inspect outputs; no live coding is expected.

**Notebook allocation:** Notebook 0 is environment validation. The first teaching notebook is LLM-only; the next notebook introduces the agent with function tools. Final attendee filenames and runnable cells belong to the notebook owner. Current sources are evidence references, not ready notebook links. Follow the parent’s `NOTEBOOK-ALLOCATION.md` contract.

## Timing proposal — presenter/preparation only

The slide targets total 2:15. Each diagram is followed by its Python example. Keep a provisional four minutes for the LLM-only activity, for 6:15 within this section. Removing the transferred 0:30 and 1:15 frames changes the section allocation; the parent owns overall reconciliation with Part 1 and the 90-minute workshop. All targets need rehearsal.

| Slide or activity | Target |
| --- | ---: |
| 0.1 — Turn 1 — One LLM call | 0:45 |
| 0.2 — Turn 1 in Python | 0:30 |
| 0.3 — Turn 2: send the history again | 0:25 |
| 0.4 — Turn 2 in Python | 0:35 |
| **Concept slides** | **2:15** |
| Notebook — make a direct LLM call | 1:00 |
| Notebook — send a follow-up with history | 1:00 |
| Notebook — inspect input/output tokens and traces | 2:00 |
| **Notebook activity** | **4:00** |
| **Part 0 including activity** | **6:15** |

Introduce token meaning on the slides and inspect reported per-call usage in the notebook after capture is prepared. Tracing begins with the first LLM run and continues through the later agent runs. Keep timing and preparation details in Notes, not audience copy.

## 0.1 — Turn 1 — One LLM call

### On-slide title

Turn 1 — One LLM call

### Exact visible wording and example

“We send instructions and a question. The model generates an answer.”

**Input context · 20 tokens** → **LLM** → **Output · 30 tokens**

**System instructions** (how the assistant should behave)

“You are a helpful ecommerce assistant.”

**User message** (the current question)

“What does 4K mean?”

Assistant: “For TVs, 4K typically means 3840 × 2160 pixels.”

“Our program keeps the user message and assistant response as conversation history.”

“Tokens are pieces of text, often words or parts of words.”

**Example token counts**

### Visual cue

Use one static input → model → output diagram, with both input roles explained on the left and the answer on the right. Keep input blue, output warm, and retained-history wording purple. Place the token definition beside the example-count label below the diagram. Show only the first turn. No video, GIF, playback controls, reveals or animation.

### Presenter cue

“The system instructions guide the assistant and the user message supplies the question. Both are input. The answer is output. Our program keeps the exchange for the next call. Here are those same inputs in Python.”

### Source/evidence note

These are round teaching counts requested by the user, not measured usage or exact tokenization. The 20 input tokens include instructions and the question; 30 output tokens represent the answer. The answer is illustrative, not a captured model response. This is one user turn with one model call. The plain-call interface is stateless: continuity is managed by our program. The direct LiteLLM response reports `usage.prompt_tokens` and `usage.completion_tokens`. See the [LiteLLM response format](https://docs.litellm.ai/docs/completion/output).

## 0.2 — Turn 1 in Python

### On-slide title

Turn 1 in Python

### Exact visible code

~~~python
from litellm import completion

messages = [
    {"role": "system", "content": "You are a helpful ecommerce assistant."},
    {"role": "user", "content": "What does 4K mean?"},
]
response = completion(
    model=workshop.model.model,
    messages=messages,
)
print(response.choices[0].message.content)
~~~

### Exact visible output

“For TVs, 4K typically means 3840 × 2160 pixels.”


### Visual cue

Give the highlighted code the main slide area, with the response beneath it. Emphasize `messages` as the input and `response.choices[0].message.content` as the returned text. Do not repeat the full diagram beside the code.

### Presenter cue

“Point to the system and user messages, then the returned text. Setup supplies the model. Keep track of `messages` and the returned answer. Both come back when we send the follow-up.”

### Source/evidence note

This candidate uses LiteLLM with the OpenRouter model already supplied by `setup_workshop`, via `workshop.model.model`. It follows the current `workshop/models.py` and `workshop/runtime.py` setup rather than the legacy product notebook's direct-Gemini configuration. The call shape follows [LiteLLM's OpenRouter documentation](https://docs.litellm.ai/docs/providers/openrouter). The snippet has not been run against a live model; the response text is illustrative. No notebook changes, provider configuration or credential access are part of this review.

## 0.3 — Turn 2: send the history again

### On-slide title

Turn 2: send the history again

### Exact visible wording and example

“A model call does not automatically remember earlier calls.”

**Input · 60 tokens** → **LLM**

System instructions: “You are a helpful ecommerce assistant.”

**Conversation history · Turn 1**

- User: “What does 4K mean?”
- Assistant: “For TVs, 4K typically means 3840 × 2160 pixels.”

**New user message · Turn 2**

“How does that compare with 1080p?”

“20 earlier input + 30 earlier output + 10 follow-up = 60 input tokens.”

“Here, state is the conversation history our program keeps between calls.”

**Example token counts**

### Visual cue

Show a newly assembled input packet: the same system instructions, the two retained messages from turn 1, and the new follow-up. Group the retained exchange under Conversation history and distinguish the new message with its own label and tint. Connect the full packet to the labelled LLM block. Place the token arithmetic and concrete state definition beneath it. Do not show a second response or an output count. This is a complete static frame with all text selectable; no animation or media controls.

### Presenter cue

“The model sees the earlier exchange because our program sends it again. Earlier output now counts as input. Here, history is our concrete example of state: information our program keeps between calls.”

### Source/evidence note

The diagram describes the stateless model-call interface used for the plain LiteLLM example. Conversation persistence belongs to the surrounding application or service; the model does not independently remember a prior API call. System instructions still belong to this request. The round counts are examples, not measurements: 20 prior input (including instructions) + 30 prior output + 10 new-message tokens = 60 next-input tokens. No second response is shown or claimed. Real requests also have provider-specific formatting/tokenization; this deliberately simplified arithmetic teaches the direction of token accounting rather than exact billing. Later calls may include selected history rather than the full transcript. ADK conversation history and named `session.state` remain distinct. No follow-up request or usage capture was run to prepare this slide.

## 0.4 — Turn 2 in Python

### On-slide title

Turn 2 in Python

### Exact visible code

~~~python
first_answer = response.choices[0].message.content or ""
turn2_messages = [
    {"role": "system", "content": "You are a helpful ecommerce assistant."},
    {"role": "user", "content": "What does 4K mean?"},
    {"role": "assistant", "content": first_answer},
    {"role": "user", "content": "How does that compare with 1080p?"},
]
turn2_response = completion(
    model=workshop.model.model,
    messages=turn2_messages,
)
print(turn2_response.choices[0].message.content)
~~~

### Exact visible example reply

“For TVs, 4K typically means 3840 × 2160 pixels.”

### Visual cue

Use the same code layout as Turn 1. Show each message as one role/content entry in the list. Put the example value of `first_answer` below the code.

### Presenter cue

“Read the four entries in order. The first two repeat the system instructions and original question. The assistant entry takes its content from the first response. The last user entry asks the follow-up. That whole list goes into the second call. In Notebook 1, try the follow-up with and without the earlier exchange.”

### Source/evidence note

Run this example after the Turn 1 snippet. It spells out the same four message roles Notebook 1 sends and uses the actual text returned by the first call. The first question and assistant reply form the conversation history. The reply below the code is the example from the preceding diagrams.

## Notebook handoff — LLM calls and traces

### On-slide title

Notebook 1: 01_llm_calls.ipynb

### Exact visible wording

“Run the supplied cells in order.”

**1 · Make an LLM call**

Instruction: “You are a helpful ecommerce assistant.”

Question: “What does 4K mean?”

**2 · Send a follow-up with history**

“Send the earlier conversation with your new question.”

Follow-up: “How does that compare with 1080p?”

**3 · Inspect tokens and traces**

“Find each call’s input, response, and input/output token counts.”

**Next**

“Build an agent with Python function tools in Part 1.”

### Visible code/output treatment

The two Python slides show the initial call and the follow-up that includes the earlier exchange. The notebook supplies complete cells to try the follow-up with and without history. Inspect the actual response and provider-reported usage; the history slides’ round numbers are teaching examples, not expected notebook output. No agent construction, tool call, function registration or ADK baseline is part of this activity. No attendee notebook link appears until verified.

### Visual cue

Three short activity steps: first call, follow-up with retained history, then token/trace inspection. Keep the same instruction, question and follow-up used by the teaching slides. Use the bot/conversation activity visual and trace-inspection icons; do not repeat the cover shopping scene. The final Next line points to Part 1. No agent-versus-plain-call comparison and no live coding.

### Presenter cue

“Run the first supplied call, then send the follow-up with its earlier exchange. Open both model-call traces. Notice which messages the program sent again and how the first response becomes part of the second input. Inspect the separate input and output usage. Part 1 then introduces the agent and function tools.”

### Source/evidence and notebook preparation notes

- This slide is a notebook activity plan, not notebook implementation or execution evidence. The final attendee filename/link and runnable captures remain with the notebook owner. No notebook, runtime, service or infrastructure is changed by this preview.
- Follow `../NOTEBOOK-ALLOCATION.md`: this first teaching activity uses direct LLM calls only. The agent loop and the first ADK agent with ordinary function tools belong to Part 1. The former slides `part0-agent` and `part0-loop` are preserved in `../../part0/transfers/` for that owner/integrator.
- Use the selected shared OpenRouter setup without adding provider configuration to the slide. The direct LiteLLM call uses the configured `workshop.model.model`. Keep the same system instruction for the follow-up and retain the actual first user message and model response before appending the new question. Do not substitute the illustrative slide response for an executed notebook output.
- Configure and verify direct-call tracing before the first LLM run. Each trace should reveal the actual supplied input, generated output and separate input/output usage. The notebook owner must verify the direct LiteLLM capture arrangement and its compatibility with later ADK tracing, avoiding duplicated nested spans. No capture is claimed ready by this slide.
- For the plain LiteLLM response, inspect `response.usage.prompt_tokens`, `response.usage.completion_tokens` and `response.usage.total_tokens`; verify that the selected provider reports them and maps them into the chosen trace. See [LiteLLM response format](https://docs.litellm.ai/docs/completion/output). Do not infer counts from characters, require the round teaching examples to match, or fill absent usage with zero.
- Compare the second input with the retained first exchange. The program chooses which history to resend; the model-call interface does not independently remember earlier calls. This is ordinary conversation history, separate from later agent-specific named state or durable shopper preferences.
- Attendees run complete supplied cells in order; no live coding or credential access is part of this lesson. Preserve tracing through all subsequent notebooks.

## Current review and handoff boundaries

- The active five-frame sequence is LLM-only. The two transferred agent/tool frames retain their original IDs and editable source under `../../part0/transfers/`; their Part 1 order and remaining review stay with that section’s owner and the parent.
- Preserve the two static turn slides, explicit example-count labels, ecommerce instruction, labelled model block, selectable highlighted code, approved artwork on the activity handoff, appearance controls and Notes.
- Keep model-call examples and round usage numbers distinct from captured notebook results. The notebook’s implementation, trace capture, actual usage and final entry point still require preparation/validation.
- The parent owns shared records, full-deck integration, overall timing and notebook allocation. The five-frame sequence is used in both the standalone and combined deck previews.
