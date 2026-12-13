"""Rebuild the official-style report locally; Overleaf main.tex is also self-contained."""
from pathlib import Path
import subprocess,sys,shutil,os
ROOT=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,str(ROOT/'scripts/build_overleaf.py')],check=True)
tex=os.environ.get('TECTONIC') or shutil.which('tectonic')
if not tex:raise SystemExit('Use Overleaf main.tex, or set TECTONIC to a local executable.')
subprocess.run([tex,'--keep-logs','main.tex'],cwd=ROOT/'report/overleaf',check=True)
shutil.copyfile(ROOT/'report/overleaf/main.pdf',ROOT/'report/final_report.pdf')
print('Generated official NIPS-style report/final_report.pdf')
