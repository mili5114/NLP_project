import json,hashlib
from pathlib import Path
root=Path.cwd();batch=root/'runs/eval/eval_freeze_v1_20261130_020552';out=root/'results/eval_freeze_v1_c_review/derived';records=[];receipt=[]
for p in sorted((batch/'EVAL').rglob('episode.json')):
 ep=json.loads(p.read_text(encoding='utf8'));mf=json.loads((p.parent/'manifest.json').read_text(encoding='utf8'))
 for k in ('task_id','condition','run_id','split'):assert ep[k]==mf[k]
 assert ep['code_commit']==mf['team_commit'];assert ep['model_revision']==mf['model']['revision']
 hashes={name:hashlib.sha256((p.parent/name).read_bytes()).hexdigest() for name in ('episode.json','manifest.json','turns.jsonl')}
 records.append({**ep,'source_trajectory_path':ep['trajectory_path'],'trajectory_path':str((p.parent/'turns.jsonl').resolve()),'source_sha256':hashes})
 receipt.append({'task_id':ep['task_id'],'condition':ep['condition'],'episode_path':p.relative_to(root).as_posix(),'sha256':hashes})
(out/'episodes.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records),encoding='utf8');(out/'sources.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
print('Mapped',len(records),'trajectories; original records unchanged')
