#!/usr/bin/env python3
"""Rebuild the accepted offline closing section with Python standard library only."""
from pathlib import Path
import base64, hashlib, html, json, re

ROOT = Path(__file__).resolve().parent
SHARED = ROOT.parent / "shared"
slides = ROOT
out = ROOT / 'preview'
out.mkdir(parents=True, exist_ok=True)
outline = (ROOT / 'content/closing-and-references-outline.md').read_text()
css = (ROOT / 'src/closing.css').read_text()
js = (ROOT / 'src/deck.js').read_text()

def image(name,alt):
    shared_art = SHARED / "assets" / name
    art = shared_art if shared_art.is_file() else ROOT / "assets" / name
    data = base64.b64encode(art.read_bytes()).decode()
    return f'<figure class="closing-art"><img src="data:image/png;base64,{data}" alt="{html.escape(alt,quote=True)}"></figure>'

def block(number):
    body=outline.split(f'## C.{number} — ',1)[1].split('\n## ',1)[0]
    title=body.split('**Exact visible title**',1)[1].split('**Exact visible text',1)[0].strip()
    content=re.split(r'\*\*Exact visible text(?: and link labels)?\*\*',body,1)[1].split('**Visual cue:**',1)[0].strip()
    return title,content

transition_title,_=block(0)
recap_title,recap=block(1)
refs_title,refs=block(3)
materials_title,materials=block(4)
thanks_title,thanks=block(5)
icons=json.loads((slides/'assets/teaching-icons.json').read_text())
recap_icons=['messages-square','eye','network','database','circle-check']
recap_topics=[line[2:] for line in recap.splitlines() if line.startswith('- ')]
recap_body='<ul class="closing-recap-list">'+''.join('<li><span class="teaching-icon" aria-hidden="true">'+icons[symbol]+'</span><span>'+html.escape(topic)+'</span></li>' for symbol,topic in zip(recap_icons,recap_topics))+'</ul>'
def resource_link_text(text):
    return re.sub(
        r'\[([^\]]+)\]\(((?:https://|\.\./)[^)]+)\)',
        lambda match: f'<a href="{match[2]}" target="_blank" rel="noopener noreferrer">{match[1]}</a>',
        html.escape(text),
    )


def resource_list(content):
    entries = []
    for line in content.splitlines():
        if line.startswith('- '):
            label, details = line[2:].split(': ', 1)
            entries.append(f'<div class="closing-resource"><h2>{resource_link_text(label)}</h2><p>{resource_link_text(details)}</p></div>')
    return '<div class="closing-resources">' + ''.join(entries) + '</div>'


items=[
    ('closing-transition',transition_title,image('checkout-tv-oat-milk-v1.png','At checkout, the fox shopper has a boxed television and oat milk in the cart and waves goodbye to the upright robot associate.'),'Close the shopping story: the fox waves goodbye with TV and oat milk, then recap. Checkout is a narrative illustration; the workshop does not place an order or execute payment.'),
    ('closing-recap',recap_title,recap_body,'Outcome-focused recap, replacing the separate generic takeaway. Participants run complete supplied cells; no live coding is implied. Skills is included at the user\'s suggestion but remains conditional on its delivered teaching scope. Simple memory refers to the small shopper-preference path. Tracing starts with the first run.'),
    ('closing-references',refs_title,resource_list(refs),'Point to the first-party DoorDash posts on the assistant architecture, memory, evaluation and shopping interface. Anthropic provides a separate commerce-agent guide and reference blueprint.'),
    ('closing-materials',materials_title,resource_list(materials),'Share the workshop materials index. The local setup instructions are for attendees who want to run the examples with their own OpenRouter key.'),
    ('closing-questions',thanks_title,'<div class="closing-split thanks-split"><div class="closing-followup"><p class="closing-question">'+html.escape(thanks)+'</p><a href="https://npatta01.github.io/adk-agent/">npatta01.github.io/adk-agent</a></div>'+image('audience-expert-fox-v2.png','The familiar fox confidently coordinates two friendly assistant robots from a laptop at a workbench.')+'</div>','Thank attendees and invite questions. Return to the familiar fox coordinating assistants, connecting to the experienced-builder vignette on the audience slide. This playful bookend does not claim that the workshop certifies expertise. The separate Conclusion checkout still closes the TV and milk shopping story; earlier cover/thanks art remains historical source.')
]
sections=[]
for n,(sid,title,body,note) in enumerate(items,1):
    extra_class=' closing-transition' if sid=='closing-transition' else ''
    sections.append(f'<section class="slide closing-preview{extra_class}" id="{sid}" data-time="Closing draft"><header class="slide-header"><h1>{html.escape(title)}</h1></header><div class="content">{body}</div><footer class="slide-footer"><span>{n}</span></footer><template class="speaker-notes"><p>{html.escape(note)}</p></template></section>')

page='''<!doctype html><html lang="en" data-theme="storybook"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Local draft preview of the PyData Global 2026 tutorial closing section."><title>PyData closing draft</title><style>'''+css+'''</style></head><body>
<a class="skip-link" href="#stage">Skip to slide</a>
<nav class="toolbar" aria-label="Presentation controls"><span class="toolbar-title">Closing preview · wording under review</span><div class="toolbar-actions"><button id="previous" aria-label="Previous slide">←</button><span id="counter"></span><button id="next" aria-label="Next slide">→</button><button id="show-overview">Slides</button><button id="show-notes">Notes</button><label class="theme-label">Theme <select id="theme"><option value="storybook">Workshop</option><option value="light">Light</option><option value="dark">Dark</option><option value="system">System</option></select></label></div></nav>
<main id="stage" tabindex="-1" aria-label="Closing slides"><div id="slides">'''+''.join(sections)+'''</div></main>
<div class="view-status"><span id="current-title"></span></div><div class="progress" aria-hidden="true"><span id="progress-bar"></span></div><div id="slide-announcement" class="sr-only" role="status" aria-live="polite"></div>
<dialog id="overview" aria-labelledby="overview-title"><div class="dialog-header"><h2 id="overview-title">Choose a slide</h2><button id="close-overview">Close</button></div><div id="overview-list"></div></dialog>
<dialog id="notes" aria-labelledby="notes-title"><div class="dialog-header"><h2 id="notes-title">Speaker notes</h2><button id="close-notes">Close</button></div><div id="notes-body"></div></dialog><script>'''+js+'''</script></body></html>'''
(out/'closing-preview.html').write_text(page)
(ROOT/'preview-manifest.json').write_text(json.dumps({'source':'content/closing-and-references-outline.md','outline_sha256':hashlib.sha256(outline.encode()).hexdigest(),'slides':[{'id':item[0],'title':item[1]} for item in items],'status':'December 10 browser review with a separate materials slide'},indent=2)+'\n')
print(json.dumps({'output':str(out/'closing-preview.html'),'slides':len(items),'bytes':len(page.encode())}))
