# Plan experimental y registro de ejecución

**SEM — 03-12-2026:** [modelo candidato y plan de validación](SEM_MODEL.md), [evidencia exclusivamente sintética](sem/SYNTHETIC_CHECK.json). Ajuste ordinal experimental de medición y SEM estructural compacto con cinco T0; no es WLSMV ni evaluación científica. Se comprueban integración EAP, simetría, congelación y separación T0/T1. El clip 0–100, las métricas y las fórmulas históricas de abajo describen el pipeline legado, no Q SEM. No se mezclan targets de calibraciones diferentes para atribuir ventaja predictiva.

**Desarrollo F1.20 — 01-12-2026:** [Ventana T1 y elegibilidad](F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md). El investigador selecciona explícitamente el01-12 como propuesta de trabajo los últimos30 días comunes, hastaR0si vigente o rupturaEsi terminó. PROV-005 se precisa y conservaProvisional para el protocolo global; reglas de calendario/extremos/episodios, copia/adaptaciónRAS/Q y comparabilidad deben formalizarse. Mismo30d no equivale a mismo horizonte/estimando. Describir por estado, precisión y desfase; medir comparabilidad con soporte, dentro del diseñoF1.18 y sin elegir ventana porMAE. Sensibilidad a otro periodo requiere respuestas realmente recogidas para él. Particionespersonas y calibracióntrain-only se mantienen.

**Desarrollo F1.18 — 01-12-2026:** [Protocolo de medida deQ](F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md). Comparaciones T0full/reduced comparten calibradorQporfold y población; calibración en cada innertrain y refitoutertrain. Evaluar proxy estimado, no Qverdadero observado. Reparametrización común restringida no aporta validación adicional por ajuste. Se ejecuta solo comprobación algebraica/gaussiana ficticia; quedan recuperaciónordinal/MonteCarlo y modelosreales por realizar.

**Actualización F1.19 — 25-11-2026:** [Protocolo de selección empírica](F1_19_ITEM_SELECTION_PROTOCOL.md) separa medir M, predecir P y construir Y. Propone selección T0 interna por grupos A/B, Ridge alpha10 fijo, full como candidato, test externo por componentes y Q común; si Q es aprendido, calibrarlo en cada innertrain. La rama reducida no usa derivados de preguntas eliminadas. K real/márgenes/congelación quedan pendientes. No se ejecuta selección, SEM o entrenamiento y no se exporta el clip0–100 legado automáticamente a QSEM.

**Vigencia 23-11-2026, posterior al acta y a las aclaraciones del investigador:** TIPI-SPA10 por persona, selección estadística de ítems con datos TFG, duración mínima3 meses y ruptura máxima12 meses; T0 anterior al inicio, una observación por par y estudio SEM para Q. RAS7 se mantiene como línea. Copias, ventanaT1 y modelo exacto siguen por concretar. [Consolidación y orden de trabajo](POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). El prototipo v0.1 es legado de ingeniería y no habilita recogida real.

Marco: objetivos y entregables del [anteproyecto presentado](PROJECT_SCOPE.md). XGBoost forma parte del entorno previsto y se incorporará en compatibilidad. Los cuatro baselines sintéticos no acreditan esa incorporación ni la evaluación real. Atracción y Hopfield deben evaluarse experimentalmente; matching bipartito cuando resulte apropiado.

## Preguntas

Principal: ¿hasta qué punto T0 personal, psicológico, valores, expectativas y estilo de vida estima calidad posterior? Secundaria: ¿combinar compatibilidad con atracción independiente mejora recomendaciones? Hopfield: ¿recupera candidatos competitivamente frente a ranking convencional?

El dataset histórico observa solo relaciones que llegaron a existir y sobrevivieron al menos un mes. No contiene resultados de todos los pares posibles ni de quienes nunca se conocieron. No generar parejas aleatorias y etiquetarlas como fracasos. Una asociación retrospectiva no demuestra causalidad ni pronóstico prospectivo en desconocidos.

