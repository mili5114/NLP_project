"""Build an offline replay from public formal trajectories; never loads references."""
import json,csv,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ev=ROOT/'docs/evidence/eval_freeze_v1_20261130'
cases=json.loads((ev/'cases.json').read_text())
summ=list(csv.DictReader((ev/'condition_summary.csv').open()))
for case in cases:
 case['traces']={}
 for c,key in [('C','C_trajectory'),(case['target'],'target_trajectory')]:
  turns=[json.loads(x) for x in (ROOT/case[key]).read_text(encoding='utf8').splitlines()]
  case['traces'][c]=[{k:t.get(k) for k in ['turn_index','is_final_answer_turn','produced_final_answer','raw_model_text','action','events','python_output','feedback','feedback_metadata','input_tokens','output_tokens','budget']} for t in turns]
payload={'cases':cases,'summary':summ,'batch':'eval_freeze_v1_20261130_020552','runner':'a02fdd9','scoring_source':'C independent offline audit; no reference values embedded'}
text=json.dumps(payload,ensure_ascii=False).replace('<','\\u003c')
template=(ROOT/'report/demo/template.html').read_text(encoding='utf8')
(ROOT/'report/demo/index.html').write_text(template.replace('__PAYLOAD__',text),encoding='utf8')
print('Built offline replay: 6 paired cases; no server, GPU or answer key required')
