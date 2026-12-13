"""Verify formal batch identities and replay feedback; outputs contain no answer keys."""
import json,hashlib,sys,dataclasses,subprocess
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path.cwd()))
from src.runtime.config import load_course_config
from src.runtime.runner import _feedback_config
from src.feedback.dispatcher import build_feedback
from src.evaluation.io import read_json,read_jsonl
root=Path.cwd();batch=root/'runs/eval/eval_freeze_v1_20261130_020552';out=root/'results/eval_freeze_v1_c_review';f=read_json('configs/frozen/freeze_manifest.json');cfg=dataclasses.replace(load_course_config(),hashes=f['course_sha256']);issues=[]
def check(ok,msg):
 if not ok:issues.append(msg)
counts=Counter();feedbacks=Counter();terminations={c:Counter() for c in 'ABCD'};finals=[];maxwall=0;coverage=Counter()
for p in sorted((batch/'EVAL').rglob('episode.json')):
 e=read_json(p);m=read_json(p.parent/'manifest.json');c=e['condition'];counts[c]+=1
 check(m['team_commit']==f['runner_commit'] and m['upstream_commit']==f['upstream_commit'] and m['model']==f['model'],'versions '+str(p.relative_to(batch)))
 check(all(m['course_hashes'].get(k)==v for k,v in f['course_sha256'].items()) and not m['course_hashes'].get('_mismatched'),'course hashes '+c)
 settings,prov=_feedback_config(cfg,c,{'min_match_chars':24} if c in 'CD' else None)
 check(e['config_sha256']==m['config_sha256']==prov['config_sha256']==f['condition_config_shas'][c],'config '+c)
 if c in 'CD':check(m['method_config']=={'min_match_chars':24},'method '+c)
 terminations[c][e['termination_reason']]+=1;maxwall=max(maxwall,e['wall_seconds'])
 for t in read_jsonl(p.parent/'turns.jsonl'):
  coverage.update(x['tool'] for x in t['events'])
  if t['is_final_answer_turn']:finals.append({'condition':c,'task_id':e['task_id'],'tokens':t['output_tokens'],'events':len(t['events'])})
  if t.get('action') is None or t['is_final_answer_turn']:continue
  built=build_feedback(python_output=t.get('python_output') or '',events=t['events'],condition=c,settings=settings)
  check(built['text']==t['feedback'],'feedback text '+c+' '+e['task_id']+' '+str(t['turn_index']))
  check(json.loads(json.dumps(built['metadata']))==t['feedback_metadata'],'feedback metadata '+c+' '+e['task_id']+' '+str(t['turn_index']))
  feedbacks[c]+=1
records=read_jsonl(out/'scored_mapped.jsonl');by={(r['task_id'],r['condition']):r for r in records};paired={}
for target in 'BD':
 rows=read_jsonl(out/'scored_mapped.jsonl');ct=Counter();mismatches=[]
 for task in f['eval_task_ids']:
  c=by[task,'C'];d=by[task,target];ct['both_correct' if c['success'] and d['success'] else 'C_only' if c['success'] else target+'_only' if d['success'] else 'both_wrong']+=1
  if c['success']!=d['success']:mismatches.append({'task_id':task,'C_success':c['success'],'target_success':d['success'],'C_input':c['input_tokens'],'target_input':d['input_tokens']})
 csum=sum(by[t,'C']['input_tokens'] for t in f['eval_task_ids']);dsum=sum(by[t,target]['input_tokens'] for t in f['eval_task_ids'])
 paired[target]={'outcomes':dict(ct),'discordant_tasks':mismatches,'C_input_reduction_relative_to_target':1-csum/dsum}
receipt={'source_data_commit':'fa071d0','runtime_commit':f['runner_commit'],'counts':dict(counts),'issues':issues,'reconstructed_feedbacks':dict(feedbacks),'terminations':{c:dict(v) for c,v in terminations.items()},'final_only_count':len(finals),'max_final_tokens':max(x['tokens'] for x in finals),'final_tool_events':sum(x['events'] for x in finals),'max_wall_seconds':maxwall,'tool_coverage':dict(coverage),'paired':paired,'reference_text_published':False}
Path('docs/evidence/eval_freeze_v1_20261130/verification.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');print(json.dumps(receipt,indent=2));sys.exit(bool(issues))
