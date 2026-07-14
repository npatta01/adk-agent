# Beginner-Friendly Visual Storytelling Redesign

## Goal

Make the agent-building concepts understandable to a beginner without reducing technical accuracy. Replace dense walls of text with a consistent visual language, introduce difficult ideas gradually, and keep every diagram editable in HTML.

## Selected approach

Use a progressive visual rewrite with three short bridge slides. The deck grows from 37 to 40 slides:

1. `bridge-stateless` after `IMG_0293`: **One call at a time**
2. `bridge-context-growth` after `IMG_0300`: **Context grows with every turn**
3. `bridge-tool-schema` after `IMG_0302`: **The model sees a tool description**

All 32 supplied slides and five chapter dividers remain. The contents slide and chapter names do not change. Bridge slides are synthetic, clearly named in metadata, and stay within the appropriate chapter's vertical navigation range.

## Visual language

- Use `lucide-react` as the single icon family.
- Icons are functional teaching cues, not decoration. Each repeated concept keeps the same icon and color across slides.
- System message: `ShieldCheck`, amber.
- User message: `User`, cyan.
- Conversation history: `MessagesSquare`, neutral.
- Tool or tool result: `Wrench`, lime.
- Model or agent: `BrainCircuit` or `Bot`, cyan/lime according to role.
- Session or memory: `Database`, cyan.
- Cost: `CircleDollarSign`, amber.
- Speed: `Gauge`, coral.
- Attention: `Focus`, lime.
- Skill document: `FileText`, lime.
- Sub-agent: `Bot`, violet with a visible separate-boundary container.
- Flow arrows use Lucide arrow icons; no text-symbol arrows, hand-built SVG, bitmap illustration, or decorative icon set is introduced.

Icons sit in square frames with the existing thin rules, charcoal surfaces, and chapter colors. Labels stay short and carry the meaning if an icon is unfamiliar. All diagrams remain editable React and CSS.

## Beginner pacing and slide treatments

### Foundations

#### New bridge after `IMG_0293` — One call at a time

Show two separate LLM calls side by side. Call 1 receives a user message and returns an answer. Call 2 starts empty until the application resends prior messages. The visual introduces statelessness before any consequences or framework vocabulary.

#### `IMG_0294` — The stateless constraint

Retitle the teaching emphasis to **If it is not sent, the model cannot know it**. Replace the four equal question blocks with one carried-context flow and two consequences only:

- conversation history must be resent;
- tool results must be appended before the next call.

Remove skills, token cost, and context-window optimization from this slide. Those concepts appear later.

#### `IMG_0296` — What is an agent

Replace the code-heavy split with one large editable architecture visual:

- `BrainCircuit`: LLM decides;
- `Wrench`: tools provide real capabilities;
- `RefreshCw`: loop repeats until done;
- `Database`: session carries useful history.

Keep one line of code-sized text only: `Agent = LLM + Tools + Loop`. Use one shopping example below the diagram.

#### `IMG_0297` — Chatbot vs Agent

Use one scenario: “Find organic milk under $4, then add the cheapest.” Show two side-by-side paths:

- Chatbot: suggests where to look, but cannot verify price or act.
- Agent: searches live products, compares prices, and calls `add_to_cart()`.

Remove the other two table rows. Keep the architectural takeaway as one sentence.

### Prompt, Context & Tools

#### `IMG_0298` — What goes into a prompt

Replace the four plain panels and large JSON block with a vertical context stack. Each message type gets its established icon, color, role label, and one short example. A bracket labels the complete stack **One model request**.

#### `IMG_0300` — The context window

Replace the single trace with two columns:

- Turn 1: system + user + tool result;
- Turn 2: the Turn 1 context carried forward, then the new user message.

Use repeated color/icon tokens so the viewer can see what was copied and what was added. The conclusion sits below: **The model remembers only because the application sends the earlier messages again.**

#### New bridge after `IMG_0300` — Context grows with every turn

Show three progressively taller context stacks labeled Early, Growing, and Long-running. Add one simple relationship: more messages → more input tokens. This prepares the viewer for cost, speed, and attention concerns without introducing solutions yet.

#### `IMG_0301` — Why context size matters

