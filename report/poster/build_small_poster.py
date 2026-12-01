"""A2 portrait variant for a 0.56 x 0.86 m course whiteboard."""
from pathlib import Path
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
ROOT=Path(__file__).resolve().parents[2];W,H=1190.55,1683.78
c=canvas.Canvas(str(ROOT/'report/poster/poster_A2_portrait.pdf'),pagesize=(W,H));c.setTitle('Selective CodeAct feedback: A2 portrait');c.setAuthor('AIAA4051 Project 14 team')
INK='#102B3A';TEAL='#087E8B';PINK='#A83B88';MUTED='#536876'
def rect(x,y,w,h,color):c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def text(s,x,y,w,size=21,bold=False,color=INK):
 p=Paragraph(s,ParagraphStyle('p',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=size*1.28,textColor=HexColor(color)));_,h=p.wrap(w,1600);p.drawOn(c,x,H-y-h);return h
def panel(title,x,y,w,h):rect(x,y,w,h,'#FFFFFF');rect(x,y,w,48,PINK);text(title,x+15,y+8,w-30,25,True,'#FFFFFF')
rect(0,0,W,H,'#F1F5F5');rect(0,0,W,192,INK)
text('Less redundant feedback.<br/>A better CodeAct agent?',40,24,1110,45,True,'#FFFFFF')
text('AIAA4051 / Project 14',40,139,600,21,False,'#BBDDDD')
text('SibeiLYU / xuzhueor / Qidan Zheng',40,166,1110,18,False,'#FFFFFF')
rows=list(csv.DictReader((ROOT/'docs/evidence/eval_freeze_v1_20261130/condition_summary.csv').open()))
for i,r in enumerate(rows):
 x=40+282*i;rect(x,224,264,102,'#FFFFFF');text(r['condition'],x+14,235,50,24,True,TEAL);text(r['success_count']+'/27',x+66,237,185,33,True);text(f"{int(r['success_count'])/27:.2%} success",x+14,286,235,20)
L,R,BW=40,610,540
panel('Question & feedback mechanism',L,356,BW,424)
text('Can deduplicating tool returns save input without losing useful context?',L+17,421,BW-34,25,True)
for i,label in enumerate(['Python action','Tool calls','Python output']):
 x=L+17+i*174;rect(x,521,160,56,'#DFEEEE');text(label,x+10,535,145,18,True)
text('Action -> actual tool returns -> model feedback -> next action',L+17,598,BW-34,20,True,TEAL)
text('<b>C:</b> Python output first; remove a successful trace return only if its complete normalized text is already visible and at least 24 characters long.',L+17,656,BW-34,21)
text('<b>D:</b> Same renderer, no filtering. Calls still execute before rendering.',L+17,740,BW-34,19)
panel('Held-out EVAL results',R,356,BW,510)
text('27 tasks per condition; all failures retained.',R+17,421,BW-34,21)
bx=R+66;by=499;bh=174
for value in (0,50,100):
 y=by+bh-bh*value/100;rect(bx,y,430,1,'#D4E0E4');text(str(value)+'%',R+8,y-10,57,15,False,MUTED)
for i,r in enumerate(rows):
 x=bx+25+i*106;v=int(r['success_count'])/27;rect(x,by+bh-bh*v,67,bh*v,TEAL if r['condition']=='C' else INK);text(r['condition'],x+22,by+bh+10,60,21,True);text(r['success_count']+'/27',x,by+bh-bh*v-30,97,18,True)
text('Condition',R+17,731,110,17,True);text('Input tokens / task',R+145,731,290,17,True)
for i,r in enumerate(rows):
 text(r['condition'],R+17,765+i*22,100,17);text(f"{float(r['mean_input_tokens']):,.2f}",R+145,765+i*22,280,17)
panel('Method & controlled setup',L,816,BW,452)
y=880
for h,b in [('Selection before EVAL','16 DEV tasks; thresholds 12 / 24 / 48. All 14/16. C2 wins the prespecified tie-break.'),('Fixed model','Qwen3.5-4B; BF16, greedy, non-thinking; fixed revision and seed 4051.'),('Common limits','12 interaction calls + final-only; 384/128 tokens; 3072 total; 180 seconds/task.'),('Shared renderer','2000 feedback characters total; Python body <=1000. Exceptions and blocked calls stay.')]:
 text(h,L+17,y,BW-34,20,True,TEAL);hgt=text(b,L+17,y+28,BW-34,19);y+=hgt+46
panel('Matched ablation: C versus D',R,902,BW,366)
text('1.24% less input',R+17,967,BW-34,36,True,TEAL)
text('1 fewer correct task',R+17,1024,BW-34,30,True,'#B84936')
text('<b>grand_tour_vacation:</b> turn 1 makes the same four flight calls. C removes duplicated event 4: 768 vs 992 feedback characters.',R+17,1090,BW-34,21)
text('Both use 7 calls. C is incorrect; D is correct. Behavior diverges, but the unique causal mechanism is unresolved.',R+17,1190,BW-34,20)
panel('Conclusion, evidence & limits',40,1304,1110,267)
text('Filtering shows a small cost-quality trade-off; it does not improve accuracy over D.',57,1372,1076,27,True)
text('C vs B: +1 correct task, 1.53% fewer input tokens. C vs D: -1 correct task, 1.24% fewer input tokens. Keep the DEV-selected C2; do not retune on EVAL.',57,1424,1076,21)
text('108/108 slots audited; 619 action feedbacks reconstructed. One model, one seed, only one success-discordant pair per comparison. No real 180-second cutoff triggered.',57,1496,1076,19)
text('github.com/mili5114/NLP_project  |  runner a02fdd9  |  data fa071d0',40,1601,1110,20,True)
text('Wang et al., Executable Code Actions Elicit Better LLM Agents, ICML 2024. Evidence: docs/evidence/eval_freeze_v1_20261130/',40,1644,1110,14,False,MUTED)
c.showPage();c.save();print('Built A2 portrait')
