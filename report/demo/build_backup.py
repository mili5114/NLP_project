from pathlib import Path
import csv
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.colors import HexColor,white
from reportlab.lib.pagesizes import landscape,A4
ROOT=Path(__file__).resolve().parents[2];styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='Big',fontSize=26,leading=32,textColor=HexColor('#102b3a'),spaceAfter=20));styles['BodyText'].fontSize=13;styles['BodyText'].leading=19
story=[]
def p(text):return Paragraph(text,styles['BodyText'])
def title(text):story.append(Paragraph(text,styles['Big']))
def table(rows,widths):
 t=Table([[p(str(x)) for x in row] for row in rows],colWidths=widths,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#dceeed')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.4,HexColor('#d4e0e4')),('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10)]));story.append(t)
title('Frozen EVAL: quality / cost trade-off')
story+=[p('Static backup for the recorded-trajectory demo. This is saved evidence, not a live model run.'),Spacer(1,16)]
s=list(csv.DictReader((ROOT/'docs/evidence/eval_freeze_v1_20261130/condition_summary.csv').open()))
table([['Condition','Correct','Input tokens / task','Output tokens / task']]+[[r['condition'],r['success_count']+'/27',f"{float(r['mean_input_tokens']):,.2f}",f"{float(r['mean_output_tokens']):,.2f}"] for r in s],[125,125,250,250])
story+=[Spacer(1,20),p('<b>C vs D:</b> 1.24% fewer input tokens, one fewer correct task. C does not outperform its matched no-filter ablation in accuracy.'),Spacer(1,14),p('Qwen3.5-4B, fixed BF16/greedy/non-thinking settings. C2 threshold 24 selected on DEV. All 108 EVAL slots retained and independently audited. Runner a02fdd9; data fa071d0.'),PageBreak()]
title('Same task, different feedback: grand_tour_vacation')
table([['C: Python-first + filtering','D: Python-first, no filtering'],['Turn 1: same four find_flights calls. Event 4 removed from trace because its return is already visible in Python output.','Turn 1: same four calls. Trace retains all four events.'],['Visible feedback: 768 characters.','Visible feedback: 992 characters.'],['Turn 2: book_hotel("C", "high rating") and the other cities.','Turn 2: book_hotel("C", "high_rating") and the other cities.'],['Turn 6 uses hotel values 95/130/150/120 in budget calculations.','Turn 5 calls budget_calculator using 110/135/160/120.'],['Incorrect; 7 calls; 13,606 input tokens.','Correct; 7 calls; 16,030 input tokens.']],[375,375])
story+=[Spacer(1,16),p('The records show action and information-use differences, including retries. They do not prove filtering alone caused the incorrect result. Open the offline HTML to inspect full actual tool returns, visible feedback and all subsequent actions.'),PageBreak()]
title('Contrasting cases and validity')
table([['Case','Observed C / D behavior'],['leisure_and_business_combo','Both correct. C: 6 calls / 10,545 input tokens; D: 5 / 8,690.'],['last_minute_tokyo_trip','Both correct. C: 3 calls / 3,345 input tokens; D: 4 / 5,007.'],['total_price_of_selected_items_1','Both have no answer after turn exhaustion; 13 calls and 34,180 input tokens each.'],['shortest_caesar_decoded_message','Both correct; matching 6 calls / 6,949 input tokens; no aligned feedback difference.']],[280,470])
story+=[Spacer(1,18),p('Limits: one model, one seed, 27 fixed tasks. Only one success-discordant pair in each C/B and C/D comparison. No EVAL retuning or retry-to-success. A log scan does not establish a hard execution sandbox.'),Spacer(1,14),p('Replay: report/demo/index.html. Full cases: report/demo/case_analysis.md. Evidence: docs/evidence/eval_freeze_v1_20261130/. Presenter instructions: speaker_notes.md.')]
SimpleDocTemplate(str(ROOT/'report/demo/static_backup.pdf'),pagesize=landscape(A4),rightMargin=35,leftMargin=35,topMargin=32,bottomMargin=32).build(story)
print('Built static_backup.pdf')
