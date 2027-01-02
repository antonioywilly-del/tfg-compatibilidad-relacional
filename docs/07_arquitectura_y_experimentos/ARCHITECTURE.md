# Arquitectura experimental

**Corte vigente: 30-12-2026 (`DEC-049`–`DEC-077`, `F4.01`, custodia consolidada `E1–E3` + `P1–P4` y revisión documental `R1`).** Marco de referencia: [anteproyecto presentado V2.1](../01_gestion_y_alcance/PROJECT_SCOPE.md). Todo el código probado hasta la fecha emplea **datos exclusivamente sintéticos/ficticios** (`0` participantes reales): el acceso OAuth de solo lectura a Google Forms API está verificado en entorno **`TEST`** (P2.08 y P4), pero **`PREPRODUCCION` OAuth y la apertura de producción (`F2.07`) permanecen pendientes y bloqueadas**.

## 1. Mapa de componentes implementados vs. pendientes

```mermaid
flowchart TD
  F["Google Forms A v1.2 (OAuth solo lectura verificado en TEST · producción bloqueada)"] -->|"forms.get + responses.list (TEST)"| API["Manifiesto y cliente Google: forms_manifest.py + google_forms_client.py + forms_api.py"]
  API --> REC["Recepción incremental: src/tfg/custodia/recepcion.py"]
  CUST["Custodia persistente SQLite + diario (E1): src/tfg/custodia/store.py"] <--> REC
  REC --> INF["Base SQLite separada de informes (sin PII/códigos)"]
  REC --> I["Adaptadores consentimiento/H-M: forms_consent.py + forms_hm.py"]
  I --> T["Reglas temporales DEC-039/067: src/tfg/data/temporal.py"]
  I --> SC["Scoring TIPI/ECR-12/RAS-7: src/tfg/data/scoring.py"]
  T --> C["Contrato fail-closed v0.2-hm: src/tfg/data/contract_hm.py"]
  SC --> C
  C --> D["Derivados T0 y linaje (50 -> 29 relacionales): src/tfg/features/hm_derived.py"]
  C --> Q["Q provisional M05_025 exacto / M01 baseline (DEC-073): target_candidates.py"]
  C --> SEM["SEM ordinal experimental: src/tfg/sem/ordinal.py"]
  INF --> FL["Flujo E3/P2.01: flujo_test.py + matriz_hm.py (29 -> 49 cols, 4 pliegues + reserva)"]
  GEST["Gestor operativo P1–P3: gestor.py + servicios.py + consultas.py + config.py + seguridad.py + copias_completas.py + ciclo_vida.py + preflight.py"] --> CUST
  GEST --> REC
  GEST --> FL
  D --> FL
  Q --> FL
  FL --> M["Modelos F4 v0.2-hm (sintético listo): f4_hm.py + cli_f4.py (Dummy, Ridge, RF, GB, XGBoost, PLS*)"]
  M -.-> R["Integración, ranking y matching (F7, pendiente)"]
  V["Estudio B visual 40–80 personas + CNN PyTorch (F6, pendiente)"] -.-> R
  R -.-> H["Modern Hopfield vs. baselines (F8, pendiente)"]
  H -.-> APP["Demo Streamlit en app/ (F9, pendiente)"]
```

## 2. Módulos activos en `src/tfg/`

### A. Contrato real `v0.2-hm` (integrado desde `v043` en `F4.01` / `DEC-070`)
Desacoplado del prototipo legado `v0.1.1`. Sin dependencias externas adicionales y verificado con casos sintéticos en memoria (`tests/test_contract_hm.py`):

