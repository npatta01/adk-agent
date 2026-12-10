#!/usr/bin/env python3
"""Build the standalone offline preview from its bounded, local source snapshot."""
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
ICONS = json.loads((SHARED / 'assets/teaching-icons.json').read_text())
LOGOS = json.loads((ROOT / 'assets/framework-logos.json').read_text())['logos']
evidence = json.loads((ROOT / 'assets/evidence/notebook-evidence.json').read_text())
code_snapshot = json.loads((ROOT / 'assets/code-excerpts.json').read_text())
codes = code_snapshot['excerpts']
first_prompt = evidence['turn1']['prompt']
second_prompt = evidence['turn2']['prompt']
first_calls = evidence['turn1']['calls']
second_calls = evidence['turn2']['calls']
recorded_products = evidence['turn1']['model_shortlist']
comparison = evidence['turn2']['model_comparison_excerpt']
query = evidence['turn1']['selected_tool_result_fields']['query']
count = evidence['turn1']['selected_tool_result_fields']['count']
sha = lambda value: hashlib.sha256(value).hexdigest()
esc = lambda value: html.escape(str(value), quote=True)


def highlight(code):
    """Highlight tokens without changing the source text, including whitespace."""
    ast.parse(code)
    lines = code.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    absolute = lambda pos: min(len(code), offsets[min(pos[0]-1, len(offsets)-1)] + pos[1])
    output, previous = [], 0
    for token in tokenize.generate_tokens(io.StringIO(code).readline):
        if token.type in (tokenize.ENDMARKER, tokenize.ENCODING):
            continue
        start, end = absolute(token.start), absolute(token.end)
        if start < previous:
            continue
        output.append(esc(code[previous:start]))
        cls = ''
        if token.type == tokenize.STRING: cls = 'py-string'
        elif token.type == tokenize.NUMBER: cls = 'py-number'
        elif token.type == tokenize.NAME and keyword.iskeyword(token.string): cls = 'py-keyword'
        elif token.type == tokenize.NAME and token.string in ('search_products', 'get_product_details', 'Agent'): cls = 'py-call'
        elif token.type == tokenize.NAME and token.string in ('query', 'product_id', 'tools', 'instruction', 'model'): cls = 'py-parameter'
        elif token.type == tokenize.OP: cls = 'py-op'
        value = esc(code[start:end])
        output.append(f'<span class="{cls}">{value}</span>' if cls else value)
        previous = end
    output.append(esc(code[previous:]))
    return ''.join(output)


def code_frame(key):
    labels = {'interface': 'Function interface · implementation omitted',
              'agent': 'Agent configuration · selected notebook source',
              'search_call': 'Recorded tool request · Python notation',
              'detail_calls': 'Recorded tool requests · Python notation'}
    source = codes[key]
    return f'<figure class="code-block p0-code p1-code"><figcaption><span>{labels[key]}</span><button class="copy-code" type="button" aria-label="Copy Python code">Copy code</button></figcaption><pre tabindex="0" aria-label="{labels[key]}; scroll horizontally if needed"><code data-code-key="{key}" data-code-sha256="{sha(source.encode())}">{highlight(source)}</code></pre></figure>'


def image_data(name):
    path = ROOT / 'assets' / name
    mime = 'image/svg+xml' if path.suffix == '.svg' else 'image/png'
    return 'data:' + mime + ';base64,' + base64.b64encode(path.read_bytes()).decode()


def logo_image(key):
    logo = next(row for row in LOGOS if row['id'] == key)
    path = ROOT / 'assets/framework-logos' / logo['asset']
    assert sha(path.read_bytes()) == logo['sha256'], 'Official logo snapshot changed: ' + key
    return '<img src="' + image_data('framework-logos/' + logo['asset']) + '" alt="" data-framework-logo="' + esc(key) + '">'


def framework_options():
    return ''.join('<a href="' + esc(row['href']) + '" target="_blank" rel="noopener noreferrer"><span class="p1-framework-logo p1-brand-' + esc(row['id']) + '">' + logo_image(row['id']) + '</span><span>' + esc(row['label']) + '</span></a>' for row in LOGOS if row['id'] != 'adk')


transferred = (ROOT / 'content/transferred-slides.html').read_text()

