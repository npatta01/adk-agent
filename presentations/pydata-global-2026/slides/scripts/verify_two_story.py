#!/usr/bin/env python3
"""Check the integrated teaching contract without invoking a browser or service."""
import base64
import hashlib
from html import unescape
import io
import json
import re
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT.parent
SECTIONS = ROOT / 'sections'
page = (ROOT / 'pydata-shopping-agent-full.html').read_text()
config = json.loads((ROOT / 'deck-config.json').read_text())
frames = {re.search(r'\bid="([^"]+)"', s)[1]: s for s in re.findall(r'<section\b.*?</section>', page, re.S)}
plain = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()
checks = {}
def check(name, condition):
    checks[name] = bool(condition)
    assert condition, name

check('68_frames_and_no_pending', len(frames) == config['main_slides'] == 68 and config['in_progress_sections'] == 0)
check('cover_still_first', config['slides'][0]['id'] == 'opening-title')
old_art_sha = '8957c72e7a5ca541c5ffbf60a3d07aef4f3ff85309c8e190957e6104ba956bdf'
check('original_v4_source_preserved', hashlib.sha256((SECTIONS/'shared/assets/shopping-crew-associate-v4.png').read_bytes()).hexdigest() == old_art_sha)
new_cover_sha = hashlib.sha256((SECTIONS/'shared/assets/shopping-crew-retail-v5.png').read_bytes()).hexdigest()
for sid in ['opening-title']:
    images = re.findall(r'src="data:image/png;base64,([^"]+)"', frames[sid])
    check(sid + '_corrected_retail_art', any(hashlib.sha256(base64.b64decode(v)).hexdigest() == new_cover_sha for v in images))
check('playful_audience', 'audience-mentor' in frames['opening-audience'] and 'audience-team-art' in frames['opening-audience'] and '🤖' not in frames['opening-audience'])
expert_fox_sha = hashlib.sha256((SECTIONS/'shared/assets/audience-expert-fox-v2.png').read_bytes()).hexdigest()
for sid in ['opening-audience', 'closing-questions']:
    images = re.findall(r'src="data:image/png;base64,([^\"]+)"', frames[sid])
    check(sid + '_expert_fox_bookend', any(hashlib.sha256(base64.b64decode(v)).hexdigest() == expert_fox_sha for v in images))
outcomes = frames['opening-outcomes'].split('<template')[0]
check('five_actual_outcomes', outcomes.count('<li>') == 5 and all(v in plain(outcomes) for v in ['LLM context', 'product search', 'MCP', 'grocery preferences', 'LLM rubric']))
check('hub_is_clickable', 'href="https://search-workshop.np-training.dev/"' in frames['setup-open'])
check('notebook_zero_path', 'presentations/pydata-global-2026/notebooks/00_setup.ipynb' in frames['setup-open'])
check('no_hub_placeholder', '[JupyterHub link]' not in page and 'url-placeholder' not in frames['setup-open'])
first_call = frames['part0-history']
check('model_bot_and_label', 'p0-model-face' in first_call and 'p0-warm-model' in first_call and 'LLM' in plain(first_call))
check('merged_first_call_copy', all(value in plain(first_call.split('<template', 1)[0]) for value in (
    'Turn 1 — One LLM call', '20 tokens', '30 tokens', 'Example token counts',
    'Input context', 'How the assistant should behave', 'The current question',
    'Tokens are pieces of text', 'Our program keeps the user message and assistant response',
)))
check('first_call_bookmarks', all(
    sid not in frames and f'"{sid}": "part0-history"' in page for sid in ('part0-call', 'part0-request')
))
check('agent_title_action_image', 'p1-title-art' in frames['part1-title'] and 'several available tools' in frames['part1-title'] and 'p1-function-caption' not in frames['part1-title'].split('<template')[0])
rows = config['slides']; ids = [r['id'] for r in rows]
check('part0_sequence', [r['id'] for r in rows if r['section'] == 'part0'] == [
    'part0-history', 'part0-code', 'part0-history-turn2', 'part0-code-turn2', 'part0-notebook',
])
check('one_python_slide_per_turn', all(
    next(r['title'] for r in rows if r['id'] == sid) == title
    for sid, title in [('part0-code', 'Turn 1 in Python'), ('part0-code-turn2', 'Turn 2 in Python')]
))
followup_frame = frames['part0-code-turn2'].split('<template', 1)[0]
followup_code = unescape(re.sub(r'<[^>]+>', '', re.search(r'<code\b[^>]*>(.*?)</code>', followup_frame, re.S)[1]))
check('followup_code_shows_four_messages', re.findall(r'"role": "(\w+)"', followup_code) == [
    'system', 'user', 'assistant', 'user',
])
check('followup_code_shows_example_reply', 'Example Turn 1 reply' in followup_frame
      and 'For TVs, 4K typically means 3840 × 2160 pixels.' in followup_frame)
