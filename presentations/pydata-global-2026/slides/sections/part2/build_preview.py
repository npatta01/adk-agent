#!/usr/bin/env python3
"""Build the scoped Part 2 preview without network or notebook execution."""
import ast
import base64
import hashlib
import html
import io
import json
import keyword
import re
import textwrap
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SHARED = ROOT.parent / "shared"
sha = lambda data: hashlib.sha256(data).hexdigest()
icons = json.loads((SHARED / 'assets/teaching-icons.json').read_text())
source = (ROOT / 'content/slides.html').read_text()
client_source = (ROOT / 'content/examples/mcp_client.py').read_text()
adk_source = (ROOT / 'content/examples/adk_product_agent.py').read_text()
skill_source = (ROOT / 'content/examples/product-research/SKILL.md').read_text()
for path in (ROOT / 'content/examples').rglob('*.py'):
    compile(path.read_text(), str(path), 'exec')
client_excerpt_start = client_source.index('            available =')
client_excerpt = textwrap.dedent(client_source[client_excerpt_start:client_source.index('            return available')]).rstrip()
client_setup = textwrap.dedent(client_source[client_source.index('    async with'):client_excerpt_start]).rstrip()
adk_excerpt = textwrap.dedent(adk_source[adk_source.index('    mcp_tools ='):adk_source.index('    return agent')]).rstrip()
skill_name = re.search(r'^name: .+$', skill_source, re.M).group(0)
skill_description = re.search(r'^description: .+$', skill_source, re.M).group(0)
skill_excerpt = '---\n' + skill_name + '\n' + skill_description + '\n---\n\n' + skill_source[skill_source.index('# Procedure'):skill_source.index('\n## Grounding')].strip()
server_excerpt = """from fastmcp import FastMCP

mcp = FastMCP("Catalog")

@mcp.tool()
async def search_products(query: str):
    \"\"\"Search for products using a natural-language query.\"\"\"
    return await products.search(query)"""
compile(server_excerpt, "mcp-server", "exec")
snippets = {
    'mcp-server': {'language': 'python', 'text': server_excerpt, 'source': 'FastMCP teaching example using the search interface from services/ecommerce-demo-api/ecommerce_demo_api/mcp_server.py'},
    'mcp-client': {'language': 'python', 'text': client_excerpt, 'source': 'content/examples/mcp_client.py; MCP 2.3.0 client API from service test source'},
    'skill-file': {'language': 'markdown', 'text': skill_excerpt, 'source': 'Selected fields and complete Procedure from content/examples/product-research/SKILL.md; ADK metadata omitted on slide'},
    'adk-wiring': {'language': 'python', 'text': adk_excerpt, 'source': 'content/examples/adk_product_agent.py; workshop/mcp.py and Order notebook cells 28–30 pattern'},
    'adk-setup': {'language': 'python', 'text': 'connection = StreamableHTTPConnectionParams(url=mcp_url)', 'source': 'content/examples/adk_product_agent.py'},
    'client-imports': {'language': 'python', 'text': 'from mcp import ClientSession\nfrom mcp.client.streamable_http import streamable_http_client', 'source': 'content/examples/mcp_client.py'},
    'client-setup': {'language': 'python', 'text': client_setup, 'source': 'Connection context and initialization from content/examples/mcp_client.py'},
}
(ROOT / 'content/snippets.json').write_text(json.dumps(snippets, indent=2) + '\n')


def highlight_python(code):
    lines = code.splitlines(keepends=True)
    offsets, total = [], 0
    for line in lines:
        offsets.append(total)
        total += len(line)
    offsets.append(total)
    position = lambda p: offsets[min(p[0] - 1, len(offsets) - 1)] + p[1]
    tokens = list(tokenize.generate_tokens(io.StringIO(code).readline))
    output, cursor = [], 0
    for index, token in enumerate(tokens):
        start, end = position(token.start), position(token.end)
        if end <= cursor or not token.string:
            continue
        output.append(html.escape(code[cursor:start]))
        style = None
        if token.type == tokenize.STRING:
            style = 'syn-string'
        elif token.type == tokenize.COMMENT:
            style = 'syn-comment'
        elif token.type == tokenize.NAME:
            if keyword.iskeyword(token.string):
                style = 'syn-keyword'
            elif index + 1 < len(tokens) and tokens[index + 1].string == '(':
                style = 'syn-call'
        value = html.escape(code[start:end])
        output.append(f'<span class="{style}">{value}</span>' if style else value)
        cursor = end
    output.append(html.escape(code[cursor:]))
    return ''.join(output)


def highlight_markdown(code):
    lines = []
    for line in code.splitlines(keepends=True):
        value = html.escape(line)
        if line.startswith('#') or line.strip() == '---':
            value = '<span class="syn-string">' + value + '</span>'
        elif re.match(r'^(name|description):', line):
            field, value = value.split(':', 1)
            value = '<span class="syn-call">' + field + ':</span>' + value
        elif re.match(r'^\d+\.', line):
            value = re.sub(r'^(\d+\.)', r'<span class="syn-keyword">\1</span>', value)
        lines.append(value)
    return ''.join(lines)


