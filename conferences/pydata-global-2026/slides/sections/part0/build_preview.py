#!/usr/bin/env python3
"""Build the standalone Part 0 section; no packages, services or model calls."""

import ast
import base64
import hashlib
import html
import io
import json
import keyword
import re
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SHARED = ROOT.parent / "shared"
OUTLINE = ROOT / "content/part0-outline.md"
source = OUTLINE.read_text()
example = json.loads((ROOT / "assets/history-example.json").read_text())
assert example["call1"]["input"] + example["call1"]["output"] + example["new_message"] == example["call2"]["input"]
icons = json.loads((SHARED / "assets/teaching-icons.json").read_text())


def esc(value):
    return html.escape(str(value), quote=True)


def icon(name):
    return '<span class="teaching-icon" aria-hidden="true">' + icons[name] + '</span>'


def paragraph(value, cls=""):
    return '<p' + (f' class="{cls}"' if cls else "") + '>' + esc(value) + '</p>'


def subsection(block, name):
    match = re.search(r"^### " + re.escape(name) + r"\n(.*?)(?=^### |\Z)", block, re.M | re.S)
    if not match:
        raise ValueError(f"Missing outline subsection: {name}")
    return match.group(1).strip()


def quotes(value):
    return re.findall(r"“(.*?)”", value, re.S)


def block(number):
    match = re.search(r"^## 0\." + str(number) + r" — .*?\n(.*?)(?=^## |\Z)", source, re.M | re.S)
    if not match:
        raise ValueError(f"Missing outline slide 0.{number}")
    return match.group(1)


def code_source(value):
    return re.search(r"~~~python\n(.*?)~~~", value, re.S).group(1).rstrip()


def highlight(code):
    """Color real Python tokens while preserving every source character."""
    ast.parse(code)
    lines = code.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))

    def absolute(position):
        row, column = position
        return offsets[min(row - 1, len(offsets) - 1)] + column

    parts, previous = [], 0
    for token in tokenize.generate_tokens(io.StringIO(code).readline):
        if token.type in (tokenize.ENDMARKER, tokenize.ENCODING):
            continue
        start, end = absolute(token.start), absolute(token.end)
        start, end = min(start, len(code)), min(end, len(code))
        if start < previous:
            continue
        parts.append(esc(code[previous:start]))
        cls = ""
        if token.type == tokenize.STRING:
            cls = "py-string"
        elif token.type == tokenize.NUMBER:
            cls = "py-number"
        elif token.type == tokenize.NAME and keyword.iskeyword(token.string):
            cls = "py-keyword"
        elif token.type == tokenize.NAME and token.string in ("completion", "print", "search_products"):
            cls = "py-call"
        elif token.type == tokenize.OP:
            cls = "py-op"
        text = esc(code[start:end])
        parts.append(f'<span class="{cls}">{text}</span>' if cls else text)
        previous = end
    parts.append(esc(code[previous:]))
    return "".join(parts)


def code_frame(code, label="Python", cls="", copy=False):
    digest = hashlib.sha256(code.encode()).hexdigest()
    button = '<button class="copy-code" type="button" aria-label="Copy Python code">Copy code</button>' if copy else ""
    return f'<figure class="code-block p0-code {cls}"><figcaption><span>{esc(label)}</span>{button}</figcaption><pre tabindex="0" aria-label="{esc(label)}; horizontally scrollable on small screens"><code data-code-sha256="{digest}">{highlight(code)}</code></pre></figure>'


def portrait():
    raw = (SHARED / "assets/warm-model-portrait-v1.png").read_bytes()
    return '<img class="p0-warm-model" src="data:image/png;base64,' + base64.b64encode(raw).decode() + '" width="1312" height="1199" alt="">'


def art():
    # An LLM-only activity uses conversation imagery, not the cover's agent/tool scene.
    return ('<figure class="p0-activity-model" aria-label="Send a TV question, receive an answer, then include the exchange in the next call">'
            '<span class="p0-activity-bubble">What does 4K mean?</span>' + portrait() +
            '<strong>LLM</strong><span class="p0-activity-bubble p0-activity-answer">A response to keep in history</span></figure>')


