"""Render the user-approved opening from canonical copy; integrate into the main deck."""
from pathlib import Path
import hashlib
import html
import json
import re

SLIDES = Path(__file__).resolve().parents[1]
OUTLINE = SLIDES / 'content/opening-and-setup-outline.md'
ART = SLIDES / 'assets/workshop/shopping-crew-associate-v4.png'
SPEAKER_PHOTO = SLIDES / 'assets/workshop/nidhin-pydata-2025.jpg'
source = OUTLINE.read_text()
icons = json.loads((SLIDES / 'assets/teaching-icons.json').read_text())


def esc(value):
    return html.escape(value, quote=True)


def inline(value):
    return re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', esc(value))


def icon(name):
    return '<span class="teaching-icon" aria-hidden="true">' + icons[name] + '</span>'


def block(identifier):
    return re.search(r'^### ' + re.escape(identifier) + r' — (.*?)(?=^### |^## |\Z)', source, re.M | re.S).group(1)


def visible(identifier):
    return block(identifier).split('**Visible text**', 1)[1].split('**Visual cue:**', 1)[0].strip()


def title(identifier):
    return block(identifier).splitlines()[0]


def image():
    return '<img src="assets/workshop/shopping-crew-associate-v4.png" alt="A smiling fox shopper looks toward a teal robot associate while pointing at a TV. The associate wears a blue vest, collared shirt, khaki trousers and STAFF badge." width="1536" height="1024">'


def speaker_photo():
    return '<figure class="speaker-photo"><img src="assets/workshop/nidhin-pydata-2025.jpg" alt="Nidhin Pattaniyil" width="250" height="250"></figure>'


def caption(text):
    return '<p class="caption">' + inline(text) + '</p>'


def paragraph(text, cls=''):
    return '<p' + (' class="' + cls + '"' if cls else '') + '>' + inline(text) + '</p>'


TIMINGS = {
    'opening-title': .25, 'opening-speaker': .5, 'opening-audience': .5,
    'opening-outcomes': .5, 'opening-agenda': .5, 'setup': .25,
    'setup-open': .5, 'setup-ready': 1.5, 'basics-prerequisites': .25,
    'part0-transition': .25,
}
NOTES = {
    'opening-title': 'Welcome attendees and introduce the shopping task briefly.',
    'opening-speaker': 'Use the supplied short bio: ML engineer in Search at Walmart.',
    'opening-audience': 'Establish the Python/basic-LLM starting point. Participants run complete cells and inspect outputs and traces.',
    'opening-outcomes': 'Introduce the five outcomes: context/tool loop, TV tracing, MCP plus a Skill, milk recall and recommendation checks. Live and replay execution evidence is tracked in the notebook receipts.',
    'opening-agenda': 'Tracing begins with the first LLM call and is inspected throughout. The later failure walkthrough is deeper diagnosis.',
    'setup': 'Invite attendees to validate their environment before the teaching begins.',
    'setup-open': 'Open https://search-workshop.np-training.dev/ and the conference-local notebooks/00_setup.ipynb. Notebook 0 is validation only; do not walk through its code. Hosted access and observed checks remain separate evidence.',
    'setup-ready': 'Run the approved four-cell Notebook 0 with notebook0_utils.py beside it. Its final cell confirms the exact model trace, then prints: ✅ If you got this far, your setup is ready! PR #37 records current execution. Previous eight-check scores are historical; actual attendee access after deployment is separate.',
    'basics-prerequisites': 'Briefly confirm the familiar Python and LLM-call starting point.',
    'part0-transition': 'Hand off to the Part 0 content under review in the main chat.',
}


def section(identifier, heading, body, chapter='', cls='', overlay='', footer='', art=''):
    eyebrow = '<p class="eyebrow">' + icon('circle-check') + esc(chapter) + '</p>' if chapter else ''
    header = f'<header class="slide-header">{eyebrow}<h1 id="title-{identifier}">{esc(heading)}</h1></header>'
    content = f'<div class="content">{body}</div>'
    main = '<div class="transition-band"><div class="transition-text">' + header + content + '</div><div class="transition-art" aria-hidden="true">' + art + '</div></div>' if 'section-transition' in cls.split() else header + content
    refs = 'approved-opening proposal'
    if identifier == 'opening-title':
        refs += ' approved-cover'
    if identifier == 'opening-speaker':
        refs += ' approved-speaker'
    rendered.append(dict(id=identifier, title=heading, body=body,
                         layout=main + overlay, footer_html=footer,
                         chapter=chapter or 'Getting started',
                         minutes=TIMINGS[identifier], refs=refs,
                         notes=NOTES[identifier], kind=('approved-opening ' + cls).strip(),
                         delivery='catch-up' if identifier == 'setup-ready' else 'explanation',
                         overlay=''))


rendered = []
heading = block('W.1').split('**On-slide title**', 1)[1].split('**Visible text**', 1)[0].strip()
section('opening-title', heading, '', cls='cover', overlay='<figure class="lesson-art">' + image() + '</figure>', footer=paragraph(visible('W.1'), 'byline'))

role = visible('W.2')
section('opening-speaker', title('W.2'), '<div class="speaker-layout"><div class="speaker-copy">' + paragraph(role, 'speaker-role') + '</div>' + speaker_photo() + '</div>')

