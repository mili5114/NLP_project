import copy
import json
import unittest
from pathlib import Path

from src.feedback.dispatcher import build_feedback
from src.feedback.anchored import DUPLICATE_MARKER


FIXTURE = Path(__file__).resolve().parents[1] / 'fixtures/feedback_input.json'


class AnchoredFeedbackTests(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads(FIXTURE.read_text(encoding='utf8'))
        self.settings = {'feedback_characters': 2000, **self.fixture['method_config']}

    def render(self, condition, output=None, events=None):
        return build_feedback(
            python_output=self.fixture['python_output'] if output is None else output,
            events=self.fixture['events'] if events is None else events,
            condition=condition, settings=self.settings)

    def test_replaces_only_duplicate_return_and_preserves_call_context(self):
        e = self.render('E')
        c = self.render('C')
        d = self.render('D')
        self.assertEqual(e['metadata']['replaced_return_indices'], [1])
        self.assertEqual(e['metadata']['selected_event_indices'], [1, 2, 3])
        self.assertEqual(e['metadata']['omitted_event_indices'], [])
        self.assertIn('[1] example_tool', e['text'])
        self.assertIn("args=('example',)", e['text'])
        self.assertIn(DUPLICATE_MARKER, e['text'])
        self.assertIn('[2] example_tool', e['text'])
        self.assertLess(len(c['text']), len(e['text']))
        self.assertLess(len(e['text']), len(d['text']))

    def test_ineligible_return_and_error_or_blocked_remain(self):
        first = self.fixture['events'][0]
        events = [
            {**first, 'index': 1, 'result_repr': 'short'},
            {**first, 'index': 2, 'execution_status': 'error', 'error_repr': 'failed'},
            {**first, 'index': 3, 'execution_status': 'blocked', 'error_repr': 'budget'},
            {**first, 'index': 4, 'result_repr': first['result_repr'] + '\n[Output Truncated]'},
        ]
        self.assertEqual(self.render('E', events=events)['text'], self.render('D', events=events)['text'])

    def test_hidden_or_clipped_python_return_remains(self):
        value = self.fixture['events'][0]['result_repr']
        for output in ('', 'x' * 1000 + value):
            with self.subTest(output_length=len(output)):
                self.assertEqual(self.render('E', output=output)['text'],
                                 self.render('D', output=output)['text'])

    def test_budget_truncation_preserves_limit_and_metadata(self):
        self.settings['feedback_characters'] = 125
        e = self.render('E')
        self.assertLessEqual(len(e['text']), 125)
        self.assertEqual(e['metadata']['feedback_chars'], len(e['text']))
        self.assertEqual(e['metadata']['replaced_return_indices'], [1])
        self.assertTrue(e['metadata']['trace_truncated'])

    def test_does_not_mutate_tool_events(self):
        before = copy.deepcopy(self.fixture['events'])
        self.render('E')
        self.assertEqual(self.fixture['events'], before)


if __name__ == '__main__':
    unittest.main()