def arrow(direction="right", cls=""):
    return f'<span class="p0-arrow {cls}" aria-hidden="true">' + icon("arrow-" + direction) + '</span>'


def model(cls=""):
    return f'<div class="p0-model {cls}" aria-label="LLM, language model"><div class="p0-model-face">{portrait()}<strong>LLM</strong></div><span class="p0-model-name">Language model</span></div>'


def usage(input_count, output_count=None):
    result = f'<div class="p0-usage"><span class="usage-input">Input <strong>{input_count}</strong></span>'
    if output_count is not None:
        result += f'<span class="usage-output">Output <strong>{output_count}</strong></span>'
    return result + '</div>'


def turn_tokens(count):
    return f'<span class="p0-turn-tokens"><strong>{count}</strong> tokens</span>'


def inline(value):
    text = esc(value)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', text)
    return text


def note_markup(value):
    items = []
    for para in value.split("\n\n"):
        if not para.strip():
            continue
        if para.startswith("- "):
            items.append('<ul>' + ''.join('<li>' + inline(line[2:]) + '</li>' for line in para.splitlines() if line.startswith('- ')) + '</ul>')
        else:
            items.append('<p>' + inline(para.replace('\n', ' ')) + '</p>')
    return ''.join(items)


sections = []
records = []


def section(sid, number, body, cls, target, title=None, extra_note=""):
    item = block(number) if number else source.split("## Notebook handoff — LLM calls and traces", 1)[1].split("\n## ", 1)[0]
    heading = title or subsection(item, "On-slide title")
    notes = subsection(item, "Presenter cue")
    source_heading = "Source/evidence note" if number else "Source/evidence and notebook preparation notes"
    evidence = subsection(item, source_heading)
    notes_html = '<h3>Presenter cue</h3>' + note_markup(notes) + '<h3>Source and preparation</h3>' + note_markup(evidence)
    if extra_note:
        notes_html += '<h3>Section timing</h3>' + note_markup(extra_note)
    count = len(sections) + 1
    sections.append(f'<section class="slide p0-slide {cls}" id="{sid}" data-time="{esc(target)}" aria-labelledby="title-{sid}" hidden><header class="slide-header"><h1 id="title-{sid}">{esc(heading)}</h1></header><div class="content">{body}</div><footer class="slide-footer"><span>{count}</span></footer><template class="speaker-notes">{notes_html}</template></section>')
    records.append({"id": sid, "title": heading, "outline_section": f"0.{number}" if number else "Notebook handoff", "speaker_target": target})


# 1. One familiar exchange; the two directions introduce token terminology.
q = quotes(subsection(block(1), "Exact visible wording and diagram labels"))
call = paragraph(q[0], "p0-lead")
call += '<div class="p0-call-flow" role="group" aria-label="Input context enters the LLM, which generates the response">'
call += '<div class="p0-payload input"><h2>Input tokens</h2>' + paragraph(q[2], "p0-description") + paragraph(q[4], "p0-example") + '</div>'
call += arrow() + model() + arrow()
call += '<div class="p0-payload output"><h2>Output tokens</h2>' + paragraph(q[3], "p0-description") + paragraph(q[5], "p0-example") + '</div></div>'
call += '<div class="p0-token-line">' + icon("braces") + paragraph(q[1]) + '</div>'
section("part0-call", 1, call, "p0-call-slide", "0:30")


# 2. The whole request, before its code representation.
q = quotes(subsection(block(2), "Exact visible wording and example"))
request = '<div class="p0-request-flow"><div class="p0-context-envelope"><div class="p0-message system"><h2>System instructions <span>— how the assistant should behave</span></h2>' + paragraph(q[0]) + '</div><div class="p0-message user"><h2>User message <span>— the current question</span></h2>' + paragraph(q[1]) + '</div><div class="p0-context-label">' + icon("messages-square") + '<strong>Input context</strong>' + paragraph(q[2]) + '</div></div>' + arrow() + model() + '</div>'
section("part0-request", 2, request, "p0-request-slide", "0:30")


