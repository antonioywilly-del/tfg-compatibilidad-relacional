from pathlib import Path
import json,re,subprocess,hashlib,html,sys
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,LongTable,TableStyle,KeepTogether
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_LEFT
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs/ethics'
OUT=ROOT/'output/ethics_uma/2026-11-24/expediente'
OUT.mkdir(parents=True,exist_ok=True)
TMP=ROOT/'tmp/ethics_uma_2026-11-24/generated_render'
TMP.mkdir(parents=True,exist_ok=True)
RUNTIME=Path('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='DocTitle',fontName='Helvetica-Bold',fontSize=17,leading=21,spaceAfter=14,textColor=colors.black,keepWithNext=True))
styles.add(ParagraphStyle(name='Section',fontName='Helvetica-Bold',fontSize=12,leading=15,spaceBefore=13,spaceAfter=7,keepWithNext=True,textColor=colors.black))
styles.add(ParagraphStyle(name='Subsection',fontName='Helvetica-Bold',fontSize=10.4,leading=13,spaceBefore=10,spaceAfter=5,keepWithNext=True,textColor=colors.black))
styles.add(ParagraphStyle(name='Prose',fontName='Helvetica',fontSize=9.5,leading=13,spaceAfter=7,allowWidows=0,allowOrphans=0))
styles.add(ParagraphStyle(name='ListText',parent=styles['Prose'],leftIndent=13,firstLineIndent=-10,spaceAfter=5))
styles.add(ParagraphStyle(name='Cell',fontName='Helvetica',fontSize=8.4,leading=11,spaceAfter=1,wordWrap='LTR'))
styles.add(ParagraphStyle(name='CellHeader',parent=styles['Cell'],fontName='Helvetica-Bold'))
styles.add(ParagraphStyle(name='Source',parent=styles['Prose'],fontSize=8.5,leading=11))
styles.add(ParagraphStyle(name='ProseA1',parent=styles['Prose'],spaceAfter=3))
styles.add(ParagraphStyle(name='ListTextA1',parent=styles['ListText'],spaceAfter=4))
styles.add(ParagraphStyle(name='SectionA1',parent=styles['Section'],spaceBefore=8,spaceAfter=5))
PAGE_W,PAGE_H=A4; WIDTH=PAGE_W-96
def clean(s):
    return str(s).replace('–','-').replace('—','-').replace('‑','-').replace('−','-').replace('≥','>=').replace('≤','<=')
def inline(s):
    s=clean(s)
    s=re.sub(r'\[(P\d{2})_[A-Z_]+\]',r'\1',s)
    result=[];pos=0
    for m in re.finditer(r'\[([^\]]+)\]\((https?://[^)]+)\)',s):
        result.append(html.escape(s[pos:m.start()]));result.append('<link href="'+html.escape(m.group(2),quote=True)+'" color="#000000"><u>'+html.escape(m.group(1))+'</u></link>');pos=m.end()
    result.append(html.escape(s[pos:]));s=''.join(result)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    return s.replace('\n','<br/>')
def para(text,style='Prose'):return Paragraph(inline(text),styles[style])
def table(headers,rows,compact=False):
    n=len(headers)
    if n==2: widths=[WIDTH*0.27,WIDTH*0.73]
    elif n==3:widths=[WIDTH*0.23,WIDTH*0.42,WIDTH*0.35]
    else:widths=[WIDTH/n]*n
    data=[[para(x,'CellHeader') for x in headers]]
    data += [[para(x,'Cell') for x in row] for row in rows]
    t=LongTable(data,colWidths=widths,repeatRows=1,hAlign='LEFT',spaceBefore=5,spaceAfter=10)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E8EBEE')),('TEXTCOLOR',(0,0),(-1,-1),colors.black),('GRID',(0,0),(-1,-1),0.45,colors.HexColor('#D9D9D9')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    if compact:
        t.setStyle(TableStyle([('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
    return t
def footer(c,d):
    c.saveState();c.setFont('Helvetica',7.5);c.setFillColor(colors.HexColor('#555555'))
    c.drawString(48,27,'TFG Antonio Vera Berman | Borrador para revision | 24 11 2026')
    c.drawRightString(PAGE_W-48,27,str(d.page));c.restoreState()
def build(path,story):
    d=SimpleDocTemplate(str(path),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=42,bottomMargin=46,title=path.stem.replace('_',' '),author='Antonio Vera Bermán')
    d.build(story,onFirstPage=footer,onLaterPages=footer)
    n=len(PdfReader(path).pages)
    rendered=TMP/path.stem;rendered.mkdir(exist_ok=True)
    for old in rendered.glob('page-*.png'):
        if old.resolve().parent!=rendered.resolve() or not re.fullmatch(r'page-\d+\.png',old.name):
            raise ValueError('Unexpected QA image path')
        old.unlink()
    z=subprocess.run([str(RUNTIME/'native/poppler/Library/bin/pdftoppm.exe'),'-scale-to','1500','-png',str(path),str(rendered/'page')],capture_output=True,text=True)
    if z.returncode:raise RuntimeError(z.stderr)
    assert len(list(rendered.glob('page-*.png')))==n
    return {'file':str(path.relative_to(ROOT)),'pages':n,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'render_folder':str(rendered.relative_to(ROOT)),'visual_review':'pending'}
# Guide from the reviewed working text.
lines=(DOCS/'UMA_APPLICATION_PREPARATION_2026-11-24.md').read_text(encoding='utf-8').splitlines()
story=[];i=0
while i<len(lines):
    line=lines[i].strip()
    if not line:i+=1;continue
    if line.startswith('|'):
        cells=lambda x:[z.strip() for z in x.strip().strip('|').split('|')]
        headers=cells(line);i+=1
        if i<len(lines) and re.match(r'^\|[\s:|\-]+\|$',lines[i].strip()):i+=1
        rows=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            rows.append(cells(lines[i]));i+=1
        story.append(table(headers,rows));continue
    if line.startswith('# '):story.append(para(line[2:],'DocTitle'));i+=1;continue
    if line.startswith('## '):story.append(para(line[3:],'Section'));i+=1;continue
    if line.startswith('### '):story.append(para(line[4:],'Subsection'));i+=1;continue
    if line.startswith('- '):story.append(para('- '+line[2:],'ListText'));i+=1;continue
    if re.match(r'^\d+\. ',line):story.append(para(line,'ListText'));i+=1;continue
    p=[line];i+=1
    while i<len(lines) and lines[i].strip() and not lines[i].strip().startswith(('#','|','- ')) and not re.match(r'^\d+\. ',lines[i].strip()):
        p.append(lines[i].strip());i+=1
    story.append(para(' '.join(p)))
if '--annex-only' in sys.argv:
    guide=json.loads((DOCS/'UMA_GENERATED_PDF_VERIFICATION_2026-11-24.json').read_text(encoding='utf-8'))['files'][0]
else:
    guide=build(OUT/'00_Guia_y_consulta_preparada_UMA.pdf',story)
# Annexes remain proposals subject to review. No form fields or signatures are invented.
data=json.loads((DOCS/'UMA_PARTICIPANT_AND_PROTOCOL_DRAFTS_2026-11-24.json').read_text(encoding='utf-8'))
story=[para('Memoria y anexos del expediente etico UMA','DocTitle'),para('Trabajo de Fin de Grado de Antonio Vera Bermán. Tutor e investigador responsable: Francisco de Asís Fernández Navarro. Preparado el 24 de noviembre de 2026 para revisión del IP y del cauce institucional.'),para('Los documentos A1-A6 desarrollan la propuesta tabular y su revisión. No son una resolución ni información definitiva para participantes; deben completarse los campos P01-P22 antes de uso. El proyecto global conserva sus fases visuales y de recomendación. Se propone evaluar ahora el procedimiento tabular y confirmar cómo tramitar ampliaciones posteriores.')]
for doc in data['documents']:
    story.append(PageBreak())
    story.append(para(doc['id']+' '+doc['title'],'DocTitle'))
    for sec in doc['sections']:
        story.append(para(sec['title'],'SectionA1' if doc['id']=='A1' else 'Section'))
        for block in sec['blocks']:
            kind=block['type']
            if kind=='paragraph':
                text=block['text'].replace('Este expediente se limita a cuestionarios tabulares bilaterales.','Para revisión del IP, se propone delimitar esta solicitud a cuestionarios tabulares bilaterales.')
                story.append(para(text,'ProseA1' if doc['id']=='A1' else 'Prose'))
            elif kind in ('bullets','numbered','checklist'):
                for j,item in enumerate(block['items'],1):
                    if isinstance(item,dict):item=item.get('text',item.get('description',str(item)))
                    prefix=str(j)+'. ' if kind=='numbered' else '- '
                    story.append(para(prefix+item,'ListTextA1' if doc['id']=='A1' else 'ListText'))
            elif kind=='table':story.append(table(block['headers'],block['rows'],compact=doc['id']=='A1'))
            else:raise ValueError('Unknown block '+kind)
story.append(PageBreak());story.append(para('Registro central de campos pendientes','DocTitle'))
story.append(para('Los nombres, contactos, territorio y edad ya confirmados no se vuelven a tratar como desconocidos. El registro identifica solo la validación o desarrollo residual necesario; no implica que todas las decisiones científicas deban estar estimadas antes de una consulta preliminar.'))
story.append(table(['Campo','Trabajo residual'],[[x['id'].split('_')[0],x['description']] for x in data['residual_pending_fields']]))
story.append(para('Fuentes y procedencia','Section'))
for text,url in [
 ('Modelos y documentación UMA','https://www.uma.es/subcomite-de-investigacion-humana/info/164366/documentacion/'),
 ('Normas generales','https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/normas-generales/'),
 ('Instrucciones y competencia','https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/instrucciones-y-documentacion/instrucciones/'),
 ('Funcionamiento y presentación','https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/funcionamiento/'),
 ('Información básica de protección de datos UMA','https://www.uma.es/secretaria-general-uma/info/133115/informacion-basica-sobre-proteccion-de-datos/')]:
    story.append(para('['+text+']('+url+')','Source'))
story.append(para('El contenido procede de los acuerdos del proyecto, las aclaraciones explícitas del 24-11 y la revisión focal de fuentes oficiales. El inventario y los originales conservan su procedencia y hashes. No se reproducen aquí ítems psicológicos sin una copia exacta cerrada; ese formulario completo sigue siendo un anexo necesario antes de la presentación final.','Source'))
annex=build(OUT/'05_Memoria_y_anexos_UMA_BORRADOR.pdf',story)
(DOCS/'UMA_GENERATED_PDF_VERIFICATION_2026-11-24.json').write_text(json.dumps({'date':'2026-11-24','files':[guide,annex],'generated_signatures':False,'submission_sent':False,'submission_ready':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'guide':guide,'annex':annex},ensure_ascii=False))

