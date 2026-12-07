"""Verify Notebook 1’s direct calls and Phoenix metadata with a stub model."""

from contextlib import nullcontext, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
COURSE = HERE.parent


class CourseContracts(unittest.TestCase):
    def test_live_llm_notebook_compares_the_same_followup_with_and_without_history(self):
        notebook = json.loads((HERE / '01_llm_calls.ipynb').read_text())
        example = json.loads((COURSE / 'part0/assets/history-example.json').read_text())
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