# 3. A whole code frame; it is actual selectable text, not an image.
b = block(3)
main_code = code_source(subsection(b, "Exact visible code"))
q = quotes(subsection(b, "Exact visible output"))
code_body = code_frame(main_code, "Python", copy=True) + '<div class="p0-code-response"><span class="p0-output-label">Response</span>' + paragraph(q[0]) + '</div>'
section("part0-code", 3, code_body, "p0-code-slide", "0:30")


# 4a. A complete first exchange; static and selectable.
q = quotes(subsection(block("4a"), "Exact visible wording and example"))
assert q[1:4] == [example["instruction"], example["question"], example["answer"]]
turn1 = paragraph(q[0], "p0-lead")
turn1 += '<div class="p0-turn1-flow"><div class="p0-turn-input"><div class="p0-call-heading"><h2>Input</h2>' + turn_tokens(example["call1"]["input"]) + '</div><div class="p0-turn-system"><h3>System instructions</h3>' + paragraph(q[1]) + '</div><div class="p0-turn-question"><h3>User</h3>' + paragraph(q[2]) + '</div></div>'
turn1 += arrow() + model() + arrow()
turn1 += '<div class="p0-turn-output"><div class="p0-call-heading"><h2>Output</h2>' + turn_tokens(example["call1"]["output"]) + '</div><h3>Assistant</h3>' + paragraph(q[3], "p0-turn-answer") + '</div></div>'
turn1 += paragraph(q[4], "p0-history-keep") + paragraph("Example token counts", "p0-example-counts")
section("part0-history", "4a", turn1, "p0-turn1-slide", "0:20")


# 4b. The next assembled request includes retained history and the follow-up.
q = quotes(subsection(block("4b"), "Exact visible wording and example"))
assert q[1:5] == [example["instruction"], example["question"], example["answer"], example["followup"]]
turn2 = paragraph(q[0], "p0-lead")
turn2 += '<div class="p0-turn2-flow"><div class="p0-turn2-input"><div class="p0-call-heading"><h2>Input for turn 2</h2>' + turn_tokens(example["call2"]["input"]) + '</div><div class="p0-turn-system"><h3>System instructions</h3>' + paragraph(q[1]) + '</div>'
turn2 += '<div class="p0-retained-history"><h3>Conversation history · Turn 1</h3><div class="p0-history-message user"><span>User</span>' + paragraph(q[2]) + '</div><div class="p0-history-message assistant"><span>Assistant</span>' + paragraph(q[3]) + '</div></div>'
turn2 += '<div class="p0-history-message new-user"><span>New user message · Turn 2</span>' + paragraph(q[4]) + '</div></div>' + arrow() + model() + '</div>'
turn2 += '<div class="p0-turn-accounting">' + paragraph(q[5], "p0-token-equation") + paragraph("Example token counts", "p0-example-counts") + '</div>'
turn2 += paragraph(q[6], "p0-history-description")
section("part0-history-turn2", "4b", turn2, "p0-turn2-slide", "0:25")


# 6. The LLM-only activity prompt; there is no unverified notebook URL or output capture.
b = source.split("## Notebook handoff — LLM calls and traces", 1)[1].split("\n## ", 1)[0]
q = quotes(subsection(b, "Exact visible wording"))
assert [q[1], q[2], q[4]] == [example["instruction"], example["question"], example["followup"]]
notebook = paragraph(q[0], "p0-lead") + '<div class="p0-notebook-layout"><ol class="p0-notebook-steps"><li><h2>Make an LLM call</h2><div class="p0-notebook-question"><span>Instruction</span>' + paragraph(q[1]) + '<span>Question</span>' + paragraph(q[2]) + '</div></li><li><h2>Send a follow-up with history</h2>' + paragraph(q[3]) + '<div class="p0-notebook-question p0-notebook-followup"><span>Follow-up</span>' + paragraph(q[4]) + '</div></li><li><h2>Inspect tokens and traces</h2>' + paragraph(q[5]) + '</li></ol><div class="p0-notebook-art">' + art() + '<div class="p0-inspect-icons">' + icon("messages-square") + arrow() + icon("eye") + '</div></div></div><div class="p0-notebook-next"><strong>Next</strong>' + paragraph(q[6]) + '</div>'
section("part0-notebook", None, notebook, "p0-notebook-slide", "4:00 activity", extra_note="The retained concept targets total 2:15, followed by a provisional four-minute LLM-only activity: 6:15 for this section, subject to rehearsal and parent reconciliation. The transferred agent/tool frames belong to Part 1. The current attendee activity is 01_llm_calls.ipynb. Notebook execution and trace/usage evidence are recorded in the teaching-suite receipt; the slide response remains illustrative.")



