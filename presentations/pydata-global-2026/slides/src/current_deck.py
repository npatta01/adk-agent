"""Compose canonical section builds without editing their independently owned sources."""
from pathlib import Path
from html.parser import HTMLParser
import ast
import contextlib
import hashlib
import html
import io
import json
import os
import re
import runpy
import shutil
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT / "sections/shared"
sha = lambda data: hashlib.sha256(data).hexdigest()


def split_selectors(value):
    result, start, depth, quote = [], 0, 0, None
    for i, char in enumerate(value):
        if quote:
            if char == quote and (not i or value[i-1] != '\\'):
                quote = None
        elif char in "\"'": quote = char
        elif char in '([': depth += 1
        elif char in ')]': depth -= 1
        elif char == ',' and depth == 0:
            result.append(value[start:i].strip()); start = i+1
    result.append(value[start:].strip())
    return result


def scope_selector(selector, key):
    scope = '[data-assembly="' + key + '"]'
    if re.fullmatch(r'(?::root|html)(?:\[[^\]]+\])?', selector):
        return scope if selector in (':root', 'html') else selector + ' ' + scope
    member = ':where(' + scope + ', ' + scope + ' *)'
    found = re.search(r'::[\w-]+|:(?:before|after|first-letter|first-line)\b', selector)
    pseudo = found.start() if found else -1
    return selector + member if pseudo < 0 else selector[:pseudo] + member + selector[pseudo:]


def scope_css(source, key):
    """Restrict a rule's target to the section, retaining its original specificity."""
    result, i = [], 0
    while i < len(source):
        if source[i].isspace(): result.append(source[i]); i += 1; continue
        if source.startswith('/*', i):
            end = source.index('*/', i)+2
            result.append(source[i:end]); i=end; continue
        start, quote, parens = i, None, 0
        while i < len(source):
            c = source[i]
            if quote:
                if c == quote and source[i-1] != '\\': quote = None
            elif c in "\"'": quote = c
            elif c == '(': parens += 1
            elif c == ')': parens -= 1
            elif parens == 0 and c in '{;': break
            i += 1
        if i == len(source): result.append(source[start:]); break
        if source[i] == ';': result.append(source[start:i+1]); i += 1; continue
        header = source[start:i].strip()
        begin, depth, quote = i+1, 1, None
        i += 1
        while depth:
            if source.startswith('/*', i) and not quote:
                i = source.index('*/', i)+2; continue
            c = source[i]
            if quote:
                if c == quote and source[i-1] != '\\': quote = None
            elif c in "\"'": quote = c
            elif c == '{': depth += 1
            elif c == '}': depth -= 1
            i += 1
        body = source[begin:i-1]
        if header.startswith(('@media', '@supports', '@container', '@layer')):
            result.append(header + '{' + scope_css(body, key) + '}')
        elif header.startswith('@'):
            result.append(header + '{' + body + '}')
        else:
            selectors = ','.join(scope_selector(s, key) for s in split_selectors(header))
            result.append(selectors + '{' + body + '}')
    return ''.join(result)


def render_source(entry):
    source = (ROOT / entry['source']).resolve()
    fingerprints = {}
    with tempfile.TemporaryDirectory(prefix='pydata-section-') as temporary:
        temp = Path(temporary)
        copy = temp / entry['key']
        copy.mkdir()
        shutil.copytree(SHARED, temp / "shared")
        paths = [source/'build_preview.py']
        for relative in entry.get('build_helpers', []):
            helper = (source/relative).resolve()
            assert helper.is_relative_to(source) and helper.is_file(), 'Invalid section build helper: ' + relative
            paths.append(helper)
        for folder in ('src', 'content', 'assets'):
            for path in (source/folder).rglob('*'):
                if not path.is_file() or '__pycache__' in path.parts:
                    continue
                if folder == 'assets' and path.suffix not in ('.json', '.png', '.jpg', '.svg', '.webp', '.md'):
                    continue
                paths.append(path)
        for path in paths:
            rel = path.relative_to(source)
            target = copy/rel; target.parent.mkdir(parents=True, exist_ok=True)
            data = path.read_bytes(); target.write_bytes(data)
            fingerprints[str(path.relative_to(ROOT.parent))] = sha(data)
        (copy/'preview').mkdir(exist_ok=True)
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(copy/'build_preview.py'))
        page = (copy/entry['preview']).read_text()
        manifest = json.loads((copy/'preview-manifest.json').read_text())
    assert sha(page.encode()) == entry['expected_preview_sha256'], (
        'Generated section differs from its pinned preview: ' + entry['key']
    )
    for path in paths:
        assert sha(path.read_bytes()) == fingerprints[str(path.relative_to(ROOT.parent))], 'Section changed during build'
    return page, manifest, fingerprints