AGENT_MAP = """<div class="p0-agent-map" role="group" aria-label="The shopper UI sends a request to the workshop app and runtime. The runtime sends context and tool definitions to a separate hosted model API. The model requests a Python function. The runtime executes it, keeps the returned data in conversation state, and passes the tool result into a subsequent model call before returning a response to the shopper.">
  <article class="p0-map-lane p0-map-shopper"><header><h2>Shopper UI</h2><p>The request and answer appear here.</p></header><div class="p0-map-card"><span>Original request</span><p>Find two matching TVs.</p></div><div class="p0-map-arrow" aria-hidden="true">↓</div><div class="p0-map-card p0-map-card-response"><span>Response to shopper</span><p>Shortlist or comparison</p></div></article>
  <div class="p0-map-connector p0-map-connector-left" aria-hidden="true"><span>request →</span><span>← response</span></div>
  <article class="p0-map-lane p0-map-runtime"><header><h2>Workshop app / runtime</h2><p class="p0-runtime-note">Notebook kernel on the workshop server.</p></header><div class="p0-runtime-step"><strong>1</strong><div><h3>Send context + tools</h3><p>Request, instructions and tool definitions</p></div></div><div class="p0-runtime-step"><strong>2</strong><div><h3>Execute Python function</h3><p>Run the operation the model requested</p></div></div><div class="p0-runtime-step"><strong>3</strong><div><h3>Keep conversation state</h3><p>Retain the tool call and returned data</p></div></div><div class="p0-runtime-step"><strong>4</strong><div><h3>Return the tool result</h3><p>Pass it into the subsequent model call</p></div></div></article>
  <div class="p0-map-connector p0-map-connector-right" aria-hidden="true"><span>context + tools →</span><span>← tool request</span><span>tool result →</span><span>← model reply</span></div>
  <article class="p0-map-lane p0-map-model"><header><h2>Hosted model API</h2><p>The model provider’s server.</p></header><div class="p0-map-card p0-map-model-card"><span>Model call 1</span><p>Choose a tool and arguments, or answer.</p></div><div class="p0-map-arrow" aria-hidden="true">↓</div><div class="p0-map-card p0-map-model-card p0-map-card-result"><span>Subsequent model call</span><p>Use the result to answer or request another tool.</p></div></article>
</div>"""


def transfer(sid):
    match = re.search(r'<section\b[^>]*\bid="' + re.escape(sid) + r'".*?</section>', transferred, re.S)
    result = match.group(0)
    if sid == 'part0-agent':
        chart = '<div class="content"><div class="p0-agent-world">' + AGENT_MAP + '</div></div>'
        result = re.sub(r'<div class="content">.*?(?=<footer class="slide-footer">)', lambda match: chart, result, count=1, flags=re.S)
        notes = ('The shopper UI sends a request to the workshop app/runtime. The workshop runtime runs in the notebook kernel. It sends '
                 'conversation context and tool definitions to a separate hosted model API, executes the requested Python '
                 'function, keeps the returned data in conversation state, and sends that result into the subsequent model call. '
                 'The runtime then returns the model response to the shopper UI. A tool request can continue the loop. Answering '
                 'can end the user turn. Conversation state here means the message and tool history supplied to the next call. The application separately handles '
                 'durable shopper preferences.')
    else:
        notes = ('Show the separate instruction and tool-definition inputs. The requested operation is displayed in Python notation, '
                 'not as a provider protocol envelope. Python executes the function, records its result and sends the updated context '
                 'into the next model call. This is one user turn. The instruction in this conceptual drawing is teaching text; the '
                 'actual notebook instruction appears on the later agent-configuration slide. Tracing was already enabled in Part 0.')
    notes += ' Reused from part0/transfers/ with its stable ID and static diagram. Footer renumbered for this preview. No live run is claimed.'
    result = re.sub(r'<template class="speaker-notes">.*?</template>',
                    '<template class="speaker-notes"><h3>Presenter cue</h3><p>' + esc(notes) + '</p><h3>Source and preparation</h3><p>part0/transfers/part1-outline.md and part1-slides.html. Selected catalog source: search_products(query: str). Direct-Gemini/OpenRouter alignment remains with the notebook owner.</p></template>', result, flags=re.S)
    result = re.sub(r'data-time="[^"]*"', 'data-time="Agent and tool exchange"', result)
    return result


