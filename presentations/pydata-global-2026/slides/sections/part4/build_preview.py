#!/usr/bin/env python3
"""Build the local Part 4 preview with no network or model calls."""
from pathlib import Path
import base64,contextlib,hashlib,html,io,json,keyword,re,runpy,tokenize
ROOT=Path(__file__).resolve().parent
SHARED=ROOT.parent/"shared"
sha=lambda b:hashlib.sha256(b).hexdigest()
main_source=(ROOT/'content/slides.html').read_text()
supporting_source=(ROOT/'content/supporting-slides.html').read_text()
assert len(re.findall(r'<section\b',main_source))==5
assert len(re.findall(r'<section\b',supporting_source))==8
source=main_source+'\n'+supporting_source
icons=json.loads((ROOT/'assets/teaching-icons.json').read_text())
example=ROOT/'content/examples/validate_detail_call.py'
captured=io.StringIO()
with contextlib.redirect_stdout(captured):runpy.run_path(str(example),run_name='__main__')
output=captured.getvalue().strip()
assert output=='PASS: selected IDs have detail calls'
snippets={
 'validate-detail':{'language':'python','text':'\n'.join(line for line in example.read_text().splitlines() if line.startswith('assert ')),'evidence':'Required selected-ID calls and returned-ID membership; order-independent'},
 'validate-detail-full':{'language':'python','text':example.read_text().rstrip(),'evidence':'Complete runnable offline example in Notes'},
 'judge-verdict':{'language':'json','text':json.dumps({'availability_coverage':'fail','reason':'Availability is not addressed\nor identified as missing.'},indent=2),'evidence':'Authored illustrative verdict; no model call'},
 'empty-result':{'language':'json','text':json.dumps({'count':0,'products':[]},indent=2),'evidence':'Selected fields of authored tool data'},
}
# Make the illustrative JSON readable without changing its valid copyable value.
snippets['judge-verdict']['text']='{\n  "availability_coverage": "fail",\n  "reason": "Availability omitted."\n}'

def highlight(code,language):
    if language=='json':
        return re.sub(r'("(?:[^"\\]|\\.)*")',r'<span class="syn-string">\1</span>',html.escape(code,quote=False))
    lines=code.splitlines(keepends=True); offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    pos=lambda t:offsets[min(t[0]-1,len(offsets)-1)]+t[1]
    tokens=list(tokenize.generate_tokens(io.StringIO(code).readline));out=[];cursor=0
    for i,t in enumerate(tokens):
        start,end=pos(t.start),pos(t.end)
        if end<=cursor or not t.string:continue
        out.append(html.escape(code[cursor:start]));style=None
        if t.type==tokenize.STRING:style='syn-string'
        elif t.type==tokenize.COMMENT:style='syn-comment'
        elif t.type==tokenize.NUMBER:style='syn-number'
        elif t.type==tokenize.NAME:
            if keyword.iskeyword(t.string):style='syn-keyword'
            elif i+1<len(tokens) and tokens[i+1].string=='(':style='syn-call'
        value=html.escape(code[start:end]);out.append(f'<span class="{style}">{value}</span>' if style else value);cursor=end
    out.append(html.escape(code[cursor:]));return ''.join(out)
source=re.sub(r'\{\{snippet:([^}]+)\}\}',lambda m:highlight(snippets[m.group(1)]['text'],snippets[m.group(1)]['language']),source)
source=source.replace('{{check_output}}',html.escape(output))
source=re.sub(r'\{\{icon:([^}]+)\}\}',lambda m:'<span class="teaching-icon" aria-hidden="true">'+icons[m.group(1)]+'</span>',source)
art=(ROOT/'assets/agent-judge-natural-arms-v3.png').read_bytes()
source=source.replace('{{section_art}}','data:image/png;base64,'+base64.b64encode(art).decode())
assert not re.search(r'\{\{[^}]+\}\}',source),'Unresolved template'
# Mobile table labels are derived from the real editable header text.
def label_table(match):
    table=match.group(0)
    headers=[re.sub('<[^>]+>','',v) for v in re.findall(r'<th[^>]*>(.*?)</th>',table.split('</thead>')[0],re.S)]
    def row_label(row):
        rowtext=row.group(0);idx=0
        def cell_label(cell):
            nonlocal idx
            value=cell.group(0);current=idx;idx+=1
            if value.startswith('<td'):value=value.replace('<td',f'<td data-label="{html.escape(headers[current],quote=True)}"',1)
            return value
        return re.sub(r'<(?:td|th)\b.*?</(?:td|th)>',cell_label,rowtext,flags=re.S)
    before,body=table.split('<tbody>',1)
    return before+'<tbody>'+re.sub(r'<tr>.*?</tr>',row_label,body,flags=re.S)
source=re.sub(r'<table\b.*?</table>',label_table,source,flags=re.S)
records=[];sections=[]
for n,s in enumerate(re.findall(r'<section\b.*?</section>',source,re.S),1):
    sid=re.search(r'\bid="([^"]+)"',s).group(1)
    title=html.unescape(re.sub('<[^>]+>','',re.search(r'<h1[^>]*>(.*?)</h1>',s,re.S).group(1)))
    number=n if n<=5 else n-5
    s=s.replace('<template class="speaker-notes">',f'<footer class="slide-footer"><span>{number}</span></footer><template class="speaker-notes">',1)
    records.append({'id':sid,'title':title});sections.append(s)
