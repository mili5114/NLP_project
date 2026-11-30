"""Editable vector poster source. Render: bundled Python build_poster.py."""
from pathlib import Path
import csv,json
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,Color,white
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
ROOT=Path(__file__).resolve().parents[2]
W,H=2383.94,1683.78 # A1 landscape; adaptable layout, not an asserted course size
NAVY='#102B3A';TEAL='#087E8B';CORAL='#B84936';MUTED='#536876';PAPER='#F1F5F5';BORDER='#D4E0E4'
OUT=ROOT/'report/poster.pdf';c=canvas.Canvas(str(OUT),pagesize=(W,H));c.setTitle('Less redundant feedback. A better CodeAct agent?');c.setAuthor('AIAA4051 Project 14 team')
def rect(x,y,w,h,color,r=0):
 c.setFillColor(HexColor(color));c.setStrokeColor(HexColor(color));c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
def text(s,x,y,w,size=23,color=NAVY,bold=False,leading=None):
 style=ParagraphStyle('p',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=leading or size*1.3,textColor=HexColor(color))
 p=Paragraph(s,style);_,h=p.wrap(w,H);p.drawOn(c,x,H-y-h);return h
def section(title,x,y,w,h):
 rect(x,y,w,h,'#FFFFFF',16);text(title,x+24,y+22,w-48,29,bold=True);rect(x+24,y+72,54,5,TEAL)
def line(s,x,y,size=22,color=NAVY,bold=False):
 c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.setFillColor(HexColor(color));c.drawString(x,H-y-size,s)
rect(0,0,W,H,PAPER);rect(0,0,W,218,NAVY)
text('Less redundant feedback.<br/>A better CodeAct agent?',60,28,1800,57,'#FFFFFF',True,64)
text('AIAA4051 | Project 14',1850,42,470,25,'#74D2D3',True)
text('SibeiLYU  /  xuzhueor  /  Qidan Zheng',60,170,1800,22,'#C9DCDF')
text('FROZEN HELD-OUT EVALUATION  |  27 tasks per condition  |  every failure retained',60,239,2200,21,MUTED,True)
summary=list(csv.DictReader((ROOT/'docs/evidence/eval_freeze_v1_20261130/condition_summary.csv').open()))
for i,s in enumerate(summary):
 x=60+i*574;rect(x,284,542,108,'#FFFFFF',12);rect(x,284,8,108,TEAL if s['condition']=='C' else NAVY,3)
 text(s['condition']+'  '+{'A':'Official output','B':'Full Trace','C':'Python-first + filter','D':'Python-first, no filter'}[s['condition']],x+26,296,500,22,bold=True)
 text(s['success_count']+'/27',x+26,328,230,38,TEAL if s['condition']=='C' else NAVY,True)
 text(f"{int(s['success_count'])/27:.2%} success",x+260,342,255,25,MUTED)
L,C,R=60,742,1704
section('01  Question & mechanism',L,424,650,460)
text('Can removing already-visible tool returns reduce cost without losing useful context?',L+24,514,602,27,bold=True)
text('CodeAct alternates Python actions, real tool calls and feedback. Feedback is part of the next model input.',L+24,627,602,24)
text('<b>C:</b> Python output first. Remove a successful return from the trace only when its complete normalized text is already visible and at least 24 characters long.',L+24,714,602,23)
text('<b>D:</b> Same format and budget, with filtering disabled. Errors and blocked calls stay visible.',L+24,819,602,21)
section('02  Controlled comparison',L,914,650,570)
y=1004
for head,body in [('Model','Qwen3.5-4B; BF16, greedy, non-thinking; one fixed revision and seed (4051).'),('Selection','16 DEV tasks; thresholds 12 / 24 / 48. All 14/16; C2 wins the prespecified tie-break.'),('Common budgets','12 interaction calls + final-only; 384 / 128 output tokens; 3072 total; 180 seconds/task.'),('Feedback','2000 characters total; Python body up to 1000; trace fills the remaining room.'),('Reused vs changed','Reused official CodeAct tasks/tools. A built the runner; B changed feedback; C built offline scoring, audit and analysis.')]:
 text(head,L+24,y,602,22,TEAL,True);h=text(body,L+24,y+32,602,21);y+=h+44
