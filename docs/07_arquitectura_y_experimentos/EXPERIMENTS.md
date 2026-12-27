# Plan experimental y registro de ejecución

**Corte vigente: 27-12-2026 (`DEC-049`–`DEC-070`, `F4.01`).** Marco de referencia: [PROJECT_SCOPE.md](../01_gestion_y_alcance/PROJECT_SCOPE.md). Todos los resultados ejecutados hasta hoy son de **ingeniería sintética** (`0` participantes reales).

---

## 1. Preguntas de investigación y límites poblacionales

1. **Compatibilidad tabular (`OBJ-01`–`OBJ-04`):** ¿hasta qué punto las características previas al inicio (T0, recordadas retrospectivamente) estiman la satisfacción global posterior de la pareja (T1, `DEC-067`)?
2. **Atracción visual y fusión (`OBJ-05`):** ¿cómo rinde una CNN por transferencia en el Estudio B independiente (`DEC-069`: 40–80 personas, 1 foto, escala 1–5, borrado al cierre) y qué aporta combinar compatibilidad y señal visual?
3. **Recomendación y Modern Hopfield (`OBJ-06`):** ¿cómo comparan ranking directo, matching bipartito/comparador genético (`F7.01`) y recuperación asociativa con Modern Hopfield evaluados sobre relevancia independiente?

**Límite poblacional vigente (`DEC-039`, `DEC-044`, `DEC-045`):** el Estudio A observa únicamente relaciones en España de personas mayores de edad (18+ al inicio y al responder) que llegaron a formarse, duraron **al menos 3 meses de calendario** y, si finalizaron, terminaron hace **12 meses o menos**. No representa todos los pares posibles ni valida automáticamente predicción prospectiva en desconocidos.

---

## 2. Matriz de experimentos (`EXP-001`–`EXP-009`)

| ID | Comparación / Objetivo | Métrica y diseño | Estado (27-12-2026) |
| --- | --- | --- | --- |
| `EXP-001` | Baselines supervisados: Dummy, Ridge, Random Forest, Gradient Boosting y **XGBoost** (+ PLS-SEM si se ratifica en `DEC-055`) | MAE primaria; RMSE, $R^2$, Pearson y Spearman secundarias; splits `person-disjoint` por componentes conexas | 4 baselines sintéticos en `v0.1`; XGBoost, PLS-SEM y datos reales pendientes |
| `EXP-002` | Representación `RAW` frente a `RAW + PAIR` (derivados T0 de [hm_derived.py](../../src/tfg/features/hm_derived.py)) | Mismos folds y modelos; diferencias pareadas de error con remuestreo por componentes | Implementado sintético (`v0.1`); pendiente sobre `v0.2-hm` real |
| `EXP-003` | Ablaciones por bloques (personalidad, apego, valores, estilo de vida, proyecto vital, expectativas, preferencias) y selección estadística de ítems (`F1.19`) | Retirar cada bloque y todos sus derivados dependientes; selección estrictamente dentro de *train* | Ablaciones sintéticas en `v0.1`; selección anidada real pendiente |
| `EXP-004` | Sesgos y error por edad / generación | Conteos, MAE y dispersión por cohortes si $N$ lo permite | Infraestructura EDA sintética; análisis real pendiente |
| `EXP-005` | Relaciones vigentes frente a finalizadas (valoración global `DEC-067`) | Distribución de satisfacción, errores y sensibilidad al tiempo desde ruptura y desfase entre respuestas | Pendiente de datos reales y ratificación de $Q$ |
| `EXP-006` | Error según duración observada (solo análisis externo, nunca entrada) | Análisis post-hoc de residuos frente a duración | Infraestructura sintética; análisis real pendiente |
| `EXP-007` | Experimento visual independiente (`Estudio B`, `DEC-069`): CNN con *transfer learning* (PyTorch/Torchvision) frente a baseline | MAE/correlación con splits disjuntos por persona fotografiada y observador | Protocolo ético A+B preparado; implementación y datos pendientes |
| `EXP-008` | Integración multimodal y ranking (`compatibilidad`, `atracción`, combinación) | Relevancia bilateral independiente (NDCG@K, Recall@K); sin usar predicciones propias como *ground truth* | Pendiente (`F7`) |
| `EXP-009` | Ranking directo vs. **Modern Hopfield** vs. matching bipartito / comparador genético (`F7.01`) | Calidad de ranking, latencia y cobertura sobre el mismo catálogo y restricciones | Pendiente (`F7`/`F8`) |

---

## 3. Verificaciones sintéticas completadas (solo ingeniería)

1. **Pipeline tabular sintético legado (`v0.1.1`, `configs/baseline.json`):** semilla `20260927`, `N=300` relaciones artificiales, 5 folds por componentes, 4 modelos × 9 variantes (`RAW`, `RAW + PAIR` y 7 ablaciones = 180 ajustes OOF). Aislado desde `F4.01` en [cli.py](../../src/tfg/cli.py) y auditable con `scripts/verify_run.py --output <dir>`. Resumen en `experiments/synthetic_summary.md`.
2. **Prototipo SEM ordinal (`src/tfg/sem/ordinal.py`, 03-12):** ajuste marginal ML aproximado y puntuación EAP verificados contra Monte Carlo, gradiente analítico y separación T0/T1 ([sem/SYNTHETIC_CHECK.json](../06_modelos_y_variable_objetivo/estudio_sem_q/SYNTHETIC_CHECK.json)).
3. **Sensibilidad T1 y AFC ordinal (`v043` `T12.9.6`–`T12.9.10` + `target_candidates.py`, 20–27 dic):** comparación sintética en escenarios `E01`–`E10` de **20 variantes en 11 familias (`M00`–`M10`)** — medias descriptivas, mínimo, geométrica, armónica, penalizadas, AFC ordinal `lavaan` (`M06`–`M08`), TRI ordinal (`M09`) y compuesto prefijado (`M10`) — con concordancia Spearman/Kendall $\tau_b$. Ninguna regla está ratificada todavía como $Q$ definitiva.
4. **Ingesta Forms A y contrato `v0.2-hm` (`F4.01`, 27-12):** suite unificada de **107 pruebas y 15 subpruebas en verde** (`pytest`) verificando aislamiento de CLI, reglas temporales `DEC-039`/`DEC-067`, scoring TIPI/ECR-12/RAS-7, derivados T0 (Jaccard 13, ajustes, conflictos) y rechazos *fail-closed*.

---

## 4. Protocolo de congelación para datos reales

Antes de ejecutar análisis confirmatorios sobre participantes reales ([EVALUATION_AND_FREEZE_PLAN.md](EVALUATION_AND_FREEZE_PLAN.md), [ANALYSIS_FREEZE_CHECKLIST.json](ANALYSIS_FREEZE_CHECKLIST.json)):
- Congelar versión de Forms A, reglas de inclusión/incompletos, estimando principal de $Q$, conjunto de comparadores, $K$ efectivo según componentes conexas y remuestreo por componentes.
- Prohibido elegir $Q$ o pesos por menor MAE/$R^2$ sobre `X`, mezclar calibraciones de $Q$ distintas entre modelos, imputar respuestas T1 o evaluar Hopfield contra el ranking del propio predictor como si fuera verdad externa.
- Todo preprocesado, selección de ítems (`F1.19`), ajuste de hiperparámetros y calibración latente/compuesta se repite estrictamente dentro de cada entrenamiento.
