# Predicción de Compatibilidad Relacional y Recomendación de Emparejamientos mediante Aprendizaje Automático Multimodal

Este proyecto se desarrolla bajo el **anteproyecto presentado V2.1**, incorporado como referencia principal el 2026-10-15. [Alcance, objetivos, entregables, tecnologías y 296 horas previstas](docs/PROJECT_SCOPE.md). Los materiales anteriores son antecedentes; las decisiones no especificadas en la propuesta siguen sujetas a su registro metodológico.

La [revisión integral vigente](docs/PROJECT_REVIEW_2026-12-02.md) distingue acuerdos, especificaciones y ejecución. Hay infraestructura tabular con **300 relaciones totalmente sintéticas**; no hay resultados científicos con personas reales. Se estudian características anteriores al inicio, recordadas retrospectivamente. H0–100 pertenece al prototipo legado; la dirección actual de Q es desarrollar y evaluar un modelo de medida SEM, todavía sin target operativo ratificado.

**SEM — 03-12-2026:** [modelo de medida y estructural del MVP](docs/SEM_MODEL.md), [backend ordinal experimental](src/tfg/sem/ordinal.py) y [demo sintética aislada](tools/run_sem_synthetic.py). RAS T1 mide satisfacción bilateral; cinco candidatos T0 estudian su asociación. La demo no utiliza participantes, no modifica la CLI anterior y no cierra copia RAS, target, validación o protocolo real.

