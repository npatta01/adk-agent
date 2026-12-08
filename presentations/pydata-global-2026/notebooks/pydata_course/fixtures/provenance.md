# PyData Global 2026 notebook fixtures

These fixtures are deliberately small and inspectable.

- `tv_story.json` copies the learner-facing prompts, selected fields, historical
  tool arguments, and a bounded answer summary from
  `slides/sections/part1/assets/evidence/notebook-evidence.json`. That source is marked
  **historical saved notebook evidence; no new execution**. The saved tool
  dictionaries are abbreviated, so the fixtures do not establish complete
  catalog grounding or current availability.
- `milk_story.json` is a constructed offline control based on the approved Part
  3 Oatly comparison. It separates two cartons for the original brunch trip from the
  durable fact `Usually buys Oatly oat milk`.

The contract checks use these fixtures offline. Attendee notebook cells run
the live workshop dependencies and use Phoenix for fresh trace links.
