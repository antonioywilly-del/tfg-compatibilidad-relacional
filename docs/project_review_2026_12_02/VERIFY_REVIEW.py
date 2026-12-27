"""Comprueba evidencia, enlaces locales y preservación del anteproyecto."""
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
json_errors=[]
json_files=list(HERE.rglob('*.json'))+[ROOT/'docs/PROJECT_REVIEW_EVIDENCE_2026-12-02.json',ROOT/'docs/F1_EXECUTION_LOG.json']
for p in json_files:
    try:
        json.loads(p.read_text(encoding='utf-8-sig'))
    except Exception as e:
        json_errors.append({'path':str(p.relative_to(ROOT)),'error':str(e)})

paths=['README.md','docs/ROADMAP.md','docs/PROJECT_SCOPE.md','docs/DECISIONS.md',
       'docs/F1_TASKS.md','docs/NOTION_SETUP.md','docs/QUESTIONS_TUTOR.md','docs/PROJECT_REVIEW_2026-12-02.md']
missing=[]
checked=0
for rel in paths:
    p=ROOT/rel
    text=p.read_text(encoding='utf-8-sig')
    for dest in re.findall(r'(?<!!)\[[^\]]+\]\(([^)]+)\)',text):
        dest=dest.strip('<>')
        if re.match(r'^[a-zA-Z]+:',dest) or dest.startswith('#'):
            continue
        dest=unquote(dest.split('#')[0])
        if not dest:
            continue
        checked+=1
        if not (p.parent/dest).exists():
            missing.append({'file':rel,'target':dest})

pdf=ROOT/'Entregables/Anteproyecto/Anteproyecto_AntonioVera_V2_1_signed.pdf'
digest=hashlib.sha256(pdf.read_bytes()).hexdigest()
expected='6e297d924ac44980a77a92ea409a418ba64205fa3fd83711d1fafc640ec2ee1b'
tasks=json.loads((HERE/'TASKS_AND_ROADMAP_UPDATE.json').read_text(encoding='utf-8-sig'))
metadata=json.loads((HERE/'METADATA_RECONCILIATION_RESULT.json').read_text(encoding='utf-8-sig'))
others=json.loads((HERE/'CLEANUP_MEMORIA_HITOS_PREGUNTAS_RECURSOS.json').read_text(encoding='utf-8-sig'))
evidence=json.loads((ROOT/'docs/PROJECT_REVIEW_EVIDENCE_2026-12-02.json').read_text(encoding='utf-8-sig'))
checks={
    'all_json_valid':not json_errors,
    'all_checked_local_links_exist':not missing,
    'signed_pdf_unchanged':digest==expected,
    'task_graph_acyclic':tasks['final_verification']['graph_acyclic'],
    'no_absent_or_deleted_dependencies':tasks['final_verification']['dependencies_to_deleted']==0 and not tasks['final_verification']['missing_dependency_targets'],
    'tasks_and_phases_complete_verified':tasks['status']=='complete_verified',
    'all_106_metadata_rows_match':metadata['checks']['expected_all_106_properties_match'],
    'protected_contract_states_metrics_unchanged':metadata['checks']['protected_fields_unchanged'],
    'memoir_milestones_questions_resources_complete':others['status']=='complete' and not others['pending_actions'],
    'all_15_schemas_unchanged':len(evidence['schema_checks'])==15 and all(x['schema_unchanged'] for x in evidence['schema_checks']),
    'current_snapshot_matches_43_tasks':sum(evidence['final_task_states'].values())==43,
    'planned_hours_preserved':tasks['final_verification']['hours_sum']==296 and tasks['final_verification']['hours_unchanged'],
}
result={'cut_date':'2026-12-02','verified_on':'2026-12-03','status':'PASS' if all(checks.values()) else 'FAIL',
        'checks':checks,'json_files_checked':len(json_files),'json_errors':json_errors,
        'local_links_checked':checked,'missing_links':missing,'signed_pdf_sha256':digest,
        'real_participant_data_used':False,'scientific_tests_repeated_by_document_check':False}
(HERE/'FINAL_VERIFICATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
raise SystemExit(0 if result['status']=='PASS' else 1)
