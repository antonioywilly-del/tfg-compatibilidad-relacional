# Plan experimental y registro de ejecución

**Corte vigente:** 30-12-2026 (`DEC-049`–`DEC-077`, custodia consolidada `P1`–`P4` + `R1` e infraestructura `F4` sobre `v0.2-hm`). Marco de referencia: [PROJECT_SCOPE.md](../01_gestion_y_alcance/PROJECT_SCOPE.md). Todos los resultados ejecutados hasta hoy son de **ingeniería sintética** (`0` participantes reales; OAuth de solo lectura verificado en entorno `TEST`, **`PREPRODUCCION` OAuth y producción bloqueadas**).

---

## 1. Preguntas de investigación y límites poblacionales

1. **Compatibilidad tabular (`OBJ-01`–`OBJ-04`):** ¿hasta qué punto las características previas al inicio (T0, recordadas retrospectivamente) estiman la satisfacción global posterior de la pareja (T1, `DEC-067`)?
2. **Atracción visual y fusión (`OBJ-05`):** ¿cómo rinde una CNN por transferencia en el Estudio B independiente (`DEC-069`: 40–80 personas, 1 foto, escala 1–5, borrado al cierre) y qué aporta combinar compatibilidad y señal visual? *(Sujeto a revisión de alcance con tutor para feb/marzo 2027.)*
3. **Recomendación y Modern Hopfield (`OBJ-06`):** ¿cómo comparan ranking directo, matching bipartito y recuperación asociativa con Modern Hopfield evaluados sobre relevancia independiente? *(Sujeto a revisión de alcance con tutor.)*

**Límite poblacional vigente (`DEC-039`, `DEC-044`, `DEC-045`, `DEC-072`, `DEC-075`):** el Estudio A observa únicamente relaciones de **parejas heterosexuales (`H`/`M`)** en España de personas mayores de edad (18+ al inicio y al responder) que llegaron a formarse, duraron **al menos 3 meses de calendario** y, si finalizaron, terminaron hace **12 meses o menos**. No representa todos los pares posibles ni valida automáticamente predicción prospectiva en desconocidos.

**Jerarquía de objetivo $Q$ (`DEC-073`, confirmada en `PEND-06`, pendiente de ratificación formal con el tutor):** **`M05_025`** principal (`0,75 × media + 0,25 × mín` en escala `0–100`), **`M01`** (media 50/50) como *baseline*, y **`PLS-SEM`** (`DEC-055`) como alternativa exploratoria.

---

## 2. Matriz de experimentos (`EXP-001`–`EXP-009`)

| ID | Comparación / Objetivo | Métrica y diseño | Estado (30-12-2026) |
| --- | --- | --- | --- |
| `EXP-001` | Baselines supervisados sobre `v0.2-hm` (49 cols): `Dummy`, `Ridge`, `Random Forest`, `Gradient Boosting`, **`XGBoost`** + `PLS` exploratorio | MAE primaria (por relación y por componente); RMSE, $R^2$, Pearson y Spearman secundarias; 4 pliegues `person-disjoint` + reserva bloque 0 intacta + bootstrap por componentes | **Implementado y verificado en sintético (`f4_hm.py`, `cli_f4.py`, 9 pruebas)**; datos reales pendientes |
| `EXP-002` | Representación `RAW` frente a `RAW + PAIR` (derivados T0 de [hm_derived.py](../../src/tfg/features/hm_derived.py)) | Mismos folds y modelos; diferencias pareadas con remuestreo por componentes | Implementado en sintético legado `v0.1`; `matriz_hm.py` proyecta las 49 columnas de pareja; pendiente evaluación real |
| `EXP-003` | Ablaciones por 10 bloques T0 (`personalidad`, `apego`, `valores`, `proyecto_vital`, `intereses`, `expectativas`, `estilo_de_vida`, `contexto`, `preferencias`, `conflicto`) y selección de ítems (`F1.19`) | Retirar cada bloque y todos sus derivados dependientes vía `mx.linaje()`; selección estrictamente dentro de *train* | **Ablaciones por 10 bloques e importancia OOF implementadas en `f4_hm.py`**; selección anidada `F1.19` y datos reales pendientes |
| `EXP-004` | Sesgos y error por edad / generación | Conteos, MAE y dispersión por cohortes si $N$ lo permite | Pendiente (`F5`) |
| `EXP-005` | Relaciones vigentes frente a finalizadas (valoración global `DEC-067`) | Distribución de satisfacción, errores y sensibilidad al tiempo desde ruptura y desfase entre respuestas | Pendiente (`F5` + datos reales) |
| `EXP-006` | Error según duración observada (solo análisis externo, nunca entrada) | Análisis post-hoc de residuos frente a duración | Pendiente (`F5` + datos reales) |
| `EXP-007` | Experimento visual independiente (`Estudio B`, `DEC-069`): CNN con *transfer learning* (PyTorch/Torchvision) | MAE/correlación con splits disjuntos por persona fotografiada y observador | Pendiente (`F6`, candidato a recorte feb/marzo) |
| `EXP-008` | Integración multimodal y ranking (`compatibilidad`, `atracción`, combinación) | Relevancia bilateral independiente (NDCG@K, Recall@K); sin usar predicciones propias como *ground truth* | Pendiente (`F7`) |
| `EXP-009` | Ranking directo vs. **Modern Hopfield** vs. matching bipartito | Calidad de ranking, latencia y cobertura sobre el mismo catálogo y restricciones | Pendiente (`F7`/`F8`, Hopfield candidato a recorte feb/marzo) |