audience = visible('W.2a')
level = audience.split('\n\n', 1)[0]
fit = audience.split('**Good fit**', 1)[1].split('**How we’ll work**', 1)[0]
fit_items = re.findall(r'^- (.+)$', fit, re.M)
how = audience.split('**How we’ll work**', 1)[1].split('**May be too introductory if**', 1)[0].strip()
less = audience.split('**May be too introductory if**', 1)[1].strip()
audience_body = paragraph(level, 'audience-level') + '<div class="audience-layout"><div class="audience-fit"><h2>Good fit</h2><ul>' + ''.join('<li>' + inline(text) + '</li>' for text in fit_items) + '</ul><h2>How we’ll work</h2>' + paragraph(how) + '</div><div class="audience-advanced">' + icon('gauge') + '<h2>May be too introductory if</h2>' + paragraph(less) + '</div></div>'
section('opening-audience', title('W.2a'), audience_body)

outcomes = visible('W.3')
items = re.findall(r'^- (.+)$', outcomes, re.M)
small_match = re.search(r'Small caption: “(.*?)”', outcomes)
rows = ''.join('<li>' + icon(symbol) + paragraph(text) + '</li>' for symbol, text in zip(['wrench', 'eye', 'database', 'circle-check'], items))
section('opening-outcomes', title('W.3'), '<ul class="opening-outcomes">' + rows + '</ul>' + (caption(small_match.group(1)) if small_match else ''))

agenda = visible('W.4')
items = re.findall(r'^\d+\. (.+)$', agenda, re.M)
agenda_icons = ['book-open', 'messages-square', 'wrench', 'network', 'database', 'eye', 'messages-square']
rows = ''.join('<li>' + icon(symbol) + paragraph(text) + '</li>' for symbol, text in zip(agenda_icons, items))
section('opening-agenda', title('W.4'), '<ol class="opening-route">' + rows + '</ol>')

flow = '<div class="setup-flow">' + '<span class="setup-arrow" aria-hidden="true">→</span>'.join('<div>' + icon(symbol) + '</div>' for symbol in ['book-open', 'braces', 'circle-check']) + '</div>'
section('setup', title('S.1'), '', cls='section-transition setup-divider', art=flow)

setup = visible('S.2')
items = re.findall(r'^\d+\. (.+)$', setup, re.M)
small = re.search(r'Small caption: “(.*?)”', setup).group(1)
steps = '<ol class="setup-steps">' + ''.join('<li>' + inline(text) + '</li>' for text in items) + '</ol>'
notebook = '<figure class="notebook-picture" aria-label="Illustration of the JupyterHub entry point and Notebook 0; not an application screenshot"><div class="browser-bar"><i></i><i></i><i></i><span>JupyterHub</span></div><div class="notebook-file">' + icon('book-open') + '<strong>Notebook 0</strong></div><div class="notebook-run" aria-hidden="true"><span>▶</span></div></figure>'
section('setup-open', title('S.2'), '<div class="setup-layout"><div class="setup-copy">' + steps + '<div class="url-placeholder" aria-label="Placeholder: attendee JupyterHub link is still to be added">[JupyterHub link]</div>' + caption(small) + '</div>' + notebook + '</div>', chapter='Setup')

ready = visible('S.3').split('\n\n')
section('setup-ready', title('S.3'), '<div class="ready-layout"><div class="ready-copy">' + paragraph(ready[0], 'ready-instruction') + paragraph(ready[1], 'ready-help') + '</div><div class="ready-symbol" aria-hidden="true">' + icon('circle-check') + '</div></div>', chapter='Setup')

basics = visible('B.1')
rows = []
for label, symbol in [('Python', 'braces'), ('LLM calls', 'messages-square'), ('New today', 'book-open')]:
    text = basics.split('**' + label + '**', 1)[1].split('**', 1)[0].strip()
    rows.append('<li>' + icon(symbol) + '<div><h2>' + esc(label) + '</h2>' + paragraph(text) + '</div></li>')
section('basics-prerequisites', title('B.1'), '<ul class="basics-list">' + ''.join(rows) + '</ul>')

transition = source.split('## Transition into Part 0', 1)[1].split('## Items to settle', 1)[0]
heading = transition.split('**Section title**', 1)[1].split('**Visible text**', 1)[0].strip()
section('part0-transition', heading, '', cls='section-transition part0-handoff', art='<div class="handoff-symbol">' + icon('messages-square') + '</div>')


SUPERSEDED = {'start', 'audience', 'learning-objectives', 'route', 'follow-along'}
LEGACY_TIMINGS = {'llm': .5, 'model-call': .5, 'prompt': .5, 'instructions': .5, 'chatbot': .5}


def integrate(existing):
    """Replace only the superseded opening; keep all remaining lesson copy."""
    remaining = [dict(frame) for frame in existing if frame['id'] not in SUPERSEDED]
    # Reserve five minutes for the approved opening within the existing envelope.
    # These legacy foundation allocations remain provisional until Part 0 review.
    for frame in remaining:
        if frame['id'] in LEGACY_TIMINGS:
            frame['minutes'] = LEGACY_TIMINGS[frame['id']]
        if frame['id'] == 'recap':
            frame['body'] = next(item['body'] for item in rendered if item['id'] == 'opening-agenda')
            frame['kind'] = 'approved-opening'
            frame['refs'] += ' approved-opening'
            frame['notes'] = 'Provisional recap synchronized with the accepted opening agenda. Closing copy is under review in its own chat.'
    return [dict(frame) for frame in rendered] + remaining
