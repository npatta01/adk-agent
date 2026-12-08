"""Derive a local, self-contained preview from the opening/setup text outline."""
from pathlib import Path
import base64
import hashlib
import html
import json
import re

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / "shared"
SLIDES = HERE
OUTLINE = SLIDES / 'content/opening-and-setup-outline.md'
OUTPUT = HERE / 'preview/opening-setup-preview.html'
ART = SHARED / 'assets/shopping-crew-retail-v5.png'
SPEAKER_PHOTO = HERE / 'assets/nidhin-pydata-2025.jpg'
source = OUTLINE.read_text()
icons = json.loads((SHARED / 'assets/teaching-icons.json').read_text())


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
    path = ART
    data = base64.b64encode(path.read_bytes()).decode()
    return '<img src="data:image/png;base64,' + data + '" alt="A fox shopper holds a phone with a natural grip and points toward two wall-mounted televisions in a retail display. A friendly teal robot associate presents the choices." width="1536" height="1024">'


def robot_portrait():
    data = base64.b64encode((SHARED / 'assets/warm-model-portrait-v1.png').read_bytes()).decode()
    return '<img class="warm-robot-portrait" src="data:image/png;base64,' + data + '" width="1312" height="1199" alt="">'


def audience_team():
    data = base64.b64encode((SHARED / 'assets/audience-expert-fox-v2.png').read_bytes()).decode()
    return '<img class="audience-team-art" src="data:image/png;base64,' + data + '" alt="The familiar fox, now an experienced agent builder, confidently coordinates two friendly assistant robots from a laptop at a workbench.">'


def speaker_photo():
    data = base64.b64encode(SPEAKER_PHOTO.read_bytes()).decode()
    return '<figure class="speaker-photo"><img src="data:image/jpeg;base64,' + data + '" alt="Portrait of Nidhin Pattaniyil from his PyData 2025 deck" width="250" height="250"></figure>'


def caption(text):
    return '<p class="caption">' + inline(text) + '</p>'


def paragraph(text, cls=''):
    return '<p' + (' class="' + cls + '"' if cls else '') + '>' + inline(text) + '</p>'


def section(identifier, heading, body, chapter='', cls='', overlay='', footer='', art=''):
    number = len(rendered) + 1
    eyebrow = '<p class="eyebrow">' + icon('circle-check') + esc(chapter) + '</p>' if chapter else ''
    header = f'<header class="slide-header">{eyebrow}<h1 id="title-{identifier}">{esc(heading)}</h1></header>'
    content = f'<div class="content">{body}</div>'
    main = '<div class="transition-band"><div class="transition-text">' + header + content + '</div><div class="transition-art" aria-hidden="true">' + art + '</div></div>' if 'section-transition' in cls.split() else header + content
    rendered.append(f'''<section class="slide {cls}" id="{identifier}" aria-labelledby="title-{identifier}" hidden>
    {main}{overlay}
    <footer class="slide-footer">{footer}<span>{number}</span></footer></section>''')


rendered = []
heading = block('W.1').split('**On-slide title**', 1)[1].split('**Visible text**', 1)[0].strip()
section('opening-title', heading, '', cls='cover', overlay='<figure class="lesson-art">' + image() + '</figure>', footer=paragraph(visible('W.1'), 'byline'))

name, role = visible('W.2').split('\n\n', 1)
section('opening-speaker', title('W.2'), '<div class="speaker-layout"><div class="speaker-copy">' + paragraph(name, 'speaker-name') + paragraph(role, 'speaker-role') + '</div>' + speaker_photo() + '</div>')

audience = visible('W.2a')
level = audience.split('\n\n', 1)[0]
fit = audience.split('**Good fit**', 1)[1].split('**How we’ll work**', 1)[0]
fit_items = re.findall(r'^- (.+)$', fit, re.M)
how = audience.split('**How we’ll work**', 1)[1].split('**May be too introductory if**', 1)[0].strip()
less = audience.split('**May be too introductory if**', 1)[1].strip()
audience_body = paragraph(level, 'audience-level') + '<div class="audience-layout"><div class="audience-fit"><h2>Good fit</h2><ul>' + ''.join('<li>' + inline(text) + '</li>' for text in fit_items) + '</ul><h2>How we’ll work</h2>' + paragraph(how) + '</div><div class="audience-advanced">' + '<figure class="audience-mentor">' + audience_team() + '</figure><h2>May be too introductory if</h2>' + paragraph(less) + '</div></div>'
section('opening-audience', title('W.2a'), audience_body)

