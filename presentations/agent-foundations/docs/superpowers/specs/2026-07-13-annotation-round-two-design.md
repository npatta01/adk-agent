# Annotation Round Two — Design Specification

## Goal

Revise the editable HTML deck from 40 slides to at least 42 slides so beginner audiences can read the examples comfortably, understand the boundary between prompts, turns, tools, and frameworks, and compare single-agent work with sub-agent delegation. Additional slides are allowed whenever separating concepts materially improves accessibility or pacing.

## Approved Direction

Use a targeted expansion as the baseline: add one chapter divider for **Tools & Tool Calling** and one teaching slide comparing a single agent with a parent-plus-specialist design. Preserve all 32 supplied source slides, the three existing bridge slides, and every existing lesson. Add further bridge or example slides when a single slide would otherwise require small text, dense code, or two competing teaching ideas.

The resulting deck contains:

- 32 supplied source slides
- 6 chapter dividers
- 3 existing beginner bridge slides
- 1 new sub-agent comparison slide
- 42 slides minimum; the final count may increase for accessibility

## Chapter Structure

1. Foundations
2. Prompt & Context
3. Tools & Tool Calling
4. Agent Patterns
5. Google ADK
6. Build & Finish

The table of contents and chapter rail show all six section names. Horizontal navigation moves between the six dividers; vertical navigation remains bounded within each section.

## Slide Revisions

### Chatbot versus agent

Replace the generic “Text answer only” label with a realistic sample response: the chatbot explains that it cannot verify live inventory or change the cart and suggests checking likely stores. Retain one shopping scenario. Increase the size and spacing of the agent’s three actions: live search, price comparison, and `add_to_cart()`.

### Prompt anatomy

Increase the size of the four message rows and their labels. Add a clear visual heading stating that the framework assembles these messages into **one model request**. The rows represent message types inside the request; they do not represent four sequential turns.

### Context across turns

Expand the earlier-turn row into two explicit items:

- Previous user query: “Find me organic milk under $4.”
- Previous tool result: live product names and prices

The current turn remains visually distinct so the slide shows how old messages and new input coexist in the context window.

### Tools as a separate chapter

Rename the existing second chapter to **Prompt & Context** and end it after the context-engineering slide. Insert a new **Tools & Tool Calling** divider immediately before the existing “What is a tool?” slide. Move tool definition, model-visible schema, and protocol into this chapter.

### Tool protocol boundary

Replace the three similarly weighted code panels with an actor-led flow:

1. LLM outputs a structured tool request.
2. Framework receives the request and executes the registered Python function.
3. Framework appends the tool result; the LLM reads it on the next model request.

Use the existing Lucide icon library for the model, framework, function, and return path. Include a prominent statement: **The LLM never runs the tool code.**

### ReAct trace

Increase storyboard text, inline-code, and step-label sizes while preserving the six-step 2×3 grid and color coding. Reduce unused padding before shrinking content.

### Sub-agent comparison

Keep the existing sub-agent boundary slide. Add a new slide immediately after it with two side-by-side flows:

- **Without a sub-agent:** one agent owns the prompt, context, web tools, reasoning loop, and final response.
- **With a sub-agent:** the parent delegates a bounded research task to a specialist with its own prompt, context, tools, and loop; only a summarized result returns.

The comparison must explain when delegation is worthwhile: isolated expertise, independent context, or a reusable specialist workflow.

### Code readability

Increase code typography on the sub-agent wiring slide, the framework comparison slide, and other specifically annotated code panels. Prefer using available vertical space and simpler adjacent copy before reducing code size.

### Callback sequencing

Remove `before_model_callback` and `before_tool_callback` from the early `LlmAgent` definition slide. Keep callbacks introduced only in the dedicated Google ADK callback lesson and its examples. The earlier slide may mention that advanced lifecycle hooks are covered later, but it must not show callback configuration prematurely.

## Visual System

Preserve the current charcoal presentation canvas, cyan/lime/amber/violet chapter tones, system typography, Lucide icon family, square icon frames, semantic code highlighting, and editable React/CSS diagrams. Do not introduce bitmap teaching visuals, custom SVGs, emoji, or decorative assets.

All revised content must remain readable at the 1600×900 capture viewport and inside the 390×844 responsive shell. Regular teaching slides do not receive the chapter rail.

## Space and Accessibility Rules

- Use the full safe slide canvas horizontally and vertically; avoid leaving large empty regions beside or below undersized teaching content.
- Increase type, diagrams, code, and spacing to occupy available space before adding decorative elements.
- Never shrink important body copy or code merely to preserve a fixed slide count.
- If content still feels dense after using the canvas, split it into sequential slides with one primary teaching idea per slide.
- Keep body copy, code, labels, and icon captions comfortably readable from presentation distance, not merely legible on a desktop monitor.
- Preserve clear hierarchy and negative space; “use the available space” does not mean filling every gap.

## Interaction and Metadata

Metadata remains the source of truth for slide order, chapter boundaries, hashes, counters, overview cards, and navigation. Every new comparison, bridge, or example slide receives its own synthetic source identifier and content index. Browser verification addresses teaching slides by source identifiers rather than brittle display numbers or a hard-coded final count.

## Verification

Automated checks must prove:

- at least 42 unique slide entries, with the exact final count derived from metadata
- 32 `IMG_*` sources remain mapped exactly once
- 6 dividers precede their chapter start sources
- 3 existing bridge slides retain their prerequisite placement
- the new comparison slide follows the sub-agent explanation
- contents and rail show six chapters
- the prompt slide explicitly says one model request
- the context slide includes a previous query and previous tool result
- the tool protocol contains the no-code-execution statement and three actor stages
- early `LlmAgent` code contains no callback parameters
- annotated text and code meet increased typography floors
- horizontal and vertical navigation, hashes, overview, mobile bounds, and console state still pass

Render every metadata-defined slide and create a focused annotation contact sheet for full-view visual inspection.

## Out of Scope

- Rewriting unannotated lessons
- Adding another callback bridge slide
- Publishing or changing sharing permissions
- Replacing the established navigation model or visual language
