"""Academic-style 56 x 86 cm portrait poster using only this project's evidence."""
from pathlib import Path
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'report/poster/poster_research_56x86.pdf'
ROWS = list(csv.DictReader((ROOT/'docs/evidence/eval_freeze_v1_20261130/condition_summary.csv').open()))
CM = 72/2.54
W,H = 56*CM,86*CM
NAVY='#27243E'; PURPLE='#49305A'; MAGENTA='#AC3586'; BLUE='#5E78A2'; TEAL='#166E75'; DARK='#292C3A'; MUTED='#556273'; RULE='#CED4DF'; LIGHT='#F2F3F7'; WHITE='#FFFFFF'; RED='#A94041'
c=canvas.Canvas(str(OUT),pagesize=(W,H))
c.setTitle('Selective Tool Feedback for CodeAct')
c.setAuthor('Sibei Lyu; Zhuoer Xu; Qidan Zheng')

def rect(x,y,w,h,color):
 c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def line(x1,y1,x2,y2,color=RULE,lw=1.3):
 c.setStrokeColor(HexColor(color));c.setLineWidth(lw);c.line(x1,H-y1,x2,H-y2)
def txt(s,x,y,w,size=21,bold=False,color=DARK,leading=None):
 st=ParagraphStyle('x',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=leading or size*1.28,textColor=HexColor(color),spaceAfter=0)
 p=Paragraph(s,st);_,h=p.wrap(w,2000);p.drawOn(c,x,H-y-h);return h
def band(title,x,y,w):
 rect(x,y,w,42,MAGENTA);txt(title,x+12,y+7,w-24,25,True,WHITE)
def small_title(title,x,y,w):
 txt(title,x,y,w,25,True,PURPLE);line(x,y+39,x+w,y+39,MAGENTA,2)
def bullet(s,x,y,w,size=20):
 txt('&#8226; '+s,x,y,w,size)

rect(0,0,W,H,WHITE)
rect(0,0,W,200,NAVY)
txt('Selective Tool Feedback for CodeAct',47,39,W-95,55,True,WHITE)
txt('A frozen evaluation of redundancy filtering',50,120,W-100,34,False,'#E8E1EE')
rect(0,200,W,74,BLUE)
txt('Sibei Lyu  |  Zhuoer Xu  |  Qidan Zheng',50,219,W-100,27,True,WHITE)
txt('AIAA4051 · Project 14',50,282,W-100,22,False,MUTED)

M=50;gap=36;col=(W-2*M-gap)/2;xl=M;xr=M+col+gap

band('Research question & contribution',xl,335,col)
txt('Can a code-action agent receive less repeated tool feedback without losing task success?',xl+4,390,col-8,29,True,PURPLE)
txt('CodeAct executes generated Python between model turns. A tool return may appear both in Python output and in an ordered call trace. We study whether omitting the already-visible copy reduces input cost.',xl+4,478,col-8,21)
small_title('What our team built',xl+4,603,col-8)
bullet('A runnable, fixed-budget CodeAct evaluation for four feedback conditions.',xl+4,652,col-8)
bullet('A conservative duplicate-return rule selected on DEV, then frozen.',xl+4,719,col-8)
bullet('A matched C/D ablation and offline audit of 108 EVAL episodes.',xl+4,786,col-8)
txt('We retain per-task model calls, generated code, tool returns, the exact feedback shown to the model, and final answers for later inspection.',xl+4,854,col-8,18,False,MUTED)

band('Study design',xr,335,col)
txt('16 DEV tasks select the rule; 27 held-out EVAL tasks test it. All four conditions use Qwen3.5-4B, the same task set, tools, prompts, seed and budgets.',xr+4,390,col-8,21)
txt('Each task permits 12 interaction turns plus a final-only answer, at most 32 tool-call attempts, 2,000 feedback characters per turn and 180 seconds.',xr+4,476,col-8,17,False,MUTED)
for i,(name,detail) in enumerate([
 ('A  Official output','Course baseline feedback.'),
 ('B  Full Trace','All ordered tool-call returns.'),
 ('C  Filtered trace','Python-first rendering; omit qualified duplicates.'),
 ('D  No-filter match','Same renderer as C, filtering disabled.')]):
  yy=548+i*77;rect(xr+4,yy,53,48,PURPLE if i<2 else TEAL);txt(name[0],xr+21,yy+9,30,24,True,WHITE)
  txt(name[3:],xr+70,yy-2,col-80,23,True,PURPLE);txt(detail,xr+70,yy+31,col-80,19)
