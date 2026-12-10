#!/usr/bin/env python3
"""Verify the local deck sources; does not execute a browser or call a model."""
from pathlib import Path
from html.parser import HTMLParser
from contextlib import redirect_stdout
import hashlib,io,json,re,runpy,shutil,subprocess,tempfile
ROOT=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
class CheckHTML(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.images=[];self.sections=[];self.notes=0;self.external=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):self.ids.append(a['id'])
        if tag=='section' and 'slide' in a.get('class','').split():self.sections.append(a['id'])
        if tag=='template' and a.get('class')=='speaker-notes':self.notes+=1
        if tag=='img':self.images.append(a)
        if tag in ('script','link','iframe','img'):
            for key in ('src','href'):
                if a.get(key,'').startswith(('http:','https:','//')):self.external.append(a[key])
manifest=json.loads((ROOT/'preview-manifest.json').read_text())
page=(ROOT/'preview/part4-preview.html').read_text()
parser=CheckHTML();parser.feed(page)
supporting=manifest['supporting_preview']
support_page=(ROOT/supporting['path']).read_text()
support_parser=CheckHTML();support_parser.feed(support_page)
checks={}
checks['seven_main_slides']=parser.sections==[v['id'] for v in manifest['slides']] and len(parser.sections)==7 and parser.sections[-1]=='part4-criteria'
checks['eight_separate_supporting_slides']=support_parser.sections==[v['id'] for v in supporting['slides']] and len(support_parser.sections)==8 and set(parser.sections).isdisjoint(support_parser.sections)
checks['unique_ids']=all(len(p.ids)==len(set(p.ids)) for p in (parser,support_parser))
checks['notes_on_every_slide']=parser.notes==7 and support_parser.notes==8
checks['all_images_have_alt']=all(x.get('alt') for p in (parser,support_parser) for x in p.images)
checks['standalone_resources']=all(not p.external for p in (parser,support_parser)) and '{{' not in page+support_page
checks['preview_hash']=sha(ROOT/'preview/part4-preview.html')==manifest['preview_sha256']
checks['supporting_hash']=sha(ROOT/supporting['path'])==supporting['sha256']
focused=manifest['focused_preview']
checks['focused_slide3_hash']=sha(ROOT/focused['path'])==focused['sha256']
checks['focused_slide3_entry']='if (!location.hash) history.replaceState(null, \"\", \"#part4-variation\");' in (ROOT/focused['path']).read_text()
checks['source_hashes']=all(sha(ROOT/path)==value for path,value in manifest['source_files'].items())
checks['unit_test_slide_removed']='part4-tests' not in parser.sections and 'unit-input' not in json.loads((ROOT/'content/snippets.json').read_text())
checks['supporting_teaching_concepts_retained']=all(v in support_parser.sections for v in ('part4-invocation','part4-judge-input','part4-result-states','part4-judge-check','part4-results'))
checks['illustrative_judge_visible']='Illustrative judge response · not a captured model result' in support_page
checks['historical_evidence_labeled']='Historical answer · selected rows' in page
checks['prepared_ids_labeled']='Prepared returned IDs' in support_page
checks['no_extra_provider_or_framework_plumbing']='AgentEvaluator' not in page+support_page and 'OPENAI_API_KEY' not in page+support_page
checks['supporting_return_link']='href="part4-preview.html#part4-criteria"' in support_page
checks['main_optional_support_link']='href="supporting-walkthrough.html#part4-invocation"' in page
checks['notebook_and_illustrative_judge_evidence_separate']='actual judge input/rubric/output remains notebook preparation' in (page+support_page) and 'Illustrative judge response · not a captured model result' in support_page
source_matrix=(ROOT/'review/industry-evaluation-sources.md').read_text()
checks['industry_source_links']=all(url in source_matrix for url in ('https://careersatdoordash.com/blog/building-ask-doordash-part-three-evaluation/','https://engineering.atspotify.com/2025/12/feedback-loops-background-coding-agents-part-3'))
code=(ROOT/'content/examples/validate_detail_call.py').read_text()
observed=io.StringIO()
with redirect_stdout(observed):runpy.run_path(str(ROOT/'content/examples/validate_detail_call.py'),run_name='__main__')
checks['code_check_output']=observed.getvalue().strip()=='PASS: selected IDs have detail calls'
bad_name=code.replace('"name": "get_product_details"','"name": "wrong_tool"')
unreturned=code.replace('detail_call_ids = {','calls.append({"name": "get_product_details", "args": {"product_id": "999999999"}})\n\ndetail_call_ids = {',1)
missing=code.replace('    {"name": "get_product_details", "args": {"product_id": "19117160038"}},\n','',1)
assert missing!=code
for name,variant in [('reject_wrong_tool',bad_name),('reject_unreturned_id',unreturned),('reject_missing_required_detail_call',missing)]:
    try:
        with redirect_stdout(io.StringIO()):exec(compile(variant,name,'exec'),{})
    except AssertionError:checks[name]=True
    else:checks[name]=False
