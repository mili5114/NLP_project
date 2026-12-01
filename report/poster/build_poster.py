"""Sparse vector posters: render A1 landscape or A2 portrait from audited CSV."""
from pathlib import Path
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
ROOT=Path(__file__).resolve().parents[2]
INK='#102B3A';TEAL='#087E8B';CORAL='#B84936';MUTED='#536876';PALE='#E5F1F0';BG='#F3F6F6';LINE='#D4E0E4'
NAMES={'A':'Official output','B':'Full Trace','C':'Python-first + filter','D':'Python-first, no filter'}
ROWS=list(csv.DictReader((ROOT/'docs/evidence/eval_freeze_v1_20261130/condition_summary.csv').open()))
class Poster:
 def __init__(self,path,w,h):
  self.w,self.h=w,h;self.c=canvas.Canvas(str(path),pagesize=(w,h));self.c.setTitle('Does redundancy filtering help CodeAct?');self.c.setAuthor('AIAA4051 Project 14 team')
 def box(self,x,y,w,h,color,r=0):
  self.c.setFillColor(HexColor(color));self.c.roundRect(x,self.h-y-h,w,h,r,fill=1,stroke=0)
 def text(self,s,x,y,w,size=27,bold=False,color=INK):
  p=Paragraph(s,ParagraphStyle('p',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=size*1.23,textColor=HexColor(color)));_,h=p.wrap(w,2000);p.drawOn(self.c,x,self.h-y-h);return h
 def line(self,x1,y1,x2,y2,color=LINE,width=2):
  self.c.setStrokeColor(HexColor(color));self.c.setLineWidth(width);self.c.line(x1,self.h-y1,x2,self.h-y2)
 def arrow(self,x1,y,x2):
  self.line(x1,y,x2,y,TEAL,3);self.line(x2-10,y-7,x2,y,TEAL,3);self.line(x2-10,y+7,x2,y,TEAL,3)
 def panel(self,title,x,y,w,h):
  self.box(x,y,w,h,'#FFFFFF',16);self.text(title,x+24,y+24,w-48,30,True);self.box(x+24,y+76,50,5,TEAL)
 def finish(self):self.c.showPage();self.c.save()
def chart(p,x,y,w,h,metric,small=False):
 # Absolute baselines make the small differences visible without truncated axes.
 maximum=100 if metric=='success' else 14000
 ticks=(0,50,100) if metric=='success' else (0,7000,14000)
 left=78;bw=w-left-12;f=19 if small else 23
 for tick in ticks:
  yy=y+h-h*tick/maximum;p.line(x+left,yy,x+w,yy,LINE,1);p.text(str(tick)+('%' if metric=='success' else ''),x,yy-12,left-5,f-4,color=MUTED)
 step=bw/4
 for i,r in enumerate(ROWS):
  value=int(r['success_count'])/27*100 if metric=='success' else float(r['mean_input_tokens'])
  xx=x+left+step*i+step*.23;bar=step*.55;bh=h*value/maximum
  p.box(xx,y+h-bh,bar,bh,TEAL if r['condition']=='C' else INK,4)
  label=r['success_count']+'/27' if metric=='success' else f'{value:,.0f}'
  p.text(label,xx-15,y+h-bh-36,bar+70,f,True)
  p.text(r['condition'],xx+bar/2-12,y+h+15,65,f+4,True)
def schematic(p,x,y,w,size=26):
 # Schematic return r is not a synthetic result mixed into evaluation data.
 p.text('Same executed tools',x,y,w,size,True,color=TEAL)
 gap=30;half=(w-gap)/2
 for i,cond in enumerate(('C','D')):
  xx=x+i*(half+gap);p.box(xx,y+63,half,225,PALE,12)
  p.text(cond+' feedback',xx+18,y+78,half-36,size,True)
  p.text('Python: return r',xx+18,y+134,half-36,size-3)
  p.text('Trace: other events',xx+18,y+177,half-36,size-3)
  if cond=='D':p.text('+ repeated return r',xx+18,y+220,half-36,size-3)
  else:p.text('duplicate removed',xx+18,y+220,half-36,size-3,True,TEAL)
 p.text('Schematic: r is already visible in Python output.',x,y+309,w,size-5,color=MUTED)
