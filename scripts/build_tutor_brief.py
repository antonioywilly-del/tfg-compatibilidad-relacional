"""Genera la copia de reunión desde el documento de decisiones del proyecto."""
from pathlib import Path
import re
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from pypdf import PdfReader
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'docs/TUTOR_DECISION_BRIEF.md'
OUT=ROOT/'output/pdf/Decisiones_metodologicas_tutor_TFG.pdf'
QA=ROOT/'tmp/pdfs/tutor_decision_brief'
FONT=Path('C:/Windows/Fonts')
for name,file in [('Arial','arial.ttf'),('Arial-Bold','arialbd.ttf'),('Arial-Italic','ariali.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONT/file)))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial-Italic',boldItalic='Arial-Bold')

STYLES={
 'body':ParagraphStyle('Body',fontName='Arial',fontSize=10.2,leading=14.3,spaceAfter=7,textColor=colors.black,allowWidows=0,allowOrphans=0),
 'title':ParagraphStyle('Title',fontName='Arial-Bold',fontSize=24,leading=28,spaceAfter=12,textColor=colors.black),
 'h1':ParagraphStyle('Heading',fontName='Arial-Bold',fontSize=15,leading=18.5,spaceBefore=6,spaceAfter=10,keepWithNext=True,textColor=colors.black),
 'h2':ParagraphStyle('Section',fontName='Arial-Bold',fontSize=11.2,leading=15,spaceBefore=8,spaceAfter=7,keepWithNext=True,textColor=colors.black),
 'small':ParagraphStyle('Small',fontName='Arial',fontSize=8.8,leading=11.4,spaceAfter=5,textColor=colors.black),
 'cell':ParagraphStyle('Cell',fontName='Arial',fontSize=9.0,leading=12,spaceAfter=0),
 'cell_center':ParagraphStyle('CellCenter',fontName='Arial',fontSize=9.0,leading=12,alignment=TA_CENTER,spaceAfter=0),
 'cell_head':ParagraphStyle('CellHead',fontName='Arial-Bold',fontSize=9.1,leading=12,textColor=colors.white,spaceAfter=0),
 'meta':ParagraphStyle('Meta',fontName='Arial',fontSize=9.0,leading=12.5,spaceAfter=7,textColor=colors.black),
}

def rich(s):
    s=s.replace('–','-').replace('—','-').replace('‑','-')
    s=escape(s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'(https://[^\s<]+)',r'<link href="\1" color="#144E74">\1</link>',s)
    return s

def p(s,style='body'):return Paragraph(rich(s),STYLES[style])

def md_table(lines,record=False):
    rows=[[c.strip() for c in line.strip().strip('|').split('|')] for line in lines]
    rows=[row for row in rows if not all(re.fullmatch(r':?-+:?',c or ' ') for c in row)]
    widths=[40,275,80,90] if record else [72,137,101,175]
    data=[]
    for i,row in enumerate(rows):
        data.append([p(c,'cell_head' if i==0 else ('cell_center' if j==0 else 'cell')) for j,c in enumerate(row)])
    table=Table(data,colWidths=widths,hAlign='LEFT',repeatRows=1,rowHeights=([27]+[25]*8) if record else None)
    table.setStyle(TableStyle([
      ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#303A44')),
      ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F4F6F8')]),
      ('GRID',(0,0),(-1,-1),.5,colors.HexColor('#D9D9D9')),
      ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
      ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),
      ('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),
    ]))
    return table

def blocks(text,small=False,record=False):
    flow=[]; lines=text.strip().splitlines(); i=0
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line.startswith('|'):
            tab=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                tab.append(lines[i]);i+=1
            flow.append(md_table(tab,record=record));flow.append(Spacer(1,9));continue
        if line.startswith('# '):flow.append(p(line[2:],'title'));i+=1;continue
        if line.startswith('## '):flow.append(p(line[3:],'h1'));i+=1;continue
        if line.startswith('- '):flow.append(p(line[2:],'small' if small else 'body'));i+=1;continue
        if re.match(r'^\d+\. ',line):
            flow.append(p(line,'small' if small else 'body'));i+=1;continue
        paragraph=[line];i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].strip().startswith(('#','|','- ')) and not re.match(r'^\d+\. ',lines[i].strip()):
            paragraph.append(lines[i].strip());i+=1
        flow.append(p(' '.join(paragraph),'small' if small else 'body'))
    return flow

def footer(canvas,doc):
    canvas.saveState();canvas.setFont('Arial',8)
    canvas.setFillColor(colors.HexColor('#4D5964'))
    canvas.drawString(45,25,'Antonio Vera  |  Decisiones metodológicas  |  21 octubre 2026')
    canvas.drawRightString(A4[0]-45,25,f'{doc.page}')
    canvas.restoreState()

def main():
    OUT.parent.mkdir(parents=True,exist_ok=True);QA.mkdir(parents=True,exist_ok=True)
    source=SOURCE.read_text(encoding='utf-8')
    first=source[:source.index('## DT01 ')]
    # El resumen ya identifica destinatario; cada página restante conserva temas completos.
    groups=[]
    for start,end in [('DT01','DT03'),('DT03','DT05'),('DT05','DT07')]:
        groups.append(source[source.index('## '+start+' '):source.index('## '+end+' ')])
    groups.append(source[source.index('## DT07 '):source.index('## Referencias para las decisiones')])
    references=source[source.index('## Referencias para las decisiones'):source.index('## Registro de acuerdos')]
    minutes=source[source.index('## Registro de acuerdos'):]
    story=blocks(first)
    for group in groups:story.append(PageBreak());story.extend(blocks(group))
    story.append(PageBreak());story.extend(blocks(references,small=True))
    story.extend(blocks(minutes,small=True,record=True))
    doc=SimpleDocTemplate(str(OUT),pagesize=A4,leftMargin=45,rightMargin=45,topMargin=39,bottomMargin=43,title='Decisiones metodológicas para el tutor',author='Antonio Vera',subject='TFG de Ingeniería Informática  Propuestas para revisión')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    reader=PdfReader(OUT)
    for i,page in enumerate(reader.pages,1):
        (QA/f'page-{i}.txt').write_text(page.extract_text() or '',encoding='utf-8')
    pdf=pdfium.PdfDocument(str(OUT))
    for i in range(len(pdf)):
        pdf[i].render(scale=1.6).to_pil().save(QA/f'page-{i+1}.png')
    print(f'PDF: {OUT}\nPáginas: {len(reader.pages)}\nRevisión visual: {QA}')

if __name__=='__main__':main()