source = (ROOT / 'content/slides.html').read_text()
source = source.replace('{{introduction}}', (ROOT / 'content/introduction.html').read_text())
source = re.sub(r'\{\{transfer:([^}]+)\}\}', lambda m: transfer(m.group(1)), source)
source = re.sub(r'\{\{icon:([^}]+)\}\}', lambda m: '<span class="teaching-icon" aria-hidden="true">' + ICONS[m.group(1)] + '</span>', source)
source = re.sub(r'\{\{logo:([^}]+)\}\}', lambda m: logo_image(m.group(1)), source)
source = source.replace('{{framework_options}}', framework_options())
source = re.sub(r'\{\{code:([^}]+)\}\}', lambda m: code_frame(m.group(1)), source)
source = source.replace('{{first_prompt}}', esc(first_prompt)).replace('{{second_prompt}}', esc(second_prompt))
assert first_prompt, 'Expected the recorded original request'
request_blocks = (
    '<div class="p1-request-message"><p class="p1-message-label">Turn 1 · Search request</p>'
    '<p class="p1-message-copy">“' + esc(first_prompt) + '”</p>'
    '<p class="p1-message-note">The ranking preference belongs to this first turn.</p></div>'
    '<div class="p1-request-message p1-follow-up-message"><p class="p1-message-label">Turn 2 · Follow-up</p>'
    '<p class="p1-message-copy">“How do those two compare? Which would you buy?”</p>'
    '<p class="p1-message-note">The same runner and session retain the shortlist for this follow-up.</p></div>'
)
source = source.replace('{{first_prompt_blocks}}', request_blocks)
source = source.replace('{{second_prompt_opening}}', esc(second_prompt.partition('. ')[0].rstrip('.') + '.'))
source = source.replace('{{search_query}}', esc(query)).replace('{{search_count}}', str(count))
source = source.replace('{{call_query}}', esc(first_calls[0]['args']['query']))
source = source.replace('{{crew}}', image_data('fox-notebook-shopping-v2.png'))
source = source.replace('{{tools_art}}', image_data('agent-tools-title-v1.png'))
source = source.replace('{{capabilities_art}}', image_data('ecommerce-agent-in-store-v2.png'))
source = source.replace('{{request_art}}', image_data('fox-tv-request-upright-v2.png'))
source = source.replace('{{trace_first}}', image_data('evidence/turn-1-tool-call.png'))
for i, product in enumerate(recorded_products):
    for key, value in product.items():
        source = source.replace('{{product' + str(i+1) + ':' + key + '}}', esc(value))
    source = source.replace('{{product' + str(i+1) + ':id}}', esc(second_calls[i]['args']['product_id']))
    rating = float(product['rating'])
    stars = ('<span class="p1-product-rating"><span class="p1-rating-stars" aria-hidden="true">★★★★★'
             '<span style="width:' + str(rating / 5 * 100) + '%">★★★★★</span></span>'
             '<strong>' + esc(product['rating']) + '</strong><span class="sr-only"> out of 5 stars</span></span>')
    source = source.replace('{{product' + str(i+1) + ':stars}}', stars)
rows = ''.join('<tr><th scope="row">' + esc(row[0]) + '</th>' + ''.join('<td data-label="' + esc(recorded_products[i]['short_name']) + '">' + esc(value) + '</td>' for i, value in enumerate(row[1:])) + '</tr>' for row in comparison)
source = source.replace('{{comparison_rows}}', rows)
if re.search(r'\{\{[^}]+\}\}', source):
    raise ValueError('Unresolved template field')

sequences = json.loads((ROOT / 'content/sequences.json').read_text())


def sequence_for(sid):
    for group in sequences:
        for index, step in enumerate(group['steps'], 1):
            if step['slide'] == sid:
                return group, index
    return None


def sequence_header(group, current):
    steps = []
    for number, step in enumerate(group['steps'], 1):
        active = ' class="is-current" aria-current="step"' if number == current else ''
        steps.append(f'<li{active}><span class="p1-sequence-number">{number}</span><span>{esc(step["label"])}</span></li>')
    return (f'<div class="p1-sequence" data-sequence="{esc(group["id"])}" data-step="{current}" role="group" '
            f'aria-label="{esc(group["label"])}, step {current} of {len(steps)}" style="--sequence-count:{len(steps)}">'
            f'<div class="p1-sequence-meta"><strong>{esc(group["label"])}</strong><span>Step {current} of {len(steps)}</span></div>'
            f'<ol aria-label="Steps in {esc(group["label"])}">' + ''.join(steps) + '</ol></div>')


sections = re.findall(r'<section\b.*?</section>', source, re.S)
records, built = [], []
for index, section in enumerate(sections, 1):
    sid = re.search(r'\bid="([^"]+)"', section).group(1)
    title = html.unescape(re.sub('<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', section, re.S).group(1)))
    footer = f'<footer class="slide-footer"><span>{index}</span></footer>'
    if '<footer' in section:
        section = re.sub(r'<footer\b.*?</footer>', footer, section, flags=re.S)
    else:
        section = section.replace('<template class="speaker-notes">', footer + '<template class="speaker-notes">', 1)
    record = {'id': sid, 'title': title}
    sequence = sequence_for(sid)
    if sequence:
        group, current = sequence
        section = section.replace('class="slide ', 'class="slide p1-sequenced ', 1)
        section = section.replace('</header>', sequence_header(group, current) + '</header>', 1)
        record['sequence'] = {'id': group['id'], 'step': current, 'total': len(group['steps'])}
    records.append(record)
    built.append(section)
