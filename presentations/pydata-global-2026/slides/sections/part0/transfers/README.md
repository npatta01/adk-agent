# Part 1 transfer reference

The user moved former Part 0 slides 6 and 7 to Part 1 on 2026-12-01. The current Part 0 preview removes them. Preserve their stable IDs: `part0-agent` and `part0-loop`.

- `part1-outline.md`: exact copy, presenter cues and evidence notes of both transferred frames.
- `part1-slides.html`: the two rendered editable section fragments, including inline icons and presenter-note templates, from the last verified eight-frame reference. Footer numbers 6 and 7 identify the original positions; the Part 1 owner/integrator should number them in its sequence.
- `part1-renderer-fragment.py`: the corresponding Python source fragment. It expects the original renderer helpers and outline headings 0.5/0.6; it is a source reference, not a standalone executable.
- `part1-styles.css`: frozen section styles used by those fragments. The accepted base and Workshop theme are in `../src/base.css` and `../src/workshop-theme.css`. Selector prefixes are unchanged for faithful reuse.

The agent frame contains its title and enlarged static feedback loop with a separate answer branch. The removed introductory sentences are in Notes. The detailed tool frame keeps the separated instruction/tool-definition blocks and query-only search contract. These are reference sources for the independently reviewed Part 1, not an implemented or approved Part 1 deck. No Part 1 file is edited by this transfer.

Standalone navigation note: `../src/deck.js` now redirects old Part 0 bookmarks to its LLM-only handoff. Do not copy those redirect aliases into the main deck, where `part0-agent` and `part0-loop` are actual Part 1 frames.
