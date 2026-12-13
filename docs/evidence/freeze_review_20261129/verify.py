"""Verify freeze identity and replay every B DEV feedback; no EVAL scoring."""
import hashlib,json,subprocess,sys,dataclasses
from pathlib import Path
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
from src.runtime.config import load_course_config
from src.runtime.runner import _feedback_config
from src.feedback.dispatcher import build_feedback
from src.evaluation.io import read_json,read_jsonl
cfg=load_course_config();f=read_json('configs/frozen/freeze_manifest.json');issues=[]
# Reconstruct Linux run hashes using verified Git blob bytes, not CRLF Windows checkout.
cfg=dataclasses.replace(cfg,hashes=f['course_sha256'])
def check(ok,msg):
 if not ok:issues.append(msg)
def gitbytes(path):return subprocess.check_output(['git','show',f['runner_commit']+':'+path])
check(f['eval_task_ids']==cfg.split['EVAL'],'EVAL task list')
check(f['limits']==cfg.raw['limits'],'limits')
check(f['model']==cfg.model,'model')
check(f['upstream_commit']==cfg.code_commit,'upstream')
for file,h in f['course_sha256'].items():check(hashlib.sha256(gitbytes('configs/course/'+file)).hexdigest()==h,'course hash '+file)
check(hashlib.sha256(gitbytes('configs/conditions/C2.json')).hexdigest()==f['method_config_file_sha256'],'method file hash')
check(read_json('configs/frozen/condition_config_shas.json')==f['condition_config_shas'],'hash map')
for c in 'ABCD':
 _,p=_feedback_config(cfg,c,{'min_match_chars':24} if c in 'CD' else None)
 check(p['config_sha256']==f['condition_config_shas'][c],'condition hash '+c)
for path in ('src/runtime/runner.py','src/runtime/backend.py','src/feedback/selective.py','scripts/env/gpu_job.sbatch'):
 check((ROOT/path).read_text(encoding='utf8').replace('\r\n','\n')==gitbytes(path).decode().replace('\r\n','\n'),'runtime source '+path)
summary={};total_replayed=0
for name in ('C1','C2','C3','D'):
 base=Path('runs/zhuoer_dev_'+name);out=Path('results/freeze_c_review')/name
 cond='D' if name=='D' else 'C';threshold={'C1':12,'C2':24,'C3':48,'D':24}[name]
 settings,prov=_feedback_config(cfg,cond,{'min_match_chars':threshold})
 scored=read_jsonl(out/'scored.jsonl');supplied={r['task_id']:r for r in read_jsonl(base/'scored.jsonl')}
 for r in scored:check(all(r.get(k)==supplied[r['task_id']].get(k) for k in ('success','scoring_reason')),name+' delivered score '+r['task_id'])
 replayed=0
 for path in base.rglob('episode.json'):
  ep=read_json(path);mf=read_json(path.parent/'manifest.json')
  check(ep['config_sha256']==prov['config_sha256'] and mf['config_sha256']==prov['config_sha256'],name+' actual config')
  check(mf['method_config']=={'min_match_chars':threshold},name+' actual threshold')
  check(mf['team_commit']==f['runner_commit'] and mf['model']==f['model'] and mf['upstream_commit']==f['upstream_commit'],name+' actual versions')
  for t in read_jsonl(path.parent/'turns.jsonl'):
   if t.get('action') is None or t.get('is_final_answer_turn'):continue
   result=build_feedback(python_output=t.get('python_output') or '',events=t['events'],condition=cond,settings=settings)
   check(result['text']==t['feedback'],name+' feedback text '+ep['task_id']+' '+str(t['turn_index']))
   check(json.loads(json.dumps(result['metadata']))==t['feedback_metadata'],name+' feedback metadata '+ep['task_id']+' '+str(t['turn_index']))
   replayed+=1
 success=sum(r['success'] for r in scored);mean=sum(r['input_tokens'] for r in scored)/len(scored)
 check(success==f['dev_batches'][name]['correct'] and mean==f['dev_batches'][name]['mean_input_tokens'],name+' metrics')
 summary[name]={'success':success,'n':len(scored),'mean_input_tokens':mean,'feedbacks_reconstructed':replayed}
 total_replayed+=replayed
c={r['task_id']:r['success'] for r in read_jsonl('results/freeze_c_review/C2/scored.jsonl')};d={r['task_id']:r['success'] for r in read_jsonl('results/freeze_c_review/D/scored.jsonl')}
check(c==d,'C2/D paired outcomes')
selected=min(('C1','C2','C3'),key=lambda k:(-summary[k]['success'],summary[k]['mean_input_tokens'],int(k[1:])))
check(selected==f['selected_candidate'],'selection')
receipt={'handoff_commit':'00f4182','runner_commit':f['runner_commit'],'issues':issues,'batches':summary,'feedbacks_reconstructed':total_replayed,'selected_candidate':selected,'c2_d_successes_identical':c==d,'input_reduction_relative_to_D':1-summary['C2']['mean_input_tokens']/summary['D']['mean_input_tokens'],'scope':'DEV freeze verification only; remote environment and EVAL not executed'}
Path('docs/evidence/freeze_review_20261129/verification.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');print(json.dumps(receipt,indent=2));sys.exit(bool(issues))