| ID | Hipótesis / comparación | Métrica y diseño | Estado |
|---|---|---|---|
| EXP-001 | Dummy, Ridge, RF, Gradient Boosting y XGBoost; ElasticNet adicional si se justifica | MAE primaria, RMSE/R²/Pearson/Spearman secundarias; folds por componentes | Cuatro baselines sintéticos; XGBoost y evaluación real pendientes |
| EXP-002 | RAW frente RAW + PAIR | Mismos folds y modelos; diferencias pareadas de error | Implementado sintético |
| EXP-003 | Retirar personalidad, apego, valores, vida, proyecto vital, expectativas, preferencias | Quitar también todo derivado dependiente; siete ablaciones | Implementado sintético |
| EXP-004 | Error por edad/cohorte | Conteos, MAE y dispersión; sin conclusiones para grupos pequeños | Tablas descriptivas sintéticas |
| EXP-005 | Actuales frente finalizadas | Distribución Q, errores y sensibilidad si N suficiente | Tablas sintéticas; decisión T1 pendiente |
| EXP-006 | Error por duración | Solo análisis externo, nunca input | Tabla sintética |
| EXP-007 | Transfer learning CNN frente baseline de atractivo | MAE de ratings y evaluación por identidad/observador | Planificado, no ejecutado |
| EXP-008 | Compatibilidad / atracción / combinación | Relevancia bilateral independiente; NDCG@K, Recall@K cuando sea definible | Requiere protocolo y etiquetas |
| EXP-009 | Ranking directo / Hopfield / matching si corresponde | Ranking, latencia, cobertura; solver compara objetivo global por separado | Planificado |

## Configuración de verificación actual

Config `configs/baseline.json`, semilla 20260927, N=300, cinco folds. Hiperparámetros fijos de ingeniería: Ridge α=10; RF 100 árboles, profundidad 6, hoja 8; GB 80 árboles, profundidad 2, hoja 8, tasa .04. No hay optimización ni elección de mejor modelo. Todas las predicciones se acotan a [0,100] después de promediar A/B; reportar esta decisión en evaluación real.

RAW y RAW + PAIR con cuatro modelos generan 40 ajustes; siete ablaciones adicionales generan 140: **180 ajustes en total**. Aumentar A/B no añade relaciones independientes. Artefactos detallados locales: métricas por fold, OOF, hashes/semilla/versiones, particiones y linaje. Resumen en `experiments/synthetic_summary.md`.

MAE=media(abs(y−p)); RMSE=raíz(media((y−p)^2)); R² respecto a media observada del conjunto evaluado; Pearson lineal y Spearman por rangos. Correlación indefinida si observados o predichos constantes: null, no cero. OOF Dummy puede tener correlación al variar la media de train entre folds; no interpretarla como aprendizaje personal.

## Plan para datos reales

Congelar formularios, exclusiones, target, splits, conjunto de comparaciones y métrica primaria antes del análisis confirmatorio. Versionar dataset con hash en entorno privado. Auditar componentes antes de fijar folds; reportar N efectivo y componente mayor. Si ajustar hiperparámetros, usar validación interna por componentes; no seleccionar features en toda la muestra ni afinar con test final.

Estimar incertidumbre de diferencias de MAE mediante remuestreo de componentes, no filas correlacionadas; definir número de réplicas y nivel antes de la corrida real. No tratar folds como muestras independientes para tests simples. Reportar dispersión y tamaños por subgrupo; cualquier umbral mínimo de publicación debe acordarse y justificarse. No equilibrar supervivencia artificialmente sin distribución objetivo conocida.

Sensibilidad del target, ampliada en [F1.05](TARGET_AGGREGATION_COMPARISON.md), 26-10-2026: propuesta A si se acuerda satisfacción media, con H/G/mínimo como sensibilidad; H continúa en el prototipo. Fijar instrumento, casos completos, límites teóricos, ventanas y definición principal antes del análisis. Usar mismos inputs/particiones/presupuesto por variante y evaluar cada etiqueta con sus propios baselines. MAE o R² entre etiquetas no seleccionan cuál mide mejor calidad; concordancia de índices no es validación externa. No ejecutar o sobrescribir corridas históricas para esta preparación. El compuesto compromiso/confianza exige criterio externo y justificación, sin optimización circular de pesos.

