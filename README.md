# Predicción de Compatibilidad Relacional y Recomendación de Emparejamientos mediante Aprendizaje Automático Multimodal

**Corte vigente:** 30-12-2026 (`DEC-001`–`DEC-077`, ensayo `P4`, consolidación documental `R1` e infraestructura `F4` sobre `v0.2-hm`).  
**Marco rector:** [Anteproyecto presentado V2.1](docs/01_gestion_y_alcance/PROJECT_SCOPE.md) (7 objetivos, 4 entregables, 10 fases, 296 horas previstas).  
**Estado de recogida:** **PRODUCCIÓN BLOQUEADA** (`0` participantes reales). Toda ejecución verificada hasta la fecha emplea datos 100 % sintéticos/ficticios.

---

## Estado actual por bloque

- **Formulario A v1.2 y custodia (`F2` en `TEST`, cerrado técnicamente en `P4` y `R1`):**
  - Formulario A v1.2 (`FORM-A-P2.01-v1.2`, 80 preguntas, 27 secciones) y custodia persistente sobre 3 bases SQLite + diario externo HMAC-SHA-256, acceso OAuth de solo lectura verificado en entorno **`TEST`**, copias completas cifradas `.tfgbkp` (`AES-256-GCM`), sobres `.tfgkey` (`Scrypt`), retiradas en 6 destinos con verificación Google firmada y panel/`preflight` (`python -m tfg.custodia.gestor` / `INICIAR_CUSTODIA_TEST.cmd`).
  - Flujo `Forms → X/y` (`src/tfg/custodia/flujo_test.py` + `src/tfg/evaluation/matriz_hm.py`): proyecta **29 predictores relacionales T0 → 49 características provisionales** (`46` base + `3` indicadores `DISC-02`/`DISC-03`), calcula **`M05_025`** principal provisional y **`M01`** baseline (`DEC-073`, `q_sem=None`, `ratified=False`), forma **componentes conexas** previas al filtro por $Q$, reparte en **4 pliegues de desarrollo + bloque 0 de reserva (~20 %)** y ajusta imputación/escalado solo en entrenamiento.
  - Documentación maestra consolidada en [docs/04_formulario_y_custodia/README.md](docs/04_formulario_y_custodia/README.md) ([arquitectura](docs/04_formulario_y_custodia/ARQUITECTURA_CUSTODIA_Y_FLUJO.md), [diccionario de 49 variables](docs/04_formulario_y_custodia/DICCIONARIO_DATOS_Y_49_VARIABLES.md), [trazabilidad y P4](docs/04_formulario_y_custodia/MATRIZ_TRAZABILIDAD_Y_VALIDACION.md) y [riesgos/checklist de apertura](docs/04_formulario_y_custodia/RIESGOS_Y_CHECKLIST_APERTURA.md)).
- **Modelado tabular `F4` sobre contrato `v0.2-hm` (verificado con sintéticos):**
  - [src/tfg/data/synthetic_hm.py](src/tfg/data/synthetic_hm.py), [src/tfg/compatibility/f4_hm.py](src/tfg/compatibility/f4_hm.py) y [src/tfg/compatibility/cli_f4.py](src/tfg/compatibility/cli_f4.py): comparativa OOF sobre bloques 1–4 (excluyendo estrictamente la reserva bloque 0) con `dummy`, `ridge`, `random_forest`, `gradient_boosting`, **`xgboost`** y `pls` exploratorio (`DEC-055`/`DEC-073`), en paralelo sobre `M05_025` y `M01`, con bootstrap pareado por componentes conexas, ablaciones por 10 bloques T0 e importancia por permutación solo en validación.
  - Consumible tanto con el generador sintético `v0.2-hm` como directamente sobre cualquier paquete exportado por `flujo_test.py` (`--paquete`).
- **Prototipos previos conservados aislados:**
  - CLI tabular sintética legada `v0.1` (`python -m tfg.cli`, aislada dentro de `--output`, 300 relaciones artificiales en `docs/08_archivo_historico/cortes_anteriores/synthetic_summary.md`).
  - Backend SEM ordinal experimental (`src/tfg/sem/ordinal.py`, [SEM_MODEL.md](docs/06_modelos_y_variable_objetivo/SEM_MODEL.md)).
- **Pendientes críticos:** ratificación formal del tutor (`PEND-01`–`07`), dictamen CEUMA/UMA/DPD y alineación del expediente ético con `DEC-072`/v1.2, corrección técnica `RSK-01`–`07` para producción, recogida real (`F3`), análisis de sesgos (`F5`), módulos `F6`–`F9` (o recorte pactado con tutor) y memoria (`F10`).

