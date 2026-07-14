# Repository Structure and Standalone Deck Design

**Date:** 2026-07-13

## Goal

Restructure `npatta01/adk-agent` so the repository can hold presentations, examples, agents, and documentation without treating the current slide deck as the entire project. Preserve both the editable slide source and a final, portable, single-file HTML artifact.

## Repository structure

The repository root contains a short repository-level README and top-level areas as they are needed. Do not create empty placeholder directories.

```text
adk-agent/
├── README.md
├── docs/
│   └── superpowers/specs/
└── presentations/
    └── agent-foundations/
        ├── agent-foundations.html
        ├── README.md
        ├── package.json
        ├── package-lock.json
        ├── index.html
        ├── vite.config.mjs
        ├── src/
        ├── scripts/
        ├── tests/
        ├── docs/
        └── design-references/
```

Future `examples/`, `agents/`, or other top-level areas should be added only when they contain real work.

## Editable source

The React, CSS, metadata, navigation, tests, extraction manifest, design references, and deck-specific design records live under `presentations/agent-foundations/`. A contributor can install dependencies, run the preview, edit the slides, and execute the existing verification commands from that directory.

## Standalone HTML artifact

`presentations/agent-foundations/agent-foundations.html` is the committed final deck. It must:

- contain the JavaScript and CSS required by the presentation;
- reference no local filesystem paths;
- require no server, dependency installation, or adjacent asset directory;
- open directly from disk in a modern browser;
- preserve the 43-slide navigation and responsive behavior;
- be reproducibly generated from the editable source by an npm script.

The normal development build may continue to use an ignored temporary output directory. The standalone artifact is intentionally version-controlled even though it is generated.

## Portable paths

Committed files must not embed host-specific home-directory or attachment paths. Documentation uses repository-relative paths. The source-preparation script accepts its input directory through a command-line argument rather than a hard-coded attachment path.

`localhost` may appear only in local-development instructions; it is a network endpoint, not a committed filesystem dependency.

## Root documentation

The root README explains the repository purpose and links to the presentation source and standalone HTML. The presentation README documents editing, previewing, verification, and regenerating `agent-foundations.html`.

## Local preview

After the move, the existing persistent preview service must use the presentation subdirectory as its working directory. The private-network preview URL and navigation behavior remain unchanged.

## Verification

The reorganization is complete when:

1. `npm test` passes from `presentations/agent-foundations/`.
2. The normal Vite production build succeeds.
3. The standalone build produces exactly one HTML file with no external stylesheet or script source references.
4. The standalone file contains the expected 43-slide application content.
5. The repository contains no committed machine-specific filesystem paths.
6. The preview service returns HTTP 200 after its working directory is updated.
7. Local `main` and `origin/main` point to the same final commit.

## Git scope

Move existing authored files with history-preserving `git mv` operations where possible. Keep dependencies, caches, slide renders, original photo previews, and ordinary Vite output ignored. Commit the structure change and generated standalone HTML to `main`, matching the repository's existing initial-publication workflow.