def opening_notes():
    tree = ast.parse((ROOT/'src/opening_setup.py').read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'NOTES' for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError('Opening presenter cues not found')


def rebase_links(frame, entry):
    parent = (ROOT/entry['source']/entry['preview']).resolve().parent
    def rewrite(match):
        value = html.unescape(match.group(1))
        parts = urlsplit(value)
        if not value or value.startswith('#') or parts.scheme or parts.netloc:
            return match.group(0)
        target = (parent/parts.path).resolve()
        relative = os.path.relpath(target, ROOT)
        if parts.fragment: relative += '#' + parts.fragment
        return 'href="' + html.escape(relative, quote=True) + '"'
    return re.sub(r'href="([^"]*)"', rewrite, frame)


def number_frame(frame, number):
    def footer(match):
        body = match.group(2)
        matches = list(re.finditer(r'<span(?:\s[^>]*)?>\s*\d+\s*</span>', body))
        assert matches, 'Slide footer number missing'
        last = matches[-1]
        return match.group(1) + body[:last.start()] + '<span>' + str(number) + '</span>' + body[last.end():] + match.group(3)
    return re.sub(r'(<footer\b[^>]*>)(.*?)(</footer>)', footer, frame, flags=re.S)


class IDs(HTMLParser):
    def __init__(self): super().__init__(); self.ids=[]
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == 'id': self.ids.append(value)


def contents_links(items, active, icons):
    rows=[]
    for item in items:
        current=item['key']==active
        state=' class="is-current" aria-current="step"' if current else ''
        progress='<span class="contents-progress">In progress</span>' if item.get('pending') else ''
        rows.append('<li><a href="#'+item['target']+'" data-contents-key="'+item['key']+'"'+state+'>'
                    '<span class="contents-icon teaching-icon" aria-hidden="true">'+icons[item['icon']]+'</span>'
                    '<span class="contents-copy"><span class="contents-kicker">'+html.escape(item['kicker'])+
                    '<span class="contents-current">Current</span>'+progress+'</span>'
                    '<span class="contents-label">'+html.escape(item['label'])+'</span></span></a></li>')
    return '<ol class="contents-list">'+''.join(rows)+'</ol>'


def contents_frame(sid, active, contents, icons):
    return ('<section class="slide assembly-contents" id="'+sid+'">'
            '<header class="slide-header"><h1>'+html.escape(contents['title'])+'</h1>'
            '<p class="contents-instruction">Choose a section to jump ahead or revisit it.</p></header>'
            '<div class="content"><nav aria-label="Workshop sections">'+contents_links(contents['items'],active,icons)+'</nav></div>'
            '<footer class="slide-footer"><span>0</span></footer>'
            '<template class="speaker-notes"><p>Briefly orient the audience. The highlighted topic is the section we are about to begin. Every row is a working section link.</p>'
            '<p>The Contents toolbar button opens the same section menu from any slide. Placeholder sections, when present, are labelled In progress. Notebook and rehearsal status stays in the project plan.</p></template></section>')


def build():
    config = json.loads((ROOT/'assembly.json').read_text())
    common = (SHARED/'src/base.css').read_text() + '\n' + (SHARED/'src/workshop-theme.css').read_text()
    icons = json.loads((SHARED/'assets/teaching-icons.json').read_text())
    pending = (ROOT/'content/in-progress.html').read_text()
    pending = re.sub(r'\{\{icon:([^}]+)\}\}', lambda m: icons[m.group(1)], pending)
    cues = opening_notes()
    frames, records, styles, inputs, sections = [], [], [], {}, []
    inputs.update({
        str(path.relative_to(ROOT.parent)): sha(path.read_bytes())
        for path in SHARED.rglob("*") if path.is_file()
    })
    contents=config['contents']
    pending_count=sum(entry['status']=='in-progress' for entry in config['sections'])
    routes={item['target']:item for item in contents['items']}
    def append_frame(frame, entry, kind='section', contents_key=None):
        sid = re.search(r'\bid="([^"]+)"', frame).group(1)
        title = html.unescape(re.sub('<[^>]+>', ' ', re.search(r'<h1[^>]*>(.*?)</h1>', frame, re.S).group(1)))
        title = re.sub(r'\s+', ' ', title).strip()
        current=contents_key or ('part0' if sid=='part0-transition' else ('setup' if entry['key']=='opening-setup' else entry['key']))
        topic=next(item for item in contents['items'] if item['key']==current)
        if 'class="speaker-notes"' not in frame:
            note = cues[sid]
            template = '<template class="speaker-notes"><p>' + html.escape(note) + '</p><p>Source: opening-setup/content/opening-and-setup-outline.md</p></template>'
            frame = frame.replace('</section>', template + '</section>')
        frame = number_frame(frame, len(records)+1)
        owner='navigation' if kind=='contents' else entry['key']
        status='navigation' if kind=='contents' else entry['status']
        attrs = ' data-assembly="'+owner+'" data-section-status="'+status+'"'
        section_label='Section navigation' if kind=='contents' else ('Part 0 — LLM calls and context' if sid=='part0-transition' else entry['label'])
        attrs += ' data-section-label="'+html.escape(section_label,quote=True)+'" data-contents-key="'+current+'"'
        attrs += ' data-contents-label="'+html.escape(topic['label'],quote=True)+'"'
        attrs += ' data-frame-kind="'+kind+'"'
        frame = re.sub(r'(<section\b[^>]*)(>)',lambda m:m.group(1)+attrs+m.group(2),frame,count=1)
        frames.append(frame)
        records.append({'id':sid,'title':title+' — '+topic['label'] if kind=='contents' else title,'section':entry['key'],'status':status,'kind':kind,'contents_key':current,'number':len(records)+1})
    capture = ''
    for entry in config['sections']:
        start = len(records)+1
        if 'source' in entry:
            page, section_manifest, fingerprints = render_source(entry)
            inputs.update(fingerprints)
            css = re.search(r'<style>(.*?)</style>', page, re.S).group(1)
            assert css.startswith(common), 'Accepted base theme changed: ' + entry['key']
            styles.append(scope_css(css[len(common):], entry['key']))
            source_frames = re.findall(r'<section\b.*?</section>', page, re.S)
            assert len(source_frames) == entry['frames']
            declared = section_manifest['slides']
            if isinstance(declared, list):
                expected = [row['id'] for row in declared]
                assert expected == [re.search(r'\bid="([^"]+)"', f).group(1) for f in source_frames]
            else:
                assert declared == len(source_frames)
            if entry['key'] == 'part1':
                capture = re.search(r'<dialog id="capture".*?</dialog>', page, re.S).group(0)
                capture = capture.replace('id="capture"', 'id="capture" data-assembly="part1"')
                capture += ''.join(re.findall(r'<template id="asset-[^"]+".*?</template>', page, re.S))
        else:
            source_frames = [re.search(r'<section\b[^>]*\bid="' + entry['pending_id'] + r'".*?</section>', pending, re.S).group(0)]
        active_chapter = None
        for frame in source_frames:
            sid = re.search(r'\bid="([^"]+)"', frame).group(1)
            if sid in routes:
                active_chapter = routes[sid]['key']
            if sid in routes and routes[sid]['key']!='setup':
                item=routes[sid]
                append_frame(contents_frame('contents-'+item['key'],item['key'],contents,icons),entry,'contents',item['key'])
            if sid==contents['initial_id']:
                append_frame(contents_frame(sid,'setup',contents,icons),entry,'contents','setup')
            else:
                if 'source' in entry: frame=rebase_links(frame,entry)
                append_frame(frame,entry, 'pending' if entry['status']=='in-progress' else 'section', active_chapter)
        sections.append({**entry, 'first_slide':start, 'last_slide':len(records)})
    ids = [record['id'] for record in records]
    expected_total=sum(entry.get('frames',1) for entry in config['sections'])+len(contents['items'])-1
    assert len(ids) == len(set(ids)) == expected_total
    assert 'part0-agent' in ids and 'part0-loop' in ids
    aliases = {key:value for key,value in config['aliases'].items() if key not in ids}
    assert all(value in ids for value in aliases.values())
    js = (ROOT/'src/current-deck.js').read_text().replace('/* __ASSEMBLY_ALIASES__ */ {}', json.dumps(aliases))
    css = common + '\n' + '\n'.join(styles) + '\n' + (ROOT/'src/current-deck.css').read_text()
    inputs.update({str(path.relative_to(ROOT.parent)):sha(path.read_bytes()) for path in [ROOT/'assembly.json', ROOT/'content/in-progress.html', ROOT/'src/current_deck.py', ROOT/'src/current-deck.js', ROOT/'src/current-deck.css', ROOT/'src/opening_setup.py']})
    inputs = dict(sorted(inputs.items()))
    source_digest = sha(json.dumps(inputs).encode())
    page = '''<!doctype html><html lang="en" data-theme="storybook"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Current PyData workshop review deck."><meta name="source-digest" content="''' + source_digest + '''"><title>PyData · Current workshop deck</title><style>''' + css + '''</style></head><body>
<a class="skip-link" href="#stage">Skip to slide</a>
<nav class="toolbar" aria-label="Presentation controls"><span class="toolbar-title">Workshop review</span><div class="toolbar-actions"><button id="previous" aria-label="Previous slide">←</button><span id="counter"></span><button id="next" aria-label="Next slide">→</button><button id="show-overview">Contents</button><button id="show-notes">Notes</button><button id="pointer-toggle" type="button" aria-pressed="false" aria-keyshortcuts="P">Pointer <kbd aria-hidden="true">P</kbd></button><label class="theme-label">Theme <select id="theme"><option value="storybook">Workshop</option><option value="light">Light</option><option value="dark">Dark</option><option value="system">System</option></select></label></div></nav>
<main id="stage" tabindex="-1" aria-label="Workshop slides"><div id="slides">''' + ''.join(frames) + '''</div></main>
<span id="presentation-pointer" aria-hidden="true" hidden></span>
<div class="view-status"><span id="current-title"></span><span id="section-status"></span></div><div class="progress" aria-hidden="true"><span id="progress-bar"></span></div><div id="slide-announcement" class="sr-only" role="status" aria-live="polite"></div>
<dialog id="overview" aria-labelledby="overview-title"><div class="dialog-header"><h2 id="overview-title">Workshop contents</h2><div class="contents-dialog-actions"><button id="jump-to-all-slides">All slides</button><button id="close-overview">Close</button></div></div><nav id="section-contents" aria-label="Jump to a section">''' + contents_links(contents['items'],'setup',icons) + '''</nav><h3 class="all-slides-heading">All slides</h3><div id="overview-list"></div></dialog>
<dialog id="notes" aria-labelledby="notes-title"><div class="dialog-header"><h2 id="notes-title">Speaker notes</h2><button id="close-notes">Close</button></div><div id="notes-body"></div></dialog>''' + capture + '<script>' + js + '</script></body></html>'
    parser=IDs(); parser.feed(page)
    assert len(parser.ids) == len(set(parser.ids)), 'Duplicate document IDs'
    assert not re.search(r'\{\{[^}]+\}\}', page), 'Unresolved source token'
    target=ROOT/'pydata-shopping-agent-full.html'; target.write_text(page)
    manifest={'revision':config['revision'], 'status':config['status'], 'main_slides':len(records), 'appendix_slides':0, 'target_minutes':config['target_minutes'], 'minutes':None, 'sections':sections, 'slides':records, 'source_digest':source_digest, 'source_files':inputs, 'preview_sha256':sha(page.encode()), 'model_tool_calls_made':0, 'in_progress_sections':pending_count}
    manifest['responsive_adjustments'] = config.get('responsive_adjustments', {})
    manifest['contents'] = contents
    (ROOT/'deck-config.json').write_text(json.dumps(manifest, indent=2)+'\n')
    (ROOT/'TIMING.md').write_text(f'# Current review sequence\n\n{len(records)} frames, including {len(contents["items"])} contents frames and {pending_count} in-progress section marker'+('' if pending_count==1 else 's')+'. The session target is 90 minutes including questions. Section timings are not reconciled or rehearsed.\n\n| Slides | Source section | Status |\n| --- | --- | --- |\n'+''.join(f'| {s["first_slide"]}–{s["last_slide"]} | {s["label"]} | {s["status"]} |\n' for s in sections))
    print(json.dumps({'output':str(target), 'slides':len(records), 'in_progress':pending_count, 'source_digest':source_digest, 'sha256':manifest['preview_sha256']}))
    return manifest
