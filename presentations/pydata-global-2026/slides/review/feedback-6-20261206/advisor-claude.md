## VERDICT

**Change the layout, not the robot's gaze.** This is an inference from text only: I have not seen the PNG or the screenshot.

In all three rejected versions, the painted robot holds the Skill as a book. That one choice causes four problems:
- "Search" appears twice on the slide.
- The art needs exact hand and eye detail, which pushed the character away from its usual look.
- The robot is a cutout cropped at the belt, floating between flat boxes.
- A made-up prop stands out most, on a slide whose lesson is two different relationships.

**Recommendation: "Agent at the counter."**
- One counter, built in CSS, holds the closed Skills, the one open **Search** card (HTML) and the robot standing behind it. The robot's head is turned toward the card.
- On the right, off the counter, a separate **MCP server** box connects to the robot by a two-lane link labelled `tool call →` and `← result`, with "MCP" on it.
- The robot is the only image. Everything else is HTML.

This is candidate 1 with specific choices. I'd reject candidate 2 and keep candidate 3 as the fallback.

## STRONGEST EVIDENCE

- **Verified:** the user rejected three versions. Between them the pose, book size and gaze changed. What never changed was a painted book in the robot's hands. So the fault most likely lies in that constant.
- **Verified (E1, E2):** Search appears twice: as the shelf item "Search / Open" and as the painted "Search" book. The "guides" arrow then sends guidance to a robot that is already holding it. Compare and Recommend also use an open-book icon, so no single Skill reads as "the open one."
- **Verified (E1):** to make the gaze readable, the latest version added white oval eyes with pupils. This replaced the arc eyes the robot has everywhere else in the deck.
- **Verified (E1, E3):** the image is cut at the belt with no surface under it. It sits in a 310px `object-fit: contain` box between two flat boxes.
- **Verified (E3):** the two relationships, which are the lesson, are the smallest marks on the slide. "guides" is a 15px label in a 30px column, and the MCP link is a single `⇄` font character. **Inference:** a thick dark-blue book across the torso is probably the highest-contrast thing on the slide.
- **Verified (E2):** the alt text only stays true if the gaze is exactly right at pixel level ("pages facing its eyes").
- **Verified (user requests):**
  - Left: a bunch of Skills with one open.
  - Right: MCP / server.
  - The agent reads the Search Skill.
  - The user asked whether it should look at the book or at the shelf of Skills.

## FAILURE MECHANISM OR DECISION LOGIC

**Inference:** five problems add up to "looks wrong." Another gaze tweak fixes only #2, and the last one cost the robot its usual face.
1. **Two copies of one Skill.** There is no single event for the viewer to read.
2. **Too much precision asked of the image.** Grip, book angle and eye direction are where generated art starts to look like a puppet.
3. **A sticker, not a scene.** A cropped cutout with nothing to stand on.
4. **Wrong emphasis.** The eye lands on a prop that isn't one of the concepts.
5. **Its back is to MCP.** In full profile the robot faces away from the whole right half of the slide.

**Why the counter is better than another book-gaze adjustment:**
- **Reading comes from the layout.** The open card sits on the same counter, just below the robot's eye line. The art only needs a head turn, which is the easiest pose to keep on-model.
- **The counter hides the hard parts.** It covers the crop line and the hands, the two riskiest areas. It also puts the Skills with the agent that reads them and leaves the server visibly separate.
- **Each relationship looks different.** Guidance is shown by closeness plus a dashed one-way arrow. MCP is a solid two-way link. You can tell them apart even in grayscale.
- **No words live in the image.** All text stays sharp, selectable, theme-aware, offline and editable.

**The three candidates:**
- **1:** adopted, with specific choices.
- **2:** rejected. Reaching into a painted shelf means more hand-on-object contact and more text inside the image.
- **3:** fallback only. It uses a proven pose but shows the relationship weakly.

## RECOMMENDATION

**Layout.** Same frame, id `part2-section` and title "MCP and Skills" unchanged. Brackets below are HTML elements.