check('flow_checkpoint_before_walkthrough', ids[ids.index('part1-request') - 1] == 'contents-part1-flow' and ids[ids.index('part1-walkthrough') - 1] == 'part1-request')
flow = rows[ids.index('part1-request'):ids.index('contents-part2')]
check('flow_chapter_highlight', all(r['contents_key'] == 'part1-flow' for r in flow))
check('concepts_chapter_highlight', all(r['contents_key'] == 'part1' for r in rows[ids.index('part1-title'):ids.index('contents-part1-flow')]))
check('parts_2_to_4_unchanged', all(k in [r['key'] for r in config['contents']['items']] for k in ['part2', 'part3', 'part4']))
check('eight_contents_topics', len(config['contents']['items']) == 8)
for key in ['part1', 'part1-flow', 'part2', 'part3', 'part4']:
    sid = 'contents-' + key
    check(sid + '_current', 'aria-current="step"' in frames[sid] and 'data-contents-key="' + key + '"' in frames[sid])
check('milk_recommendation_no_list_write', all('Add oat milk to my list' not in frames[sid] for sid in ['part3-save-recall', 'part3-compare']))
check('memory_example_without_footer_disclaimer', 'Illustrative comparison' not in frames['part3-compare'] and 'Example catalog query' in frames['part3-compare'] and 'does not promise a different winner' in frames['part3-compare'])
one_meaning = frames['part4-same-meaning'].split('<template', 1)[0]
check('same_meaning_follows_two_recommendations', ids[ids.index('part4-evaluation') + 1] == 'part4-same-meaning'
      and one_meaning.count('class="p4-pair-row"') == 2 and one_meaning.count('$70') == 2)
check('evaluation_checks_before_notebook', ids[ids.index('part4-checks') + 1] == 'part4-criteria')
check('availability_stays_in_evidence', 'availability' not in plain(frames['part4-evaluation'].split('<template', 1)[0]).lower()
      and 'Availability: not addressed' in frames['part4-evidence'])
check('tv_answer_example_without_caption', 'Illustrative answer excerpts' not in frames['part4-evaluation'].split('<template', 1)[0])
for sid in ['part4-invocation', 'part4-judge-input', 'part4-judge-verdict', 'part4-cases', 'part4-recovery', 'part4-judge-check', 'part4-result-states', 'part4-results']:
    check(sid + '_stays_supporting', sid not in frames)
art_paths = [
    'shared/assets/shopping-crew-retail-v5.png',
    'shared/assets/warm-model-portrait-v1.png',
    'shared/assets/audience-expert-fox-v2.png',
    'part1/assets/agent-tools-title-v1.png',
    'part1/assets/ecommerce-agent-in-store-v2.png',
    'part1/assets/fox-tv-request-upright-v2.png',
    'part1/assets/fox-notebook-shopping-v2.png',
    'part2/assets/robot-consults-guidance-v5.png',
    'part2/assets/fox-mcp-shopping-v1.png',
    'part3/assets/milk-preference-recall-v1.png',
    'part4/assets/agent-judge-natural-arms-v3.png',
    'closing/assets/checkout-tv-oat-milk-v1.png',
]
for relative in art_paths:
    raw = (SECTIONS/relative).read_bytes()
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        check(relative + '_transparent_asset', im.mode == 'RGBA' and im.getextrema()[-1][0] == 0)
    check(relative + '_actually_embedded', base64.b64encode(raw).decode() in page)
check('twelve_distinct_active_images', len({hashlib.sha256((SECTIONS/p).read_bytes()).hexdigest() for p in art_paths}) == 12)
check('generic_outcomes_no_case_names', 'TV search' not in outcomes and 'milk brand' not in outcomes)
check('unique_username_guidance', all(v in frames['setup-open'] for v in ['unique username', 'GitHub handle', 'workshop password']))
check('phoenix_viewer_sign_in', all(v in frames['setup-open'] for v in [
    'href="https://phoenix.np-training.dev/login"', 'viewer email and password from the instructor',
]))
check('minimal_setup_success_copy', all('✅ If you got this far, your setup is ready!' in frames[sid]
                                       for sid in ['setup-open', 'setup-ready']))
