"""Read-only paired C/D analysis for the proposed exploratory follow-up."""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.feedback.selective import build_feedback_for_condition
from src.runtime.config import load_course_config
from src.runtime.runner import feedback_settings


BATCH = ROOT / 'runs/eval/eval_freeze_v1_20261130_020552/EVAL'
OUT = ROOT / 'docs/evidence/followup_phase0_20261210'


def records(condition: str) -> dict[str, Path]:
    result = {}
    for p in sorted((BATCH / condition).glob('*/episode.json')):
        task = json.loads(p.read_text(encoding='utf8'))['task_id']
        if task in result:
            raise ValueError(f'duplicate {condition} task: {task}')
        result[task] = p.parent
    return result


def turns(folder: Path) -> list[dict]:
    return [json.loads(line) for line in (folder / 'turns.jsonl').read_text(encoding='utf8').splitlines()]


def main() -> None:
    c_runs, d_runs = records('C'), records('D')
    if set(c_runs) != set(d_runs) or len(c_runs) != 27:
        raise ValueError('expected exactly 27 matched C/D tasks')
    scored = {(r['task_id'], r['condition']): r for r in csv.DictReader(
        (ROOT / 'docs/evidence/eval_freeze_v1_20261130/per_task.csv').open(encoding='utf8'))}
    settings = feedback_settings(load_course_config())
    settings['min_match_chars'] = 24
    rows = []
    total = Counter()
    for task in sorted(c_runs):
        ct, dt = turns(c_runs[task]), turns(d_runs[task])
        triggers = visible = potential = counterfactual_saved = 0
        first_diff = ''
        for turn in ct:
            meta = turn.get('feedback_metadata') or {}
            triggers += meta.get('rule_trigger_count', 0)
            visible += bool(meta.get('visible_feedback_changed', False))
            if turn.get('feedback') is None or turn.get('python_output') is None:
                continue
            args = dict(python_output=turn['python_output'], events=turn['events'], settings=settings)
            reconstructed = build_feedback_for_condition(condition='C', **args)
            if reconstructed['text'] != turn['feedback']:
                raise ValueError(f'C feedback reconstruction mismatch: {task} turn {turn["turn_index"]}')
            unfiltered = build_feedback_for_condition(condition='D', **args)
            potential += len(unfiltered['text'])
            counterfactual_saved += len(unfiltered['text']) - len(turn['feedback'])
            if not first_diff and unfiltered['text'] != turn['feedback']:
                first_diff = str(turn['turn_index'])
        cr, dr = scored[(task, 'C')], scored[(task, 'D')]
        row = dict(task_id=task, c_success=cr['success'], d_success=dr['success'],
                   c_input_tokens=cr['input_tokens'], d_input_tokens=dr['input_tokens'],
                   input_tokens_c_minus_d=int(cr['input_tokens'])-int(dr['input_tokens']),
                   c_model_calls=cr['model_calls'], d_model_calls=dr['model_calls'],
                   rule_triggers=triggers, visible_changed_turns=visible,
                   counterfactual_visible_chars_without_filter=potential,
                   counterfactual_visible_chars_saved=counterfactual_saved,
                   first_c_filter_visible_turn=first_diff)
        rows.append(row)
        total.update(rule_triggers=triggers, visible_changed_turns=visible,
                     visible_chars_saved=counterfactual_saved)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / 'paired_diagnostics.csv').open('w', encoding='utf8', newline='') as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    top = sorted(rows, key=lambda r: abs(r['input_tokens_c_minus_d']), reverse=True)[:5]
    payload = dict(scope='Existing formal EVAL data only; no new model runs', matched_tasks=len(rows),
                   total_rule_triggers=total['rule_triggers'],
                   total_visible_changed_turns=total['visible_changed_turns'],
                   total_counterfactual_visible_chars_saved=total['visible_chars_saved'],
                   c_less_total_input_tasks=sum(r['input_tokens_c_minus_d'] < 0 for r in rows),
                   c_more_total_input_tasks=sum(r['input_tokens_c_minus_d'] > 0 for r in rows),
                   equal_total_input_tasks=sum(r['input_tokens_c_minus_d'] == 0 for r in rows),
                   largest_absolute_input_differences=top,
                   note='Counterfactual D is rendered from each C turn; this is local feedback contrast, not a counterfactual trajectory.')
    (OUT / 'summary.json').write_text(json.dumps(payload, indent=2) + '\n', encoding='utf8')
    print(json.dumps({k: v for k, v in payload.items() if k != 'largest_absolute_input_differences'}, indent=2))


if __name__ == '__main__':
    main()