def landscape():
 p=Poster(ROOT/'report/poster.pdf',2383.94,1683.78)
 p.box(0,0,p.w,p.h,BG);p.box(0,0,p.w,220,INK)
 p.text('Does redundancy filtering help CodeAct?',60,38,2260,65,True,'#FFFFFF')
 p.text('Selective tool feedback  |  AIAA4051 Project 14',60,127,2100,30,color='#BBDDDD')
 p.text('SibeiLYU / xuzhueor / Qidan Zheng',60,180,2100,23,color='#FFFFFF')
 for i,label in enumerate(['Qwen3.5-4B','16 DEV / 27 EVAL','Same tools + budgets','Frozen threshold: 24']):
  x=60+i*574;p.box(x,253,542,76,'#FFFFFF',12);p.text(label,x+22,274,500,27,True)
 L,C,R=60,742,1704
 p.panel('01  Remove the duplicate',L,370,650,1060)
 p.text('Less repetition.<br/>Keep useful context.',L+24,478,602,36,True)
 schematic(p,L+24,616,602,26)
 p.text('C filters a complete, visible return<br/>only when it is at least 24 characters.',L+24,1010,602,28)
 p.text('D keeps every trace event.<br/>Same format. Same character budget.',L+24,1130,602,28,True)
 p.text('Errors and blocked calls stay visible.<br/>Filtering does not cancel tool execution.',L+24,1288,602,24,color=MUTED)
 p.panel('02  Success on 27 held-out tasks',C,370,930,580)
 chart(p,C+26,548,850,258,'success')
 p.text('A: Official output  |  B: Full Trace',C+32,863,850,23,color=MUTED)
 p.text('C: Python-first + filter  |  D: Python-first, no filter',C+32,903,850,23,color=MUTED)
 p.panel('03  Mean input tokens per task',C,988,930,442)
 chart(p,C+26,1147,850,173,'input')
 p.panel('04  The matched ablation',R,370,620,1060)
 p.text('C versus D',R+24,478,572,30,True,color=TEAL)
 p.text('1.24%',R+24,549,572,82,True,color=TEAL)
 p.text('less input',R+24,652,572,32)
 p.text('1 fewer',R+24,753,572,57,True,color=CORAL)
 p.text('correct task',R+24,825,572,32)
 p.line(R+24,920,R+596,920)
 p.text('One real trajectory',R+24,959,572,29,True)
 p.text('grand_tour_vacation',R+24,1008,572,25,color=MUTED)
 for y,c,ch,outcome,color in [(1082,'C','768','incorrect',CORAL),(1190,'D','992','correct',TEAL)]:
  p.box(R+24,y,572,82,PALE,10);p.text(c+'   '+ch+' chars',R+43,y+12,320,29,True);p.text(outcome,R+365,y+20,215,25,True,color)
 p.text('Same first four flight calls; 7 model calls each.<br/>This pair does not establish a unique cause.',R+24,1310,572,22,color=MUTED)
 p.box(60,1470,2264,118,INK,14)
 p.text('Small token savings; no accuracy gain over the matched ablation.',86,1494,2200,37,True,'#FFFFFF')
 p.text('108 audited runs  /  619 feedback checks  /  one model and seed',60,1609,2200,23,color=MUTED)
 p.text('github.com/mili5114/NLP_project  |  runner a02fdd9  |  data fa071d0  |  CodeAct: Wang et al., ICML 2024',60,1650,2264,18,color=MUTED)
 p.finish()
def portrait():
 p=Poster(ROOT/'report/poster/poster_A2_portrait.pdf',1190.55,1683.78)
 p.box(0,0,p.w,p.h,BG);p.box(0,0,p.w,210,INK)
 p.text('Less feedback.<br/>Better CodeAct agents?',40,22,1110,49,True,'#FFFFFF')
 p.text('AIAA4051 Project 14  |  SibeiLYU / xuzhueor / Qidan Zheng',40,163,1110,19,color='#FFFFFF')
 p.text('Qwen3.5-4B  /  16 DEV -> 27 EVAL  /  fixed tools & budgets',40,244,1110,23,True)
 p.panel('01  Same output, less repetition',40,309,1110,450)
 schematic(p,64,410,1062,26)
 p.panel('02  Success on 27 held-out tasks',40,772,1110,374)
 chart(p,64,908,1020,140,'success',True)
 p.text('A Official output   /   B Full Trace   /   C Python-first + filter   /   D Python-first, no filter',64,1105,1062,19,color=MUTED)
 p.panel('03  C versus matched no-filter D',40,1182,1110,268)
 p.text('1.24%',64,1294,430,57,True,TEAL);p.text('less input',64,1370,430,27)
 p.text('1 fewer',610,1294,500,57,True,CORAL);p.text('correct task',610,1370,500,27)
 p.text('Case: grand_tour_vacation | C: 768 chars, wrong; D: 992 chars, correct.',64,1415,1062,18,color=MUTED)
 p.box(40,1486,1110,98,INK,12)
 p.text('Small savings; no accuracy gain over D.',62,1509,1066,32,True,'#FFFFFF')
 p.text('C: visible returns >=24 chars only; errors / blocked calls retained.',40,1605,1110,19,color=MUTED)
 p.text('108 audited runs | one model / seed | Wang et al., ICML 2024 | github.com/mili5114/NLP_project',40,1644,1110,15,color=MUTED)
 p.finish()
if __name__=='__main__':landscape()