check('duplicate_prerequisites_retired', 'basics-prerequisites' not in frames and config['contents']['items'][0]['key']=='setup')
check('retired_bookmark_alias', '"basics-prerequisites": "opening-audience"' in page)
check('part0_custom_context_illustration', all(v in frames['part0-transition'] for v in ['context-divider-art','Earlier messages','New question','Response','warm-robot-portrait']))
check('mcp_activity_after_code', ids[ids.index('part2-adk')+1]=='part2-notebook')
check('mcp_activity_notebook_and_inspection', all(v in frames['part2-notebook'] for v in ['03_mcp_skills.ipynb','Run the supplied cells','Open the trace','Skill loading','Compare with Python tools']))
chat = frames['part3-context'].split('<template', 1)[0]
check('same_prompt_in_both_chats', chat.count('Find plant-based milk.') == 2
      and chat.count('Which brand would you like?') == 2
      and chat.index('Find plant-based milk.') < chat.index('I like Oatly oat-based milk.'))
recall = frames['part3-save-recall'].split('<template', 1)[0]
check('divider_between_visits', recall.index('App-saved visit') < recall.index('recall-phase-divider') < recall.index('Fresh chat'))
check('explicit_memory_handoffs', all(v in frames['part3-save-recall'] for v in ['add_session_to_memory', 'load_memory', 'Find plant-based milk.']))
check('separate_agent_and_evaluator', all(v in frames['part4-section'] for v in ['p4-evaluator-scene','Shopping agent','Evaluator','judge robes','Checks against criteria']))
check('speaker_about_me_name_in_body', '<h1 id="title-opening-speaker">About me</h1>' in frames['opening-speaker'] and plain(frames['opening-speaker'].split('<template')[0]).count('Nidhin Pattaniyil') == 1)
check('tv_request_before_route', 'Find two highly rated 55-inch 4K TVs under $400.' in frames['part1-request'] and 'p1-request-layout' in frames['part1-request'] and 'p1-shopper' not in frames['part1-walkthrough'].split('<template')[0])
check('shortlist_exact_ratings_and_stars', all(value in frames['part1-shortlist'] for value in ['p1-rating-stars', '4.4', '4.7', '11,451', '80 reviews', '$248.00', '$318.00']))
check('ecommerce_choices_remain_conceptual', all(value in frames['part1-ecommerce'] for value in [
    'p1-tools-map', 'search_products(query)', 'get_product_details(product_id)', 'get_order(order_id)',
]) and 'uses search + item details' not in frames['part1-ecommerce'].split('<template', 1)[0])
mcp_divider = frames['part2-section'].split('<template', 1)[0]
check('mcp_divider_introduces_the_section', all(value in mcp_divider for value in ['Skills', 'Agent app', 'MCP', 'Tool server', 'p2-divider-map'])
      and not any(value in mcp_divider for value in ('p2-skills-server-map', 'search_products', 'Publishes tools')))
check('numbered_lesson_dividers', all('workshop-section-number' in frames[sid].split('<template', 1)[0]
      for sid in ['part0-transition', 'part1-title', 'part1-request', 'part2-section', 'part3-section', 'part4-section']))
check('judge_has_visible_criteria', all(value in frames['part4-section'].split('<template')[0] for value in ['p4-criteria-card','Tool use','Coverage','Clarity','Submits an answer']))
check('conclusion_fox_checkout', all(value in frames['closing-transition'] for value in ['fox shopper','boxed television and oat milk','waves goodbye','upright robot']))
check('request_labels_followup', 'follow-up' in plain(frames['part1-request'].split('<template', 1)[0]).lower()
      and 'How do those two compare? Which would you buy?' in frames['part1-request'])
check('notebook_two_handoff', '02_function_tools.ipynb' in frames['part1-notebook'].split('<template', 1)[0])
check('agent_loop_responsibilities', all(label in plain(frames['part0-agent'].split('<template', 1)[0]) for label in [
    'Shopper UI', 'Workshop app / runtime', 'Hosted model API', 'Execute Python function', 'Subsequent model call',
]))
check('shopper_roles_in_activities', all('fox shopper' in frames[sid].lower().split('<template')[0] and 'human attendee' not in frames[sid].lower().split('<template')[0] for sid in ['part1-notebook','part2-notebook']))
check('search_result_handling_cases', all(value in frames['part2-implementation'].split('<template')[0] for value in ['Too many matches','No matches','Unclear request','Unavailable item','Narrow the query','Broaden or clarify','Ask a question','Offer alternatives']))
check('distinct_mcp_activity_image', 'Same search · different tool connections' in frames['part2-notebook'] and 'p2-skills-server-map' not in frames['part2-notebook'])
check('store_context_in_tool_scene', 'Inside a retail store' in frames['part1-ecommerce'])
check('detail_turn_badge_removed_not_provenance', 'Recorded notebook output · Turn 2' not in frames['part1-details'].split('<template')[0] and 'older recorded comparison' in frames['part1-details'])
check('memory_source_in_notes_only', 'How Ask DoorDash uses these signals' not in frames['part3-persistence'].split('<template')[0] and 'building-ask-doordash-part-two-intelligence' in frames['part3-persistence'].split('<template')[1])
mcp_start = ids.index('part2-mcp')
check('mcp_server_then_client', ids[mcp_start:mcp_start + 3] == ['part2-mcp', 'part2-mcp-server', 'part2-mcp-python'])
server_frame = frames['part2-mcp-server'].split('<template', 1)[0]
server_code = unescape(re.sub(r'<[^>]+>', '', re.search(r'<code data-snippet="mcp-server">(.*?)</code>', server_frame, re.S)[1]))
check('mcp_server_definition', all(value in server_code
      for value in ['from fastmcp import FastMCP', 'mcp = FastMCP("Catalog")', '@mcp.tool()',
                    'async def search_products(query: str)', 'return await products.search(query)']))