**Custodia, Forms A y sensibilidad T1 — 27-12-2026:** formulario de Estudio A (S00–S19 sin S18) verificado técnicamente en [QA del 19-12](docs/PILOT_QA_20261219.md) y solicitud ética conjunta A+B preparada ([ética](docs/ETHICS.md), `DEC-069`). En `MANUAL/SCRIPTS/custodia/V04/v043/` se ha ensayado con datos sintéticos la custodia, la vinculación H/M, la calibración AFC ordinal en R/`lavaan` y la sensibilidad/criterios de 20 reglas de satisfacción `M01`–`M10` (`T10`–`T12.9.10`). Siguen 0 participantes reales y sin implementar `F4` (XGBoost real) ni `F6`–`F9`. Estado vigente consolidado en [Notion (corte 27-12-2026)](https://app.notion.com/p/443512f7b51281fb80e4c59257934372).

**F4.01 — Consolidación Git, CLI aislada y contrato `v0.2-hm` (27-12-2026, `DEC-070`):** `.gitignore` endurecido excluyendo `MANUAL/`, `output/`, `outputs/`, `*.pdf` y `*.xlsx`; CLI sintética `v0.1` aislada dentro de `--output` (sin sobrescribir rutas fijas salvo `--update-legacy-artifacts`); contrato real H/M (`v0.2-hm`, esquema en `configs/relationship_hm_v02.schema.json`) integrado en `src/tfg/` (`scoring.py`, `temporal.py`, `contract_hm.py`, `forms_hm.py`, `hm_derived.py`, `target_candidates.py`), manteniendo `q_sem` sin ratificar y 0 participantes reales. Suite verificada: **107 pruebas y 15 subpruebas en verde**.

Entrega/solicitud: **8–19 de febrero de 2027**; informe del tutor hasta el 23 de febrero; defensa **8–18 de marzo**, día individual pendiente. [Calendario oficial](https://www.uma.es/etsi-informatica/info/162386/calendario-tfg-2026-27/).

## Ejecutar en Windows

La CLI `v0.1` (`tfg.cli`) es exclusivamente de ingeniería sintética y está aislada desde `F4.01`: escribe todos sus artefactos (`relationships.jsonl`, `relationship.schema.json`, `synthetic_summary.md`, `manifest.json`, métricas y figuras) **dentro de `--output`** y rechaza configuraciones no sintéticas o del nuevo contrato. Solo actualiza las rutas fijas legadas (`data/synthetic/relationships.jsonl`, `configs/relationship.schema.json`, `experiments/synthetic_summary.md`) si se pasa `--update-legacy-artifacts`. El nuevo contrato real H/M vive desacoplado en `src/tfg/data/{contract_hm,forms_hm,scoring,temporal,target_candidates}.py` y `src/tfg/features/hm_derived.py`.

Python 3.12 recomendado; probado con 3.12.14. Desde la raíz:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q --basetemp=tmp\pytest_run
.\.venv\Scripts\python.exe -m tfg.cli --output tmp\synthetic_check --ablations
.\.venv\Scripts\python.exe scripts\verify_run.py --output tmp\synthetic_check
```

En esta máquina el entorno `.venv` ya está preparado. También se puede instalar con `uv pip install --python .venv\Scripts\python.exe -r requirements.txt` y después `uv pip install --python .venv\Scripts\python.exe --no-deps -e .`. No requiere activar PowerShell ni modificar su política de ejecución. En Linux, sustituir `.venv\Scripts\python.exe` por `.venv/bin/python`.

`requirements.txt` fija versiones de la ejecución verificada, incluidas dependencias transitivas. `pyproject.toml` expresa rangos compatibles. La instalación editable requiere setuptools, incluido en requirements. No se necesitan PyTorch, servidores, claves ni servicios externos.

## Qué produce

- `data/synthetic/relationships.jsonl`: datos artificiales regenerables.
- `configs/relationship.schema.json`: contrato formal del prototipo legado; no es el protocolo real cerrado. Validación semántica adicional en Python.
- `experiments/synthetic_baseline/`: EDA, figuras, particiones, métricas por fold, predicciones OOF, errores por subgrupo, linaje de features y manifiesto de versiones/semillas/hashes.
- [Resumen de verificación](experiments/synthetic_summary.md): único informe numérico sintético previsto para Git.

La ejecución completa compara cuatro modelos en RAW y RAW + PAIR, y siete ablaciones por bloques, con cinco folds disjuntos por personas. No hace búsqueda de hiperparámetros ni selecciona un ganador científico. Sin `--ablations` ejecuta las dos variantes principales.

## Organización

```text
configs/               Contratos y configuración
data/                  Datos locales excluidos de Git
src/tfg/data/          Validación, target y generador
src/tfg/features/      Features T0 y linaje
src/tfg/compatibility/ Pipelines tabulares simétricos
src/tfg/evaluation/    Componentes, CV, métricas y EDA
src/tfg/vision/        Reservado, sin implementación
src/tfg/recommender/   Reservado, sin implementación
src/tfg/hopfield/      Reservado, sin implementación
src/tfg/api/           Reservado, sin implementación
app/ notebooks/       Reservados
tests/                Integridad científica y pruebas de integración
docs/                 Protocolo, decisiones y planificación
```

El paquete `tfg` evita colisiones con nombres genéricos como `data`. No se ha creado un remoto ni publicado archivos. Los originales Word/PDF permanecen intactos y excluidos de Git por defecto.

## Leer primero

Para el estado actual: [revisión integral](docs/PROJECT_REVIEW_2026-12-02.md) y [agenda vigente del tutor](https://app.notion.com/p/405512f7b5128106bba2ea2193ed5dca). Como antecedente histórico se conserva el [documento de decisiones para el tutor](docs/TUTOR_DECISION_BRIEF.md), con [PDF de reunión](output/pdf/Decisiones_metodologicas_tutor_TFG.pdf) y [versión editable en Notion](https://app.notion.com/p/400512f7b51281e0a572e698667e2227). Ese documento conserva las propuestas de octubre; los acuerdos posteriores se registran en DECISIONS y la revisión vigente.

Nueva entrega: [auditoría de 42 referencias](docs/bibliography/AUDIT.md), [fichas críticas](docs/bibliography/CRITICAL_REVIEWS.md) y [recomendaciones y prioridades](docs/bibliography/METHODOLOGY_AND_PRIORITIES.md). Los 15 PDF aportados conservan su contenido y están reorganizados; se añadieron 19 PDF y ocho enlaces oficiales pendientes de descarga.

[Estado e inventario](docs/INVENTORY.md), [plan](docs/ROADMAP.md), [decisiones](docs/DECISIONS.md), [preguntas al tutor](docs/QUESTIONS_TUTOR.md), [dataset](docs/DATASET.md), [diccionario completo](docs/DATA_DICTIONARY.md), [formulario](docs/FORM_DESIGN.md), [ética](docs/ETHICS.md), [arquitectura](docs/ARCHITECTURE.md), [experimentos](docs/EXPERIMENTS.md), [fuentes](docs/REFERENCES.md).

[Informe de la primera iteración](docs/ITERATION_001.md). Para regenerar las tablas de diseño tras cambiar el contrato: `python scripts/build_design_tables.py`.

**El formulario es un borrador de diseño, no está listo para reclutar.** [DEC-067 y S15–S16](docs/PILOT_S15_S16_20261217.md) establecen la valoración global del episodio con la RAS de Moral adaptada. Quedan pendientes la revisión de los instrumentos, la importación y los requisitos institucionales. El contrato sintético v0.1.1 almacena puntuaciones normalizadas; aún no transforma respuestas reales de escalas. No se entrenan CNN ni Hopfield y no se construye la aplicación en esta iteración.
