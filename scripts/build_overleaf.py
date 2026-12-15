"""Build teacher-linked NIPS-style LaTeX from the reviewed Markdown."""
from pathlib import Path
import re,shutil
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'report/overleaf';(OUT/'figures').mkdir(parents=True,exist_ok=True)
shutil.copyfile(ROOT/'report/figures/eval_freeze_v1/token_cost.pdf',OUT/'figures/token_cost.pdf')
def esc(s):
 d={'&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_\allowbreak{}','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','\\':r'\textbackslash{}'}
 return ''.join(r'\seqsplit{'+x+'}' if re.fullmatch('[0-9a-f]{40,64}',x) else ''.join(d.get(c,c) for c in x) for x in re.split(r'([0-9a-f]{40,64})',s.replace('**','')))
out=[r'''\documentclass{article}
\usepackage{nips15submit_e,times}
\nipsfinalcopy
\usepackage[T1]{fontenc}
\usepackage{graphicx,booktabs,tabularx,array,seqsplit}
\usepackage{xurl}
\usepackage[hidelinks]{hyperref}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\title{Selective Tool Feedback for CodeAct:\\A Frozen Evaluation of Redundancy Filtering}
\author{Sibei Lyu \And Zhuoer Xu \And Qidan Zheng}
\date{}
\begin{document}
\maketitle
'''];buf=[];started=False;abstract=False;refs=False
lines=(ROOT/'report/final_report.md').read_text(encoding='utf8').splitlines()
def flush():
 if buf:out.append(esc(' '.join(buf))+'\n\n');buf.clear()
i=0
while i<len(lines):
 s=lines[i].strip();i+=1
 if s=='### Abstract':started=abstract=True;out.append('\\begin{abstract}\n');continue
 if not started:continue
 if not s:flush();continue
 if s=='<!-- PAGE -->':flush();continue
 if s.startswith('### '):
  flush()
  if abstract:out.append('\\end{abstract}\n');abstract=False
  h=s[4:]
  if h=='References':out.append('\\clearpage\\label{bodyend}\\section*{References}\n');refs=True
  elif h.startswith('Appendix A.'):out.append('\\clearpage\\appendix\\section{Reproduction identities and checks}\n')
  elif h.startswith('Appendix B.'):out.append('\\section{Items to confirm before course submission}\n')
  elif h.startswith('Appendix D.'):out.append('\\clearpage\\section*{Appendix D. Post-hoc E/D full DEV follow-up}\n')
  elif re.match(r'^\d+\.\d+',h):out.append('\\subsection{'+esc(re.sub(r'^\d+\.\d+\s*','',h))+'}\n')
  else:out.append('\\section'+('*' if refs else '')+'{'+esc(re.sub(r'^\d+\.\s*','',h))+'}\n')
  continue
 if s.startswith('#### '):flush();out.append('\\subsection{'+esc(re.sub(r'^\d+\.\d+\s*','',s[5:]))+'}\n');continue
 if s.startswith('|'):
  flush();rows=[];i-=1
  while i<len(lines) and lines[i].strip().startswith('|'):
   cells=[x.strip() for x in lines[i].strip().strip('|').split('|')];i+=1
   if not all(re.fullmatch('[: -]+',v or ' ') for v in cells):rows.append(cells)
  n=len(rows[0]);cols=r'p{.24\linewidth}Y' if n==2 else r'p{.28\linewidth}Yp{.23\linewidth}' if n==3 else 'Y'*n
  out.append('{\\small\n\\setlength{\\tabcolsep}{3pt}\\renewcommand{\\arraystretch}{1.16}\n\\noindent\\begin{tabularx}{\\linewidth}{'+cols+'}\n\\toprule\n')
  for j,row in enumerate(rows):out.append(' & '.join(('\\textbf{'+esc(v)+'}') if j==0 else esc(v) for v in row)+r' \\'+'\n'+('\\midrule\n' if j==0 else ''))
  out.append('\\bottomrule\\end{tabularx}\n}\n\\medskip\n');continue
 if s.startswith('!['):
  flush()
  match=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',s)
  if not match:raise ValueError(f'Unsupported Markdown image syntax: {s}')
  caption,path=match.groups()
  if path.startswith('overleaf/figures/'):
   image=path.removeprefix('overleaf/');width='1'
  elif path.endswith('token_cost.png'):
   image='figures/token_cost.pdf';width='.68'
  else:
   source=(ROOT/path).resolve()
   if not source.is_file():raise FileNotFoundError(source)
   image_name=source.name
   shutil.copyfile(source,OUT/'figures'/image_name)
   image='figures/'+image_name;width='.92'
  out.append(r'\begin{figure}[ht]\centering\includegraphics[width='+width+r'\linewidth]{'+image+r'}\caption{'+esc(caption)+r'}\end{figure}'+'\n')
  continue
 if refs and re.match(r'^\[\d+\]',s):flush();out.append(''.join('\\url{'+x+'}' if x.startswith('https://') else esc(x) for x in re.split(r'(https://\S+)',s))+'\n\n');continue
 buf.append(s)
flush();out.append('\\end{document}\n');(OUT/'main.tex').write_text(''.join(out),encoding='utf8');print('Generated Overleaf main.tex')