outcomes = visible('W.3')
items = re.findall(r'^- (.+)$', outcomes, re.M)
small_match = re.search(r'Small caption: “(.*?)”', outcomes)
rows = ''.join('<li>' + icon(symbol) + paragraph(text) + '</li>' for symbol, text in zip(['messages-square', 'eye', 'network', 'database', 'circle-check'], items))
section('opening-outcomes', title('W.3'), '<ul class="opening-outcomes">' + rows + '</ul>' + (caption(small_match.group(1)) if small_match else ''))

agenda = visible('W.4')
items = re.findall(r'^\d+\. (.+)$', agenda, re.M)
agenda_icons = ['book-open', 'messages-square', 'wrench', 'eye', 'network', 'database', 'circle-check', 'messages-square']
rows = ''.join('<li>' + icon(symbol) + paragraph(text) + '</li>' for symbol, text in zip(agenda_icons, items))
section('opening-agenda', title('W.4'), '<ol class="opening-route">' + rows + '</ol>')

flow = '<div class="setup-flow">' + '<span class="setup-arrow" aria-hidden="true">→</span>'.join('<div>' + icon(symbol) + '</div>' for symbol in ['book-open', 'braces', 'circle-check']) + '</div>'
section('setup', title('S.1'), '', cls='section-transition setup-divider', art=flow)

setup = visible('S.2')
items = re.findall(r'^\d+\. (.+)$', setup, re.M)
small = re.search(r'Small caption: “(.*?)”', setup).group(1)
username = re.search(r'Username guidance: “(.*?)”', setup).group(1)
steps = '<ol class="setup-steps">' + ''.join('<li>' + inline(text) + '</li>' for text in items) + '</ol>'
notebook = '<figure class="notebook-picture" aria-label="Illustration of the JupyterHub entry point and Notebook 0; not an application screenshot"><div class="browser-bar"><i></i><i></i><i></i><span>JupyterHub</span></div><div class="notebook-file">' + icon('book-open') + '<strong>Notebook 0</strong></div><div class="notebook-run" aria-hidden="true"><span>▶</span></div></figure>'
section('setup-open', title('S.2'), '<div class="setup-layout"><div class="setup-copy">' + steps + paragraph(username, 'username-guidance') + '<a class="workshop-url" href="https://search-workshop.np-training.dev/" target="_blank" rel="noopener noreferrer">search-workshop.np-training.dev ↗</a>' + caption(small) + '</div>' + notebook + '</div>', chapter='Setup')

ready = visible('S.3').split('\n\n')
section('setup-ready', title('S.3'), '<div class="ready-layout"><div class="ready-copy">' + paragraph(ready[0], 'ready-instruction') + paragraph(ready[1], 'ready-help') + '</div><div class="ready-symbol" aria-hidden="true">' + icon('circle-check') + '</div></div>', chapter='Setup')

# The audience slide already states the prerequisites; B.1 is retired.

transition = source.split('## Transition into Part 0', 1)[1].split('## Items to settle', 1)[0]
heading = transition.split('**Section title**', 1)[1].split('**Visible text**', 1)[0].strip()
section('part0-transition', heading, '', cls='section-transition part0-handoff', art='<div class="context-divider-art"><div class="context-divider-inputs"><span>Earlier messages</span><span>New question</span></div><span class="context-divider-arrow">→</span><figure>' + robot_portrait() + '<figcaption>LLM</figcaption></figure><span class="context-divider-arrow">→</span><span class="context-divider-output">Response</span></div>')

