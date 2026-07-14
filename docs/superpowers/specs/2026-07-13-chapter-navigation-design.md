# Chapter Navigation and Divider Design

## Goal

Reduce the deck's cognitive load by separating high-level orientation from section-level concept previews.

## Selected visual targets

- Contents: `/home/npatta01/data/presentation/adk_agent/html-deck/design-references/contents-selected.png`
- Chapter divider: `/home/npatta01/data/presentation/adk_agent/html-deck/design-references/chapter-divider-selected.png`

## Information architecture

The deck has five chapters:

1. Foundations
2. Prompt, Context & Tools
3. Agent Patterns
4. Google ADK
5. Build & Finish

The existing contents slide shows only those five names. It does not show descriptions, individual slide titles, slide ranges, section slide counts, or jump instructions.

Five new chapter-divider slides appear immediately before their chapter content. Each divider shows the chapter number, name, one learning objective, and a concise “Concepts covered” list.

## Navigation

A slim five-marker vertical rail appears only on the contents slide and the five divider slides. It communicates chapter position and is not clickable. Regular teaching slides do not show the rail.

Navigation uses two distinct axes:

- Left/right moves across the horizontal root sequence: title, contents, then the five chapter dividers.
- Up/down moves vertically through the divider and teaching slides inside the active chapter, bounded to that chapter.
- Page Up/Down and the Space key follow vertical slide navigation. Home/End still reach the first and last deck entries.
- Visible controls name both axes so the interaction is discoverable. Swipe remains linear next/previous for touch ergonomics.
- Direct hashes and overview selection continue to address all 37 slides.

## Motion

Horizontal chapter changes use a restrained horizontal fade. Vertical teaching-slide changes use a vertical fade. Chapter-divider entrances remain stronger than regular content transitions. `prefers-reduced-motion` removes all animations.

## Visual constraints

- Preserve the established charcoal, white, cyan, lime, amber, and violet design system.
- Preserve square geometry, thin rules, heavy sans-serif headings, and readable body typography.
- Do not add gradients, shadows inside slides, illustrations, icons, rounded pills, jump affordances, or section slide counts.
- Keep all slide content within the 16:9 stage at 1600 × 900 capture size.

## Acceptance criteria

- The deck contains 37 slides: 32 supplied source slides plus five clearly marked synthetic chapter dividers.
- The contents slide shows exactly five chapter names and no explanatory text.
- Each divider contains the correct chapter objective and concept list.
- The chapter rail appears only on the contents and divider slides.
- Navigation, overview, hashes, mobile bounds, capture mode, print layout, and reduced motion continue to work.
- Visual QA compares both selected mockups with equivalent implementation captures and ends with `final result: passed`.
