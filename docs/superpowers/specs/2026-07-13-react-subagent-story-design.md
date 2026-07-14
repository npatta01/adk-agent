# ReAct and Sub-Agent Story Redesign

## Goal

Replace the box-heavy ReAct trace with one compact continuous visual, and teach the need for sub-agents through a concrete problem before introducing the architecture.

## Final Scope

The deck increases from 42 to 43 slides. ReAct remains one slide. One new synthetic slide is inserted before the sub-agent definition to establish the problem. Existing supplied slides remain present and the current two-axis navigation model is preserved.

## ReAct Trace

The existing six-card 2×3 grid is removed. The trace becomes one continuous horizontal journey across the safe canvas:

1. Reason: live products are needed.
2. Request `search_for_products("organic milk", 4.00)`.
3. Observe the two returned prices.
4. Decide that $3.48 is the cheapest.
5. Request `add_to_cart("A1", 1)`.
6. Complete with the final user-facing confirmation.

Use a single visible path with numbered circular nodes, Lucide icons, short labels, and arrows. Alternate supporting copy above and below the path to avoid collisions. Emphasize the observation in the middle because the new result changes the next action. Do not place each step inside a card or panel.

The bottom takeaway states: **The result changes what the agent does next.**

## Sub-Agent Teaching Sequence

### Slide 1 — The problem comes first

Insert a new slide immediately before the current sub-agent definition.

Example request: **“Compare these two laptops using current independent benchmarks and recent reviews. Which is better for video editing?”**

The shopping agent already carries the two products, their prices, the cart, and the customer’s preferences. Answering the request well also requires searching several independent sources, reading benchmarks and detailed reviews, reconciling conflicting findings, preserving source links, and keeping temporary notes. Show these two kinds of work pulling the same agent in different directions.

Primary takeaway: **A bounded research task can clutter the parent’s context and distract from its main job.**

### Slide 2 — Introduce the sub-agent through the example

Retitle and rewrite the current definition slide around the same laptop-comparison request. Use one simple three-stage flow:

1. Parent sends a bounded research question.
2. Research specialist uses its own prompt, context, web tools, and loop to compare current benchmarks and reviews.
3. A concise cited comparison returns to the parent.

Replace the generic “web specialist” explanation with concrete inputs and outputs. Keep only the facts that explain the boundary: separate loop, isolated context, and one additional model invocation.

### Slide 3 — Make the benefit visible

Redesign the current comparison slide around **what stays out of the parent context**. Use two large context areas rather than five narrow boxes:

- Parent context: shopping history, customer request, and the returned summary.
- Specialist workspace: research instructions, search queries, source pages, and working notes.

Connect them with one labeled return path: **Only the useful summary comes back.**

The bottom outcomes are: cleaner parent context, reusable research workflow, and independent tool/model choices. These are short labels, not additional cards.

## Visual System

Reuse the existing charcoal canvas, typography, chapter colors, Lucide icons, semantic code pills, and React/CSS components. Keep every diagram editable. Do not add bitmap illustrations, custom SVGs, emoji, or decorative assets.

Use the safe canvas fully while preserving readable negative space. The ReAct trace must read left to right at presentation distance. The sub-agent slides must communicate through one story, not abstract architecture labels.

## Metadata and Navigation

Add synthetic source `bridge-subagent-problem` after `IMG_0307` and before `IMG_0308`. Assign a unique content index, label, and violet tone. The final metadata-defined count is 43.

Horizontal chapter navigation and vertical in-section navigation remain source-driven. Overview, hashes, counter, swipe, keyboard, capture, print, and responsive behavior continue to derive from metadata.

## Verification

Automated checks must prove:

- 43 unique slide entries and all 32 supplied sources exactly once
- `bridge-subagent-problem` sits directly before `IMG_0308`
- the ReAct trace has six path nodes and no `.story-step` cards
- the ReAct takeaway mentions that the result changes the next action
- the problem slide contains the laptop benchmark-and-review request and parent-context clutter takeaway
- the definition slide contains one parent, one specialist, and one returned summary
- the benefit slide has exactly two context areas and the “Only the useful summary comes back” statement
- existing navigation, mobile bounds, syntax highlighting, and zero-console-error checks still pass

Render all 43 slides and inspect the ReAct trace plus the three-slide sub-agent sequence at 1600×900.

## Out of Scope

- Splitting ReAct across two slides
- Adding a new “when not to use a sub-agent” slide; the existing Skill vs Sub-Agent lesson already covers that decision
- Reworking unrelated chapters or publishing the deck