reordered=code.replace('detail_call_ids = {','calls.reverse()\n\ndetail_call_ids = {',1)
reordered_output=io.StringIO()
with redirect_stdout(reordered_output):exec(compile(reordered,'reordered_calls','exec'),{})
checks['allow_reordered_valid_calls']=reordered_output.getvalue().strip()=='PASS: selected IDs have detail calls'
opening=manifest['opening_preview']
checks['opening_preview_hash']=sha(ROOT/opening['path'])==opening['sha256']
checks['opening_starts_at_answers']='if (!location.hash) history.replaceState(null, "", "#part4-evaluation");' in (ROOT/opening['path']).read_text()
pair_sections=[re.search(r'<section\b[^>]*id="'+sid+r'".*?</section>',page,re.S).group(0).split('<template class="speaker-notes">',1)[0] for sid in ['part4-evaluation','part4-same-meaning','part4-variation']]
checks['matched_pair_structure']=all('class="p4-matched-pair"' in b and 'class="p4-pair-given"' in b and b.count('class="p4-pair-row"')==2 for b in pair_sections)
main_visible=re.sub(r'<template class="speaker-notes">.*?</template>','',page,flags=re.S)
checks['same_meaning_after_recommendations']=parser.sections.index('part4-same-meaning')==parser.sections.index('part4-evaluation')+1
checks['checks_slide_before_criteria']=parser.sections.index('part4-checks')<parser.sections.index('part4-criteria')
checks['answer_provenance_in_notes']='Illustrative answer excerpts · human labels' not in main_visible and 'illustrative answer excerpts use recorded product values and human labels' in page
checks['framework_class_names_hidden_from_audience']=all(name not in main_visible for name in ('CorrectnessEvaluator','ToolInvocationEvaluator','ToolResponseHandlingEvaluator','exact_match','preference_used'))
checks['notebook_handoff_layout']='class="p4-notebook-layout"' in main_visible and '05_evaluate.ipynb' in main_visible and main_visible.count('class="p4-notebook-steps"')==1
checks['section_number_class']='class="eyebrow workshop-section-number"' in main_visible

# Standard-library builder must work outside the shared checkout as a portable bundle.
with tempfile.TemporaryDirectory(prefix='pydata-part4-rebuild-') as temp:
    target=Path(temp)/'part4'
    shutil.copytree(ROOT.parent/'shared', target.parent/'shared')
    shutil.copytree(ROOT,target,ignore=shutil.ignore_patterns('preview','review','output','__pycache__'))
    subprocess.run(['python3',str(target/'build_preview.py')],capture_output=True,text=True,check=True)
    checks['portable_byte_identical_rebuild']=sha(target/'preview/part4-preview.html')==sha(ROOT/'preview/part4-preview.html')
    checks['portable_focused_slide3_rebuild']=sha(target/focused['path'])==sha(ROOT/focused['path'])
    checks['portable_opening_rebuild']=sha(target/opening['path'])==sha(ROOT/opening['path'])
    checks['portable_supporting_rebuild']=sha(target/supporting['path'])==sha(ROOT/supporting['path'])
report={'ok':all(checks.values()),'kind':'source/code/portability checks only','checks':checks,'frames':len(parser.sections),'supporting_frames':len(support_parser.sections),'execution':{'code_check':'executed; supporting only','negative_code_controls':3,'valid_reordered_control':1,'agent_calls':0,'catalog_calls':0,'judge_calls':0},'browser_rendering':'unverified; local file navigation rejected by browser security policy; no alternate browser route attempted','screenshot_count':0}
(ROOT/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
assert report['ok']
