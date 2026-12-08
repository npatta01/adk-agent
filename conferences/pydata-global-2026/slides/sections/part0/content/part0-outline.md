# Part 0 — slide text outline

**Status:** six-frame Part 0 preview: five LLM/context teaching slides followed by an LLM-only notebook handoff. The user explicitly moved the former agent overview and detailed tool exchange (slides 6 and 7) to Part 1. Their preserved source is in `../../part0/transfers/`. Visual review and actual notebook implementation remain separate.

**Role:** establish direct LLM calls, system/user input, retained conversation history, separate input/output tokens and trace inspection. Part 1 introduces the agent loop and the first ADK agent with ordinary function tools. The separate no-tool ADK exercise is omitted from Part 0.

**Audience:** knows basic Python and how to call an LLM. Participants run complete supplied notebook cells and inspect outputs; no live coding is expected.

**Notebook allocation:** Notebook 0 is environment validation. The first teaching notebook is LLM-only; the next notebook introduces the agent with function tools. Final attendee filenames and runnable cells belong to the notebook owner. Current sources are evidence references, not ready notebook links. Follow the parent’s `NOTEBOOK-ALLOCATION.md` contract.

## Timing proposal — presenter/preparation only

The retained individual slide targets total 2:15. Keep a provisional four minutes for the LLM-only activity, for 6:15 within this section. Removing the transferred 0:30 and 1:15 frames changes the section allocation; the parent owns overall reconciliation with Part 1 and the 90-minute workshop. All targets need rehearsal.

| Slide or activity | Target |
| --- | ---: |
| 0.1 — One LLM call | 0:30 |
| 0.2 — What goes into a model call? | 0:30 |
| 0.3 — The same call in Python | 0:30 |
| 0.4a — Turn 1: the first exchange | 0:20 |
| 0.4b — Turn 2: send the history again | 0:25 |
| **Concept slides** | **2:15** |
| Notebook — make a direct LLM call | 1:00 |
| Notebook — send a follow-up with history | 1:00 |
| Notebook — inspect input/output tokens and traces | 2:00 |
| **Notebook activity** | **4:00** |
| **Part 0 including activity** | **6:15** |

Introduce token meaning on the slides and inspect reported per-call usage in the notebook after capture is prepared. Tracing begins with the first LLM run and continues through the later agent runs. Keep timing and preparation details in Notes, not audience copy.

## 0.1 — One LLM call

### On-slide title

One LLM call

### Exact visible wording and diagram labels

“We send a message. The model generates a response.”

**Input tokens** → **LLM** → **Output tokens**

“Tokens are pieces of text, often words or parts of words.”

Input label: “Context supplied for this call.”

Output label: “What the model generates.”

Input: “What does 4K mean?”

Response: “For TVs, 4K typically means 3840 × 2160 pixels.”


### Visual cue

One clear input → LLM → response diagram, using the TV-resolution question. Label its two directions as input and output tokens, using distinct highlights. Use a labelled model block rather than a brain icon. Exact tokenization is not shown here; the history slide uses explicitly requested example counts. Keep the request explanation and code on the following slides.

### Presenter cue

“Input is the context supplied for this call; output is what the model generates. Both are counted in tokens. First, look at what goes into our request.”

### Source/evidence note

The response is illustrative, not a captured model output. Tokenization is described without claiming a particular tokenizer's exact split. The direct LiteLLM response reports `usage.prompt_tokens` and `usage.completion_tokens`; see [response format](https://docs.litellm.ai/docs/completion/output). Provider usage details, reasoning tokens, caching, prices and measurement code remain preparation/supporting material. No numeric measurement has been captured for this example. This slide introduces no provider configuration or notebook activity.

## 0.2 — What goes into a model call?

### On-slide title

What goes into a model call?

### Exact visible wording and example

**System instructions — how the assistant should behave**

“You are a helpful ecommerce assistant.”

**User message — the current question**

“What does 4K mean?”

**Input context**

“The information supplied with this call.”

### Visual cue

Stack the system and user messages, bracket both as input context, and point to the LLM. Preserve this stack's reading order and exact text on the code slide. History and tools extend the same input mechanism later.

### Presenter cue

“The instructions guide the assistant's behavior; the user message supplies the current question. Both are part of the input. Here are those same messages in Python.”

### Source/evidence note

The short instruction is proposed teaching text, not an approved final shopping-agent prompt. It requests a style of explanation without implying access to a catalog. This request-component explanation stays brief; detailed agent instructions and ADK registration belong to Part 1. No request has been run to produce this example.

## 0.3 — The same call in Python

### On-slide title

The same call in Python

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

“Point to the system and user messages, then the returned text. Setup already supplies the model. Next, see how our program carries the conversation forward.”

### Source/evidence note

This candidate uses LiteLLM with the OpenRouter model already supplied by `setup_workshop`, via `workshop.model.model`. It follows the current `workshop/models.py` and `workshop/runtime.py` setup rather than the legacy product notebook's direct-Gemini configuration. The call shape follows [LiteLLM's OpenRouter documentation](https://docs.litellm.ai/docs/providers/openrouter). The snippet has not been run against a live model; the response text is illustrative. No notebook changes, provider configuration or credential access are part of this review.

## 0.4a — Turn 1: the first exchange

### On-slide title

Turn 1: the first exchange

### Exact visible wording and example

“We send instructions and a question. The model generates an answer.”

**Input · 20 tokens** → **LLM** → **Output · 30 tokens**

System instructions: “You are a helpful ecommerce assistant.”

User: “What does 4K mean?”

Assistant: “For TVs, 4K typically means 3840 × 2160 pixels.”

“Our program keeps the user message and assistant response as conversation history.”

**Example token counts**

### Visual cue

Use one static input → model → output diagram, with full instructions and question on the left and the answer on the right. Keep input blue, output warm, and retained-history wording purple. Show only the first turn. No video, GIF, playback controls, reveals or animation.

### Presenter cue

“Input includes the instructions and question. The longer answer can use more tokens. Our program keeps the exchange; the next slide shows what the next model call receives.”

### Source/evidence note

These are round teaching counts requested by the user, not measured usage or exact tokenization. The 20 input tokens include instructions and the question; 30 output tokens represent the answer. The answer is illustrative, not a captured model response. This is one user turn with one model call. The plain-call interface is stateless: continuity is managed by our program. The third browser review explicitly requests two static slides for turn 1 and turn 2; this supersedes both earlier animation approaches. Keep the original `part0-history` ID for this first frame and add `part0-history-turn2` for the second. The two frames share the original 45-second timing target (20 + 25 seconds).

## 0.4b — Turn 2: send the history again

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

The earlier Python slide supplies the direct-call example. The notebook supplies complete cells for the first call and a follow-up using retained user/assistant messages. Inspect the actual response and provider-reported usage; the history slides’ round numbers are teaching examples, not expected notebook output. No agent construction, tool call, function registration or ADK baseline is part of this activity. No attendee notebook link appears until verified.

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

- The active six-frame sequence is LLM-only. The two transferred agent/tool frames retain their original IDs and editable source under `../../part0/transfers/`; their Part 1 order and remaining review stay with that section’s owner and the parent.
- Preserve the two static turn slides, explicit example-count labels, ecommerce instruction, labelled model block, selectable highlighted code, approved artwork on the activity handoff, appearance controls and Notes.
- Keep model-call examples and round usage numbers distinct from captured notebook results. The notebook’s implementation, trace capture, actual usage and final entry point still require preparation/validation.
- The parent owns shared records, full-deck integration, overall timing and notebook allocation. This section update changes only the assigned outline/review and standalone Part 0 bundle.