check('adk_filter_explanation', 'exposes only product search and product details' in plain(frames['part2-adk'].split('<template', 1)[0]))
check('phoenix_first_trace_terms', all(value in frames['setup-ready'].split('<template')[0] for value in [
    'trace', 'span', 'call_llm', 'Messages', 'execute_tool',
]))
check('notebook_two_live_followup', 'How do those two compare? Which would you buy?' in frames['part1-details'])
check('tv_walkthrough_has_no_provenance_badges', all('p1-recorded' not in frames[sid] for sid in [
    'part1-tool-execution', 'part1-search', 'part1-shortlist', 'part1-answer', 'part1-trace',
]))
speaker = re.search(r'<img src="data:image/png;base64,([^"]+)"', frames['opening-speaker'])
check('supplied_speaker_headshot', bool(speaker) and
      base64.b64decode(speaker[1]) == (SECTIONS/'opening-setup/assets/nidhin-headshot.png').read_bytes())
check('manual_mcp_and_detail_names', all(value in frames['part2-mcp-python'] for value in [
    'Python chooses the tool', 'get_product_details', 'product_details',
]))
check('notebook_four_actual_comparison', all(value in frames['part3-compare'] for value in [
    '04_memory.ipynb', 'Find plant-based milk.', 'load_memory', 'search_products',
]))
notebook_five = frames['part4-criteria'].split('<template', 1)[0]
check('notebook_five_handoff', all(value in notebook_five for value in ['05_evaluate.ipynb', 'Phoenix', 'trace']))
check('framework_neutral_checks', not any(
    value in frames[sid].split('<template', 1)[0]
    for sid in ['part4-checks', 'part4-criteria']
    for value in ['CorrectnessEvaluator', 'ToolInvocationEvaluator', 'ToolResponseHandlingEvaluator', 'exact_match', 'preference_used']
))
references = frames['closing-references'].split('<template', 1)[0]
check('direct_doordash_readings', all(value in references for value in [
    '/building-doordash-assistant-an-engineering-overview/',
    '/building-ask-doordash-part-two-intelligence/',
    '/building-ask-doordash-part-three-evaluation/',
    '/building-ask-doordash-part-5-a-grounded-interface-for-shopping-agents/',
]))
materials = frames['closing-materials'].split('<template', 1)[0]
check('workshop_materials_own_slide', ids[ids.index('closing-references') + 1] == 'closing-materials'
      and 'Workshop notebooks' not in references
      and all(value in materials for value in ['WORKSHOP-MATERIALS.md', 'run-locally', 'Optional labs 6–7']))
zero = json.loads((COURSE/'notebooks/00_setup.ipynb').read_text())
zero_receipt = json.loads((COURSE/'notebooks/notebook0-verification.json').read_text())
check('approved_minimal_notebook0_scope', sum(c['cell_type']=='code' for c in zero['cells'])==4 and (COURSE/'notebooks/notebook0_utils.py').is_file())
check('approved_notebook0_exact_artifacts', all(hashlib.sha256((COURSE/'notebooks'/name).read_bytes()).hexdigest()==sha for name,sha in zero_receipt['artifact_sha256'].items()))
check('recap_five_matched_outcomes', frames['closing-recap'].split('<template')[0].count('<li>') == 5 and all(v in plain(frames['closing-recap']) for v in ['LLM context', 'product search', 'MCP', 'grocery preferences', 'LLM rubric']))
report = {'checks': len(checks), 'passed': sum(checks.values()), 'results': checks,
          'preview_sha256': hashlib.sha256(page.encode()).hexdigest(),
          'browser_rendering': 'unverified; no alternate route attempted after policy rejection',
          'live_calls': 0}
(ROOT / 'review/two-story-verification.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({k: v for k, v in report.items() if k != 'results'}, indent=2))