Interpretabilidad: permutation importance fuera de train; SHAP/PDP solo si aportan explicación defendible. Correlación entre features, importancia inestable y N pequeño limitan interpretación. No confundir asociación predictiva con causalidad.

## Límite de ranking

Las etiquetas Q de parejas históricas no bastan para validar NDCG de desconocidos. No evaluar Hopfield contra rankings del propio predictor como si fueran ground truth de calidad: eso mide imitación. Diseñar evaluación independiente de aceptación/atracción mutua, que a su vez no equivale a calidad posterior. La fase visual debe separar fotografías y observadores entre particiones conforme al escenario de generalización.

## Aporte temporal de F1.06 — 02-11-2026

[Informe F1.06](TEMPORAL_PROTOCOL_PROPOSAL.md), [Notion](https://app.notion.com/p/40c512f7b512814085f2fde17bf2219e), amplía EXP-005/006: definir significado de ventana e instrumento antes de confirmar análisis; describir estado, duración, recuerdo, cobertura, omisiones y N independiente. Resultados por estado/desfase solo si viables, con incertidumbre y límites. Igual longitud no prueba mismo estimando, y person-disjoint no elimina contaminación retrospectiva. No seleccionar ventanas o cortes por menor error. Comparar ventanas requiere respuestas recogidas para cada una: no transformar un score global en uno de 30 días por renombrarlo. La eventual agrupación y los umbrales siguen pendientes; no hay nuevos experimentos, modelos o datos.

## Matriz y especificación de evaluación — 23-11-2026

[F1.11](RESEARCH_EXPERIMENT_MATRIX.md) enlaza EXP-001–009 con OBJ-01–06, datos/resultados, hipótesis propuestas, baselines y condiciones; no crea experimentos nuevos. [F1.09](VARIABLE_PAIR_FEATURE_AUDIT.md) permite reconciliar RAW/PAIR y ablaciones con las 199 columnas T0 candidatas y sus fuentes, sin dar por seleccionadas todas las preguntas. [F1.12](EVALUATION_AND_FREEZE_PLAN.md) desarrolla MAE/secundarias ya previstas, comparación pareada, presupuesto y remuestreo por componentes; K real, nivel/réplicas y decisiones restantes se conservan pendientes en el [checklist](ANALYSIS_FREEZE_CHECKLIST.json), con execution_ready=false.

[F1.13](BIAS_AND_GENERALIZATION_PLAN.md) prepara selección/supervivencia/recuerdo/cobertura, N e incertidumbre sin prometer análisis de subgrupos inviables. [F1.14](VISUAL_RANKING_HOPFIELD_QUESTIONS.md) delimita visual dirigido/medio, ranking, asignación y alternativas Hopfield con catálogo/relevancia independiente, sin elegir arquitectura, pesos o etiquetas. La anotación de un algoritmo genético requiere aclaración y no se añade automáticamente al plan.

Estas son entregas documentales y comprobaciones de ingeniería focalizadas con casos ficticios; no hay nuevos entrenamientos, resultados reales, generalización prospectiva o demostración de mejora. Las corridas históricas y contratos se conservan. Los cierres y congelación real siguen pendientes; [F1.16](ACTA_CONSOLIDATION_DRAFT.md)/[F1.17](F2_HANDOFF_DRAFT.md) permanecen preparatorios.


## Consecuencias del acta para EXP-001–009 — 23-11-2026

Antes de entrenar: definir medidaSEM y selección empírica de ítems. SelecciónT0 dentro de train/validación interna; desarrollo de etiquetaT1 con calibración y evaluación explícitas, no circular contraT0. RAW/PAIR y sieteablaciones siguen como comparaciones de representación, no validez causal. Captaciónestratificada, particiones y ponderación son operaciones distintas; componentes personales priman sobre equilibrar categorías. El comparador genético se prepara enF7.01 bajoDEC-043; objetivo/fitness/restricciones por concretar, sin crear unEXP-010 ni introducir un modelo ya desarrollado. R17–21difieren concreción de complementarios conservando objetivos/fases.

