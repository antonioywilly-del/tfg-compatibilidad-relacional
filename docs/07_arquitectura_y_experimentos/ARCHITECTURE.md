# Arquitectura experimental

**Corte vigente: 28-12-2026 (`DEC-049`–`DEC-073`, `F4.01`, Entregas 1–3 y Bloque P1 de custodia TEST).** Marco de referencia: [anteproyecto presentado V2.1](../01_gestion_y_alcance/PROJECT_SCOPE.md). Todo el código probado hasta la fecha emplea **datos exclusivamente sintéticos/ficticios en entorno `TEST`** (`0` participantes reales) y mantiene **pendiente la conexión autenticada en vivo a Google Forms API** y el despliegue en entorno institucional de producción (`F2.07`).

## 1. Mapa de componentes implementados vs. pendientes

```mermaid
flowchart TD
  F["Google Forms A (S00–S19 sin S18, QA 19-12, pausado · API autenticada pendiente)"] -.->|"Lotes JSON ficticios en TEST (E2/E3)"| API["Forms API TEST: src/tfg/data/forms_api.py"]
  API --> REC["Recepción incremental TEST: src/tfg/custodia/recepcion.py"]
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
  INF --> FL["Flujo TEST E3: flujo_test.py + matriz_hm.py (29 -> 46 cols, 4 pliegues + reserva)"]
  GEST["Gestor operativo TEST (Bloque P1): gestor.py + servicios.py + consultas.py + config.py + INICIAR_CUSTODIA_TEST.cmd"] --> CUST
  GEST --> REC
  GEST --> FL
  D --> FL
  Q --> FL
  FL --> M["Modelos F4: baselines v0.1 + XGBoost/PLS-SEM pendientes"]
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

### B. Custodia persistente SQLite, recepción incremental simulada y flujo `Forms JSON → X/y` (Entregas 1–3, entorno `TEST`)
Implementación verificada en Windows exclusivamente con material ficticio (sin red, sin credenciales ni participantes reales):

- **Entrega 1 · Custodia persistente SQLite ([CUSTODIA_PERSISTENTE.md](../04_formulario_y_custodia/CUSTODIA_PERSISTENTE.md)):** `configs/custodia_piloto.sql` y `src/tfg/custodia/store.py` (`Custodia`, `ErrorCustodia`). Almacena únicamente huellas HMAC-SHA-256 con clave externa (`archivo_clave` de 32 bytes o `TFG_CUSTODIA_HMAC_HEX`), separa base principal y diario externo de protección (retiradas, revocaciones y propagaciones) en transacciones `BEGIN IMMEDIATE` con `journal_mode=DELETE` y `synchronous=FULL`, aplica roles explícitos `H`/`M` (`DEC-072`), control `Q14`, vigencias UTC `[desde, hasta)`, copias firmadas `.mac` y restauración verificada que reaplica retiradas/revocaciones posteriores. Rechaza rutas dentro de repositorios Git, OneDrive o rutas UNC.
- **Entrega 2 · Recepción incremental simulada de Forms A ([RECEPCION_FORMS_TEST.md](../04_formulario_y_custodia/RECEPCION_FORMS_TEST.md)):** `src/tfg/data/forms_api.py` y `src/tfg/custodia/recepcion.py` (`recibir_test`). Acepta únicamente `entorno=TEST`, `perfil=GIT` e identificadores/avisos `TEST-*`, congela el manifiesto de 80 preguntas por ID, recorre todas las páginas simuladas de `forms.responses.list`, usa `(formId, responseId)` bajo HMAC como identidad nativa, envía ediciones y reenvíos a cuarentena (`forms_control`, `forms_historial`, `forms_cuarentena`) sin heredar consentimiento ni sobrescribir respuestas previas, contabiliza negativas sin buscar participantes y persiste informes aceptados (sin códigos ni IDs de persona/episodio) en una cuarta base SQLite separada.
- **Entrega 3 · Flujo `Forms JSON ficticio → X/y` ([FLUJO_HM_TEST.md](../04_formulario_y_custodia/FLUJO_HM_TEST.md)):** `src/tfg/custodia/flujo_test.py` (`ejecutar_test`, `vigente_test`) y `src/tfg/evaluation/matriz_hm.py`. Toma un lote JSON externo ficticio (`tests/fixtures/forms_a_e3_test.json` en pruebas), ejecuta recepción E2, proyecta **29 predictores relacionales T0 → 46 características** (`28` numéricas —25 continuas + 3 binarias—, `15` indicadores `bl_*` de combinación de conflictos y `3` indicadores `indecision_hijos`, `indecision_matrimonio`, `ausente_jaccard`), unifica `M05_025` con `target_candidates.compute_primary_q_from_items` (7/7 RAS sin doble inversión) junto a `M01` de referencia (`q_sem=None`, `ratified=False`), calcula **componentes conexas sobre enlaces autorizados antes del filtro de $Q$**, reparte en **4 pliegues de desarrollo + bloque 0 de reserva (~20 %)** con `GroupKFold(n_splits=5, shuffle=False)`, ajusta media/desviación poblacional de las 25 continuas y mediana de Jaccard estrictamente en cada *train*, audita el linaje T0 (`control/linaje.json`) y firma el paquete (`control/sello`).
- **Bloque P1 / P1.1 / P1.2 · Gestor operativo de custodia `TEST` ([guía de usuario](../04_formulario_y_custodia/GESTOR_CUSTODIA_TEST_GUIA_USUARIO.md) · [arquitectura técnica](../04_formulario_y_custodia/GESTOR_CUSTODIA_TEST_ARQUITECTURA.md)):** `src/tfg/custodia/{config,consultas,servicios,gestor,demo_test}.py`, plantilla `configs/custodia_gestor_test.template.json` y lanzador Windows `INICIAR_CUSTODIA_TEST.cmd`. Unifica el menú interactivo en español (con entrada oculta para códigos sensibles) y subcomandos CLI equivalentes sobre la misma capa de servicios (`python -m tfg.custodia.gestor`), añadiendo lectura segura sin huellas ni RAS (`consultas.py`), revocación por `invitation_id` (`Custodia.revocar_por_id`), anotaciones administrativas sanitizadas (`gestor_notas_incidencia` STRICT e inmutable), exigencia obligatoria y transaccional de `archivo_informes` en `Custodia.restaurar` cuando la copia contiene esquema E2 (manteniendo compatibilidad con E1 pura), prevalidación del destino JSON y recuperación verificable tras fallo de escritura (`RESTAURADA_CONFIG_PENDIENTE` / `copia recuperar-config`), separación sin solape ni anidamiento de los 7 directorios, escritura privada `0o700`/`0o600` en POSIX sin depender de `umask` y demostración ficticia autosuficiente (`demo_test.py`). Suite verificada: **214 pruebas y 15 subpruebas en verde**.
- **Frontera `TEST` vs. producción:** el flujo y el gestor rechazan cualquier entorno distinto de `TEST`, no conectan con Google en vivo ni autentican cuentas reales, no gestionan borrados remotos ni resolución definitiva de ediciones/Q14, no entrenan modelos y no certifican permisos NTFS/cifrado de disco, política independiente de copias completas ni autorización UMA (`F2.07`).

### C. Backend SEM experimental (`src/tfg/sem/ordinal.py`)
Modelo probit ordinal intercambiable por máxima verosimilitud marginal aproximada y puntuación EAP ([SEM_MODEL.md](../06_modelos_y_variable_objetivo/SEM_MODEL.md)). La calibración sin `X` produce proxy latente solo desde T1; el SEM estructural con `X` no puede construir el target. WLSMV/robustez (`lavaan`) y la vía compuesta PLS-SEM ([PLS_Q_PREDICTION_PLAN.md](../06_modelos_y_variable_objetivo/PLS_Q_PREDICTION_PLAN.md), `DEC-055`) siguen pendientes de cierre con el tutor.

### D. Prototipo tabular sintético legado `v0.1.1` (aislado)
- `src/tfg/data/{schema,synthetic,target}.py`, `src/tfg/features/pairs.py`, `src/tfg/compatibility/models.py` (Dummy, Ridge, Random Forest, Gradient Boosting), `src/tfg/evaluation/{splits,metrics,eda}.py`.
- `src/tfg/cli.py` está aislada desde `F4.01`: escribe todos sus artefactos dentro de `--output`, rechaza rutas o configuraciones no sintéticas y solo modifica rutas fijas legadas (`data/synthetic/`, `configs/relationship.schema.json`, `experiments/synthetic_summary.md`) si se indica `--update-legacy-artifacts`. Auditable con `scripts/verify_run.py --output <dir>`.

## 3. Diseño de evaluación y prevención de fugas

- **Separación temporal estricta:** ninguna variable T1, control, fecha, duración, estado de ruptura ni identificador entra en `X`. En inferencia bastan columnas T0; `matriz_hm.auditar_columnas()` y `hm_derived.assert_hm_t0_contract()` bloquean cualquier desviación de linaje y las pruebas verifican que alterar T1 cambia `y` sin alterar `X`.
- **Particiones sin personas compartidas (`person-disjoint`):** grafo no dirigido persona–persona sobre enlaces autorizados **antes del filtro por $Q$** (para conservar puentes sin puntuación, sin reconstruir enlaces con retiradas) → componentes conexas → `GroupKFold` (4 pliegues de desarrollo + bloque 0 de reserva ~20 % en `matriz_hm.py`). Una componente nunca se divide entre *train*, validación y reserva; con menos de 5 componentes elegibles se detiene como `COMPONENTES_INSUFICIENTES`.
- **Ajuste exclusivamente en *train*:** imputación (mediana de Jaccard solo de *train*; `JACCARD_SIN_AJUSTE` si falta por completo en entrenamiento), codificación, estandarización poblacional de las 25 continuas (manteniendo binarios los 21 indicadores), selección estadística de ítems ([F1_19_ITEM_SELECTION_PROTOCOL.md](../03_diseno_metodologico_y_datos/F1_19_ITEM_SELECTION_PROTOCOL.md)) y cualquier calibración aprendida de $Q$ se ajustan dentro de cada pliegue de entrenamiento. Las pruebas verifican que modificar validación o reserva no altera los parámetros de ajuste de *train*.

## 4. Módulos pendientes de implementación (`F4` y `F6`–`F9`)

- **Compatibilidad (`F4`, `src/tfg/compatibility/`):** incorporar **XGBoost** y conectar el entrenamiento/CV al contrato real `v0.2-hm` (y PLS-SEM si se ratifica con el tutor en `DEC-055`).
- **Atracción visual (`F6`, `src/tfg/vision/`):** Estudio B independiente (`DEC-069`: 40–80 personas, 1 fotografía por participante, escala 1–5, borrado seguro al cierre), extractor CNN con *transfer learning* en PyTorch/Torchvision y splits disjuntos por observador/fotografiado.
- **Integración y matching (`F7`, `src/tfg/recommender/`):** fusión multimodal, ranking directo, matching bipartito y comparador genético (`F7.01` debe precisar antes qué optimiza el genético), evaluados con relevancia independiente.
- **Modern Hopfield (`F8`, `src/tfg/hopfield/`):** recuperación asociativa acotada comparada en igualdad de condiciones frente a ranking directo sobre el mismo catálogo y etiquetas externas.
- **Aplicación demostradora (`F9`, `app/`):** interfaz en **Streamlit** que reciba un perfil de entrada y devuelva candidatos ordenados con datos autorizados/sintéticos por defecto y explicación explícita de incertidumbre y límites. FastAPI y LightGBM no forman parte del alcance presentado.