def render_snippet(match):
    item = snippets[match.group(1)]
    return (highlight_python if item['language'] == 'python' else highlight_markdown)(item['text'])


source = re.sub(r'\{\{snippet:([^}]+)\}\}', render_snippet, source)
section_art_path = ROOT / 'assets/robot-consults-guidance-v5.png'
section_art = section_art_path.read_bytes()
source = source.replace('{{section_art}}', 'data:image/png;base64,' + base64.b64encode(section_art).decode('ascii'))
activity_art_path = ROOT / 'assets/fox-mcp-shopping-v1.png'
activity_art = activity_art_path.read_bytes()
source = source.replace('{{activity_art}}', 'data:image/png;base64,' + base64.b64encode(activity_art).decode('ascii'))
source = re.sub(r'\{\{icon:([^}]+)\}\}', lambda m: '<span class="teaching-icon" aria-hidden="true">' + icons[m.group(1)] + '</span>', source)
if re.search(r'\{\{[^}]+\}\}', source):
    raise ValueError('Unresolved template token')

records, built = [], []
for index, section in enumerate(re.findall(r'<section\b.*?</section>', source, re.S), 1):
    sid = re.search(r'\bid="([^"]+)"', section).group(1)
    title = html.unescape(re.sub('<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', section, re.S).group(1)))
    section = section.replace('<template class="speaker-notes">', f'<footer class="slide-footer"><span>{index}</span></footer><template class="speaker-notes">', 1)
    records.append({'id': sid, 'title': title})
    built.append(section)
assert [r['id'] for r in records] == ['part2-section', 'part2-implementation', 'part2-mcp', 'part2-mcp-server', 'part2-mcp-python', 'part2-skills', 'part2-skill-mcp', 'part2-adk', 'part2-notebook']

styles = [
    SHARED / "src/base.css",
    SHARED / "src/workshop-theme.css",
    ROOT / "src/part2.css",
]
css = "\n".join(path.read_text() for path in styles)
js = (ROOT / 'src/deck.js').read_text()
page = '''<!doctype html><html lang="en" data-theme="storybook"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Local Part 2 slides: MCP tools, reusable Skill instructions and a Skill guiding the agent's MCP tool use."><title>Part 2 · MCP and Skills</title><style>''' + css + '''</style></head><body>
<a class="skip-link" href="#stage">Skip to slide</a>
<nav class="toolbar" aria-label="Presentation controls"><span class="toolbar-title">Part 2 · MCP and Skills</span><div class="toolbar-actions"><button id="previous" aria-label="Previous slide">←</button><span id="counter"></span><button id="next" aria-label="Next slide">→</button><button id="show-overview">Slides</button><button id="show-notes">Notes</button><label class="theme-label">Theme <select id="theme"><option value="storybook">Workshop</option><option value="light">Light</option><option value="dark">Dark</option><option value="system">System</option></select></label></div></nav>
<main id="stage" tabindex="-1" aria-label="Part 2 slides"><div id="slides">''' + ''.join(built) + '''</div></main>
<div class="view-status"><span id="current-title"></span></div><div class="progress" aria-hidden="true"><span id="progress-bar"></span></div><div id="slide-announcement" class="sr-only" role="status" aria-live="polite"></div>
<dialog id="overview" aria-labelledby="overview-title"><div class="dialog-header"><h2 id="overview-title">Choose a slide</h2><button id="close-overview">Close</button></div><div id="overview-list"></div></dialog>
<dialog id="notes" aria-labelledby="notes-title"><div class="dialog-header"><h2 id="notes-title">Speaker notes</h2><button id="close-notes">Close</button></div><div id="notes-body"></div></dialog>
<script>''' + js + '''</script></body></html>'''
out = ROOT / 'preview/part2-preview.html'
out.parent.mkdir(exist_ok=True)
out.write_text(page)
manifest = {'status': 'Section divider, server and client examples, Skill guidance, and the notebook handoff', 'slides': records, 'raster_images': 1, 'section_art_sha256': sha(section_art), 'preview_sha256': sha(page.encode()), 'agent_model_catalog_mcp_calls': 0, 'illustrative_flow': True, 'code_validation': 'Syntax and source-contract checks only; no live Product run'}
manifest['source_files'] = {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in [ROOT/'content/slides.html', *[ROOT/'src'/name for name in ['part2.css','deck.js']]]}
manifest['source_files'][str(section_art_path.relative_to(ROOT))] = sha(section_art)
manifest['source_files'][str(activity_art_path.relative_to(ROOT))] = sha(activity_art)
manifest['raster_images'] = 2
for path in [ROOT/'content/snippets.json', *(ROOT/'content/examples').rglob('*')]:
    if path.is_file():
        manifest['source_files'][str(path.relative_to(ROOT))] = sha(path.read_bytes())
manifest['source_files']['content/review-baseline.json'] = sha((ROOT/'content/review-baseline.json').read_bytes())
(ROOT / 'preview-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'output': str(out), 'slides': len(records), 'bytes': len(page.encode())}))
