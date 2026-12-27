"""Sincroniza el corte vigente con evidencia ya verificada; no cambia metodología."""
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
REPORT_URL = 'https://app.notion.com/p/42a512f7b5128130b8f3f71511d758dc'
tasks = json.loads((HERE/'TASKS_AND_ROADMAP_UPDATE.json').read_text(encoding='utf-8-sig'))
assert tasks['status'] == 'complete_verified'
graph = tasks['final_task_graph']
states = dict(Counter(x['status'] for x in graph))
f1 = [x for x in graph if '3ea512f7b51281a3b7fcf8a81a9222aa' in x['phase_ids']]
assert len(graph) == 43 and len(f1) == 25
assert tasks['final_verification']['graph_acyclic']
log_path = ROOT/'docs/F1_EXECUTION_LOG.json'
d = json.loads(log_path.read_text(encoding='utf-8-sig'))
history_key = 'previous_delivery_snapshot_2026_12_01_before_integral_review'
if history_key not in d:
    d[history_key] = d['current_delivery_snapshot']
d['current_delivery_snapshot'] = {
    'date': '2026-12-02', 'consolidated_and_verified_on': '2026-12-03',
    'verified_in_notion': True, 'F1_total': len(f1),
    'F1_states': dict(Counter(x['status'] for x in f1)),
    'F1': 'En progreso', 'F2': 'En progreso', 'F10': 'En progreso documental',
    'total_planned_hours': 296, 'real_hours': None, 'weekly_capacity_hours': None,
    'report': REPORT_URL, 'F1_16_consolidated': True, 'F1_17': 'Bloqueado',
    'F1_18_documentary_completed': True, 'F1_19_documentary_completed': True,
    'F1_20_documentary_completed': True, 'real_selection': False,
    'analysis_frozen': False, 'bibliography_total': 66,
    'total_active_tasks': 43, 'task_states': states, 'total_metadata_records': 548,
    'deleted_instruments_task_not_recreated': True,
    'working_T1_selected_by_user': 'latest30days_state_1Dec_working_proposal',
    'ethics_preparation': 'Borradores24-11 y cotejoF1.18–20 pendientes de cierre. No consta resolución favorable en recursos revisados; estado externo actual no inferido.',
    'review_evidence': 'docs/PROJECT_REVIEW_EVIDENCE_2026-12-02.json',
    'calendar_decision': 'DEC-046', 'new_execution_tasks': 7,
    'synthetic_engineering_task_completed_from_existing_evidence': True,
    'scientific_objectives_marked_complete_by_review': False
}
log_path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

p=ROOT/'docs/NOTION_SETUP.md'; t=p.read_text(encoding='utf-8-sig')
t=t.replace('## Actualización vigente del 2026-10-15','## Configuración histórica del 2026-10-15')
p.write_text(t,encoding='utf-8')

p=ROOT/'docs/PROJECT_SCOPE.md'; t=p.read_text(encoding='utf-8-sig')
t=t.replace('Los acuerdos previos compatibles —p. ej., Q de trabajo 0–100, 20–40 participantes visuales, formulario por pareja y relaciones actuales/finalizadas— siguen como desarrollo operativo; no son especificaciones literales del anteproyecto. Su validez y los detalles provisionales se revisan según DECISIONS y QUESTIONS_TUTOR. La recogida espera cierre de instrumentos/protocolo.',
'''Los desarrollos operativos anteriores no son especificaciones literales del anteproyecto y conservan la evolución registrada en DECISIONS. En particular, H0–100 es legado de ingeniería ante la dirección SEM de DEC-035; no constituye el target científico final. El número visual, copias, puntuación y arquitecturas deben concretarse en sus fases. La autorrespuesta bilateral y relaciones vigentes/finalizadas se mantienen; la recogida espera cierre de instrumentos/protocolo y condiciones institucionales.''')
p.write_text(t,encoding='utf-8')

p=ROOT/'docs/QUESTIONS_TUTOR.md'; t=p.read_text(encoding='utf-8-sig')
replacements={
'Copia/clave/omisiones y selección empírica DEC-038 por especificar enF1.19':'F1.19 identifica fuente/clave y propone omisiones/selección; etiquetas e instrucciones retrospectivas y copia final por cotejar',
'Objetivo provisional 20–30 minutos por pareja; medir en piloto':'Duración aún no medida; pool condicionado de29ítems/persona más el resto de Forms. Medir carga individual y pérdidas bilaterales en piloto autorizado',
'Consultar tutor, CEUMA y DPD; definir responsable, almacenamiento y retención':'Expediente preparado24-11; cerrar preguntas/proveedor/custodia/retirada y cotejoF1.18–20. Comprobar estado externo y cauce/respuesta; no consta resolución favorable',
'F1.06 (02-11-2026): discutir actual/pre-ruptura, con 30 días pre-final solo candidato; contrastar intervalo reciente común en longitud, tramo común desde inicio y global. Igual longitud no iguala etapa; análisis por estado si viable':'El investigador seleccionó últimos30días hasta R0/E como propuesta el1-12. F1.20 especifica reglas; ratificar copia/instrucciones, calendario3/12 y episodios. Igual longitud no iguala etapa',
'Adultos en ambos momentos; no heredar restricción heterosexual del DOCX antiguo':'España y18+ al inicio y al responder confirmados24-11. Canales y captación por concretar; no heredar restricción heterosexual del DOCX antiguo'
}
for old,new in replacements.items():
    t=t.replace(old,new)
p.write_text(t,encoding='utf-8')

ev_path=ROOT/'docs/PROJECT_REVIEW_EVIDENCE_2026-12-02.json'
ev=json.loads(ev_path.read_text(encoding='utf-8-sig'))
ev['final_task_states']=states
ev['F1_states']=dict(Counter(x['status'] for x in f1))
ev['task_graph_verified']=tasks['final_verification']['graph_acyclic']
ev['absent_or_deleted_dependency_targets']=0
ev['F10_documentary_in_progress']=True
ev_path.write_text(json.dumps(ev,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'F1_total':len(f1),'task_states':states,'total_metadata':548,'scientific_protocol_changed':False},ensure_ascii=False))
