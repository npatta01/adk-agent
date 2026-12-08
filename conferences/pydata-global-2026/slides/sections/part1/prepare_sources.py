#!/usr/bin/env python3
"""Refresh the bounded source snapshot from the selected local notebook; no execution."""
import ast
import base64
import hashlib
import html
import io
import json
import keyword
import re
import subprocess
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = next(parent for parent in ROOT.parents if (parent / "workshop").is_dir())

# These are the exact source revisions used for the recorded slide excerpts.
def archived_file(revision: str, path: str) -> bytes:
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=REPO)


NOTEBOOK = archived_file(
    "de2376cd99a0239925d5b057b14155d353c1e95b",
    "future/product/notebooks/02_product_function_tools_phoenix.ipynb",
)
CATALOG = archived_file(
    "49b3bfce8171166cdb18c5523c3c399035e2d25e",
    "future/product/skills/product-shopping/scripts/product_catalog.py",
)
NOTEBOOK_SOURCE = json.loads(NOTEBOOK)
ICONS = json.loads((ROOT / 'assets/teaching-icons.json').read_text())
sha = lambda value: hashlib.sha256(value).hexdigest()
esc = lambda value: html.escape(str(value), quote=True)


def cell_code(index):
    return ''.join(NOTEBOOK_SOURCE['cells'][index]['source'])


def saved_streams(index):
    return [''.join(item.get('text', [])) for item in NOTEBOOK_SOURCE['cells'][index].get('outputs', [])
            if item.get('output_type') == 'stream' and item.get('name') == 'stdout']


def answer(index):
    prefix = 'product_function_tools_agent > '
    candidates = [value.split(prefix, 1)[1].strip() for value in saved_streams(index)
                  if prefix in value and not value.split(prefix, 1)[1].startswith('[')]
    return max(candidates, key=len)


def calls(index):
    found = []
    for value in saved_streams(index):
        for name, args in re.findall(r'\[Calling tool: (\w+)\((\{.*?\})\)\]', value):
            args = ast.literal_eval(args)
            allowed = {'query'} if name == 'search_products' else {'product_id'}
            if name not in ('search_products', 'get_product_details') or set(args) != allowed:
                raise ValueError('Unexpected saved tool interface')
            found.append({'name': name, 'args': args})
    return found


first_answer, second_answer = answer(17), answer(20)
first_calls, second_calls = calls(17), calls(20)
assert len(first_calls) == 1 and len(second_calls) == 2
first_prompt = ast.literal_eval(re.search(r'^FIRST_PROMPT = (.*)$', cell_code(17), re.M).group(1))
second_prompt = ast.literal_eval(re.search(r'^SECOND_PROMPT = (.*)$', cell_code(20), re.M).group(1))
assert "session_id='product-function-tools-session'" in cell_code(17)
assert "session_id='product-function-tools-session'" in cell_code(20)

recorded_products = []
for name, body in re.findall(r'\d+\.\s+\*\*(.*?)\*\*\s*\n(.*?)(?=\n\d+\.\s+\*\*|\Z)', first_answer, re.S):
    price = re.search(r'\*\*Price:\*\*\s*\$([\d,.]+)', body)
    rating = re.search(r'\*\*Rating:\*\*\s*([\d.]+)', body)
    reviews = re.search(r'\*\*Number of Reviews:\*\*\s*([\d,]+)', body)
    if not all((price, rating, reviews)):
        continue
    model = re.search(r'\(([^)]+)\)$', name)
    recorded_products.append({'name': name, 'short_name': name.split()[0] + ' ' + model.group(1),
                              'price': price.group(1), 'rating': rating.group(1), 'reviews': reviews.group(1)})
assert len(recorded_products) == 2
comparison = []
for line in second_answer.splitlines():
    if not line.startswith('|'):
        continue
    cells = [value.strip().replace('**', '') for value in line.strip('|').split('|')]
    if len(cells) == 3 and cells[0] in ('Price', 'Peak Brightness', 'HDMI Ports', 'Refresh Rate', 'Seller'):
        comparison.append(cells)
assert len(comparison) == 5

printed = ''.join(''.join(item.get('data', {}).get('text/plain', []))
                  for item in NOTEBOOK_SOURCE['cells'][17].get('outputs', []))
response_start = printed.index('FunctionResponse(')
count = int(re.search(r"'count': (\d+)", printed[response_start:]).group(1))
query = re.search(r"'query': '([^']+)'", printed[response_start:]).group(1)
evidence = {'status': 'historical saved notebook evidence; no new execution',
            'notebook_sha256': sha(NOTEBOOK),
            'turn1': {'prompt': first_prompt, 'calls': first_calls,
                      'selected_tool_result_fields': {'query': query, 'count': count},
                      'result_note': 'Saved repr truncates candidate dictionaries; shortlist below is model output.',
                      'model_shortlist': recorded_products, 'model_answer': first_answer},
            'turn2': {'prompt': second_prompt, 'calls': second_calls,
                      'model_comparison_excerpt': comparison, 'model_answer': second_answer}}
(ROOT / 'assets/evidence/notebook-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')

catalog_source = CATALOG.decode()
catalog_ast = ast.parse(catalog_source)
search_node = next(node for node in catalog_ast.body if isinstance(node, ast.FunctionDef) and node.name == 'search_products')
interface = '\n'.join(catalog_source.splitlines()[search_node.lineno-1:search_node.body[0].end_lineno])
agent_code = cell_code(15).split('shopping_agent = Agent(', 1)[1].split('function_tools_runner', 1)[0].rstrip()
agent_code = 'shopping_agent = Agent(' + agent_code
codes = {'interface': interface, 'agent': agent_code,
         'search_call': f'search_products(query={json.dumps(first_calls[0]["args"]["query"])})',
         'detail_calls': '\n'.join(f'get_product_details(product_id={json.dumps(call["args"]["product_id"])})' for call in second_calls)}


code_snapshot = {"notebook_sha256": sha(NOTEBOOK), "catalog_sha256": sha(CATALOG), "excerpts": codes}
(ROOT / "assets/code-excerpts.json").write_text(json.dumps(code_snapshot, indent=2) + "\n")
for index in (18, 21):
    for name, item in NOTEBOOK_SOURCE["cells"][index].get("attachments", {}).items():
        if name not in ("turn-1-tool-call.png", "turn-2-detail-calls.png"):
            continue
        data = item["image/png"]
        data = "".join(data) if isinstance(data, list) else data
        (ROOT / "assets/evidence" / name).write_bytes(base64.b64decode(data))
print(json.dumps({"status": "sanitized source snapshot refreshed", "model_calls_made": 0}))