- `src/tfg/data/forms_consent.py`: validación de consentimiento por capas a partir de lotes versionados.
- `src/tfg/data/forms_hm.py`: parser CSV de Forms A (81 cabeceras únicas de `docs/04_formulario_y_custodia/esquemas_piloto/PILOT_CSV_20261219.json`, redacción principal `DEC-071`), resolución privada de invitaciones `codigo → (person_id, relationship_id, role_hm)` para parejas heterosexuales `H`/`M` (`DEC-072`) sin inferir roles por posición ni exponer códigos, doble consentimiento (bloquea `DRAFT` por defecto), cribado `18+`/España/3–12m, detección `Q14` y avisos de distancia discordante.
- `src/tfg/data/temporal.py`: calendario civil exacto (`DEC-039`: mín. 3 meses, máx. 12 meses desde ruptura; `DEC-067`: valoración global `relacion_completa`, sin ventana fija de 30 días).
- `src/tfg/data/scoring.py`: puntuación exacta sin imputación ni redondeo previo de TIPI-SPA v2 (5 rasgos), Spanish ECR-12 orden 2023 (ansiedad/evitación) y RAS-7 Moral 2008 (inversión única `6 − x` en ítems 4 y 7; 7/7 exigidos).
- `src/tfg/data/contract_hm.py` + `configs/relationship_hm_v02.schema.json`: contrato formal `0.2.0-hm-draft` (JSON Schema Draft 2020-12), validador *fail-closed* sobre las 6 tablas (rechazo de PII, edades `<18`, rangos invertidos, sector residual, duplicados `Q14` y `q_sem` poblado en ingesta por defecto) y cálculo de componentes conexas (`compute_hm_components`).
- `src/tfg/features/hm_derived.py`: derivados de pareja estrictamente T0 (`dif_abs_*`, `coincide_*`, Jaccard sobre 13 intereses incluyendo mascotas con unión vacía → `None`, ajustes de edad/distancia/ocio/mascotas/rutina/valor familia/ritmo, catálogo simétrico de 15 conflictos) y guardián anti-fugas `assert_hm_t0_contract`.
- `src/tfg/data/target_candidates.py`: catálogo `M00`–`M10` con roles explícitos (`DEC-073`: **`M05_025` principal provisional**, **`M01` baseline**, **`PLS-SEM` alternativa exploratoria**, resto sensibilidad; `ratified=False` hasta confirmación formal del tutor), helpers exactos `compute_primary_q_m05_025()`, `compute_primary_q_from_items()` (7/7 ítems RAS, rechaza fraccionarios sin truncar y evita doble inversión) y `compute_baseline_q_m01()`, evaluadores `M01`–`M05`/`M10` y métricas de concordancia de orden (Spearman y Kendall $\tau_b$).

### B. Custodia persistente, Google Forms API, seguridad, copias y flujo `Forms → X/y` (`E1–E3` + `P1–P4`)
Documentación consolidada en lenguaje claro en [ARQUITECTURA_CUSTODIA_Y_FLUJO.md](../04_formulario_y_custodia/ARQUITECTURA_CUSTODIA_Y_FLUJO.md), [DICCIONARIO_DATOS_Y_49_VARIABLES.md](../04_formulario_y_custodia/DICCIONARIO_DATOS_Y_49_VARIABLES.md), [MATRIZ_TRAZABILIDAD_Y_VALIDACION.md](../04_formulario_y_custodia/MATRIZ_TRAZABILIDAD_Y_VALIDACION.md) y [P4_ACTA_ACEPTACION_TECNICA.md](../04_formulario_y_custodia/P4_ACTA_ACEPTACION_TECNICA.md):

