# Two-Axis Navigation Compass Design

## Goal

Make the deck's existing two-axis navigation immediately understandable and clickable without converting the presentation back to a single 37-slide horizontal sequence.

## Selected approach

Add one compact navigation compass at the right edge of the presentation stage. It remains outside the editable slide canvas, so exported and printed slides stay clean.

- Left and right move between the title, contents, and chapter dividers.
- Up and down move within the active chapter.
- The compass is visible in the interactive deck and hidden in capture and print modes.

This is preferred over a divider-only cue because the controls remain discoverable after entering a chapter. It is preferred over horizontal-only navigation because it preserves the useful distinction between section movement and slide movement.

## States and copy

The compass uses four real buttons arranged spatially around a small center label:

- `↑` — previous slide in this section
- `↓` — next slide in this section
- `←` — previous section
- `→` — next section
- Center label — `Slides` on regular chapter content; `Enter section` on chapter dividers

Unavailable directions are visibly disabled and cannot be clicked. On a chapter divider, the down button is emphasized because it enters the chapter; the up button is disabled because vertical navigation is bounded to the current chapter. Title and contents retain only valid horizontal directions.

Every arrow has a descriptive accessible name. Hover and keyboard focus reveal a concise text label without permanently adding dense instructional copy.

## Interaction

The compass dispatches the same horizontal and vertical actions already used by the keyboard and bottom control bar. It does not introduce a second navigation model or new deck state.

- Clicking an arrow updates the hash, counter, transition direction, and active slide exactly as the corresponding keyboard arrow does.
- Keyboard arrows, Page Up/Down, Space, Home/End, overview, swipe, and direct hashes remain unchanged.
- Focus stays on the clicked compass button after navigation so repeated movement remains convenient.

## Visual treatment

- Square geometry, thin rules, and the existing charcoal surface continue the deck's established design language.
- The active chapter tone colors the compass emphasis and focus state.
- The control is intentionally smaller and quieter than slide content but large enough for a reliable click target.
- It must not overlap the slide header, footer, chapter rail, chapter concepts, or bottom controls.
- No rounded pill, gradient, illustration, emoji, section slide count, or decorative icon is introduced.

## Responsive behavior

Desktop and tablet show the full spatial compass. On compact viewports, the same four buttons remain available in a tighter layout beside the stage; labels remain accessible through names rather than persistent text. The compass must remain fully inside the viewport and must not create horizontal scrolling.

## Acceptance criteria

- One visible compass appears in the interactive deck.
- Its four buttons use the existing horizontal and vertical navigation actions.
- Disabled states match the current slide's valid movement boundaries.
- On every chapter divider, down is enabled and visually emphasized while up is disabled.
- A click on divider slide 24's down button moves to slide 25; up on slide 25 returns to slide 24.
- Left/right from a chapter divider moves to adjacent horizontal roots.
- Keyboard navigation and the existing bottom controls still work.
- The compass is hidden in capture and print modes.
- Desktop and 390 × 844 browser checks show no clipping or horizontal overflow.
- The full test suite, production build, browser verification, and 37-slide render pass without console errors.
