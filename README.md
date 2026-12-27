# Predicción de Compatibilidad Relacional y Recomendación de Emparejamientos mediante Aprendizaje Automático Multimodal

Este proyecto se desarrolla bajo el **anteproyecto presentado V2.1**, incorporado como referencia principal el 2026-10-15. [Alcance, objetivos, entregables, tecnologías y 296 horas previstas](docs/01_gestion_y_alcance/PROJECT_SCOPE.md). Los materiales anteriores son antecedentes; las decisiones no especificadas en la propuesta siguen sujetas a su registro metodológico.

La [revisión histórica del 2 de diciembre](docs/08_archivo_historico/cortes_anteriores/PROJECT_REVIEW_2026-12-02.md) y el [corte vigente del 27 de diciembre](https://app.notion.com/p/443512f7b51281fb80e4c59257934372) distinguen acuerdos, especificaciones y ejecución. Hay infraestructura tabular con **300 relaciones totalmente sintéticas** (`v0.1` aislada) y contrato real `v0.2-hm` verificado con casos sintéticos; no hay resultados científicos con personas reales. Se estudian características anteriores al inicio, recordadas retrospectivamente. H0–100 pertenece al prototipo legado; la definición definitiva de $Q$ sigue pendiente de ratificación con el tutor.

**SEM — 03-12-2026:** [modelo de medida y estructural del MVP](docs/06_modelos_y_variable_objetivo/SEM_MODEL.md), [backend ordinal experimental](src/tfg/sem/ordinal.py) y [demo sintética aislada](tools/run_sem_synthetic.py). RAS T1 mide satisfacción bilateral; cinco candidatos T0 estudian su asociación. La demo no utiliza participantes, no modifica la CLI anterior y no cierra copia RAS, target, validación o protocolo real.

**Custodia, Forms A y sensibilidad T1 — 27-12-2026:** formulario de Estudio A (S00–S19 sin S18) verificado técnicamente en [QA del 19-12](docs/04_formulario_y_custodia/PILOT_QA_20261219.md) y solicitud ética conjunta A+B preparada ([ética](docs/05_etica_y_privacidad/ETHICS.md), `DEC-069`). En `MANUAL/SCRIPTS/custodia/V04/v043/` se ha ensayado con datos sintéticos la custodia, la vinculación H/M, la calibración AFC ordinal en R/`lavaan` y la sensibilidad/criterios de 20 reglas de satisfacción `M01`–`M10` (`T10`–`T12.9.10`). Siguen 0 participantes reales y sin implementar `F4` (XGBoost real) ni `F6`–`F9`. Estado vigente consolidado en [Notion (corte 27-12-2026)](https://app.notion.com/p/443512f7b51281fb80e4c59257934372).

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

El paquete `tfg` evita colisiones con nombres genéricos como `data`. El repositorio cuenta con copia remota privada en GitHub (`antonioywilly-del/tfg-compatibilidad-relacional`, `DEC-070`). Los originales Word/PDF, expedientes éticos y datos reales permanecen locales y excluidos de Git por `.gitignore`.

## Leer primero

- **Estado vigente (27-12-2026):** [Estado en Notion (corte 27-12-2026)](https://app.notion.com/p/443512f7b51281fb80e4c59257934372) · [Agenda vigente del tutor](https://app.notion.com/p/405512f7b5128106bba2ea2193ed5dca) · [Plan de trabajo](docs/01_gestion_y_alcance/ROADMAP.md) · [Decisiones (`DEC-001`–`DEC-070`)](docs/01_gestion_y_alcance/DECISIONS.md) · [Cuestiones abiertas al tutor](docs/01_gestion_y_alcance/QUESTIONS_TUTOR.md).
- **Alcance, datos y formulario:** [Alcance del anteproyecto](docs/01_gestion_y_alcance/PROJECT_SCOPE.md) · [Contrato del dataset (`v0.2-hm`)](docs/03_diseno_metodologico_y_datos/DATASET.md) · [Diseño del formulario A](docs/04_formulario_y_custodia/FORM_DESIGN.md) · [QA técnico del 19-12](docs/04_formulario_y_custodia/PILOT_QA_20261219.md) · [Guía de escalas y scoring](docs/03_diseno_metodologico_y_datos/SCALES_AND_SCORING_GUIDE.md) · [Ética A+B](docs/05_etica_y_privacidad/ETHICS.md) · [Tareas F2](docs/01_gestion_y_alcance/F2_TASKS.md).
- **Arquitectura, modelado y bibliografía:** [Arquitectura](docs/07_arquitectura_y_experimentos/ARCHITECTURE.md) · [Plan experimental](docs/07_arquitectura_y_experimentos/EXPERIMENTS.md) · [SEM MVP](docs/06_modelos_y_variable_objetivo/SEM_MODEL.md) · [Plan PLS-SEM](docs/06_modelos_y_variable_objetivo/PLS_Q_PREDICTION_PLAN.md) · [Fuentes (76 fichas)](docs/02_bibliografia_y_estado_del_arte/REFERENCES.md) · [Estado del arte](docs/02_bibliografia_y_estado_del_arte/STATE_OF_THE_ART.md) · [Inventario y precedencia](docs/01_gestion_y_alcance/INVENTORY.md).
- **Índice completo en español:** [docs/README.md](docs/README.md) · **Archivo histórico:** [docs/08_archivo_historico/](docs/08_archivo_historico/README.md).

**El formulario del Estudio A sigue pausado y no está autorizado para reclutar.** Antes de abrir piloto humano quedan pendientes los cierres de copia RAS/TIPI, aviso legal definitivo, gestión del botón «Enviar» en salidas y resolución ética UMA ([PILOT_QA_20261219.md](docs/04_formulario_y_custodia/PILOT_QA_20261219.md), [ETHICS.md](docs/05_etica_y_privacidad/ETHICS.md)). Todas las pruebas ejecutadas (`107 passed, 15 subtests passed`) usan únicamente casos sintéticos (`0` participantes reales).