**Calendario oficial UMA 2026–27:** entrega/solicitud **8–19 de febrero de 2027**; informe del tutor hasta el 23 de febrero; defensa **8–18 de marzo** (3.er llamamiento: 2–15 jun / defensa 5–16 jul). [Calendario oficial](https://www.uma.es/etsi-informatica/info/162386/calendario-tfg-2026-27/).

---

## Ejecutar en Windows

Python 3.12 recomendado (probado en 3.12.14). El entorno `.venv` ya incluye `numpy`, `pandas`, `scipy`, `scikit-learn`, `xgboost`, `matplotlib` y `pytest`.

```powershell
# Instalación (si se recrea .venv)
py -3.12 -m venv .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
uv pip install --python .venv\Scripts\python.exe --no-deps -e .

# Batería de pruebas (323 pruebas recolectadas: 314 custodia/contrato/v0.1 + 9 F4 v0.2-hm)
$temporal = Join-Path $env:LOCALAPPDATA ("Temp\TFG-pytest-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q --basetemp "$temporal"

# Gestor operativo de custodia TEST
.\INICIAR_CUSTODIA_TEST.cmd
.\.venv\Scripts\python.exe -m tfg.custodia.gestor --help

# Fase F4 sobre contrato v0.2-hm (sintético reproducible o paquete flujo_test)
.\.venv\Scripts\python.exe -m tfg.compatibility.cli_f4 --sintetico --n 300 --seed 20261230 --output tmp\f4_sintetico_check --ablaciones --importancia

# Pipeline legado v0.1 aislado (solo verificación de ingeniería histórica)
.\.venv\Scripts\python.exe -m tfg.cli --output tmp\synthetic_check --ablations
.\.venv\Scripts\python.exe scripts\verify_run.py --output tmp\synthetic_check
```

---

## Organización del repositorio

```text
configs/               Contratos JSON Schema, esquema SQLite, manifiestos TEST y plantillas
data/                  Datos locales excluidos de Git (sintéticos regenerables)
src/tfg/custodia/      Custodia SQLite, Google Forms OAuth TEST, copias .tfgbkp, retiradas y preflight
src/tfg/data/          Contrato v0.2-hm, scoring TIPI/ECR/RAS, temporal, Forms API, M05_025/M01 y synthetic_hm
src/tfg/features/      Derivados T0 (50 -> 29 -> 49 cols) y guardián anti-fugas
src/tfg/compatibility/ Modelado F4 v0.2-hm (XGBoost, baselines, PLS exploratorio, ablaciones, bootstrap) + legado v0.1
src/tfg/evaluation/    Componentes conexas, GroupKFold, matriz_hm (49 cols), métricas y EDA
src/tfg/sem/           Prototipo SEM ordinal experimental
src/tfg/vision/        Reservado (F6)
src/tfg/recommender/   Reservado (F7)
src/tfg/hopfield/      Reservado (F8)
app/ notebooks/       Reservados (F9 Streamlit y cuadernos)
tests/                Integridad científica, fixtures TEST y pruebas de integración (323 casos)
docs/                 Documentación organizada en 8 carpetas temáticas numeradas
```

Repositorio privado en GitHub: `antonioywilly-del/tfg-compatibilidad-relacional`. Los originales firmados, expediente ético, bibliografía PDF, copias cifradas y datos locales permanecen en `MANUAL/` y quedan excluidos de Git por `.gitignore`.

---

## Leer primero

- **Gestión y alcance:** [PROJECT_SCOPE.md](docs/01_gestion_y_alcance/PROJECT_SCOPE.md) · [ROADMAP.md](docs/01_gestion_y_alcance/ROADMAP.md) · [DECISIONS.md](docs/01_gestion_y_alcance/DECISIONS.md) · [QUESTIONS_TUTOR.md](docs/01_gestion_y_alcance/QUESTIONS_TUTOR.md) · [INVENTORY.md](docs/01_gestion_y_alcance/INVENTORY.md) · [F2_TASKS.md](docs/01_gestion_y_alcance/F2_TASKS.md).
- **Formulario A, custodia y 49 variables:** [Guía de entrada R1](docs/04_formulario_y_custodia/README.md) · [Arquitectura](docs/04_formulario_y_custodia/ARQUITECTURA_CUSTODIA_Y_FLUJO.md) · [Diccionario 49 variables](docs/04_formulario_y_custodia/DICCIONARIO_DATOS_Y_49_VARIABLES.md) · [Trazabilidad y P4](docs/04_formulario_y_custodia/MATRIZ_TRAZABILIDAD_Y_VALIDACION.md) · [Riesgos y checklist de apertura](docs/04_formulario_y_custodia/RIESGOS_Y_CHECKLIST_APERTURA.md) · [Manual P3-D](docs/04_formulario_y_custodia/P3_D_MANUAL_Y_PREPARACION.md).
- **Datos, escalas y ética:** [DATASET.md](docs/03_diseno_metodologico_y_datos/DATASET.md) · [SCALES_AND_SCORING_GUIDE.md](docs/03_diseno_metodologico_y_datos/SCALES_AND_SCORING_GUIDE.md) · [INCLUSION_AND_RECRUITMENT_PROPOSAL.md](docs/03_diseno_metodologico_y_datos/INCLUSION_AND_RECRUITMENT_PROPOSAL.md) · [ETHICS.md](docs/05_etica_y_privacidad/ETHICS.md).
- **Modelado, arquitectura y bibliografía:** [ARCHITECTURE.md](docs/07_arquitectura_y_experimentos/ARCHITECTURE.md) · [EXPERIMENTS.md](docs/07_arquitectura_y_experimentos/EXPERIMENTS.md) · [EVALUATION_AND_FREEZE_PLAN.md](docs/07_arquitectura_y_experimentos/EVALUATION_AND_FREEZE_PLAN.md) · [PLS_Q_PREDICTION_PLAN.md](docs/06_modelos_y_variable_objetivo/PLS_Q_PREDICTION_PLAN.md) · [REFERENCES.md](docs/02_bibliografia_y_estado_del_arte/REFERENCES.md) · [STATE_OF_THE_ART.md](docs/02_bibliografia_y_estado_del_arte/STATE_OF_THE_ART.md).
- **Índice completo y archivo histórico:** [docs/README.md](docs/README.md) · [docs/08_archivo_historico/README.md](docs/08_archivo_historico/README.md).
