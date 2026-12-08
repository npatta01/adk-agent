# Current browser revision — 2026-12-06

Nine active frames: audience already supplies the prerequisites, so B.1 below is retired and its bookmark redirects to the audience. The cover uses the corrected retail-wall scene v5, and Part 0 uses the custom model/context illustration. Setup includes unique-username guidance and the approved four-cell Notebook 0 green-check message. Current copy/art is a review revision; earlier approval/source-preparation statements below are historical where superseded.

# Opening and setup — slide text outline

**Status:** the user accepted the current opening/setup version on 2026-11-30 and requested handoff to the main chat for integration. The ten-frame preview is the reviewed visual reference. The current integration revision uses the known Hub URL and Notebook 0 path. Notebook execution and hosted readiness are recorded separately; the 2026-11-30 acceptance is historical, not approval of this revision.

**Review ownership:** this chat owns the reviewed introduction/setup copy and preview. The main chat owns integration into the deck, reconciliation with the detailed teaching material, final pacing and the matching recap. Acceptance here covers the current opening/setup version, not unreviewed later lessons or hosted-workshop readiness.

## Welcome

### W.1 — Title

**On-slide title**

Build, Trace, and Evaluate a Personalized Shopping Agent

**Visible text**

PyData Global 2026

**Visual cue:** center the shopping illustration in the middle of the slide, with the title above it and “PyData Global 2026” in the bottom footer. The fox is the shopper, with its original relaxed eyes, eyebrows and soft smile, and navy trousers. It looks toward the clerk while pointing at a TV. The teal robot is a store associate in a blue work vest, pale collared polo, khaki trousers and staff badge, presenting the TVs. Preserve natural expressions and clear customer/associate roles. Keep the title as editable text and omit the “Welcome” label.

**Presenter cue:** welcome attendees and introduce the shopping task briefly.

**Source/preparation note:** use the submitted tutorial title. The subtitle is omitted after the user questioned it. The latest visual feedback removes the speaker-name byline from the title slide and the repeated “Welcome” label from opening slides; retain the speaker's name on W.2. Revise the existing illustration for clothing and clear sightlines, preserving its character identities and style. This remains a local preview until reviewed.

### W.2 — About me

**Visible text**

**Nidhin Pattaniyil**

ML engineer, Search · Walmart

**Visual cue:** use the actual headshot extracted from the 2025 PyData deck's “About Us” page, beside the short role line. Keep the introduction simple and the name visible only once.

**Presenter cue:** “I’m Nidhin, an ML engineer in Search at Walmart.” Move straight to the learning outcomes.

**Source/preparation note:** the user supplied this role and employer and asked not to spend much time on the introduction. Current feedback requests “About me” as the title, with the name appearing once in the body beside the photo. The cached `references/previous-pydata/deep-research-2025.pdf`, PDF page 2, explicitly labels the right-hand portrait “Nidhin Pattaniyil”. Extracted embedded JPEG object 22, 250 × 250, unchanged, into the local preview assets. No additional bio, project list or contact details are needed.

### W.2a — Who this tutorial is for

**Visible text**

Beginner to intermediate

**Good fit**

- You know Python and have made basic LLM calls.
- Agents, MCP, tracing or evaluation are new to you.

**How we’ll work**

Run complete supplied cells and inspect outputs and traces. No live coding.

**May be too introductory if**

You already build agents and deploy them to production.

**Visual cue:** preserve the audience structure. Beside the advanced-audience note, show the familiar fox as an experienced agent builder, confidently coordinating two friendly robots from a laptop. Keep its teal glasses, orange scarf and navy waistcoat. This represents the already-experienced audience; it does not imply that a short workshop certifies expertise.

**Presenter cue:** briefly establish the expected starting point and pace, then move to the learning outcomes.

**Source/preparation note:** the user requested a clearer audience/expertise statement, a beginner/intermediate level and who may benefit less. The Python and basic LLM-call prerequisites and guided-cell format come from the established tutorial scope. This audience slide replaces the small audience caption on W.3; learning-outcome wording remains with the main chat. Exact audience wording is provisional.

### W.3 — What you’ll learn

**Visible text**

- Explain LLM context and the agent’s tool loop.
- Trace a product search and follow-up comparison.
- Connect catalog tools with MCP and guide their use with a Skill.
- Recall a shopper’s grocery preferences on a later visit.
- Check recommendations with Python and an LLM rubric.

**Visual cue:** five simple, labeled milestones. These describe learner outcomes, not the detailed running order.

**Presenter/source note:** these current integration outcomes match the five teaching notebooks and the submitted tutorial promise. Participants run supplied code; the outcomes do not imply writing an agent from scratch during the session. The user requested the explicit milk-memory outcome; the context-versus-preferences distinction can remain a teaching detail in the main chat. That chat still owns teaching validation and the matching recap.

### W.4 — Our route today

**Visible text**

