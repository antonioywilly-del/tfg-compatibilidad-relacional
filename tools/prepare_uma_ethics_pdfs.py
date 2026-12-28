from pathlib import Path
from io import BytesIO
import json, hashlib, subprocess, textwrap, sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, NumberObject, TextStringObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'docs/05_etica_y_privacidad/expediente_uma/UMA_FORM_VALUES_2026-11-24.json').read_text(encoding='utf-8'))
SRC=ROOT/DATA['originals_folder']
OUT=ROOT/'output/ethics_uma/2026-11-24/expediente'
OUT.mkdir(parents=True,exist_ok=True)
RUNTIME=Path('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies')
TMP=ROOT/'tmp/ethics_uma_2026-11-24/filled_render'
TMP.mkdir(parents=True,exist_ok=True)
verification_path=ROOT/'docs/05_etica_y_privacidad/expediente_uma/UMA_PDF_FIELD_VERIFICATION_2026-11-24.json'
only_source=sys.argv[1] if len(sys.argv)>1 else None
reports=[]
if only_source and verification_path.exists():
    reports=[x for x in json.loads(verification_path.read_text(encoding='utf-8'))['files'] if x['source']!=only_source]

def effective(a):
    cur=a
    while '/T' not in cur and '/Parent' in cur:
        cur=cur['/Parent'].get_object()
    return cur

def wrap_lines(text,width,size):
    lines=[]
    for para in text.split('\n'):
        if not para:
            lines.append('');continue
        line=''
        for word in para.split():
            candidate=(line+' '+word).strip()
            if line and stringWidth(candidate,'Helvetica',size)>width:
                lines.append(line);line=word
            else:line=candidate
        lines.append(line)
    return lines