# Preserve the stylesheet separator in the accepted preview.
base_css = (SHARED / 'src/base.css').read_text() + '\n' + (SHARED / 'src/workshop-theme.css').read_text() + '\n\n\n'
custom_css = r'''
.toolbar { justify-content:space-between; }
.toolbar-title { color:var(--muted);font-size:13px; }
.preview-tag { color:var(--muted);font-size:11px;letter-spacing:.06em;text-transform:uppercase; }
.view-status { max-width:none;width:auto;margin:8px 24px 0;font-size:12px; }
.slide-header h1 { max-width:1100px; }
.cover .slide-header { margin-top:12px;width:100%;max-width:none; }
.cover .slide-header h1 { font-size:46px;line-height:1.12;max-width:1100px; }
.cover .content { margin-top:30px; }
.cover .content:empty { display:none; }
.cover .byline { font-size:20px;line-height:1.5; }
.cover .slide-footer { margin-top:auto;justify-content:space-between;align-items:flex-end; }
.cover>.lesson-art { display:block;position:absolute;top:50%;left:50%;right:auto;transform:translate(-50%,-50%);width:min(78%,560px);height:auto;aspect-ratio:3/2; }
.cover>.lesson-art img { display:block;width:100%;height:auto;max-height:none;object-fit:contain; }
.speaker-copy { display:flex;flex-direction:column;gap:22px;max-width:780px;z-index:1; }
.speaker-layout { display:grid;grid-template-columns:minmax(0,1fr) 250px;align-items:center;gap:65px; }
.speaker-photo { width:250px;margin:0; }
.speaker-photo img { display:block;width:100%;height:auto;border-radius:14px;border:1px solid var(--line); }
.speaker-name { font-family:Georgia,serif;font-size:44px;line-height:1.12;color:var(--ink); }
.speaker-role { font-size:31px;color:var(--teal); }
#opening-speaker .slide-header h1 { font-size:58px; }
.speaker-symbol { position:absolute;right:85px;top:235px;display:flex;align-items:center;gap:12px;color:var(--teal); }
.speaker-symbol>.teaching-icon:first-child svg { width:125px;height:125px;stroke-width:1.2; }
.speaker-symbol>.teaching-icon:last-child { border:1px solid var(--line);border-radius:50%;padding:16px;background:var(--tint);margin-top:110px;margin-left:-25px; }
.speaker-symbol>.teaching-icon:last-child svg { width:44px;height:44px; }
.audience-level { color:var(--teal);font-size:28px;font-weight:600; }
.audience-layout { display:grid;grid-template-columns:1.15fr 1fr;gap:65px;align-items:start; }
.audience-fit { display:flex;flex-direction:column;gap:20px; }
.audience-layout h2 { font-family:inherit;font-size:23px;letter-spacing:-.02em;color:var(--teal); }
.audience-fit ul { margin:0 0 5px;padding-left:27px;font-size:25px;line-height:1.45; }
.audience-fit li+li { margin-top:12px; }
.audience-fit li::marker { color:var(--teal); }
.audience-fit p,.audience-advanced p { font-size:25px;line-height:1.45; }
.audience-advanced { border-top:3px solid var(--warm);padding-top:21px;display:flex;flex-direction:column;gap:20px; }
.audience-advanced>.teaching-icon { align-self:flex-start;color:var(--warm); }
.audience-advanced h2 { color:var(--warm); }
.outcome-lead { font-size:26px;color:var(--muted); }
.opening-outcomes { list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:24px 42px; }
.opening-outcomes li { display:grid;grid-template-columns:50px 1fr;gap:17px;align-items:start;padding-top:20px;border-top:1px solid var(--line); }
.opening-outcomes li>.teaching-icon { background:var(--tint);color:var(--teal);border-radius:12px;width:49px;height:49px; }
.opening-outcomes li:nth-child(3)>.teaching-icon { background:var(--warm-bg);color:var(--warm); }
.opening-outcomes li:nth-child(4)>.teaching-icon { color:var(--purple);background:var(--code); }
.opening-outcomes p { font-size:25px;line-height:1.35; }
#opening-outcomes .content { gap:30px; }
#opening-outcomes .caption { max-width:1000px;font-size:19px;line-height:1.5; }
.opening-route { list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:14px; }
.opening-route li { display:grid;grid-template-columns:47px 1fr;align-items:center;gap:15px; }
.opening-route li>.teaching-icon { width:42px;height:42px;border-radius:11px;background:var(--tint);color:var(--teal); }
.opening-route li>.teaching-icon svg { width:27px;height:27px; }
.opening-route li:nth-child(2)>.teaching-icon { background:var(--code);color:var(--purple); }
.opening-route li:nth-child(3)>.teaching-icon { background:var(--warm-bg);color:var(--warm); }
.opening-route li:nth-child(5)>.teaching-icon { background:var(--code);color:var(--purple); }
.route-number { color:var(--teal);font-size:17px;font-weight:600;border-bottom:1px solid var(--line);padding-bottom:6px; }
.opening-route p { font-size:26px;line-height:1.35; }
.trace-caption { display:flex;align-items:center;gap:12px;color:var(--teal);font-size:20px;margin-top:7px; }
.trace-caption svg { width:25px;height:25px; }
.setup-flow { display:flex;align-items:center;justify-content:space-between;gap:25px; }
.setup-divider .slide-header h1 { font-size:72px; }
.setup-flow>div { display:flex;flex-direction:column;align-items:center;gap:28px;flex:1; }
.setup-flow>div>.teaching-icon { width:125px;height:125px;border-radius:50%;background:var(--tint);color:var(--teal); }
.setup-flow>div:nth-of-type(2)>.teaching-icon { background:var(--warm-bg);color:var(--warm); }
.setup-flow>div:nth-of-type(3)>.teaching-icon { background:var(--code);color:var(--purple); }
.setup-flow svg { width:58px;height:58px;stroke-width:1.5; }
.setup-flow p { font-family:Georgia,serif;font-size:43px; }
.setup-arrow { color:var(--muted);font-size:39px;padding-bottom:70px; }
.setup-layout { display:grid;grid-template-columns:1.2fr .8fr;gap:50px;align-items:center; }
.setup-copy { display:flex;flex-direction:column;gap:28px; }
.setup-steps { margin:0;padding-left:32px;font-size:27px;line-height:1.45; }
.setup-steps li+li { margin-top:22px; }
.setup-steps li::marker { color:var(--teal);font-weight:600; }
.setup-copy .caption { font-size:18px;line-height:1.5; }
.workshop-url { align-self:flex-start;border:1px solid var(--line);border-radius:9px;padding:10px 16px;font-size:20px;color:var(--blue);overflow-wrap:anywhere;text-underline-offset:.2em; }
.audience-wizard { font-size:48px;line-height:1.2;letter-spacing:.08em; }
.notebook-picture { background:var(--surface);border:2px solid var(--line);border-radius:16px;overflow:hidden;min-height:285px;transform:rotate(2deg);box-shadow:10px 12px 0 var(--tint); }
.browser-bar { padding:17px 18px;display:flex;gap:6px;align-items:center;border-bottom:1px solid var(--line);background:var(--code); }
.browser-bar i { width:7px;height:7px;border-radius:50%;background:var(--line); }
.browser-bar span { margin-left:12px;font-size:16px;color:var(--muted); }
.notebook-file { display:flex;align-items:center;justify-content:center;gap:12px;padding:36px 18px 20px;font-size:26px; }
.notebook-file svg { color:var(--teal); }
.notebook-run { display:flex;justify-content:center;padding:9px 0 34px; }
.notebook-run span { display:flex;align-items:center;justify-content:center;width:66px;height:66px;padding-left:4px;border-radius:18px;background:var(--tint);color:var(--teal);font-size:32px; }
.ready-layout { display:grid;grid-template-columns:1.5fr 1fr;gap:65px;align-items:center; }
.ready-copy { display:flex;flex-direction:column;gap:32px; }
.ready-instruction { font-size:37px;line-height:1.4; }
.ready-help { font-size:24px;color:var(--muted);max-width:620px; }
.ready-symbol { display:flex;align-items:center;justify-content:center;color:var(--teal);background:var(--tint);width:240px;height:240px;border-radius:50%;justify-self:center; }
.ready-symbol svg { width:145px;height:145px;stroke-width:1.3; }
.handoff-copy { max-width:720px;font-size:36px;line-height:1.4; }
.handoff-symbol { position:absolute;right:110px;top:260px;color:var(--teal); }
.handoff-symbol svg { width:135px;height:135px;stroke-width:1.3; }
.section-transition { justify-content:center; }
.transition-band { position:absolute;inset:0;display:block; }
.transition-text { position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:calc(100% - 104px);max-width:1100px;display:flex;flex-direction:column;align-items:center;gap:24px;text-align:center; }
.transition-text>.slide-header { width:100%;min-width:0; }
.transition-text>.slide-header h1 { margin:0 auto; }
.transition-text>.content { width:100%;flex:none;justify-content:center;min-width:0;align-items:center; }
.transition-text>.content:empty { display:none; }
.transition-art { position:absolute;left:50%;bottom:calc(50% + 140px);transform:translateX(-50%);width:calc(100% - 104px);max-width:780px;display:flex;justify-content:center;align-items:center; }
.transition-subtitle { font-size:31px;line-height:1.4;color:var(--muted); }
.section-transition .slide-footer { position:absolute;bottom:22px;left:52px;right:52px; }
.section-transition .setup-flow { gap:38px;margin:0;justify-content:center; }
.section-transition .setup-flow>div { flex:0 0 auto;gap:0;min-width:0; }
.section-transition .setup-flow>div>.teaching-icon { width:90px;height:90px; }
.section-transition .setup-flow svg { width:44px;height:44px; }
.section-transition .setup-flow p { font-size:31px; }
.section-transition .setup-arrow { font-size:29px;padding:0; }
.part0-handoff .slide-header h1 { font-size:50px;line-height:1.16; }
.part0-handoff .content { flex-direction:column;align-items:center; }
.section-transition .handoff-symbol { position:static;align-self:center;margin:0;flex:0 0 auto; }
.section-transition .handoff-symbol svg { width:78px;height:78px; }
.section-transition .handoff-copy { font-size:29px;line-height:1.4;max-width:900px;text-align:center; }
.basics-list { list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:30px; }
.basics-list li { display:grid;grid-template-columns:56px 1fr;gap:22px;align-items:start;border-top:1px solid var(--line);padding-top:23px; }
.basics-list li>.teaching-icon { width:52px;height:52px;background:var(--tint);border-radius:12px;color:var(--teal); }
.basics-list h2 { font-family:inherit;font-size:25px;color:var(--teal);margin-bottom:11px; }
.basics-list p { font-size:27px;line-height:1.4; }
#overview { max-width:min(940px,94vw); }
#overview-list button { text-align:left; }
@media(max-width:799px) {
 .toolbar { flex-wrap:wrap;gap:8px; }
 .toolbar-title { font-size:12px; }
 .toolbar-actions { flex-wrap:wrap; }
 .preview-tag { display:none; }
 .view-status { margin:10px 20px 24px; }
 .view-status>span:last-child { display:none; }
 .cover .slide-header { margin-top:12px;max-width:none; }
 .cover .slide-header h1 { font-size:clamp(32px,6.5vw,42px); }
 .cover>.lesson-art { position:absolute;top:50%;left:50%;width:min(78%,560px);height:auto; }
 .cover>.lesson-art img { max-height:none; }
 .cover .content { margin-top:0; }
 .cover .byline { font-size:18px; }
 .cover .slide-footer { margin-top:auto; }
 .speaker-name { font-size:42px; }
 .speaker-role { font-size:25px; }
 .speaker-layout { grid-template-columns:minmax(0,1fr) 220px;gap:30px; }
 .speaker-photo { width:220px; }
 #opening-speaker .slide-header h1 { font-size:42px; }
 .audience-level { font-size:24px; }
 .audience-layout { grid-template-columns:minmax(0,1fr);gap:35px; }
 .audience-fit { gap:18px; }
 .audience-layout h2 { font-size:22px; }
 .audience-fit ul,.audience-fit p,.audience-advanced p { font-size:22px; }
 .audience-advanced { padding-top:20px;gap:18px; }
 .speaker-symbol { position:static;align-self:center;gap:5px;margin:40px 0; }
 .speaker-symbol>.teaching-icon:first-child svg { width:110px;height:110px; }
 .opening-outcomes { grid-template-columns:1fr;gap:22px; }
 .opening-outcomes li { grid-template-columns:40px 1fr;gap:15px;padding-top:18px; }
 .opening-outcomes li>.teaching-icon { width:38px;height:38px; }
 .opening-outcomes li svg { width:25px;height:25px; }
 .opening-outcomes p { font-size:22px; }
 #opening-outcomes .caption { font-size:17px; }
 .outcome-lead { font-size:22px; }
 .opening-route { gap:20px; }
 .opening-route li { grid-template-columns:30px 1fr;gap:15px;align-items:start; }
 .opening-route li>.teaching-icon { width:31px;height:31px;border-radius:8px; }
 .opening-route li>.teaching-icon svg { width:22px;height:22px; }
 .opening-route p { font-size:22px; }
 .route-number { font-size:15px;margin-top:3px; }
 .trace-caption { font-size:19px; }
 .setup-divider .slide-header h1 { font-size:48px; }
 .setup-flow { flex-direction:row;gap:8px;margin:35px 0; }
 .setup-flow>div { gap:14px;min-width:0; }
 .setup-flow>div>.teaching-icon { width:clamp(54px,12vw,85px);height:clamp(54px,12vw,85px); }
 .setup-flow svg { width:clamp(28px,6vw,42px);height:clamp(28px,6vw,42px); }
 .setup-flow p { font-size:clamp(22px,4.7vw,32px); }
 .setup-arrow { transform:none;padding:0 0 44px;font-size:24px;line-height:1; }
 .setup-layout { grid-template-columns:minmax(0,1fr);gap:40px; }
 .setup-steps { font-size:23px;padding-left:26px; }
 .setup-copy { gap:25px; }
 .setup-copy .caption { font-size:17px; }
 .workshop-url { max-width:100%;font-size:18px; }
 .notebook-picture { min-height:240px;width:calc(100% - 15px);margin:0 8px 15px 0; }
 .notebook-file { font-size:24px;padding-top:28px; }
 .ready-layout { grid-template-columns:minmax(0,1fr);gap:40px; }
 .ready-instruction { font-size:29px; }
 .ready-help { font-size:22px; }
 .ready-symbol { width:165px;height:165px;margin:10px 0; }
 .ready-symbol svg { width:100px;height:100px; }
 .handoff-copy { font-size:28px; }
 .handoff-symbol { position:static;align-self:center;margin:45px 0; }
 .transition-text { width:calc(100% - 44px);gap:20px; }
 .transition-art { width:calc(100% - 44px);bottom:calc(50% + 125px); }
 .transition-subtitle { font-size:25px; }
 .section-transition .slide-footer { left:22px;right:22px;bottom:24px; }
 .section-transition .setup-flow { gap:24px;margin:0; }
 .section-transition .setup-flow>div>.teaching-icon { width:clamp(44px,9vw,65px);height:clamp(44px,9vw,65px); }
 .section-transition .setup-flow svg { width:31px;height:31px; }
 .section-transition .setup-flow p { font-size:25px; }
 .section-transition .setup-arrow { font-size:23px;padding:0; }
 .part0-handoff .slide-header h1 { font-size:34px; }
 .part0-handoff .content { gap:18px; }
 .section-transition .handoff-symbol svg { width:56px;height:56px; }
 .section-transition .handoff-copy { font-size:23px; }
 .basics-list { gap:25px; }
 .basics-list li { grid-template-columns:38px 1fr;gap:16px;padding-top:20px; }
 .basics-list li>.teaching-icon { width:36px;height:36px; }
 .basics-list li>.teaching-icon svg { width:25px;height:25px; }
 .basics-list h2 { font-size:23px; }
 .basics-list p { font-size:22px; }
}
@media(max-width:500px) {
 .speaker-layout { grid-template-columns:minmax(0,1fr);gap:25px;text-align:center;justify-items:center; }
 .speaker-photo { width:200px;order:-1; }
 .section-transition .setup-flow { gap:12px; }
 .section-transition .setup-flow>div>.teaching-icon { width:54px;height:54px; }
 .section-transition .setup-arrow { font-size:20px; }
 .part0-handoff .slide-header h1 { font-size:32px; }
}
@media print { .view-status,.preview-tag { display:none!important; } }
.audience-mentor {display:block;width:min(100%,290px);height:auto;margin:0 0 20px;}
.audience-team-art {display:block;width:100%;height:auto;max-height:200px;object-fit:contain;}
.warm-robot-portrait {display:block;width:100%;height:100%;object-fit:contain;}
.username-guidance {font-size:20px;line-height:1.45;max-width:620px;color:var(--muted);padding:12px 0;border-top:1px solid var(--line);}
.username-guidance strong {color:var(--teal);}
.username-guidance code {font-size:.95em;white-space:nowrap;color:var(--ink);}
.part0-handoff .transition-band {position:static;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:30px;flex:1;width:100%;}
.part0-handoff .transition-text {position:static;transform:none;width:100%;}
.part0-handoff .transition-art {position:static;transform:none;order:-1;width:100%;max-width:760px;}
.context-divider-art {display:grid;grid-template-columns:minmax(0,1fr) 28px 140px 28px minmax(0,1fr);align-items:center;gap:15px;width:100%;font-size:24px;}
.context-divider-art figure {margin:0;text-align:center;color:var(--teal);font-weight:700;}
.context-divider-art img {width:140px;height:128px;}
.context-divider-art figcaption {font-size:23px;margin-top:6px;}
.context-divider-inputs {display:grid;gap:12px;}
.context-divider-inputs span,.context-divider-output {padding:15px 17px;border:1px solid var(--line);border-radius:14px;background:var(--tint);text-align:center;line-height:1.25;}
.context-divider-inputs span:first-child {background:var(--code);}
.context-divider-arrow {color:var(--teal);text-align:center;font-size:30px;}
@media(max-width:799px){.username-guidance{font-size:18px;}.context-divider-art{grid-template-columns:minmax(0,1fr) 14px 80px 14px minmax(0,1fr);gap:6px;font-size:16px;}.context-divider-art img{width:80px;height:73px;}.context-divider-art figcaption{font-size:17px;}.context-divider-inputs span,.context-divider-output{padding:10px 5px;}.context-divider-arrow{font-size:22px;}.part0-handoff .transition-band{gap:28px;}}

'''