```
LEFT · on one counter (all HTML/CSS)
 Skills · reusable guidance
 [Compare]
 [Recommend] [OPEN Search card] ╌guides╌> ROBOT
 ════════════ counter ════════════ [Agent] ══

RIGHT · off the counter
 ROBOT ─── tool call ──> ┌ MCP server ─────┐
       <──── result ───  │ search_products │
              MCP        │ product_details │
                         │ get_order       │
                         └─────────────────┘
```

**Image vs HTML**
- **Image:** one transparent PNG of the robot, nothing else.
- **HTML/CSS:** the counter, an "Agent" name plate (real `<h2>` text), both headings, the closed chips, the open card, both connectors, the server box and the `<code>` tool names.

**Robot brief.** Use an approved arc-eyed robot from the deck as the reference, not v4, which has the pupils. Generate it through the `art-style-guide` workflow.
- Waist-up. Body facing the viewer or turned no more than 15° left.
- Head turned about 30–40° to the viewer's left and tilted about 10° down.
- Eyes: the same arc shapes and colour, moved toward the lower-left of the face screen. No pupils, no white ovals.
- A smile and a slight forward lean, so it looks attentive rather than sleepy.
- Arms relaxed, with the hands below where the counter top will be.
- No book, paper or props, no background and no new text. The vest text must not be mirrored.

**What draws the eye, in order**
- The robot's face draws the eye first. Its head turn leads to the Search card.
- The open card and the server box are equals: similar size and border weight, purple for the Skill and teal for the server.
- The closed chips are small and muted, with a closed-folder icon or no icon.
- Labels are at least 18px, lines 3px, and the MCP lanes at least 100px long.

**Text**
- Keep the visible word count no higher than today: Skills, reusable guidance, Compare, Recommend, Search, guides, Agent, MCP, tool call, result, MCP server, publishes tools, and the three tool names.
- The card body is 2–3 numbered placeholder lines marked `aria-hidden`. Use real words only if they paraphrase the actual product-research instructions.

**Beginner reading order (presenter cue)**
1. "On the left: Skills, reusable guidance. Our agent has opened the Search one and is reading it."
2. "On the right: an MCP server publishes tools. The agent calls them over MCP and gets results back."
3. "Guidance it reads; tools it calls." Then move to the next slide.

**Code structure (untested sketch)**
```html
<figure class="p2-skills-server-map">
  <div class="p2-counter">
    <div class="p2-skill-group"><!-- h2 Skills, p, closed chips, open card --></div>
    <div class="p2-guides" aria-hidden="true">guides</div>
    <div class="p2-agent"><img …><h2 class="p2-agent-plate">Agent</h2></div>
  </div>
  <div class="p2-mcp-link"><!-- tool call → / ← result / MCP --></div>
  <div class="p2-server-toolbox"><!-- unchanged --></div>
</figure>
```
```css
.p2-skills-server-map{display:grid;grid-template-columns:minmax(0,1.9fr) minmax(96px,128px) minmax(200px,1fr);gap:12px;align-items:center}
.p2-counter{position:relative;display:flex;align-items:flex-end;gap:14px;padding-bottom:46px}
.p2-counter::after{content:"";position:absolute;inset:auto 0 0;height:46px;z-index:2;background:var(--warm-bg);border:2px solid var(--line);border-radius:12px}
.p2-agent{position:relative}
.p2-agent img{display:block;height:300px;width:auto;position:relative;z-index:1;margin-bottom:-30px}
.p2-agent-plate{position:absolute;left:50%;bottom:-40px;transform:translateX(-50%);z-index:3}
```

