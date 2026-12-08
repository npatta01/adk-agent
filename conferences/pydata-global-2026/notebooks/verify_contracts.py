"""Focused negative controls for teaching evidence, scope and live-path parsing."""
import ast
import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock, patch

from pydata_course import memory_case, load_fixture
from pydata_course.memory import ScopedMemoryStore
from pydata_course.observations import check_detail_calls, check_requested_coverage
from pydata_course import live

HERE = Path(__file__).resolve().parent
COURSE = HERE.parent
sys.path.insert(0, str(HERE.parents[2]))

class CourseContracts(unittest.TestCase):
    def test_exact_historical_answers(self):
        original=json.loads((COURSE/'slides/sections/part1/assets/evidence/notebook-evidence.json').read_text())
        fixture=load_fixture('tv_story')
        for turn in ['turn1','turn2']:
            self.assertEqual(fixture['turns'][turn]['answer'],original[turn]['model_answer'])

    def test_part0_instruction_and_followup_match_slides(self):
        original=json.loads((COURSE/'slides/sections/part0/assets/history-example.json').read_text())
        fixture=load_fixture('tv_story')['llm_example']
        self.assertEqual(fixture['system_instruction'],original['instruction'])
        self.assertEqual(fixture['turn2_prompt'],original['followup'])

    def test_live_llm_notebook_compares_the_same_followup_with_and_without_history(self):
        notebook = json.loads((HERE / '01_llm_calls.ipynb').read_text())
        example = json.loads((COURSE / 'slides/sections/part0/assets/history-example.json').read_text())
        first_answer = 'This answer came from the test model.'
        requests = []
        spans = []
        statuses = []
        trace_urls = [f'https://example.invalid/redirects/traces/{index:032x}' for index in (1, 2, 3)]
        model_settings = {'api_base': 'https://openrouter.ai/api/v1', 'max_tokens': 2048}

        def capture_request(*, model, messages, **options):
            requests.append((model, [dict(message) for message in messages], options))
            return NS(
                model='test-response-model',
                choices=[NS(message=NS(content=first_answer), finish_reason='stop')],
                usage=NS(
                    prompt_tokens=11,
                    completion_tokens=7,
                    total_tokens=18,
                    prompt_tokens_details=NS(cached_tokens=0) if len(requests) < 3 else None,
                    completion_tokens_details=NS(reasoning_tokens=2) if len(requests) < 3 else None,
                ),
            )

        def start_span(name):
            trace_id = len(spans) + 1
            attributes = {}
            spans.append((name, attributes))
            return nullcontext(NS(
                set_attribute=attributes.__setitem__,
                set_attributes=attributes.update,
                set_status=statuses.append,
                get_span_context=lambda: NS(is_valid=True, trace_id=trace_id),
            ))

        scope = {'__name__': '__main__'}
        workshop_runtime = NS(
            project_name='workshop-learner',
            model=NS(model='openrouter/test-model', _additional_args=model_settings),
            tracer_provider=NS(get_tracer=lambda name: NS(start_as_current_span=start_span),
                               force_flush=lambda: True),
            phoenix_url='https://example.invalid',
        )
        runtime_module = NS(setup_workshop=lambda app_name: workshop_runtime)
        with (
            patch.dict(os.environ, {'PYDATA_COURSE_MODE': 'replay'}),
            patch.dict(sys.modules, {
                'workshop.runtime': runtime_module,
                'litellm': NS(completion=capture_request),
            }),
            patch.object(live, 'direct_model_call',
                         side_effect=AssertionError('Notebook 1 should call LiteLLM directly')),
            patch('IPython.display.display') as display,
            redirect_stdout(StringIO()) as output,
        ):
            for index, cell in enumerate(notebook['cells'], start=1):
                if cell['cell_type'] != 'code':
                    continue
                program = compile(''.join(cell['source']), f'Notebook 1 cell {index}', 'exec')
                exec(program, scope)

        system = {'role': 'system', 'content': example['instruction']}
        question = {'role': 'user', 'content': example['question']}
        followup = {'role': 'user', 'content': example['followup']}
        answer = {'role': 'assistant', 'content': first_answer}
        expected = [[system, question], [system, followup], [system, question, answer, followup]]
        self.assertEqual(requests, [('openrouter/test-model', messages, model_settings) for messages in expected])
        self.assertEqual([json.loads(attributes['input.value'])['messages'] for _, attributes in spans], expected)
        for (_, attributes), messages in zip(spans, expected, strict=True):
            for index, message in enumerate(messages):
                prefix = f'llm.input_messages.{index}.message'
                self.assertEqual(attributes.get(f'{prefix}.role'), message['role'])
                self.assertEqual(attributes.get(f'{prefix}.content'), message['content'])
            self.assertEqual(attributes.get('llm.output_messages.0.message.role'), 'assistant')
            self.assertEqual(attributes.get('llm.output_messages.0.message.content'), first_answer)
            self.assertEqual(
                json.loads(attributes.get('llm.invocation_parameters', '{}')),
                {'model': 'openrouter/test-model', 'max_tokens': 2048},
            )
            self.assertEqual(attributes.get('llm.provider'), 'openrouter')
            self.assertEqual(attributes.get('llm.system'), 'openrouter')
            self.assertEqual(attributes.get('llm.finish_reason'), 'stop')
            self.assertEqual(attributes.get('gen_ai.operation.name'), 'chat')
            self.assertEqual(attributes.get('gen_ai.request.max_tokens'), 2048)
            self.assertEqual(attributes.get('gen_ai.response.model'), 'test-response-model')
        for _, attributes in spans[:2]:
            self.assertEqual(attributes.get('llm.token_count.prompt_details.cache_read'), 0)
            self.assertEqual(attributes.get('llm.token_count.completion_details.reasoning'), 2)
        self.assertNotIn('llm.token_count.prompt_details.cache_read', spans[-1][1])
        self.assertNotIn('llm.token_count.completion_details.reasoning', spans[-1][1])
        self.assertEqual([status.name for status in statuses], ['OK', 'OK', 'OK'])
        self.assertEqual(len({name for name, _ in spans}), 3)
        self.assertIn('workshop-learner', output.getvalue())
        displayed = [call.args[0]._repr_markdown_() for call in display.call_args_list]
        self.assertEqual(len(displayed), len(trace_urls))
        for markdown, trace_url in zip(displayed, trace_urls, strict=True):
            self.assertIn(f']({trace_url})', markdown)

    def test_memory_uses_only_explicit_lookup(self):
        for shopper, fact in [('shopper-1',None),('unknown',None),('other-shopper','Usually buys store-brand oat milk')]:
            case=memory_case(retrieval_enabled=True,shopper_id=shopper,retrieved_fact=fact)
            text=' '.join(case['context'])
            self.assertNotIn('Oatly',text)
            if fact:self.assertIn(fact,text)

    def test_current_trip_quantity_not_carried_to_new_visit(self):
        case=memory_case(retrieval_enabled=True,shopper_id='shopper-1',retrieved_fact='Usually buys Oatly oat milk')
        self.assertNotIn('carton',' '.join(case['context']).lower())

    def test_detail_order_is_independent_and_duplicates_fail(self):
        ids=['19117160038','14566603957']
        self.assertEqual(check_detail_calls(ids)['status'],'PASS')
        self.assertEqual(check_detail_calls(ids+ids[:1])['status'],'FAIL')

    def test_word_heuristic_does_not_claim_semantic_failure(self):
        result=check_requested_coverage('Both products are in stock.')
        self.assertNotIn('does not explicitly address',result['reason'])
        self.assertEqual(result['status'],'NOT_FOUND')

    def test_memory_permissions_and_concurrent_updates(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'profiles'/'memory.json';store=ScopedMemoryStore(path)
            store.put('initial','usual_oat_milk','Oatly')
            self.assertEqual(stat.S_IMODE(path.stat().st_mode),0o600)
            self.assertEqual(stat.S_IMODE(path.parent.stat().st_mode),0o700)
            def save(i):ScopedMemoryStore(path).put('shopper-'+str(i),'usual_oat_milk',str(i))
            with ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(save,range(24)))
            for i in range(24):self.assertEqual(store.get('shopper-'+str(i),'usual_oat_milk'),str(i))

    def test_teaching_notebooks_use_the_live_path_directly(self):
        live_functions = {
            '02_tv_agent.ipynb': 'call_agent',
            '03_tv_mcp_skills.ipynb': 'run_adk_turn_live',
            '04_milk_memory.ipynb': 'run_adk_turn_live',
            '05_evaluate.ipynb': 'client.experiments.run_experiment',
        }
        for filename, live_function in live_functions.items():
            path = HERE / filename
            if not path.is_file():
                continue
            with self.subTest(notebook=filename):
                notebook = json.loads(path.read_text())
                programs = [ast.parse(''.join(cell['source'])) for cell in notebook['cells']
                            if cell['cell_type'] == 'code']
                calls = [node for program in programs for node in ast.walk(program) if isinstance(node, ast.Call)]
                self.assertIn(live_function, {ast.unparse(call.func) for call in calls})
                for program in programs:
                    source = ast.unparse(program)
                    self.assertNotRegex(source, r'\b(?:NOTEBOOK_MODE|COURSE_MODE|PYDATA_COURSE_MODE|replay_agent_turns|replay_mcp_turns)\b')

    def test_invalid_judge_outputs_are_explicitly_unassessable(self):
        for text in ['null','[]','{}','{"verdict":"WOW","reason":"great"}','{"verdict":"PASS","reason":""}','not JSON']:
            result=live.parse_judge_response(text)
            self.assertEqual(result['verdict'],'UNASSESSABLE')
            self.assertTrue(result['reason'])
        self.assertEqual(live.parse_judge_response('{"verdict":"FAIL","reason":"Availability omitted"}')['verdict'],'FAIL')

    def test_evaluation_keeps_public_facts_from_mcp_results(self):
        from workshop.evaluation import evaluation_turn

        responses = [
            NS(name="search_products", response={
                "structuredContent": {"products": [{"product_id": "42", "name": "TV", "url": "https://example.invalid"}]},
            }),
            NS(name="product_details", response={
                "structuredContent": {"product_id": "42", "seller": "Demo store"},
            }),
            NS(name="product_details", response={"isError": True, "content": [{"text": "Raw server error"}]}),
            NS(name="get_order", response={"order_id": "WM-DEMO-0404", "error": "not_found"}),
        ]
        turn = {"answer": "The TV is available.", "tool_calls": [],
                "events": [NS(get_function_responses=lambda: responses)]}
        self.assertEqual(evaluation_turn("Find a TV", turn)["tool_results"], [
            {"name": "search_products", "result": {"products": [{"product_id": "42", "name": "TV"}]}},
            {"name": "product_details", "result": {"product_id": "42", "seller": "Demo store"}},
            {"name": "product_details", "result": {"error": "mcp_tool_error"}},
            {"name": "get_order", "result": {"order_id": "WM-DEMO-0404", "error": "not_found"}},
        ])

    def test_mcp_callback_only_removes_plain_copies_of_structured_results(self):
        from google.adk.tools.base_tool import BaseTool
        from google.adk.tools.mcp_tool import McpTool

        from pydata_course.mcp_results import remove_duplicate_mcp_text

        structured = {"products": [{"product_id": "42", "display": True}]}
        duplicate = {"type": "text", "text": json.dumps(structured, indent=2)}
        separate_text = {"type": "text", "text": "Some products are unavailable."}
        annotated_copy = {**duplicate, "annotations": {"audience": ["user"]}}
        changed_copy = {
            "type": "text",
            "text": json.dumps({"products": [{"product_id": "42", "display": 1}]}),
        }
        image = {"type": "image", "data": "AQ==", "mimeType": "image/png"}
        result = {
            "content": [duplicate],
            "structuredContent": structured,
            "isError": False,
            "meta": {"source": "catalog"},
        }
        tool = Mock(spec=McpTool, name="mcp_tool")

        def clean(response):
            return remove_duplicate_mcp_text(tool, {}, NS(), response)

        compacted = {k: v for k, v in result.items() if k != "content"}
        self.assertEqual(clean(result), compacted)
        self.assertEqual(result["content"], [duplicate])
        other_blocks = [separate_text, annotated_copy, image, changed_copy]
        mixed = {**result, "content": [duplicate, *other_blocks]}
        self.assertEqual(clean(mixed), {**result, "content": other_blocks})
        self.assertIsNone(clean({**result, "isError": True}))
        self.assertIsNone(clean({"content": [separate_text]}))
        self.assertIsNone(clean({**result, "content": other_blocks}))
        self.assertIsNone(remove_duplicate_mcp_text(Mock(spec=BaseTool), {}, NS(), result))

    def test_memory_grade_requires_recall_before_a_matching_search(self):
        from google.adk.tools.load_memory_tool import LoadMemoryResponse
        from phoenix.evals import bind_evaluator

        from workshop.evaluation import catalog_searches_with_memory

        notebook = json.loads((HERE / "05_evaluate.ipynb").read_text())
        source = next(cell["source"] for cell in notebook["cells"] if cell["id"] == "evaluate-memory-check")
        scope = {"bind_evaluator": bind_evaluator}
        exec("".join(source), scope)

        preference = "I like Oatly oat-based milk."
        remembered = {"content": {"role": "user", "parts": [{"text": preference}]}}

        def search(query):
            return NS(
                get_function_calls=lambda: [NS(name="search_products", args={"query": query})],
                get_function_responses=lambda: [],
            )

        def recall(payload):
            return NS(
                get_function_calls=lambda: [],
                get_function_responses=lambda: [
                    NS(name="load_memory", response={"result": payload}),
                ],
            )

        adk_result = LoadMemoryResponse.model_validate({"memories": [remembered]})
        serialized_result = adk_result.model_dump()
        for events, expected_score in [
            ([recall(adk_result), search("OATLY oat milk")], 1),
            ([recall(serialized_result), search("Oatly oat milk")], 1),
            ([search("Oatly milk"), recall(adk_result)], 0),
            ([recall(LoadMemoryResponse()), search("Oatly milk")], 0),
            ([recall(adk_result), search("plant-based milk")], 0),
        ]:
            scores = scope["preference_check"].evaluate({
                "output": {"memory_searches": catalog_searches_with_memory(events)},
                "input": {"previous_visit": preference},
                "expected": {"search_brand": "Oatly"},
            })
            self.assertEqual(scores[0].score, expected_score, events)

    def test_all_experiments_use_the_same_correctness_check(self):
        notebook = json.loads((HERE / "05_evaluate.ipynb").read_text())
        sources = {cell["id"]: "".join(cell["source"]) for cell in notebook["cells"]}
        runs = []
        correctness = object()
        preference = object()

        async def load_cases(filename):
            return NS(id=filename)

        async def run_experiment(*, dataset, evaluators, **_):
            runs.append((dataset.id, correctness in evaluators, preference in evaluators))
            return {"experiment_id": "local-test"}

        experiments = NS(
            run_experiment=run_experiment,
            get_experiment_url=lambda *args, **kwargs: "https://example.invalid/experiment",
        )
        scope = {
            "load_cases": load_cases, "client": NS(experiments=experiments),
            "dataset": NS(id="05_evaluation_cases.json"), "run_agent": object(),
            "runtime": NS(project_name="test"), "uuid4": lambda: NS(hex="0123456789"),
            "display": lambda _: None, "Markdown": str,
            "show_cases": lambda _: None, "correctness_check": correctness,
            "trajectory_check": object(), "preference_check": preference,
            "answer_check": object(), "tool_call_check": object(),
        }
        for cell_id in ("evaluate-run-experiment", "evaluate-run-memory", "evaluate-run-scope"):
            program = compile(sources[cell_id], cell_id, "exec", ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
            asyncio.run(eval(program, scope))

        self.assertEqual(runs, [
            ("05_evaluation_cases.json", True, False),
            ("05_evaluation_memory_cases.json", True, True),
            ("05_evaluation_scope_cases.json", True, False),
        ])

    def test_final_answer_joins_parts_and_usage_sums_calls(self):
        def event(parts,final=False,prompt=2,output=3):
            return NS(content=NS(role='model',parts=[NS(text=s,function_call=None,thought=False) for s in parts]),usage_metadata=NS(prompt_token_count=prompt,candidates_token_count=output,total_token_count=prompt+output),is_final_response=lambda:final)
        result=live.summarize_adk_events([event(['thinking']),event(['One',' answer'],True)])
        self.assertEqual(result['answer'],'One answer')
        self.assertEqual(result['usage']['total_tokens'],10)
        self.assertEqual(len(result['model_call_usage']),2)

    def test_traced_turn_keeps_the_shopper_session_and_events(self):
        session_inputs = []
        event = NS(
            content=NS(role="model", parts=[NS(text="Two TVs", function_call=None)]),
            is_final_response=lambda: True,
        )

        async def run_debug(prompt, *, user_id, session_id, quiet):
            session_inputs.append((prompt, user_id, session_id, quiet))
            return [event]

        span = NS(set_attribute=lambda *_: None, get_span_context=lambda: NS(trace_id=42))
        tracer = NS(start_as_current_span=lambda _: nullcontext(span))
        runtime = NS(
            tracer_provider=NS(get_tracer=lambda _: tracer, force_flush=lambda: True),
            phoenix_url="https://example.invalid",
        )
        turn = asyncio.run(live.run_adk_turn_live(
            runtime, NS(run_debug=run_debug), "Find a TV",
            user_id="shopper", session_id="returning-visit", trace_name="product-search",
        ))

        self.assertEqual(session_inputs, [("Find a TV", "shopper", "returning-visit", True)])
        self.assertEqual(turn["events"], [event])
        self.assertEqual(turn["answer"], "Two TVs")
        self.assertEqual(
            turn["trace_url"], "https://example.invalid/redirects/traces/0000000000000000000000000000002a",
        )

    def test_mcp_mapping_is_labelled_constructed(self):
        from pydata_course import replay_mcp_turns
        for item in replay_mcp_turns():
            self.assertIn('CONSTRUCTED',item['evidence_label'])
            self.assertNotIn('saved MCP',item['evidence_label'])

if __name__=='__main__':unittest.main(verbosity=2)
