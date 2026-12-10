"""Academic-style 56 x 86 cm portrait poster using only this project's evidence."""
from pathlib import Path
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'report/poster/poster_research_56x86_rev7.pdf'
ROWS = list(csv.DictReader((ROOT/'docs/evidence/eval_freeze_v1_20261130/condition_summary.csv').open()))
CM = 72/2.54
W,H = 56*CM,86*CM
NAVY='#27243E'; PURPLE='#49305A'; MAGENTA='#AC3586'; BLUE='#5E78A2'; TEAL='#166E75'; DARK='#20212B'; MUTED='#20212B'; RULE='#CED4DF'; LIGHT='#F2F3F7'; WHITE='#FFFFFF'; RED='#A94041'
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

def section_label(label,x,y,w):
 rect(x,y,w,35,TEAL);txt(label,x+10,y+5,w-20,21,True,WHITE)

rect(0,0,W,H,WHITE)
rect(0,0,W,200,NAVY)
txt('Selective Tool Feedback for CodeAct',47,39,W-95,55,True,WHITE)
txt('A frozen evaluation of redundancy filtering',50,120,W-100,34,False,'#E8E1EE')
rect(0,200,W,74,BLUE)
txt('Sibei Lyu  |  Zhuoer Xu  |  Qidan Zheng',50,219,W-100,27,True,WHITE)
txt('AIAA4051 · Project 14  |  Code and evidence: github.com/mili5114/NLP_project',50,282,W-100,22,False,DARK)

M=50;gap=36;col=(W-2*M-gap)/2;xl=M;xr=M+col+gap

band('Research question & contribution',xl,320,col)
txt('Can an agent receive less repeated tool feedback without losing task success?',xl+4,370,col-8,29,True,PURPLE)
txt('CodeAct executes generated Python between model turns. Successful tool returns can appear in both interpreter output and an ordered call trace. We test whether removing only the repeated copy reduces measured input while retaining task performance.',xl+4,444,col-8,20)
section_label('OUR CONTRIBUTIONS',xl+4,555,col-8)
bullet('A reproducible local runner for the prescribed CodeAct tasks, with fixed budgets and per-turn event logs.',xl+8,602,col-16,18)
bullet('A conservative duplicate-return filter, selected among three thresholds on DEV and frozen before EVAL.',xl+8,660,col-16,18)
bullet('A matched C/D ablation, offline scoring pipeline, and independent audit of all 108 episodes.',xl+8,718,col-16,18)
section_label('WHAT IS MEASURED',xl+4,780,col-8)
txt('We retain actions, tool calls, visible feedback, model-call/token use and final answers. Failures and no-answer episodes stay in the denominator.',xl+8,828,col-16,18)
txt('Only feedback presentation changes; the model, tools and tool execution stay fixed.',xl+8,902,col-16,18,True,TEAL)
section_label('WHY THE QUESTION MATTERS',xl+4,968,col-8)
txt('The trace links each return to its tool and arguments. Removing a duplicate saves context but may also remove a useful cue, so we measure cost and task success together.',xl+8,1015,col-16,18)

band('Study design & conditions',xr,320,col)
txt('16 DEV tasks select the rule; 27 fixed EVAL tasks test the frozen choice. All conditions use Qwen3.5-4B, the same tools, prompts, seed, runtime and task budgets.',xr+4,370,col-8,20)
section_label('FOUR FEEDBACK CONDITIONS',xr+4,466,col-8)
for i,(name,detail) in enumerate([
 ('A  Official output','Course baseline feedback.'),
 ('B  Full Trace','Every ordered tool return.'),
 ('C  Filtered trace','Python first; omit qualified duplicate returns.'),
 ('D  Matched control','Same Python-first format, without filtering.')]):
 yy=510+i*60;rect(xr+4,yy,45,43,PURPLE if i<2 else TEAL);txt(name[0],xr+18,yy+8,30,23,True,WHITE)
 txt(name[3:],xr+62,yy-2,col-70,21,True,PURPLE);txt(detail,xr+62,yy+27,col-70,17)
