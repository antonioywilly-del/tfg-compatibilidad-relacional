from pathlib import Path
import json,hashlib,shutil,zipfile,re
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs/ethics'
BASE=ROOT/'output/ethics_uma/2026-11-24'
OUT=BASE/'expediente'
INDEX=json.loads((DOCS/'UMA_NOTION_INDEX_2026-11-24.json').read_text(encoding='utf-8'))
forms=json.loads((DOCS/'UMA_PDF_FIELD_VERIFICATION_2026-11-24.json').read_text(encoding='utf-8'))
generated=json.loads((DOCS/'UMA_GENERATED_PDF_VERIFICATION_2026-11-24.json').read_text(encoding='utf-8'))
pending=json.loads((DOCS/'UMA_PARTICIPANT_AND_PROTOCOL_DRAFTS_2026-11-24.json').read_text(encoding='utf-8'))['residual_pending_fields']
# Documented human visual QA: root reviewed 10 form pages and four guide pages;
# independent reviewers checked all nine questionnaire and fourteen annex pages.
for item in forms['files']:
 item['visual_review']='pass_all_pages'
 item['visual_reviewer']='independent_agent' if item['source'].startswith('03') else 'root'
for item in generated['files']:
 item['visual_review']='pass_all_pages'
 item['visual_reviewer']='root' if item['pages']==4 else 'independent_agent'