---

## 3. Verificaciones sintéticas completadas (solo ingeniería)

1. **Motor `F4` sobre contrato `v0.2-hm` (`src/tfg/compatibility/f4_hm.py`, `cli_f4.py`, `synthetic_hm.py`, 30-12-2026):** benchmark reproducible de `N=300` relaciones sintéticas (`240` desarrollo en 4 pliegues / `189` componentes conexas / `60` en bloque 0 de reserva excluida) comparando los 6 modelos (`dummy`, `ridge`, `random_forest`, `gradient_boosting`, `xgboost`, `pls` exploratorio) en paralelo sobre `M05_025` y `M01`, con paridad numérica verificada frente a `matriz_hm.ajustar`/`transformar`, bootstrap pareado por componentes conexas, 10 ablaciones por bloque T0 e importancia por permutación solo en validación (`tests/test_f4_hm.py`: **9/9 pruebas en verde**).
2. **Custodia persistente SQLite, OAuth `TEST`, copias cifradas y flujo `Forms → X (49 cols) / y` (`E1`–`E3`, `P1`–`P4`, 28–30 dic):** validado en ensayo operativo `P4` ([P4_ACTA_ACEPTACION_TECNICA.md](../04_formulario_y_custodia/P4_ACTA_ACEPTACION_TECNICA.md), [MATRIZ_TRAZABILIDAD_Y_VALIDACION.md](../04_formulario_y_custodia/MATRIZ_TRAZABILIDAD_Y_VALIDACION.md); **314 pruebas** + 15 subpruebas; total repositorio **323 pruebas recolectadas**).
3. **Sensibilidad T1 y AFC ordinal (`v043` + `target_candidates.py`, 20–28 dic):** comparación sintética de 20 variantes en 11 familias (`M00`–`M10`) con concordancia Spearman/Kendall $\tau_b$.
4. **Prototipo SEM ordinal (`src/tfg/sem/ordinal.py`, 03-12):** ajuste marginal ML aproximado y puntuación EAP verificados contra Monte Carlo y separación T0/T1 ([SYNTHETIC_CHECK.json](../06_modelos_y_variable_objetivo/estudio_sem_q/SYNTHETIC_CHECK.json)).
5. **Pipeline tabular sintético legado (`v0.1.1`, `configs/baseline.json`):** semilla `20260927`, `N=300`, 5 folds por componentes, 4 modelos × 9 variantes = 180 ajustes OOF. Aislado en [cli.py](../../src/tfg/cli.py) y auditable con `scripts/verify_run.py --output <dir>`. Resumen en `docs/08_archivo_historico/cortes_anteriores/synthetic_summary.md`.

---

## 4. Protocolo de congelación para datos reales

Antes de ejecutar análisis confirmatorios sobre participantes reales ([EVALUATION_AND_FREEZE_PLAN.md](EVALUATION_AND_FREEZE_PLAN.md), [ANALYSIS_FREEZE_CHECKLIST.json](ANALYSIS_FREEZE_CHECKLIST.json)):
- Congelar versión de Forms A v1.2, reglas de inclusión/incompletos, estimando principal de $Q$ (`M05_025`), comparadores, $K$ efectivo según componentes conexas y remuestreo por componentes.
- Prohibido elegir $Q$ o pesos por menor MAE/$R^2$ sobre `X`, tocar el bloque 0 de reserva durante desarrollo, imputar respuestas T1 o evaluar rankings contra el propio predictor como si fuera verdad externa.
- Todo preprocesado, selección de ítems (`F1.19`), ajuste de hiperparámetros y calibración latente/compuesta se repite estrictamente dentro de cada entrenamiento.