styles = [
    SHARED / "src/base.css",
    SHARED / "src/workshop-theme.css",
    ROOT / "src/part0.css",
]
css = "\n".join(path.read_text() for path in styles)
js = (ROOT / "src/deck.js").read_text()
asset = SHARED / "assets/shopping-crew-associate-v4.png"
manifest = {
    "source": "content/part0-outline.md",
    "discussion_source": "../slides/content/part0-outline.md",
    "outline_sha256": hashlib.sha256(source.encode()).hexdigest(),
    "css_sources": ["../shared/src/base.css", "../shared/src/workshop-theme.css", "src/part0.css"],
    "art_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "art_source": "Approved opening-setup/assets/shopping-crew-associate-v4.png; unchanged copy",
    "slides": records,
    "code": {"part0-code": main_code},
    "transferred_slides": {"part0-agent": "Part 1; transfers/part1-outline.md and transfers/part1-slides.html", "part0-loop": "Part 1; transfers/part1-outline.md and transfers/part1-slides.html"},
    "notebook_scope": "LLM-only: direct call, follow-up with retained history, separate input/output tokens and trace inspection; no ADK activity.",
    "example_token_counts": {key: example[key] for key in ("call1", "call2", "new_message", "provenance")},
    "history_format": "Two static turn slides; no embedded media, animation or playback controls.",
    "animations": [],
    "revision": "2026-12-01 six-frame Part 0: transferred agent/tool slides and LLM-only notebook handoff",
    "status": "User authorized the standalone slide preview after text discussion; visual review pending.",
    "scope": "Part 0 only; no main-deck integration, notebook implementation, model/catalog request or public publication.",
}
meta = json.dumps(manifest, ensure_ascii=False).replace('<', '\\u003c')
page = '''<!doctype html><html lang="en" data-theme="storybook"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Part 0 of Build, Trace, and Evaluate a Personalized Shopping Agent: LLM calls, context, history, tokens and trace inspection."><title>PyData · Part 0 preview</title><style>''' + css + '''</style></head><body>
<a class="skip-link" href="#stage">Skip to slide</a>
<nav class="toolbar" aria-label="Presentation controls"><span class="toolbar-title">Part 0 · Local preview</span><div class="toolbar-actions"><button id="previous" aria-label="Previous slide">←</button><span id="counter"></span><button id="next" aria-label="Next slide">→</button><button id="show-overview">Slides</button><button id="show-notes">Notes</button><label class="theme-label">Theme <select id="theme"><option value="storybook">Workshop</option><option value="light">Light</option><option value="dark">Dark</option><option value="system">System</option></select></label></div></nav>
<main id="stage" tabindex="-1" aria-label="Part 0 slides"><div id="slides">''' + ''.join(sections) + '''</div></main>
<div class="view-status"><span id="current-title"></span><span>← → Navigate · O Slides · N Notes</span></div><div class="progress" aria-hidden="true"><span id="progress-bar"></span></div><div id="slide-announcement" class="sr-only" role="status" aria-live="polite"></div>
<dialog id="overview" aria-labelledby="overview-title"><div class="dialog-header"><h2 id="overview-title">Choose a slide</h2><button id="close-overview">Close</button></div><div id="overview-list"></div></dialog>
<dialog id="notes" aria-labelledby="notes-title"><div class="dialog-header"><h2 id="notes-title">Speaker notes</h2><button id="close-notes">Close</button></div><div id="notes-body"></div></dialog>
<script type="application/json" id="preview-provenance">''' + meta + '''</script><script>''' + js + '''</script></body></html>'''
output = ROOT / "preview/part0-preview.html"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(page)
(ROOT / "preview-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({"output": str(output), "slides": len(records), "bytes": output.stat().st_size, "outline_sha256": manifest["outline_sha256"]}))
