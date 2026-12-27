"""Consolida documentación local; conserva copias previas y el historial de acuerdos."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
REPORT = 'PROJECT_REVIEW_2026-12-02.md'
REVIEW_URL = 'https://app.notion.com/p/42a512f7b5128130b8f3f71511d758dc'
FILES = ['README.md', 'docs/ROADMAP.md', 'docs/PROJECT_SCOPE.md', 'docs/DECISIONS.md',
         'docs/F1_TASKS.md', 'docs/NOTION_SETUP.md', 'docs/QUESTIONS_TUTOR.md',
         'docs/F1_EXECUTION_LOG.json']
texts = {}
for rel in FILES:
    raw = (ROOT / rel).read_bytes()
    backup = HERE / 'local_before' / rel
    backup.parent.mkdir(parents=True, exist_ok=True)
    if not backup.exists():
        backup.write_bytes(raw)
    texts[rel] = raw.decode('utf-8-sig').replace('\r\n', '\n')

status = ('**Estado vigente — corte 2 de diciembre de 2026, consolidado el 3 de diciembre:** '
          'F1 y F2 siguen En progreso. F1 conserva 25 tareas activas: 22 Completado como entregas '
          'documentales o preparación, y tres abiertas (cierre metodológico Pendiente tutor, '
          'ética En progreso y F1.17 Bloqueado). Las especificaciones F1.18–20 no son un protocolo '
          'aprobado ni resultados con personas. [Revisión integral](' + REPORT + ') y '
          '[estado vigente en Notion](' + REVIEW_URL + '). Se mantienen 296 horas previstas; '
          'no se infieren horas realizadas o restantes.')
for rel in ['docs/ROADMAP.md', 'docs/F1_TASKS.md', 'docs/NOTION_SETUP.md']:
    t = texts[rel]
    start = t.find('**Estado vigente tras el acta,23-11-2026:**')
    if start >= 0:
        end = t.index('\n\n', start)
        t = t[:start] + status + t[end:]
    elif status not in t:
        at = t.index('\n\n')
        t = t[:at+2] + status + '\n\n' + t[at+2:]
    texts[rel] = t

t = texts['docs/ROADMAP.md']
t = t.replace('No se han comunicado fechas objetivo ni horas realizadas. Defensa se conserva como hito fuera de ese presupuesto.',
              'Solicitud y memoria: 8–19 de febrero de 2027; informe del tutor: hasta el 23 de febrero; defensa: 8–18 de marzo, día individual pendiente (DEC-046). Las horas realizadas y la capacidad semanal no constan. La defensa queda fuera de las 296 horas previstas.')
t = t.replace('En progreso:19tareas completadas y7abiertas/26. ActaF1.16consolidada; SEM/selección/instrumentos, ventanaT1 e institución por cerrar; F1.17Bloqueado',
              'En progreso: 22 entregas/preparaciones completadas y tres tareas abiertas entre 25 activas. F1.18–20 especificados; copias/instrucciones, ratificación/ejecución Q, reglas finales T1 e institución pendientes')
t = t.replace('| F10 | Evaluación y memoria | 25 | Pendiente: evaluación global, resultados, discusión, limitaciones y memoria |',
              '| F10 | Evaluación y memoria | 25 | En progreso documental: cuatro capítulos con borradores parciales; evaluación global, resultados, discusión, resto de capítulos y revisión académica pendientes |')
t = t.replace('## Historial de siguientes pasos previo al acta completada',
              '## Plan hasta la entrega\n\nEl calendario condicionado, los puntos de revisión de viabilidad y las tareas F4.01/F6.01/F7.02/F8.01/F9.01/F10.01/F10.02 están en la [revisión integral](PROJECT_REVIEW_2026-12-02.md). Prioridad inmediata: cierre de copias/Q/T1 y estado institucional, F2.01 con ficticios, F2.02 y Git/CLI; después migración, piloto autorizado y captación. Redactar memoria en paralelo. Borrador completo el 31 de enero: meta interna propuesta, sin compromiso de resolución ética o captación.\n\n## Historial de siguientes pasos previo al acta completada')
texts['docs/ROADMAP.md'] = t

t = texts['README.md']
t = t.replace('Primera iteración: infraestructura tabular ejecutable con **300 relaciones totalmente sintéticas**. El objetivo científico es estudiar si características disponibles al inicio de una relación permiten estimar su calidad posterior. La salida 0–100 es una estimación experimental, no una probabilidad de éxito. No existen resultados científicos con personas reales todavía.',
              'La [revisión integral vigente](docs/PROJECT_REVIEW_2026-12-02.md) distingue acuerdos, especificaciones y ejecución. Hay infraestructura tabular con **300 relaciones totalmente sintéticas**; no hay resultados científicos con personas reales. Se estudian características anteriores al inicio, recordadas retrospectivamente. H0–100 pertenece al prototipo legado; la dirección actual de Q es desarrollar y evaluar un modelo de medida SEM, todavía sin target operativo ratificado.\n\nEntrega/solicitud: **8–19 de febrero de 2027**; informe del tutor hasta el 23 de febrero; defensa **8–18 de marzo**, día individual pendiente. [Calendario oficial](https://www.uma.es/etsi-informatica/info/162386/calendario-tfg-2026-27/).')
t = t.replace('## Ejecutar en Windows',
              '## Ejecutar en Windows\n\nLa CLI actual es de ingeniería sintética: incluso con `--output` escribe `data/synthetic/relationships.jsonl`, `configs/relationship.schema.json` y `experiments/synthetic_summary.md` en rutas fijas. Antes de migrar o usar datos reales, aislarla y añadir protección (F4.01). No ejecutar sobre artefactos del nuevo protocolo sin esa separación. La auditoría del 2 de diciembre verificó 37 pruebas en la suite y recuperó la restante con un directorio temporal accesible; no fue una primera ejecución completamente verde. [Evidencia técnica](docs/project_review_2026_12_02/TECHNICAL_AUDIT.md).')
t = t.replace('contrato formal cerrado; validación semántica adicional en Python.',
              'contrato formal del prototipo legado; no es el protocolo real cerrado. Validación semántica adicional en Python.')
t = t.replace('Para la próxima revisión: [documento de decisiones para el tutor]',
              'Para el estado actual: [revisión integral](docs/PROJECT_REVIEW_2026-12-02.md) y [agenda vigente del tutor](https://app.notion.com/p/405512f7b5128106bba2ea2193ed5dca). Como antecedente histórico se conserva el [documento de decisiones para el tutor]')
t = t.replace('Las recomendaciones siguen pendientes de acuerdo.',
              'Ese documento conserva las propuestas de octubre; los acuerdos posteriores se registran en DECISIONS y la revisión vigente.')
texts['README.md'] = t

dec = '''\n\n## DEC-046 — Calendario de entrega y defensa 2027\n\n**Confirmado por el investigador** en la revisión iniciada el 2 de diciembre de 2026: febrero corresponde a la entrega; la defensa será en marzo. Segundo llamamiento: solicitud y memoria del **8 al 19 de febrero de 2027**, informe del tutor hasta el **23 de febrero** y defensa del **8 al 18 de marzo**. El día individual sigue por asignar. [Calendario oficial ETSI Informática](https://www.uma.es/etsi-informatica/info/162386/calendario-tfg-2026-27/) y [aclaración literal](project_review_2026_12_02/SCHEDULE_AND_USER_CLARIFICATION.json). [Registro Notion](https://app.notion.com/p/42a512f7b51281d58cb2eb2046a85aa8).\n\n**Impacto:** separar entrega de defensa y conservar margen de revisión. Borrador completo el 31 de enero es una meta interna propuesta; no es un plazo oficial o un compromiso acordado del tutor. Las 296 horas son el presupuesto original, no horas restantes. No cambian objetivos, entregables, fases ni metodología por esta decisión administrativa. [Revisión y plan condicionado](PROJECT_REVIEW_2026-12-02.md).\n'''
if '## DEC-046 —' not in texts['docs/DECISIONS.md']:
    texts['docs/DECISIONS.md'] += dec

scope = '''\n\n## Calendario confirmado en la revisión del 2 de diciembre de 2026\n\nDEC-046 distingue **entrega/solicitud del 8 al 19 de febrero de 2027**, informe del tutor hasta el 23 de febrero y **defensa del 8 al 18 de marzo** (día individual pendiente). Es una aclaración posterior del investigador, contrastada con el calendario oficial, no contenido literal del PDF. No altera los siete objetivos, cuatro entregables, diez fases o 296 horas previstas. El plan hasta entrega es condicionado a cierre metodológico, cauce institucional, captación y capacidad disponible; [revisión integral](PROJECT_REVIEW_2026-12-02.md).\n'''
if '## Calendario confirmado en la revisión del 2 de diciembre' not in texts['docs/PROJECT_SCOPE.md']:
    texts['docs/PROJECT_SCOPE.md'] += scope

t = texts['docs/QUESTIONS_TUTOR.md']
start = t.index('**Vigencia 23-11-2026')
end = t.index('\n\n', start)
fresh = '''**Vigencia: revisión del 2 de diciembre, consolidada el 3 de diciembre.** No se reabren bilateralidad, TIPI10/persona, selección empírica, filtros3/12meses, España o18+ en ambos momentos. F1.18–20 completan preparación documental. Priorizar: (1) copia RAS íntegra y referente/copia de apego; (2) ratificación de constructo/restricciones, estimador y puntuación Q; (3) formalización de la propuesta T1 de30días elegida por el investigador; (4) estado institucional real, privacidad y expediente; (5) viabilidad, horas disponibles y captación para entrega8–19febrero/defensa8–18marzo. [Revisión integral](PROJECT_REVIEW_2026-12-02.md) y [agenda vigente](https://app.notion.com/p/405512f7b5128106bba2ea2193ed5dca). Las tablas y adendas siguientes conservan la evolución histórica; no equivalen a decisiones reabiertas.'''
t = t[:start] + fresh + t[end:]
texts['docs/QUESTIONS_TUTOR.md'] = t

for rel, text in texts.items():
    if rel.endswith('.json'):
        continue
    (ROOT / rel).write_text(text, encoding='utf-8', newline='\n')
print(json.dumps({'updated': [p for p in FILES if not p.endswith('.json')], 'backups': 'local_before/', 'scientific_code_changed': False}, ensure_ascii=False))