assert [r['id'] for r in records] == ['part4-section', 'part4-evaluation', 'part4-variation', 'part4-evidence', 'part4-criteria', 'part4-invocation', 'part4-judge-input', 'part4-judge-verdict', 'part4-cases', 'part4-recovery', 'part4-judge-check', 'part4-result-states', 'part4-results']
styles = [
    SHARED / "src/base.css",
    SHARED / "src/workshop-theme.css",
    ROOT / "src/evaluation.css",
]
css = "\n".join(path.read_text() for path in styles)
js=(ROOT/'src/deck.js').read_text()
page='''<!doctype html><html lang="en" data-theme="storybook"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Private Part 4 review: agent evaluations, deterministic validation, trajectory checks and an LLM judge."><title>Part 4 · Diagnose and evaluate</title><style>'''+css+'''</style></head><body><a class="skip-link" href="#stage">Skip to slide</a><nav class="toolbar" aria-label="Presentation controls"><span class="toolbar-title">Part 4 · Diagnose and evaluate</span><div class="toolbar-actions"><button id="previous" aria-label="Previous slide">←</button><span id="counter"></span><button id="next" aria-label="Next slide">→</button><button id="show-overview">Slides</button><button id="show-notes">Notes</button><label class="theme-label">Theme <select id="theme"><option value="storybook">Workshop</option><option value="light">Light</option><option value="dark">Dark</option><option value="system">System</option></select></label></div></nav><main id="stage" tabindex="-1" aria-label="Part 4 slides"><div id="slides">'''+''.join(sections)+'''</div></main><div class="view-status"><span id="current-title"></span></div><div class="progress" aria-hidden="true"><span id="progress-bar"></span></div><div id="slide-announcement" class="sr-only" role="status" aria-live="polite"></div><dialog id="overview" aria-labelledby="overview-title"><div class="dialog-header"><h2 id="overview-title">Choose a slide</h2><button id="close-overview">Close</button></div><div id="overview-list"></div></dialog><dialog id="notes" aria-labelledby="notes-title"><div class="dialog-header"><h2 id="notes-title">Speaker notes</h2><button id="close-notes">Close</button></div><div id="notes-body"></div></dialog><script>'''+js+'''</script></body></html>'''
all_sections=''.join(sections)
supporting=page.replace(all_sections,''.join(sections[5:]))
supporting=supporting.replace('Part 4 · Diagnose and evaluate','Part 4 · Supporting walkthrough')
supporting=supporting.replace('<div class="toolbar-actions">','<div class="toolbar-actions"><a class="p4-support-return" href="part4-preview.html#part4-criteria">Back to main slides</a>',1)
page=page.replace(all_sections,''.join(sections[:5]))
path=ROOT/'preview/part4-preview.html';path.parent.mkdir(exist_ok=True);path.write_text(page)
(ROOT/'preview/supporting-walkthrough.html').write_text(supporting)
focused = page.replace('<script>' + js, '<script>if (!location.hash) history.replaceState(null, "", "#part4-variation");</script><script>' + js, 1)
(ROOT/'preview/slide-03.html').write_text(focused)
opening = page.replace('<script>' + js, '<script>if (!location.hash) history.replaceState(null, "", "#part4-evaluation");</script><script>' + js, 1)
(ROOT/'preview/opening.html').write_text(opening)
(ROOT/'content/snippets.json').write_text(json.dumps(snippets,indent=2)+'\n')
(ROOT/'content/evidence/code-check.json').write_text(json.dumps({'source':'content/examples/validate_detail_call.py','source_sha256':sha(example.read_bytes()),'stdout':output,'model_calls':0,'network_calls':0,'input_basis':'authored returned/selected ID sets plus both exact saved detail calls'},indent=2)+'\n')
files=[ROOT/'build_preview.py',ROOT/'verify_sources.py',ROOT/'content/slides.html',ROOT/'content/supporting-slides.html',*(ROOT/'src').glob('*'),*(ROOT/'assets').glob('*'),example,ROOT/'content/snippets.json',*(ROOT/'content/evidence').glob('*.json')]
manifest={'status':'Proposed five-slide main sequence; former slides 6–13 are separate supporting material; not main-deck integration','slides':records[:5],'supporting_preview':{'path':'preview/supporting-walkthrough.html','slides':records[5:],'sha256':sha(supporting.encode())},'opening_preview':{'path':'preview/opening.html','start_slide':'part4-evaluation','sha256':sha(opening.encode())},'focused_preview':{'path':'preview/slide-03.html','start_slide':'part4-variation','sha256':sha(focused.encode())},'preview_sha256':sha(page.encode()),'section_art_sha256':sha(art),'source_files':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in files if p.is_file()},'execution':{'code_check':'executed offline; shown only in supporting material','judge_verdict':'illustrative, not executed; supporting material only','agent_catalog_model_calls':0},'timing':'unrehearsed; core ends at slide 5; actual notebook evaluator rehearsal recorded separately; delivery timing remains unrehearsed'}
(ROOT/'preview-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'output':str(path),'slides':len(records[:5]),'supporting_slides':len(records[5:]),'bytes':len(page.encode()),'code_check':output}))