1. Get set up.
2. LLM calls and context.
3. Agents and function tools.
4. Follow the TV agent flow.
5. Connect catalog tools with MCP and Skills.
6. Recall a usual milk preference.
7. Diagnose and evaluate.
8. Recap and questions.

**Visual cue:** give each agenda item a relevant icon: setup/book, LLM/conversation bubbles, Python tools/wrench, MCP/network, memory/database, diagnosis/eye, questions/messages. Keep the ordered route easy to scan and reuse it at section transitions.

**Presenter/source note:** this is the proposed running order. Removed the tracing caption from the audience slide after the user questioned it; it had been a reminder that tracing begins with the first agent run. That behavior remains part of the teaching plan. The later trace walkthrough is deeper diagnosis. Match the final recap to the agreed learning goals and teaching topics.

Notebook 0 belongs to the setup check; the learning outcomes describe the main tutorial and are presented before setup. The presenter will not walk through Notebook 0's code or contents.

## Setup

### S.1 — Setup

**Visible text**

**Visual cue:** keep only the “Setup” title centered in the middle of the slide, with the three setup icons in a separate horizontal row above it. No subtitle or repeated Open/Run/Check wording. The practical “Open the workshop” instructions follow immediately on S.2.

**Presenter cue:** “Let’s check that everyone’s workshop environment is working before we begin.”

### S.2 — Open the workshop

**Visible text**

1. Open JupyterHub using the workshop link.
2. Open **00_setup.ipynb** (Notebook 0).
3. Run Notebook 0 to check that your workshop environment is working.

Username guidance: “**Choose a unique username.** Your GitHub handle is fine. This is a separate workshop login, not GitHub sign-in. Use the same username when you return.”

Small caption: “Run the complete supplied cells. Ask for help if a check fails.”

**Visual cue:** the verified JupyterHub link and a clear pointer to Notebook 0.

**Presenter cue:** “Open JupyterHub and run Notebook 0. The instructions are also in the README and this presentation.” Allow attendees to run the validation; do not walk through the notebook's contents or explain its code.

**Source/preparation note:** the user selected JupyterHub and Notebook 0 as the setup path and clarified that Notebook 0 only validates that things work. It is not a teaching walkthrough. The Hub is https://search-workshop.np-training.dev/. The conference-local entry is notebooks/00_setup.ipynb. Its separate validation chat owns execution evidence and access limits. A visible Hub link does not certify attendee access or successful model/tool calls.

**Username presenter cue:** “I use my GitHub handle, npatta01, but this workshop account is not connected to GitHub.” Attendees choose their own unique name.

### S.3 — Run setup and check you’re ready

**Visible text**

Check that **Notebook 0** finishes with “✅ If you got this far, your setup is ready!”

If a check fails, ask for help before we continue.

**Visual cue:** Notebook 0's final validation result, once its actual output is verified. No code walkthrough.

**Presenter cue:** confirm attendees see successful validation, resolve setup problems, then move to Part 0. Do not explain Notebook 0's internal checks or code.

**Source/preparation note:** Notebook 0's actual validation checks and success output remain to be supplied by the notebook owner. Insert a verified output excerpt when available; no literal success message is proposed here yet. The existing shared banner, `✅ Workshop ready · OpenRouter configured · Phoenix tracing enabled`, confirms configuration rather than a successful end-to-end request and must not stand in for Notebook 0's validation. Shared setup does not display a Phoenix link; `run_agent(...)` displays one after a run. Retain first-run trace inspection in the main teaching section. No fresh hosted-environment or model execution is claimed here.

## Basics and prerequisites

### B.1 — Basics / prerequisites

**Visible text**

**Python**

Read a function, pass arguments and inspect a returned value.

**LLM calls**

Send a prompt and read the model’s response.

**New today**

Agents, MCP, tracing and evaluation can be new to you.

**Visual cue:** three short, open rows with Python/braces, LLM/messages and learning/book icons. Keep this a brief starting-point reminder before the Part 0 transition.

**Presenter cue:** briefly confirm the familiar starting point, then hand off to the Part 0 refresher.

**Source/preparation note:** the user requested basics/prerequisites before the Part 0 transition. This proposed orientation frame repeats the established Python/basic-LLM baseline; it adds no agent/MCP/tracing/evaluation prerequisite and does not replace or expand the main chat's teaching material. The main chat owns integrating any substantive basics lesson and the final 90-minute pacing.

## Transition into Part 0

**Section title**

Part 0 — LLM calls and context

**Visible text**

**Visual cue:** keep only the section title centered in the middle of the slide, with a conversation-bubbles icon above it to suggest the prompt/response exchange. Replace the generic brain/circuit metaphor. No refresher subtitle. Match the Setup transition; this remains an orientation frame.

The main presentation continues with Part 0, which is reviewed separately.

## Items to settle before slide implementation

- Exact attendee JupyterHub URL, access steps and Notebook 0 filename.
- README/presentation instructions matching that setup path.
- Notebook 0 setup cell/output, followed by a verified first agent run and trace.

The current opening/setup copy and preview are accepted for integration. The workshop-delivery details above still need verification.