for spec in DATA['forms']:
    if only_source and spec['source']!=only_source:
        continue
    path=SRC/spec['source']
    reader=PdfReader(path)
    original_fields=reader.get_fields() or {}
    values=spec['values']
    assert set(values)<=set(original_fields),(spec['source'],set(values)-set(original_fields))
    writer=PdfWriter()
    writer.clone_document_from_reader(reader)
    field_objs={}
    locations={}
    for pn,page in enumerate(writer.pages):
        for ref in page.get('/Annots',[]):
            a=ref.get_object()
            if a.get('/Subtype')!='/Widget':continue
            cur=effective(a)
            name=str(cur.get('/T',''))
            field_objs[name]=cur
            locations.setdefault(name,[]).append((pn,a))
    prepared={};capacity=[];rendered_values={}
    for name,value in values.items():
        obj=field_objs[name]
        if obj.get('/FT')=='/Btn':
            prepared[name]=value;rendered_values[name]=value;continue
        pageidx,a=locations[name][0]
        x0,y0,x1,y1=map(float,a['/Rect'])
        w,h=x1-x0-5,y1-y0-3
        multi=bool(int(obj.get('/Ff',0))&4096)
        if '\n' in value and h>20 and not multi:
            obj[NameObject('/Ff')]=NumberObject(int(obj.get('/Ff',0))|4096);multi=True
        size=10.5 if name=='studyname_2' and spec['source'].startswith('03') else 9.5
        if not multi:
            size=min(size,max(8.0,(y1-y0)*0.78))
            while stringWidth(value,'Helvetica',size)>w and size>8.0:size-=0.25
            if stringWidth(value,'Helvetica',size)>w:
                raise ValueError('Single-line overflow '+spec['source']+' '+name)
            count=1
        else:
            count=len(wrap_lines(value,w,size))
            while count*size*1.18>h and size>9.0:
                size-=0.25;count=len(wrap_lines(value,w,size))
            if count*size*1.18>h:
                raise ValueError('Multiline overflow '+spec['source']+' '+name+' '+str((h,count,size)))
        rendered_value='\n'.join(wrap_lines(value,w,size)) if multi else value
        assert ' '.join(rendered_value.split())==' '.join(value.split())
        prepared[name]=(rendered_value,'/He',size)
        rendered_values[name]=rendered_value
        capacity.append({'field':name,'page':pageidx+1,'font_size':size,'estimated_lines':count,'height':round(h,2),'explicit_softwrap':rendered_value!=value})
    writer.update_page_form_field_values(None,prepared,auto_regenerate=False,flatten=False)
    for i,page in enumerate(writer.pages):
        width,height=float(page.mediabox.width),float(page.mediabox.height)
        memory=BytesIO()
        c=canvas.Canvas(memory,pagesize=(width,height))
        c.setFont('Helvetica',8)
        c.setFillColorRGB(0.6,0.12,0.10)
        c.drawString(38,74,'BORRADOR PARA REVISION DEL IP  |  24 11 2026  |  SIN FIRMAR NI PRESENTAR')
        if spec['source'].startswith('03') and i==3:
            c.setFont('Helvetica',7.5)
            c.drawString(38,85,'Q2: el estudio incluye 18 anos o mas al inicio y al responder; la casilla oficial dice >18.')
        if spec['source'].startswith('04') and i==1:
            c.setFont('Helvetica',7.5)
            c.drawString(38,410,'Fase tabular: audio, video y testimonios no aplican. No se han marcado decisiones del participante.')
        c.save()
        page.merge_page(PdfReader(memory).pages[0])
    writer.add_metadata({'/Title':spec['output'].replace('_',' ').replace('.pdf',''),'/Author':'Antonio Vera Bermán','/Subject':'Preparacion de expediente para revision del tutor y condiciones institucionales'})
    target=OUT/spec['output']
    with target.open('wb') as f:writer.write(f)
    check=PdfReader(target);fields=check.get_fields() or {}
    assert len(fields)==len(original_fields),(spec['source'],len(fields),len(original_fields))
    failures=[];widgets=0
    for name,value in rendered_values.items():
        if str(fields[name].get('/V',''))!=value:
            failures.append([name,'canonical',str(fields[name].get('/V','')),value])
    for page in check.pages:
        for ref in page.get('/Annots',[]):
            a=ref.get_object()
            if a.get('/Subtype')!='/Widget':continue
            widgets+=1;cur=effective(a);name=str(cur.get('/T',''))
            if name not in rendered_values:continue
            if str(cur.get('/V',''))!=rendered_values[name]:failures.append([name,'widget-parent'])
            normal=a.get('/AP',{}).get('/N')
            if normal is None:failures.append([name,'missing-appearance'])
            if cur.get('/FT')=='/Btn':
                expected=rendered_values[name] if rendered_values[name] in normal else '/Off'
                if str(a.get('/AS','/Off'))!=expected:failures.append([name,'button-appearance',str(a.get('/AS')),expected])
    assert not failures,failures
    rendered=TMP/target.stem;rendered.mkdir(exist_ok=True)
    z=subprocess.run([str(RUNTIME/'native/poppler/Library/bin/pdftoppm.exe'),'-scale-to','1500','-png',str(target),str(rendered/'page')],capture_output=True,text=True)
    assert z.returncode==0,z.stderr
    assert len(list(rendered.glob('page-*.png')))==len(check.pages)
    reports.append({'source':spec['source'],'output':str(target.relative_to(ROOT)),'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'pages':len(check.pages),'canonical_fields':len(fields),'widgets':widgets,'filled_fields':len(values),'all_values_and_appearances_valid':True,'interactive':True,'capacity':capacity,'render_folder':str(rendered.relative_to(ROOT)),'visual_review':'pending'})
out=ROOT/'docs/05_etica_y_privacidad/expediente_uma/UMA_PDF_FIELD_VERIFICATION_2026-11-24.json'
out.write_text(json.dumps({'date':'2026-11-24','summary_words':DATA['summary_word_count'],'files':reports,'signatures_created':False,'originals_modified':False,'submission_ready':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'forms':len(reports),'pages':sum(x['pages'] for x in reports),'filled':sum(x['filled_fields'] for x in reports),'canonical_and_widget_check':'pass','visual_review':'pending'},ensure_ascii=False))