section('03  Results: quality and cost',C,424,930,620)
text('C is not the most accurate condition.',C+24,514,882,32,bold=True)
text('Filtering saves a little input, but loses one success against its matched ablation.',C+24,563,882,23,MUTED)
# Vector success bars; full 0..100% axis.
bx=C+102;by=662;bw=700;bh=190
for tick in (0,25,50,75,100):
 yy=by+bh-bh*tick/100;rect(bx,yy,bw,1,BORDER);text(str(tick)+'%',C+24,yy-11,70,17,MUTED)
for i,s in enumerate(summary):
 x=bx+42+i*174;value=int(s['success_count'])/27;rect(x,by+bh-bh*value,98,bh*value,TEAL if s['condition']=='C' else NAVY,4);text(s['condition'],x+30,by+bh+10,65,23,bold=True);text(str(s['success_count'])+'/27',x+12,by+bh-bh*value-34,115,20,bold=True)
xs=[C+24,C+162,C+350,C+550,C+730]
for x,label in zip(xs,['Condition','Input tokens','Output tokens','Calls','Correct']):text(label,x,910,185,19,MUTED,True)
for i,s in enumerate(summary):
 y=946+25*i
 for x,val in zip(xs,[s['condition'],f"{float(s['mean_input_tokens']):,.2f}",f"{float(s['mean_output_tokens']):,.2f}",f"{float(s['mean_model_calls']):.2f}",s['success_count']+'/27']):text(val,x,y,185,19)
section('04  Paired trajectory: a quality regression',C,1076,930,408)
text('grand_tour_vacation  |  C versus D',C+24,1163,882,25,bold=True)
text('Turn 1: same four flight calls. C omits event 4 because its return is already in Python output. Visible feedback: <b>768 vs 992 characters</b>.',C+24,1210,882,23)
text('Final outcome: <b>C incorrect, D correct</b>; both use 7 calls. Input tokens: 13,606 vs 16,030. A smaller feedback does not guarantee a better answer.',C+24,1300,882,23)
text('C vs D: 23 both correct / 0 C-only / 1 D-only / 3 both wrong. This descriptive pair is not proof of a single causal failure mechanism.',C+24,1400,882,20,MUTED)
section('05  What the ablation says',R,424,620,466)
text('1.24% less input',R+24,522,572,44,TEAL,True)
text('1 fewer correct task',R+24,590,572,35,CORAL,True)
text('C relative to D on EVAL. Compared with B, C has one extra success and uses 1.53% fewer input tokens.',R+24,662,572,24)
text('D has the highest observed success rate. We retain the DEV-selected C2 and report this negative accuracy result.',R+24,770,572,23,bold=True)
section('06  Evidence & boundaries',R,922,620,562)
y=1010
for head,body in [('Audit','108/108 slots; zero errors/warnings. 619 action feedbacks independently reconstructed.'),('Failures retained','No answer: A 5; B/C/D 2 each. No retry-to-success or EVAL retuning.'),('Limits','27 fixed tasks, one model/seed. Only one discordant pair per comparison. No real 180-second cutoff triggered.'),('Next small experiment','On a new development split, test whether keeping tool identity beside deduplicated returns preserves associations.')]:
 text(head,R+24,y,572,22,TEAL,True);h=text(body,R+24,y+32,572,21);y+=h+44
rect(60,1518,W-120,108,NAVY,12)
text('REPRODUCE  github.com/mili5114/NLP_project',84,1534,2200,22,'#FFFFFF',True)
text('runner a02fdd9  |  data fa071d0  |  batch eval_freeze_v1_20261130_020552  |  C2 threshold 24',84,1571,2200,18,'#C9DCDF')
text('Wang et al. Executable Code Actions Elicit Better LLM Agents, ICML 2024.  |  Evidence: docs/evidence/eval_freeze_v1_20261130/',60,1643,2250,16,MUTED)
c.showPage();c.save();print(OUT)