script = r'''
(() => {
 'use strict';
 if (location.hash === '#basics-prerequisites') history.replaceState(null, '', '#opening-audience');
const slides = [...document.querySelectorAll('.slide')];
 const ids = slides.map(s => s.id);
 const $ = id => document.getElementById(id);
 const overview = $('overview');
 const theme = $('theme');
 const media = matchMedia('(prefers-color-scheme: dark)');
 let index = Math.max(0, ids.indexOf(location.hash.slice(1)));
 const stored = (() => { try { return localStorage.getItem('pydata-opening-theme'); } catch { return null; } })();
 theme.value = ['storybook','light','dark','system'].includes(stored) ? stored : 'storybook';
 function setTheme() {
  document.documentElement.dataset.theme = theme.value === 'system' ? (media.matches ? 'dark' : 'light') : theme.value;
 }
 setTheme();
 theme.addEventListener('change', () => { setTheme(); try { localStorage.setItem('pydata-opening-theme', theme.value); } catch {} });
 media.addEventListener('change', setTheme);
 function resize() {
  document.documentElement.style.setProperty('--scale', String(Math.max(.2, Math.min((innerWidth - 48) / 1280, (innerHeight - 119) / 720))));
 }
 function render() {
  slides.forEach((slide,n) => { slide.hidden = n !== index; });
  $('previous').disabled = index === 0;
  $('next').disabled = index === slides.length - 1;
  $('counter').textContent = `${index + 1} / ${slides.length}`;
  const heading = slides[index].querySelector('h1').textContent;
  $('current-title').textContent = heading;
  $('slide-announcement').textContent = `Slide ${index + 1} of ${slides.length}: ${heading}`;
  $('progress-bar').style.width = `${100 * (index + 1) / slides.length}%`;
  document.documentElement.dataset.slide = ids[index];
  resize();
 }
 function go(n, update = true) {
  index = Math.max(0, Math.min(slides.length - 1,n));
  if(update) history.pushState(null,'',`#${ids[index]}`);
  render();
  if(innerWidth < 800) scrollTo({top:0,behavior:'instant'});
 }
 slides.forEach((slide,n) => {
  const button = document.createElement('button');
  const number = document.createElement('span');
  const heading = document.createElement('strong');
  number.textContent = String(n + 1).padStart(2,'0');
  heading.textContent = slide.querySelector('h1').textContent;
  button.append(number,heading);
  button.addEventListener('click',() => { overview.close(); go(n); });
  $('overview-list').append(button);
 });
 function showOverview() { overview.showModal(); $('overview-list').children[index].focus(); }
 $('previous').addEventListener('click',() => go(index - 1));
 $('next').addEventListener('click',() => go(index + 1));
 $('show-overview').addEventListener('click',showOverview);
 $('close-overview').addEventListener('click',() => overview.close());
 addEventListener('resize',resize);
 addEventListener('hashchange',() => go(Math.max(0,ids.indexOf(location.hash.slice(1))),false));
 addEventListener('popstate',() => go(Math.max(0,ids.indexOf(location.hash.slice(1))),false));
 document.addEventListener('keydown',event => {
  if(overview.open || event.ctrlKey || event.altKey || event.metaKey || /INPUT|TEXTAREA|SELECT/.test(event.target.tagName)) return;
  if(event.target.closest('button,a') && [' ','Enter'].includes(event.key)) return;
  const actions = {ArrowRight:() => go(index + 1),ArrowDown:() => go(index + 1),PageDown:() => go(index + 1),' ':() => go(index + 1),ArrowLeft:() => go(index - 1),ArrowUp:() => go(index - 1),PageUp:() => go(index - 1),Home:() => go(0),End:() => go(slides.length - 1),o:showOverview,O:showOverview};
  if(actions[event.key]) { event.preventDefault(); actions[event.key](); }
 });
 if(!ids.includes(location.hash.slice(1))) history.replaceState(null,'',`#${ids[0]}`);
 render();
})();
'''

