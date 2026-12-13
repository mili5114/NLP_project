"""Bundle member C's presentation artifacts and public evidence; no private references."""
from pathlib import Path
import json,hashlib,zipfile
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'report/delivery';OUT.mkdir(exist_ok=True)
files=[ROOT/'report/overleaf_project.zip',ROOT/'scripts/build_overleaf.py',ROOT/'report/poster.pdf',ROOT/'report/sections/03_results.md',ROOT/'report/final_report.pdf',ROOT/'report/final_report.md',ROOT/'scripts/build_final_report.py',OUT/'resource_accounting.csv',OUT/'report_validation.json',OUT/'poster_revision_20261201.json',OUT/'README.md']
for directory in ['report/overleaf','report/poster','report/demo','report/figures/eval_freeze_v1','docs/evidence/eval_freeze_v1_20261130']:
 files.extend(p for p in (ROOT/directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in {'.log','.aux','.out','.xdv','.gz'} and p.name != '.gitignore')
files=sorted(set(files));manifest={'date':'2026-12-01','scope':'C presentation and audited public results','batch':'eval_freeze_v1_20261130_020552','runner_commit':'a02fdd9bd122238ad925e93c03135d3eaf9c26ba','open_items':['board selection and registered author names','TA demo/recording format','team review of integrated report','original environment verification and complete resource ledger attachments'],'files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
with zipfile.ZipFile(OUT/'C_delivery_20261130.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[OUT/'manifest.json']:z.write(p,p.relative_to(ROOT))
print('Bundled',len(files),'public files; ZIP sha256',hashlib.sha256((OUT/'C_delivery_20261130.zip').read_bytes()).hexdigest())