section_label('SHARED COURSE BUDGETS',xr+4,770,col-8)
budget_items=[('12 + 1','interaction + final-only calls'),('384 / 128','output tokens: interaction / final'),
              ('32','tool attempts per task, including blocked'),('180 s','hard task deadline'),
              ('2,000','feedback characters per turn')]
for i,(v,label) in enumerate(budget_items):
 col_idx=i%2;row=i//2;bx=xr+8+col_idx*((col-32)/2+8);by=816+row*58
 txt(v,bx,by,88,21,True,TEAL);txt(label,bx+94,by+1,(col-32)/2-100,16)
section_label('MATCHED ABLATION',xr+4,1008,col-8)
txt('C vs D isolates filtering: same Python-first renderer and limits, with filtering enabled only in C. A/B also change feedback organization.',xr+8,1051,col-16,16)

band('How feedback is selected and shown',M,1140,W-2*M)
flow=[('1','Run action','Execute Python; record each tool event in order.'),('2','Show Python','Keep the visible output within its fixed budget.'),('3','Check return','Match only complete successful returns of at least 24 characters.'),('4','Render trace','C omits a qualified duplicate; D retains the full event.'),('5','Continue','Send exact feedback to the next model turn; retain all task effects.')]
fw=(W-2*M-4*18)/5
for i,(n,title,body) in enumerate(flow):
 xx=M+i*(fw+18);rect(xx,1204,fw,175,LIGHT);rect(xx,1204,fw,8,TEAL if i in (1,3) else PURPLE)
 rect(xx+14,1228,42,42,TEAL if i in (1,3) else PURPLE);txt(n,xx+28,1236,20,22,True,WHITE)
 txt(title,xx+14,1282,fw-28,21,True,PURPLE);txt(body,xx+14,1328,fw-28,17)
 if i<4:
  line(xx+fw+3,1494,xx+fw+14,1494,MAGENTA,2)
txt('Eligibility is deterministic. Errors, blocked, short, opaque and truncated returns stay in the trace.',M+5,1392,W-2*M-10,18,True,DARK)

band('Frozen A/B/C/D EVAL results · 27 tasks per condition',M,1440,W-2*M)
rect(xl,1490,col,67,LIGHT);rect(xl,1490,8,67,TEAL)
txt('MATCHED C/D · TASK SUCCESS',xl+22,1496,col-36,15,True,PURPLE)
txt('C 23/27  ·  D 24/27  ·  D solves 1 more task',xl+22,1519,col-36,20,True,DARK)
rect(xr,1490,col,67,LIGHT);rect(xr,1490,8,67,BLUE)
txt('MATCHED C/D · MEAN INPUT TOKENS / TASK',xr+22,1496,col-36,15,True,PURPLE)
txt('C 10,983  ·  D 11,121  ·  C uses 1.24% fewer',xr+22,1519,col-36,20,True,DARK)
small_title('Task success',xl+4,1580,col-8)
axis_x=xl+82;axis_w=col-235
for i,row in enumerate(ROWS):
 y=1640+i*34;rate=int(row['success_count'])/27;color=TEAL if row['condition']=='C' else PURPLE
 txt(row['condition'],xl+6,y-17,45,25,True,color)
 line(axis_x,y,axis_x+axis_w,y,RULE,3)
 line(axis_x,y,axis_x+axis_w*rate,y,color,5)
 c.setFillColor(HexColor(color));c.circle(axis_x+axis_w*rate,H-y,12,stroke=0,fill=1)
 txt(f"{row['success_count']}/27",axis_x+axis_w+20,y-16,110,21,True,DARK)
line(axis_x,1790,axis_x+axis_w,1790,RULE,1)
for rate in (0,.5,1):txt(f'{int(rate*100)}%',axis_x+axis_w*rate-19,1794,60,15,False,DARK)
small_title('Mean input tokens / task',xr+4,1580,col-8)
for i,row in enumerate(ROWS):
 y=1640+i*34;v=float(row['mean_input_tokens']);color=TEAL if row['condition']=='C' else BLUE
 txt(row['condition'],xr+6,y-17,45,25,True,color)
 line(xr+82,y,xr+82+axis_w,y,RULE,3)
 line(xr+82,y,xr+82+axis_w*v/14000,y,color,5)
 c.setFillColor(HexColor(color));c.circle(xr+82+axis_w*v/14000,H-y,12,stroke=0,fill=1)
 txt(f'{v:,.0f}',xr+82+axis_w+18,y-16,120,21,True,DARK)
