# Memory integration package verification — 2026-12-06

Artifact: [editable HTML](pydata-shopping-agent.html). 59 frames: 51 section-owned frames, seven contents frames and one evaluation marker. HTML SHA-256: `758134e28af62c7db97d1978b0d0851416a69f85041f12a59f95a4f8d0f2371e`. Source digest: `47cb6e35783408e671c91dd4f283ce3e7d82ee580d702002fd11bd35b117a06d`.

This PR is stacked on source PR #32 at `9e38940daefef8b0517632ca3b0e29998c3e2c42`. Its five approved memory frames replace the placeholder and preserve their Notes, artwork, copy, IDs and Illustrative comparison footer. Merge #32 first and retarget the integration PR to main. Canonical section sources and unfinished evaluation work are outside this diff.

The clean checkout matches the reviewed assembly after excluding only source-fingerprint metadata. Local-only provenance notes and retired assets from the shared checkout are not packaged. Repeated and source-only portable builds reproduce this HTML and manifest byte-for-byte; all 86 source fingerprints match.

The exact clean package passed 1,062 offline layout cases, 459 standalone-reference comparisons, all 49 contents links and nine menu cases, including Notes, images, the two retired bookmarks, copy/select, captures, phone keyboard scrolling and print. No layout/fidelity issues, runtime errors or external requests were observed. The memory contact sheet and phone history/dark-comparison views were visually inspected.

Receipts: [portable package](review/current-assembly/part3-integration.json), [full browser checks](review/current-assembly/verification.json), [menu checks](review/current-assembly/contents-verification.json). Views: [memory section](review/current-assembly/part3-contact-sheet.png), [full deck](review/current-assembly/contact-sheet.png), [phone comparison](review/current-assembly/part3-compare-390-dark.png).

The Oatly inputs and choices are illustrative. Before a live demo, fix request/catalog/instructions/model across two fresh chats for the same shopper, toggle retrieval and inspect the supplied fact and selected item. Both runs may choose Oatly. No model/catalog/memory/evaluator run, notebook/service change or timing rehearsal is certified by these HTML checks.
