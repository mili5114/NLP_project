"""Build the editable Markdown research report as a paginated review PDF."""
from pathlib import Path
import re,html,json
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image,KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor,white
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
ROOT=Path(__file__).resolve().parents[1];W,H=A4;WIDTH=W-88
styles={
 'body':ParagraphStyle('body',fontName='Helvetica',fontSize=10,leading=13.2,spaceAfter=7,splitLongWords=True),
 'title':ParagraphStyle('title',fontName='Helvetica-Bold',fontSize=23,leading=27,spaceAfter=8,textColor=HexColor('#102b3a')),
 'subtitle':ParagraphStyle('subtitle',fontName='Helvetica',fontSize=14,leading=18,spaceAfter=12,textColor=HexColor('#087e8b')),
 'h':ParagraphStyle('h',fontName='Helvetica-Bold',fontSize=13.5,leading=17,spaceBefore=8,spaceAfter=8,textColor=HexColor('#102b3a'),keepWithNext=True),
 'h2':ParagraphStyle('h2',fontName='Helvetica-Bold',fontSize=11,leading=14,spaceBefore=6,spaceAfter=5,keepWithNext=True),
 'cell':ParagraphStyle('cell',fontName='Helvetica',fontSize=8.4,leading=10.5,splitLongWords=True),
 'cellhead':ParagraphStyle('cellhead',fontName='Helvetica-Bold',fontSize=8.4,leading=10.5,textColor=HexColor('#102b3a'),splitLongWords=True),
 'caption':ParagraphStyle('caption',fontName='Helvetica-Oblique',fontSize=8.5,leading=11,spaceAfter=7)}
def p(s,sty='body'):return Paragraph(html.escape(s).replace('**',''),styles[sty])
def grid(rows):
 n=len(rows[0]);widths=[WIDTH/n]*n
 if n==2:widths=[WIDTH*.24,WIDTH*.76]
 if n==3:widths=[WIDTH*.29,WIDTH*.47,WIDTH*.24]
 if n==4:widths=[WIDTH*.36,WIDTH*.2,WIDTH*.19,WIDTH*.25]
 if n==5:widths=[WIDTH*.38]+[WIDTH*.155]*4
 if n==6:widths=[WIDTH*.16,WIDTH*.13,WIDTH*.14,WIDTH*.21,WIDTH*.21,WIDTH*.15]
 t=Table([[p(s,'cellhead' if i==0 else 'cell') for s in row] for i,row in enumerate(rows)],colWidths=widths,repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#e4efef')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.7,HexColor('#087e8b')),('LINEBELOW',(0,1),(-1,-1),.3,HexColor('#d4e0e4')),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
 return t
lines=(ROOT/'report/final_report.md').read_text(encoding='utf-8-sig').splitlines();story=[];buf=[]
def flush():
 if buf:story.append(p(' '.join(buf)));buf.clear()
i=0
while i<len(lines):
 s=lines[i].strip()
 if not s:flush();i+=1;continue
 if s=='<!-- PAGE -->':flush();story.append(PageBreak());i+=1;continue
 if s.startswith('# '):flush();story.append(p(s[2:],'title'));i+=1;continue
 if s.startswith('## '):flush();story.append(p(s[3:],'subtitle'));i+=1;continue
 if s.startswith('#### '):flush();story.append(p(s[5:],'h2'));i+=1;continue
 if s.startswith('### '):flush();story.append(p(s[4:],'h'));i+=1;continue
 if s.startswith('|'):
  flush();rows=[]
  while i<len(lines) and lines[i].strip().startswith('|'):
   row=[x.strip() for x in lines[i].strip().strip('|').split('|')]
   if not all(re.fullmatch(r'[: -]+',x or ' ') for x in row):rows.append(row)
   i+=1
  story.extend([Spacer(1,4),grid(rows),Spacer(1,10)]);continue
 if s.startswith('!['):
  flush();m=re.match(r'!\[(.*?)\]\((.*?)\)',s);image=Image(str(ROOT/'report'/m[2]));scale=min(WIDTH/image.imageWidth,155/image.imageHeight);image.drawWidth=image.imageWidth*scale;image.drawHeight=image.imageHeight*scale;image.hAlign='CENTER';story.extend([image,p(m[1],'caption')]);i+=1;continue
 buf.append(s);i+=1
flush()
def footer(c,doc):
 c.saveState();c.setStrokeColor(HexColor('#d4e0e4'));c.line(44,H-34,W-44,H-34);c.setFillColor(HexColor('#536876'));c.setFont('Helvetica',8);c.drawString(44,H-27,'AIAA4051 | Project 14 | Team review copy');c.drawRightString(W-44,26,('Body '+str(doc.page)+'/6') if doc.page<=6 else ('References / appendix | '+str(doc.page)));c.restoreState()
SimpleDocTemplate(str(ROOT/'report/final_report_review_layout.pdf'),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=45,bottomMargin=43,title='Selective Tool Feedback for CodeAct',author='AIAA4051 Project 14 team').build(story,onFirstPage=footer,onLaterPages=footer)
print('Generated report/final_report.pdf')