Use three large icon-led zones for cost, speed, and attention. Each gets one plain-language sentence and one practical implication. End with a small preview strip: **Later: compaction summarizes old history; on-demand skills load detail only when needed.** Do not explain skills here.

#### `IMG_0302` — What is a tool

Teach only the application side: a tool is a real typed function the framework can execute. Show the Python function prominently beside a `Wrench` capability card. Keep the docstring-interface takeaway. Remove the tool schema from this slide.

#### New bridge after `IMG_0302` — The model sees a tool description

Show function → generated schema as a two-part visual. The left side is the real Python function signature; the right side is the concise name, description, and parameters shown to the model. State clearly: **The model sees the description, not the function body.**

#### `IMG_0303` — How tool calling works

Keep this as the separate request/execution protocol: model emits a structured request, framework executes the function, result is appended. The bridge slide explains the schema; this slide explains runtime behavior.

### Agent Patterns

#### `IMG_0304` — The ReAct loop

Replace the three panels with a large three-node cycle:

- `BrainCircuit` Reason;
- `Wrench` Act;
- `Eye` Observe.

Connect nodes with Lucide directional arrows and place `RefreshCw` in the center. The only supporting sentence is: **Repeat until the agent can answer or complete the action.**

#### `IMG_0305` — A real ReAct trace

Replace the monolithic code block with a color-coded storyboard:

1. Reason — identify the need to search.
2. Act — call `search_for_products()`.
3. Observe — highlight the cheapest returned item.
4. Reason — decide the user's instruction permits the cart action.
5. Act — call `add_to_cart()`.
6. Complete — return the result.

Reason, action, observation, and completion use consistent colors and stepped indentation. Only actual function calls use monospace styling.

#### `IMG_0306` — What is a skill

Show one agent with a shelf of available capability documents. Recipe, order care, returns, and product search are visible but inactive. For the request “Make pasta for four,” only the Recipe skill lights up and moves into the active context stack. Supporting copy explains that the same agent gains relevant instructions only for this turn.

#### `IMG_0308` — What is a sub-agent

Show Parent Agent → `AgentTool` call → separate Web Specialist boundary → search tools → concise result returned to the parent. The violet specialist container visually communicates a separate LLM loop. Keep three short facts: own prompt/tools, extra model invocation, isolated context.

## Information density rules

- One primary teaching idea per slide.
- One worked example per comparison or process slide.
- Maximum six storyboard steps.
- Maximum three explanatory zones unless the slide is an explicit sequence.
- Supporting prose is one or two sentences per zone.
- Code remains only where the code itself is the teaching object.
- Advanced terms appear only after their prerequisite concept; previews are labeled as previews.

## Interaction and accessibility

- Existing horizontal/vertical navigation, compass, overview, hashes, swipe, keyboard controls, capture mode, and print remain unchanged except for the total count of 40.
- Every icon has adjacent visible text; icons are `aria-hidden` when the text already names the concept.
- Diagrams use DOM reading order that matches the visual sequence.
- Color never carries meaning by itself; every step includes a text label.
- Compact viewports keep diagrams inside the stage without changing the deck's interactive navigation shell.

## Acceptance criteria

- The deck contains 40 slides: 32 supplied images, five chapter dividers, and three documented bridge slides.
- All eleven annotated slides receive the approved treatment.
- `lucide-react` is the only new visual dependency.
- No supplied slide is removed, and the five chapter names remain unchanged.
- `IMG_0297` contains one scenario, not three examples.
- `IMG_0300` visibly separates Turn 1 and Turn 2.
- `IMG_0301` previews compaction and skills without explaining skills prematurely.
- `IMG_0302` contains the real function but not the generated schema.
- `bridge-tool-schema` contains the schema explanation; `IMG_0303` contains runtime tool calling.
- ReAct, skills, and sub-agent slides use editable icon-led diagrams instead of monolithic text blocks.
- Browser checks cover 40-slide metadata, bridge placement, navigation boundaries, compass behavior, overview count, mobile bounds, capture hiding, and zero console errors.
- Visual QA captures every redesigned slide at 1600 × 900 and confirms no P0, P1, or P2 issue remains.