assert len(records) == len(set(row['id'] for row in records))
assert {'part0-agent', 'part0-loop'}.issubset(row['id'] for row in records)

styles = [
    SHARED / "src/base.css",
    SHARED / "src/workshop-theme.css",
    ROOT / "src/transferred.css",
    ROOT / "src/part1.css",
]
css = "\n".join(path.read_text() for path in styles)
js = (ROOT / 'src/deck.js').read_text()
captures = ''.join(f'<template id="asset-{name}"><img src="{image_data("evidence/" + name + ".png")}" alt="Recorded Phoenix capture from the saved notebook: {esc(name)}"></template>' for name in ('turn-1-tool-call', 'turn-2-detail-calls'))
capture_js = """document.querySelectorAll('[data-capture]').forEach(button => {button.addEventListener('click', () => {const img=document.querySelector('#asset-'+button.dataset.capture).content.querySelector('img');document.querySelector('#capture-image').src=img.src;document.querySelector('#capture-image').alt=img.alt;document.querySelector('#capture').showModal();});});document.querySelector('#close-capture').addEventListener('click',()=>document.querySelector('#capture').close());"""
page = '''<!doctype html><html lang="en" data-theme="storybook"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Local standalone Part 1 preview: agents, Python function tools, data flow, framework responsibilities and a recorded shopping-agent example."><title>Part 1 · Agents and function tools</title><style>''' + css + '''</style></head><body>
<a class="skip-link" href="#stage">Skip to slide</a>
<nav class="toolbar" aria-label="Presentation controls"><span class="toolbar-title">Part 1 · Agents and function tools</span><div class="toolbar-actions"><button id="previous" aria-label="Previous slide">←</button><span id="counter"></span><button id="next" aria-label="Next slide">→</button><button id="show-overview">Slides</button><button id="show-notes">Notes</button><label class="theme-label">Theme <select id="theme"><option value="storybook">Workshop</option><option value="light">Light</option><option value="dark">Dark</option><option value="system">System</option></select></label></div></nav>
<main id="stage" tabindex="-1" aria-label="Part 1 slides"><div id="slides">''' + ''.join(built) + '''</div></main>
<div class="view-status"><span id="current-title"></span></div><div class="progress" aria-hidden="true"><span id="progress-bar"></span></div><div id="slide-announcement" class="sr-only" role="status" aria-live="polite"></div>
<dialog id="overview" aria-labelledby="overview-title"><div class="dialog-header"><h2 id="overview-title">Choose a slide</h2><button id="close-overview">Close</button></div><div id="overview-list"></div></dialog>
<dialog id="notes" aria-labelledby="notes-title"><div class="dialog-header"><h2 id="notes-title">Speaker notes</h2><button id="close-notes">Close</button></div><div id="notes-body"></div></dialog>
<dialog id="capture" aria-labelledby="capture-title"><div class="dialog-header"><h2 id="capture-title">Recorded Phoenix capture · saved notebook run</h2><button id="close-capture">Close</button></div><img id="capture-image" alt=""></dialog>''' + captures + '<script>' + js + capture_js + '</script></body></html>'
output = ROOT / 'preview/part1-preview.html'
output.parent.mkdir(exist_ok=True)
output.write_text(page)
manifest = {'status': 'Local preview revised from 2026-12-04 browser comments; user visual review pending', 'slides': records,
            'code': codes, 'notebook_sha256': code_snapshot['notebook_sha256'], 'source_sha256': sha((ROOT / 'content/slides.html').read_bytes()),
            'art_sha256': sha((SHARED / 'assets/shopping-crew-associate-v4.png').read_bytes()),
            'historical_evidence': True, 'model_calls_made': 0, 'preview_sha256': sha(page.encode())}
manifest['sequences'] = sequences
manifest['framework_logos'] = LOGOS
manifest['source_files'] = {str(path.relative_to(ROOT)): sha(path.read_bytes()) for path in (ROOT / 'content/slides.html', ROOT / 'content/introduction.html', ROOT / 'content/sequences.json', ROOT / 'assets/framework-logos.json')}
(ROOT / 'preview-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'output': str(output), 'frames': len(records), 'bytes': len(page.encode())}))
