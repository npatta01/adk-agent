#!/usr/bin/env python3
"""Check the assembled HTML and source fidelity without opening a browser."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import hashlib
import json
import re
import runpy
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FULL_DECK = ROOT/'pydata-shopping-agent-full.html'
ASSEMBLY_ATTRS = {'data-assembly', 'data-section-status', 'data-section-label',
                  'data-contents-key', 'data-contents-label', 'data-frame-kind'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.resources, self.images = [], [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            self.ids.append(a['id'])
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        if tag == 'img':
            self.images.append(a)
        if tag in ('img', 'script', 'link', 'iframe', 'audio', 'video'):
            self.resources.extend(a[k] for k in ('src', 'href') if a.get(k))


class FrameEvents(HTMLParser):
    """Compare content, Notes, images and attributes independently of footer numbering."""
    def __init__(self, base, notes):
        super().__init__()
        self.base, self.notes = base, notes
        self.stack, self.events, self.skip = [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.skip:
            self.skip += 1
            return
        if tag == 'template' and a.get('class') == 'speaker-notes' and not self.notes:
            self.skip = 1
            return
        a = {k: v for k, v in a.items() if k not in ASSEMBLY_ATTRS}
        href = a.get('href')
        if href:
            u = urlsplit(href)
            if u.path and not u.scheme and not u.netloc:
                a['href'] = str((self.base / unquote(u.path)).resolve()) + ('#'+u.fragment if u.fragment else '')
        self.events.append(('start', tag, sorted(a.items())))
        if tag not in ('area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if self.skip:
            self.skip -= 1
            return
        self.events.append(('end', tag))
        if self.stack:
            self.stack.pop()

    def handle_data(self, data):
        if self.skip or not data.strip():
            return
        if 'footer' in self.stack and data.strip().isdigit():
            data = '<frame-number>'
        self.events.append(('text', data))


def frames(page):
    return {re.search(r'\bid="([^"]+)"', value).group(1): value
            for value in re.findall(r'<section\b.*?</section>', page, re.S)}


def verify():
    config = json.loads((ROOT/'deck-config.json').read_text())
    page = FULL_DECK.read_text()
    document = Document(); document.feed(page)
    actual = frames(page)
    assert len(actual) == config['main_slides']
    assert list(actual) == [s['id'] for s in config['slides']]
    assert len(document.ids) == len(set(document.ids)), 'Duplicate HTML IDs'
    assert not re.search(r'\{\{[^}]+\}\}', page), 'Unresolved template'
    assert all(u.startswith('data:') or (not urlsplit(u).scheme and not urlsplit(u).netloc) for u in document.resources), 'External runtime resource'
    assert all('alt' in image for image in document.images), 'Missing image alternative'
    assert not re.search(r'@import\b|url\([\s\'"]*(?:https?:|//)', re.search(r'<style>(.*?)</style>', page, re.S).group(1)), 'External CSS resource'

    links = 0
    for href in document.links:
        u = urlsplit(href)
        if u.scheme or u.netloc:
            continue
        if not u.path:
            assert not u.fragment or u.fragment in document.ids or u.fragment in config.get('aliases', {}), href
            continue
        target = (ROOT/unquote(u.path)).resolve()
        assert target.is_file(), 'Missing local link: '+href
        if u.fragment and target.suffix == '.html':
            destination = Document(); destination.feed(target.read_text())
            assert u.fragment in destination.ids, 'Missing local fragment: '+href
        links += 1

    render_source = runpy.run_path(str(ROOT / "src/current_deck.py"))["render_source"]
    compared, notes_compared, excluded = 0, 0, []
    for section in config['sections']:
        if 'source' not in section:
            continue
        folder = (ROOT/section['source']).resolve()
        source_page = folder/section['preview']
        section_page, manifest, _ = render_source(section)
        source_frames = frames(section_page)
        for sid, value in source_frames.items():
            if sid == config['contents']['initial_id']:
                continue  # The parent intentionally owns the clickable agenda.
            notes = 'class="speaker-notes"' in value
            expected = FrameEvents(source_page.parent, notes); expected.feed(value)
            observed = FrameEvents(ROOT, notes); observed.feed(actual[sid])
            assert expected.events == observed.events, 'Section content/Notes changed: '+sid
            compared += 1
            notes_compared += int(notes)
        for row in manifest.get('supporting_preview', {}).get('slides', []):
            assert row['id'] not in actual, 'Supporting frame entered the main sequence: '+row['id']
            excluded.append(row['id'])

    routes = config['contents']['items']
    contents = [s for s in config['slides'] if s['kind'] == 'contents']
    for slide in contents:
        frame = actual[slide['id']]
        assert frame.count('aria-current="step"') == 1
        for item in routes:
            assert 'href="#'+item['target']+'"' in frame
            assert item['target'] in actual
        active = re.search(r'<a\b[^>]*aria-current="step"[^>]*>', frame).group(0)
        assert 'data-contents-key="'+slide['contents_key']+'"' in active
    for name, digest in config['source_files'].items():
        assert sha(ROOT.parent/name) == digest, 'Source drift: '+name

    html_before = FULL_DECK.read_bytes()
    legacy_route = ROOT/'pydata-shopping-agent.html'
    redirect_before = legacy_route.read_bytes()
    manifest_before = (ROOT/'deck-config.json').read_bytes()
    subprocess.run(['python3', str(ROOT/'build.py')], check=True, capture_output=True)
    assert FULL_DECK.read_bytes() == html_before
    assert legacy_route.read_bytes() == redirect_before
    assert (ROOT/'deck-config.json').read_bytes() == manifest_before
    with tempfile.TemporaryDirectory(prefix='pydata-assembly-source-') as temporary:
        dest = Path(temporary)/'conference'; (dest/'slides').mkdir(parents=True)
        for name in ('build.py', 'assembly.json', 'src/current_deck.py', 'src/current-deck.js', 'src/current-deck.css', 'src/opening_setup.py', 'content/in-progress.html'):
            p = dest/'slides'/name; p.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT/name, p)
        shutil.copytree(
            ROOT / "sections",
            dest / "slides/sections",
            ignore=shutil.ignore_patterns("review", "preview", "preview-manifest.json", "__pycache__"),
        )
        subprocess.run(['python3', str(dest/'slides/build.py')], check=True, capture_output=True)
        assert (dest/'slides'/FULL_DECK.name).read_bytes() == html_before
        assert (dest/'slides/deck-config.json').read_bytes() == manifest_before

    report = {'source_checks_passed': True, 'slides': config['main_slides'],
              'section_content_comparisons': compared,
              'section_notes_comparisons': notes_compared,
              'contents_frames': len(contents), 'section_links': len(contents)*len(routes),
              'pending_markers': config['in_progress_sections'],
              'supporting_frames_excluded': excluded, 'local_links_checked': links,
              'source_fingerprints': len(config['source_files']),
              'repeat_and_portable_builds_byte_identical': True,
              'preview_sha256': sha(FULL_DECK),
              'browser_rendering': 'unverified; no browser attempted after recorded source-chat policy rejection',
              'browser_interactions': 'unverified', 'live_model_or_judge_calls': 0}
    output = ROOT/'review/current-assembly'; output.mkdir(parents=True, exist_ok=True)
    (output/'part4-integration.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    verify()