manifest = {
    'outline': str(OUTLINE.relative_to(SLIDES)),
    'outline_sha256': hashlib.sha256(source.encode()).hexdigest(),
    'css_sources': ['../shared/src/base.css', '../shared/src/workshop-theme.css'],
    'art_source': '../shared/' + str(ART.relative_to(SHARED)),
    'speaker_photo': str(SPEAKER_PHOTO.relative_to(SLIDES)),
    'speaker_photo_source': 'deep-research-2025.pdf, page 2, embedded image object 22; unchanged JPEG',
    'original_art_source': 'Existing repository asset: conferences/pydata-global-2026/slides/assets/workshop/shopping-crew.png',
    'scope': 'Opening and setup preview only; no main-deck or teaching-content changes.',
    'review_status': 'Current revision from thirteen browser comments; original 2026-11-30 approval is historical.',
    'provisional': ['Actual attendee access after deployment', 'Visual review of this revision'],
    'slides': len(rendered),
}
page = '''<!doctype html><html lang="en" data-theme="storybook"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Local review preview of the PyData Global 2026 tutorial opening and follow-along setup."><title>PyData · Opening and setup preview</title><style>''' + base_css + '\n' + custom_css + '''</style></head><body>
<a class="skip-link" href="#stage">Skip to slide</a>
<nav class="toolbar" aria-label="Presentation controls"><span class="toolbar-title">Opening &amp; setup <span class="preview-tag">· Draft preview</span></span><div class="toolbar-actions"><button id="previous" aria-label="Previous slide">←</button><span id="counter"></span><button id="next" aria-label="Next slide">→</button><button id="show-overview">Slides</button><label class="theme-label">Theme <select id="theme"><option value="storybook">Workshop</option><option value="light">Light</option><option value="dark">Dark</option><option value="system">System</option></select></label></div></nav>
<main id="stage" tabindex="-1" aria-label="Opening and setup slides"><div id="slides">''' + '\n'.join(rendered) + '''</div></main>
<div class="view-status"><span id="current-title"></span><span>← → Navigate · O Slides</span></div><div class="progress" aria-hidden="true"><span id="progress-bar"></span></div><div id="slide-announcement" class="sr-only" role="status" aria-live="polite"></div>
<dialog id="overview" aria-labelledby="overview-title"><div class="dialog-header"><h2 id="overview-title">Choose a slide</h2><button id="close-overview">Close</button></div><div id="overview-list"></div></dialog>
<script type="application/json" id="preview-provenance">''' + json.dumps(manifest).replace('<','\\u003c') + '''</script><script>''' + script + '''</script></body></html>'''
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(page)
(HERE / 'preview-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'output':str(OUTPUT),'slides':len(rendered),'bytes':OUTPUT.stat().st_size,'outline_sha256':manifest['outline_sha256']}))
