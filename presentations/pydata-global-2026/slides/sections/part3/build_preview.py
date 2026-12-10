#!/usr/bin/env python3
"""Build the editable offline Part 3 preview."""
import base64
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SHARED = ROOT.parent / "shared"
source = (ROOT / 'content/slides.html').read_text()
icons = json.loads((ROOT / 'assets/teaching-icons.json').read_text())
source = re.sub(r'\{\{icon:([^}]+)\}\}', lambda item:
                '<span class="teaching-icon memory-icon" aria-hidden="true">' + icons[item[1]] + '</span>', source)
def inline_image(match):
    filename, alt = match.groups()
    image = ROOT / 'assets' / filename
    mime = {'.png': 'image/png', '.svg': 'image/svg+xml', '.webp': 'image/webp'}[image.suffix]
    data = base64.b64encode(image.read_bytes()).decode('ascii')
    return f'<img src="data:{mime};base64,{data}" alt="{html.escape(alt, quote=True)}">'

source = re.sub(r'\{\{image:([^|}]+)\|([^}]*)\}\}', inline_image, source)
styles = [
    SHARED / "src/base.css",
    SHARED / "src/workshop-theme.css",
    ROOT / "src/memory.css",
]
css = "\n".join(path.read_text() for path in styles)
js = (ROOT / 'src/deck.js').read_text()
page='''<!doctype html><html lang="en" data-theme="storybook"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="PyData Global 2026 · Memory and personalization."><title>Part 3 · Memory and personalization</title><style>'''+css+'''</style></head><body>
<a class="skip-link" href="#stage">Skip to slide</a>
<nav class="toolbar" aria-label="Presentation controls"><span class="toolbar-title">Part 3 · Memory and personalization</span><div class="toolbar-actions"><button id="previous" aria-label="Previous slide">←</button><span id="counter"></span><button id="next" aria-label="Next slide">→</button><button id="show-overview">Slides</button><button id="show-notes">Notes</button><label class="theme-label">Theme <select id="theme"><option value="storybook">Workshop</option><option value="light">Light</option><option value="dark">Dark</option><option value="system">System</option></select></label></div></nav>
<main id="stage" tabindex="-1" aria-label="Memory and personalization slides"><div id="slides">'''+source+'''</div></main>
<div class="view-status"><span id="current-title"></span></div><div class="progress" aria-hidden="true"><span id="progress-bar"></span></div><div id="slide-announcement" class="sr-only" role="status" aria-live="polite"></div>
<dialog id="overview" aria-labelledby="overview-title"><div class="dialog-header"><h2 id="overview-title">Choose a slide</h2><button id="close-overview">Close</button></div><div id="overview-list"></div></dialog>
<dialog id="notes" aria-labelledby="notes-title"><div class="dialog-header"><h2 id="notes-title">Speaker notes</h2><button id="close-notes">Close</button></div><div id="notes-body"></div></dialog><script>'''+js+'''</script></body></html>'''
out = ROOT / 'preview'
out.mkdir(exist_ok=True)
target = out / 'part3-preview.html'
target.write_text(page)
frames = re.findall(r'<section class="slide memory-slide" id="([^"]+)">\s*<header class="slide-header">(?:<p class="eyebrow[^\"]*">[^<]*</p>)?<h1>(.*?)</h1>', source)
assert len(frames) == len({sid for sid, _ in frames}) == 5
manifest = {
    'status': 'Part 3 review draft',
    'preview_sha256': hashlib.sha256(page.encode()).hexdigest(),
    'slides': [{'id': sid, 'title': title} for sid, title in frames],
}
(ROOT / 'preview-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(f'{target} · {len(frames)} slides')