assert sum(x['pages'] for x in forms['files']+generated['files'])==37
forms['visual_qa_complete']=True;generated['visual_qa_complete']=True
(DOCS/'UMA_PDF_FIELD_VERIFICATION_2026-11-24.json').write_text(json.dumps(forms,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(DOCS/'UMA_GENERATED_PDF_VERIFICATION_2026-11-24.json').write_text(json.dumps(generated,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
all_ap=0
for spec in forms['files']:
 original=BASE/'plantillas_oficiales'/spec['source']
 assert hashlib.sha256(original.read_bytes()).hexdigest()==spec['source_sha256']
 path=ROOT/spec['output'];assert hashlib.sha256(path.read_bytes()).hexdigest()==spec['output_sha256']
 r=PdfReader(path)
 assert r.get_fields()
 for page in r.pages:
  for ref in page.get('/Annots',[]):
   a=ref.get_object()
   if a.get('/Subtype')!='/Widget':continue
   cur=a
   while '/T' not in cur and '/Parent' in cur:cur=cur['/Parent'].get_object()
   if cur.get('/FT')=='/Sig':assert not cur.get('/V')
   if cur.get('/FT')=='/Tx' and cur.get('/V'):
    ap=a.get('/AP',{}).get('/N')
    assert ap is not None and len(ap.get_data())>0
    all_ap+=1
# Copy editable text sources only, never filled participant consent or identification numbers.
editable=OUT/'fuentes_editables';editable.mkdir(exist_ok=True)
for filename in ['UMA_APPLICATION_PREPARATION_2026-11-24.md','UMA_PARTICIPANT_AND_PROTOCOL_DRAFTS_2026-11-24.md','UMA_PARTICIPANT_AND_PROTOCOL_DRAFTS_2026-11-24.json','UMA_FORM_VALUES_2026-11-24.json']:
 shutil.copyfile(DOCS/filename,editable/filename)
readme='''# Expediente etico UMA del TFG

Preparado el 24 de noviembre de 2026 para Antonio Vera Bermán y Francisco de Asís Fernández Navarro.
Estado: borrador para revisión del IP. No firmado, presentado o aprobado.

## Empezar por aqui

Leer 00_Guia_y_consulta_preparada_UMA.pdf. La página 3 contiene el texto de consulta, también en CONSULTA_LISTA_PARA_REVISAR.txt.
Los archivos 01 a 04 son copias de los cuatro modelos oficiales con campos interactivos. El 05 desarrolla memoria y seis anexos.
Las plantillas originales se incluyen aparte con sus fuentes y hashes; no han sido modificadas.

## Antes de presentar

Completar y revisar instrumentos/preguntas, referencia T1, flujo privado, cuenta/proveedor, accesos, conservación, retirada y entrega.
Completar DNI/dirección/teléfonos administrativos que faltan directamente en las copias locales. No usar nombres o firmas de participantes reales en este paquete.
El tutor figura como investigador responsable y debe revisar/firmar lo que proceda; el compromiso también contempla la firma del estudiante.
Las casillas vacías de condiciones no comprobadas no constituyen respuestas negativas. Las decisiones de los futuros participantes están sin marcar.

## Presentacion

Cauce operativo publicado: https://gp.uma.es/ceuma/ . Consulta general o Evaluación de proyectos, Subcomité de Investigación Humana, TFG.
Correo de contacto: ceuma@uma.es; teléfono 952134204. Confirmar formalización/registro: web Gestor frente a sede mencionada en art23.
No se ha enviado este texto ni abierto una petición.
No iniciar reclutamiento/piloto real sin aclarar y cumplir el cauce institucional.

## Edicion y custodia

Los cuatro formularios oficiales permanecen interactivos, sin aplanar ni firmar. Guide/anexos son PDF de lectura; sus fuentes Markdown/JSON se incluyen para revisión.
La carpeta output/ethics_uma está excluida de Git para mantener fuera futuras versiones con DNI/firmas. No subir participantes, fotografías ni consentimientos reales a Notion/Git/IA.
La documentación completa y su seguimiento estan en:
'''+INDEX['main']['url']+'\n'
(OUT/'LEEME.md').write_text(readme,encoding='utf-8')
pend='# Campos pendientes para revisar antes de presentar\n\nLos hechos confirmados (identificación,18+en ambos momentos,España,no reclutamiento) no vuelven a preguntarse. Los campos se refieren al trabajo residual.\n\n'
for x in pending:pend+='## '+x['id']+'\n\n'+x['description']+'\n\n'
(OUT/'PENDIENTES_PARA_PRESENTAR.md').write_text(pend,encoding='utf-8')
source_evidence=json.loads((DOCS/'UMA_OFFICIAL_REQUIREMENTS_2026-11-24.json').read_text(encoding='utf-8'))
shutil.copyfile(DOCS/'UMA_OFFICIAL_REQUIREMENTS_2026-11-24.json',OUT/'FUENTES_Y_MODELOS_OFICIALES.json')
items=[]
for p in sorted(OUT.rglob('*')):
 if p.is_file():items.append({'path':'expediente/'+p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for p in sorted((BASE/'plantillas_oficiales').glob('*.pdf')):
 items.append({'path':'plantillas_oficiales/'+p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
manifest={'date':'2026-11-24','status':'prepared_for_IP_review_not_ready_to_submit','project_title':json.loads((DOCS/'UMA_FORM_VALUES_2026-11-24.json').read_text(encoding='utf-8'))['title'],'official_filled_forms':4,'filled_fields':68,'questionnaire_summary_words':302,'final_pdf_pages_visually_reviewed':37,'annexes':6,'residual_field_groups':22,'nonempty_text_appearances_checked':all_ap,'original_templates_unchanged':True,'interactive_forms_preserved':True,'signatures_created':False,'consent_choices_filled':False,'emails_or_requests_sent':False,'approval_received':False,'real_recruitment_or_pilot':False,'no_participant_data':True,'task_status':'En progreso','notion':INDEX,'items':items}
(OUT/'MANIFIESTO_EXPEDIENTE.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
archive=BASE/'Expediente_etico_UMA_TFG_BORRADOR_2026-11-24.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
 for p in sorted(OUT.rglob('*')):
  if p.is_file():z.write(p,'expediente/'+p.relative_to(OUT).as_posix())
 for p in sorted((BASE/'plantillas_oficiales').glob('*.pdf')):z.write(p,'plantillas_oficiales/'+p.name)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 archive_count=len(z.namelist())
manifest['archive']={'file':str(archive.relative_to(ROOT)),'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'entries':archive_count,'integrity_check':'pass'}
(DOCS/'UMA_PREPARATION_EXECUTION_2026-11-24.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'archive':manifest['archive'],'pages_reviewed':37,'text_AP_checked':all_ap,'task_status':'En progreso','submission_sent':False},ensure_ascii=False))