txt('The C/D pair isolates the filter within one feedback renderer.',xr+4,862,col-8,22,True,TEAL)

band('Method: remove only visible duplicates',M,944,W-2*M)
txt('Keep tool order, arguments, exceptions and blocked calls. For a successful tool call, omit its trace return only if the complete return is already visible in Python output and has at least 24 characters.',M+4,1002,W-2*M-8,23)
txt('DEV selection compared three thresholds under the same success-first criterion; the 24-character rule was frozen before EVAL. The method does not suppress new return values or alter executed tool effects.',M+4,1086,W-2*M-8,18,False,MUTED)
small_title('Same execution, different visible feedback',M+4,1150,W-2*M-8)
half=(W-2*M-gap)/2
for x,head,rows,accent in [
 (xl,'C · filter ON',['Python output: return r','Trace: ordered call, return omitted','Model sees r once'],TEAL),
 (xr,'D · filter OFF',['Python output: return r','Trace: ordered call, return r','Model sees r twice'],MAGENTA)]:
 rect(x,1223,col,187,LIGHT);rect(x,1223,col,7,accent)
 txt(head,x+17,1242,col-34,25,True,accent)
 for j,row in enumerate(rows):txt(row,x+17,1289+j*37,col-34,20)
txt('Schematic r illustrates duplication; it is not a measured task outcome.',M+4,1428,W-2*M-8,17,False,MUTED)

band('Held-out results: all 27 tasks per condition',M,1480,W-2*M)
small_title('Task success',xl+4,1545,col-8)
top=1655;chart_h=325;axis_x=xl+75;axis_w=col-105
for rate in (0,.5,1):
 y=top+chart_h*(1-rate);line(axis_x,y,axis_x+axis_w,y,RULE,1);txt(f'{int(rate*100)}%',xl+4,y-13,65,17,False,MUTED)
for i,row in enumerate(ROWS):
 rate=int(row['success_count'])/27;bw=axis_w/6;bx=axis_x+(i+.55)*axis_w/4;bh=rate*chart_h
 rect(bx,top+chart_h-bh,bw,bh,TEAL if row['condition']=='C' else PURPLE)
 txt(row['success_count']+'/27',bx-8,top+chart_h-bh-41,bw+30,22,True)
 txt(row['condition'],bx+12,top+chart_h+12,bw+16,23,True)
small_title('Mean input tokens / task',xr+4,1545,col-8)
for i,row in enumerate(ROWS):
 yy=1644+i*91;v=float(row['mean_input_tokens']);wid=(col-230)*v/14000
 txt(row['condition'],xr+5,yy+1,35,22,True);rect(xr+48,yy+3,wid,28,TEAL if row['condition']=='C' else BLUE)
 txt(f'{v:,.0f}',xr+58+wid,yy-1,135,21,True)
txt('Paired tasks: C/B = 22 both correct, 1 C-only, 0 B-only, 4 both wrong. C/D = 23 both correct, 0 C-only, 1 D-only, 3 both wrong.',M+4,2020,W-2*M-8,18)
txt('By category, C/D correct: decoding 2/2 vs 2/2; trade 4/5 vs 4/5; travel 8/9 vs 9/9; web 9/11 vs 9/11. Means include failures.',M+4,2070,W-2*M-8,18)
txt('Mean output tokens / task: A 823, B 595, C 592, D 606. Mean model calls: A 8.44, B 6.56, C 6.74, D 6.74.',M+4,2103,W-2*M-8,16,False,MUTED)

band('Matched ablation: a cost-quality trade-off',M,2130,W-2*M)
txt('C vs D',M+4,2192,180,30,True,PURPLE)
txt('1.24% fewer input tokens',M+180,2194,560,27,True,TEAL)
txt('but 1 fewer correct task',M+760,2194,650,27,True,RED)
txt('In grand_tour_vacation, both conditions made the same four flight calls. C omitted an already-visible return (768 feedback characters) and answered incorrectly; D retained it (992 characters) and answered correctly. One case cannot establish a unique cause.',M+4,2252,W-2*M-8,20)
line(M,2340,W-M,2340)
txt('Takeaway  Conservative filtering saves a small amount of input; this matched test does not show an accuracy gain. Feedback compression should be judged with task success, not token cost alone.',M+4,2350,W-2*M-8,17,True,PURPLE)
txt('Evidence: 108 audited EVAL records · one model and seed · frozen DEV choice · full traces and code: github.com/mili5114/NLP_project',M+4,2412,W-2*M-8,12,False,MUTED)
c.showPage();c.save();print(OUT)