- **Custodia y recepción (`E1`–`E2` + `P2`):** `configs/custodia_piloto.sql`, `src/tfg/custodia/{store,recepcion}.py` y `src/tfg/data/{forms_manifest,google_forms_client,forms_api}.py` gestionan las tres bases SQLite (principal, diario externo HMAC e informes sin códigos ni IDs), el manifiesto congelado v2 (`FORM-A-P2.01-v1.2`), la lectura autenticada OAuth en `TEST`, la cuarentena de ediciones/reenvíos y la idempotencia en reimportación.
- **Flujo analítico (`E3` + `P2.01`):** `src/tfg/custodia/flujo_test.py` y `src/tfg/evaluation/matriz_hm.py` proyectan **29 predictores relacionales T0 → 49 características provisionales** (`46` base + `3` indicadores `DISC-02`/`DISC-03`: `indecision_modelo_relacion`, `indecision_mascotas`, `ausente_apego_bloque`; `25` en `CONTINUAS` y `24` binarias), calculan `M05_025` principal provisional y `M01` de referencia (`q_sem=None`, `ratified=False`), forman componentes conexas antes del filtro por $Q$, reparten en **4 pliegues de desarrollo + bloque 0 de reserva (~20 %)** ajustando imputación (Jaccard y apego) y escalado solo en entrenamiento, y sellan cada exportación (`vigente_test`).
- **Gestor, entornos, copias cifradas, retiradas y preflight (`P1` + `P3-A/B/C/D`):** `src/tfg/custodia/{config,consultas,servicios,seguridad,copias_completas,ciclo_vida,preflight,gestor,demo_test}.py` y `INICIAR_CUSTODIA_TEST.cmd` integran aislamiento `TEST`/`PREPRODUCCION`/`PRODUCCION` (bloqueada), copias completas cifradas `.tfgbkp` (`AES-256-GCM`), sobres `.tfgkey` (`Scrypt`), `.tfgprot`, testigo HMAC, bloqueo de activación sin diario vigente (`P3-B.2`), retiradas en 6 destinos con barrido Google OAuth firmado (`P3-C.1`) y panel/`preflight`. Batería automatizada actual: **314 pruebas recolectadas y 15 subpruebas**; ensayo `P4` cerrado en `TEST` ficticio con reservas abiertas ([RIESGOS_Y_CHECKLIST_APERTURA.md](../04_formulario_y_custodia/RIESGOS_Y_CHECKLIST_APERTURA.md)).
- **Frontera `TEST` vs. producción:** el software bloquea por código `PRODUCCION`, no acredita OAuth en `PREPRODUCCION`, requiere corregir la propiedad/ACL de archivos nuevos en Windows y espera autorización institucional (`CEUMA`/`UMA`/`DPD`) y ratificación del tutor antes de recoger datos reales.

### C. Modelado tabular `F4` sobre `v0.2-hm` (verificado en entorno sintético, 30-12-2026)
- `src/tfg/data/synthetic_hm.py`: generador sintético determinista `v0.2-hm` (respeta `Q14`, componentes conexas, `DISC-01`–`03`, 7/7 ítems RAS-7 y exactitud `M05_025`/`M01`) y exportador de paquetes en el mismo formato que `flujo_test.py`.
- `src/tfg/compatibility/f4_hm.py`: carga *fail-closed* de paquetes exportados (`cargar_paquete_hm`, bloqueando `PRODUCCION` por defecto y exigiendo verificación criptográfica de `control/sello` mediante `flujo_test.vigente_test` con `sesion_custodia` o `config_custodia` para cualquier paquete de custodia `TEST`/`PREPRODUCCION`, rechazando paquetes alterados, sin sello, suplantados o invalidados tras una retirada) o sintéticos (`desde_sintetico`), `PreprocesadorHM` con paridad exacta respecto a `matriz_hm.ajustar`/`transformar`, evaluación OOF sobre los 4 pliegues de desarrollo excluyendo estrictamente el bloque `0` de reserva (protegido tras `evaluar_reserva_congelada(..., confirmar_evaluacion_reserva=True)`), modelos `dummy`, `ridge`, `random_forest`, `gradient_boosting`, **`xgboost`** y `pls` exploratorio (`DEC-055`/`DEC-073`), tuning interno `GroupKFold` opcional, bootstrap pareado por componentes conexas (`F1.12`), ablaciones por 10 bloques T0 retirando todo derivado dependiente vía `mx.linaje()` e importancia por permutación solo en validación.
- `src/tfg/compatibility/cli_f4.py`: CLI reproducible (`python -m tfg.compatibility.cli_f4`, con `--config-custodia` opcional para paquetes sellados de custodia) que escribe manifiesto (incluido `sello_custodia_verificado`), tablas CSV, informe Markdown y figura PNG dentro de `--output`. Cubierto por `tests/test_f4_hm.py` (**13 pruebas**).

### D. Backend SEM experimental (`src/tfg/sem/ordinal.py`)
Modelo probit ordinal intercambiable por máxima verosimilitud marginal aproximada y puntuación EAP ([SEM_MODEL.md](../06_modelos_y_variable_objetivo/SEM_MODEL.md)). La calibración sin `X` produce proxy latente solo desde T1; el SEM estructural con `X` no puede construir el target. WLSMV/robustez (`lavaan`) y la vía compuesta PLS-SEM ([PLS_Q_PREDICTION_PLAN.md](../06_modelos_y_variable_objetivo/PLS_Q_PREDICTION_PLAN.md), `DEC-055`) siguen pendientes de cierre con el tutor.