line(xr+82,1790,xr+82+axis_w,1790,RULE,1)
for v in (0,7000,14000):txt(f'{v/1000:g}k',xr+82+axis_w*v/14000-17,1794,60,15,False,DARK)

section_label('WHERE THE CONDITIONS DIFFER · CATEGORY SUCCESS',M,1840,W-2*M)
cats=list(csv.DictReader((ROOT/'docs/evidence/eval_freeze_v1_20261130/category_summary.csv').open()))
cat_names=[('message_decoder','Message decoding'),('trade_calculator','Trade calculation'),('travel_itinerary_planning','Travel planning'),('web_browsing','Web browsing')]
cat_positions=[(M+6,1888),(W*.51,1888),(M+6,1992),(W*.51,1992)]
cat_panel_w=(W-2*M-34)/2
for (key,label),(xx,top) in zip(cat_names,cat_positions):
 vals={r['condition']:r for r in cats if r['category']==key};n=int(vals['A']['N'])
 txt(label,xx,top,cat_panel_w,17,True,PURPLE)
 gx=xx+54;gw=cat_panel_w-145;gy=top+29
 for cond,j in [('A',0),('B',1),('C',2),('D',3)]:
  yy=gy+j*19;rate=int(vals[cond]['successes'])/n;cc=TEAL if cond=='C' else (BLUE if cond=='D' else PURPLE)
  txt(cond,xx+4,yy-9,28,16,True,cc);line(gx,yy,gx+gw,yy,RULE,2.2)
  c.setFillColor(HexColor(cc));c.circle(gx+gw*rate,H-yy,6.8,stroke=0,fill=1)
  txt(f"{vals[cond]['successes']}/{n}",gx+gw+8,yy-9,48,16,True,cc)
 for tick in (0,.5,1):
  tx=gx+gw*tick;line(tx,gy-5,tx,gy+62,RULE,.9);txt(f'{int(tick*100)}%',tx-10,top+94,40,13,False,DARK)

band('Paired outcomes & what the trajectories show',M,2125,W-2*M)
txt('MATCHED C/D · 27 paired tasks',M+8,2175,W*.46,19,True,PURPLE)
legend=[('Both correct',23,TEAL),('D only',1,RED),('Both wrong',3,'#AEB6C2')]
barx=M+160;barw=W*.35
for ri,(label,count,color) in enumerate(legend):
 yy=2210+ri*25;txt(label,M+8,yy-11,145,15,True,color)
 rect(barx,yy-7,barw,18,LIGHT);rect(barx,yy-7,barw*count/27,18,color)
 txt(str(count),barx+barw*count/27+8,yy-11,36,15,True,DARK)
txt('One discordant pair; 26/27 outcomes agree. Descriptive evidence, not a significance claim.',M+8,2290,W*.46,13,True,RED)
line(W*.51,2170,W*.51,2330,RULE,1)
txt('Observed feedback change · grand_tour_vacation',W*.54,2175,W*.42,19,True,PURPLE)
rect(W*.55,2205,W*.38,54,LIGHT);rect(W*.55,2205,W*.19,54,'#E5EDF3');rect(W*.74,2205,W*.19,54,'#E8F2F1')
txt('D · full trace',W*.56,2210,W*.17,14,True,BLUE);txt('4 flight returns\n992 visible chars',W*.56,2232,W*.17,12)
txt('C · filtered trace',W*.75,2210,W*.17,14,True,TEAL);txt('one duplicate hidden\n768 visible chars',W*.75,2232,W*.17,12)
txt('Same four calls. C was wrong and D correct, but later calls differed; this single case cannot prove why.',W*.55,2270,W*.38,13)

rect(M,2335,W-2*M,30,NAVY)
txt('TAKEAWAY  ·  C saves 1.24% mean input tokens vs D, while D solves one more task. No accuracy gain is established.',M+10,2340,W-2*M-20,15,True,WHITE)
c.showPage();c.save();print(OUT)