**Technical pitfalls**
- **Mirroring:** don't flip the robot with CSS; the vest text would flip too.
- **Crop line:** `object-fit: contain` in a fixed box lets the robot float above the counter at narrow widths. Size the image by height, trim its transparent edges, and keep the crop at least 25px below the counter top.
- **No touching:** don't make the painted hands touch HTML elements. The gaze crosses a gap, which still works when the layout resizes.
- **Card shape:** rotate the card 1° at most, or not at all, because rotation blurs text. Don't draw it as a speech or thought bubble; that would make the Skill look like the robot's own output.
- **Arrows:** replace the `⇄` character and its 90° rotation with CSS or SVG arrows. On narrow screens, make the lanes vertical and keep labels unrotated.
- **Narrow screens:** keep the card and robot as one row on the counter, move the closed chips above, and stack the server below.
- **Themes:** use only the existing theme variables. Check the PNG edges on the dark theme and the "Agent" plate's contrast in every theme.
- **Leftover CSS:** before deleting the old divider rules (`.p2-skill-shelf`, `.p2-server-access` and so on), search for any other slide that uses them.
- **Words around the image:** update the image alt text, the figure's aria-label, the speaker notes and the artwork provenance record. Keep the existing disclaimers:
  - The diagram is illustrative, not a captured run.
  - "Search" is a teaching label for the product-research Skill.
  - Compare and Recommend are illustrative.
  - The model requests calls; the application's MCP client makes them.
- **Nothing that looks like a live run:** no "loaded ✓", no timestamps, no JSON on the link.

**Acceptance checklist (no browser needed)**
- [ ] The new PNG next to an approved robot at the same height: same face, colours, ears and vest. Arc eyes, no pupils.
- [ ] The PNG has no prop and no new text, and its edges are clean on light and dark backgrounds.
- [ ] "Search" appears once, as the card. The shelf shows only the closed Compare and Recommend.
- [ ] On the user's screenshot, a line drawn along the robot's head direction lands on the card.
- [ ] The CSS numbers keep the crop hidden at desktop width and at 799px and below.
- [ ] In grayscale, the dashed one-way arrow and the solid two-way link are easy to tell apart, and labels are at least 18px.
- [ ] Visible word count is no higher than now.
- [ ] Scope:
  - The diff touches only this section's markup, the divider CSS, and the image plus its mapping and provenance.
  - Still 65 frames, with the following seven slides unchanged.
  - The existing build passes, with no external URLs.
- [ ] Five-second check with the user: "What does the agent get from Skills? From MCP?" The expected answer is "guidance" and "tool calls with results."

## WHAT COULD CHANGE THE RECOMMENDATION

- **The user says the problem was only the robot, or only the layout:** make just that change.
- **An approved robot pose already turns left:** reuse it and skip new art entirely.
- **Generation can't keep the arc eyes through a head turn in three tries:** use the approved front-facing robot behind the counter (a version of candidate 3) and let the "guides" arrow carry the relationship.
- **The user wants a fully painted scene:** use candidate 2, with blank card faces in the painting and HTML text laid over them in a fixed-ratio container. This breaks more easily when resized.
- **The later Skill/MCP diagram puts them on opposite sides:** flag the mismatch or align that slide. The user's left-Skills / right-MCP request takes priority.
- **The deck already uses a counter to mean something else**, such as checkout: use a plain desk instead.

## RISKS AND UNKNOWNS

- **Unknown:** I saw no pixels. Every visual diagnosis here is inferred from the packet's descriptions.
- **Unknown:** which of the problems the user is reacting to. Changing several at once improves the odds but makes it hard to tell what fixed it. The first action below tests the layout on its own.
- **Risk:** arc eyes with a downward tilt can look sleepy. Keep the upward "smile" arcs, the smile and the forward lean.
- **Risk:** a flat CSS counter next to a painted robot can look pasted on. Use soft corners, theme colours and a subtle highlight on the top edge, and no texture images.
- **Risk:** crop exposure and crowding at narrow widths can't be checked in a browser here. Rely on height-based sizing and the user's screenshots at desktop and phone sizes.
- **Risk:** saying "the agent calls" skips the model-versus-runtime detail. That's acceptable on a divider; the precise version stays in the notes and the next slides.
- **Minor (inference):** the title "MCP and Skills" runs opposite to the left-to-right reading. Don't rename it without checking the contents slide at frame 40.

## FIRST BOUNDED ACTION

1. Build only the counter layout in HTML/CSS, using an already approved robot image as a stand-in. No new art yet.
2. Rebuild and run the static checks above.
3. Ask the user for one screenshot verdict on the layout alone.

If the user approves the layout, generate only the head-turn robot (at most three attempts against the approved reference) and swap it in. If not, ask the user one A/B question before making any more art.