### E. Prototipo tabular sintético legado `v0.1.1` (aislado)
- `src/tfg/data/{schema,synthetic,target}.py`, `src/tfg/features/pairs.py`, `src/tfg/compatibility/models.py` (Dummy, Ridge, Random Forest, Gradient Boosting), `src/tfg/evaluation/{splits,metrics,eda}.py`.
- `src/tfg/cli.py` está aislada desde `F4.01`: escribe todos sus artefactos dentro de `--output`, rechaza rutas o configuraciones no sintéticas y solo modifica rutas fijas legadas (`data/synthetic/`, `configs/relationship.schema.json`, `experiments/synthetic_summary.md`) si se indica `--update-legacy-artifacts`. Auditable con `scripts/verify_run.py --output <dir>`.

## 3. Diseño de evaluación y prevención de fugas

- **Separación temporal estricta:** ninguna variable T1, control, fecha, duración, estado de ruptura ni identificador entra en `X`. En inferencia bastan columnas T0; `matriz_hm.auditar_columnas()` y `hm_derived.assert_hm_t0_contract()` bloquean cualquier desviación de linaje y las pruebas verifican que alterar T1 cambia `y` sin alterar `X`.
- **Particiones sin personas compartidas (`person-disjoint`):** grafo no dirigido persona–persona sobre enlaces autorizados **antes del filtro por $Q$** (para conservar puentes sin puntuación, sin reconstruir enlaces con retiradas) → componentes conexas → `GroupKFold` (4 pliegues de desarrollo + bloque 0 de reserva ~20 % en `matriz_hm.py`). Una componente nunca se divide entre *train*, validación y reserva; con menos de 5 componentes elegibles se detiene como `COMPONENTES_INSUFICIENTES`.
- **Ajuste exclusivamente en *train*:** imputación (mediana de `jaccard_intereses`, `dif_abs_apego_ansiedad` y `dif_abs_apego_evitacion` solo de *train*; `JACCARD_SIN_AJUSTE` si falta por completo en entrenamiento), codificación, estandarización poblacional de las 25 columnas `CONTINUAS` (manteniendo binarias las 24 restantes), selección estadística de ítems ([F1_19_ITEM_SELECTION_PROTOCOL.md](../03_diseno_metodologico_y_datos/F1_19_ITEM_SELECTION_PROTOCOL.md)) y cualquier calibración aprendida de $Q$ se ajustan dentro de cada pliegue de entrenamiento. Las pruebas verifican que modificar validación o reserva no altera los parámetros de ajuste de *train*.

## 4. Módulos pendientes de implementación (`F5` y `F6`–`F9`)

- **Análisis de variables y sesgos (`F5`):** extender `f4_hm.py` con evaluación sistemática por subgrupos (edad/cohorte, estado vigente vs. finalizada, duración post-hoc) y selección estadística de ítems `F1.19` dentro de *train*, más evaluación congelada con datos reales cuando se autorice producción.
- **Atracción visual (`F6`, `src/tfg/vision/`):** Estudio B independiente (`DEC-069`: 40–80 personas, 1 fotografía por participante, escala 1–5, borrado seguro al cierre), extractor CNN con *transfer learning* en PyTorch/Torchvision y splits disjuntos por observador/fotografiado (sujeto a revisión de alcance con el tutor).
- **Integración y matching (`F7`, `src/tfg/recommender/`):** fusión multimodal, ranking directo, matching bipartito y comparador genético (`F7.01` debe precisar antes qué optimiza el genético), evaluados con relevancia independiente.
- **Modern Hopfield (`F8`, `src/tfg/hopfield/`):** recuperación asociativa acotada comparada en igualdad de condiciones frente a ranking directo sobre el mismo catálogo y etiquetas externas.
- **Aplicación demostradora (`F9`, `app/`):** interfaz en **Streamlit** que reciba un perfil de entrada y devuelva candidatos ordenados con datos autorizados/sintéticos por defecto y explicación explícita de incertidumbre y límites. FastAPI y LightGBM no forman parte del alcance presentado.
