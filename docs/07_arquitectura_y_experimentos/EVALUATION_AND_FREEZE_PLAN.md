# F1.12 — Evaluación, incertidumbre y congelación del análisis

**Vigencia 23-11-2026, posterior al acta y a las aclaraciones del investigador:** TIPI-SPA10 por persona, selección estadística de ítems con datos TFG, duración mínima3 meses y ruptura máxima12 meses; T0 anterior al inicio, una observación por par y estudio SEM para Q. RAS7 se mantiene como línea. Copias, ventanaT1 y modelo exacto siguen por concretar. [Consolidación y orden de trabajo](../08_archivo_historico/cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). El prototipo v0.1 es legado de ingeniería y no habilita recogida real.

**23-11-2026. Especificación documental condicionada al cierre metodológico y a la viabilidad real.** Desarrolla [EXPERIMENTS](EXPERIMENTS.md), [F1.07](../03_diseno_metodologico_y_datos/INCLUSION_AND_RECRUITMENT_PROPOSAL.md), [F1.08](../03_diseno_metodologico_y_datos/IDENTITY_AND_SPLIT_PROTOCOL.md), F1.09/F1.11, [F1.05](../06_modelos_y_variable_objetivo/TARGET_AGGREGATION_COMPARISON.md) y [F1.06](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md). No se ejecuta entrenamiento, se elige un target nuevo o se decide una arquitectura.

## 1. Qué se compara

El resultado principal será el que se acuerde antes de evaluar datos reales, obtenido de ambas satisfacciones válidas y temporalmente compatibles. A sigue como propuesta si se quiere nivel medio bilateral; H permanece operativa en v0.1. Ventanas e instrumento están abiertos. El acta propone estudiar ecuaciones estructurales, pero no especifica indicadores o procedimiento: no se genera Q mediante esa técnica por este documento.

Cada comparación tiene la misma población analítica, información disponible, particiones, preprocesamiento elegible y presupuesto declarado. RAW frente RAW+PAIR pregunta por el aporte del par; las ablaciones retiran un bloque y todo derivado que dependa de él. No comparar un modelo con más información T1 frente a otro T0 y atribuir la diferencia al algoritmo. El [informe F1.09](../08_archivo_historico/dataset_legado/VARIABLE_PAIR_FEATURE_AUDIT.md) audita la elegibilidad estructural/semántica; no prueba validez psicológica de los atributos.

## 2. Unidades y particiones

Relaciones, personas y componentes son unidades diferentes. Las predicciones se calculan por relación; la separación respeta componentes conexas de identidades. Las dos orientaciones A/B y registros conectados no se consideran muestras independientes adicionales.

1. Auditar y resolver identidad/duplicados antes de construir particiones. Si una identidad es incierta, no afirmar person-disjoint para ella.
2. Medir número/tamaño de componentes y su concentración. La configuración sintética de cinco folds no decide K real. Comprobar tamaño de train/test y viabilidad de la validación interna.
3. Congelar asignación/semilla/procedimiento y reutilizarlos en comparaciones pareadas. No romper una componente para equilibrar edades, estado o target.
4. Si se ajustan hiperparámetros, realizar búsqueda interna con personas separadas, exclusivamente en outer train; outer test no elige parámetros, variables, ventanas o escalas.
5. Las transformaciones, imputaciones, escalado, codificación, selección de variables y representación aprendida se ajustan dentro del entrenamiento pertinente. El intercambio de A/B se realiza después de dividir y solo en train; inferencia simétrica conserva el procedimiento acordado.

Una posible división final reservada se decidirá según tamaño/evaluabilidad; no se añade un holdout minúsculo por fórmula ni se reutiliza su resultado para corregir el modelo. Si el número de componentes no permite el diseño previsto, se informa y revisa antes de ejecutar; no usar filas independientes como solución aparente.

## 3. Métricas y escala

Se desarrolla la métrica prevista en EXP-001: **MAE primaria**, con RMSE, R², Pearson y Spearman secundarias. Debe ratificarse en la congelación; no se selecciona por resultados. Expresar errores en las unidades y rango del Q finalmente acordado; una escala de trabajo 0–100 no es una probabilidad de éxito.

| Métrica | Interpretación y límite |
| --- | --- |
| MAE | Error absoluto medio por relación; especificar si el resumen final pondera relaciones o componentes, pues no responden a la misma pregunta |
| RMSE | Penaliza más errores grandes; secundaria prevista |
| R² | Referido al conjunto evaluado y su variación; puede ser negativo o no definible si falta variación |
| Pearson/Spearman | Asociación lineal/monótona; correlación indefinida se informa como tal, no cero |
| Distribución de errores | N, dispersión y tamaños por estado/cohorte/desfase cuando sea defendible; no una promesa individual para cada pareja |

La receta técnica actual promedia predicciones A/B y acota a [0,100]. Ese comportamiento se mantiene en la corrida histórica; el protocolo real deberá registrar si lo conserva y aplicar la misma regla a los modelos comparados. No recalcular históricos para que parezcan haber usado otra decisión.

## 4. Presupuesto de comparación explícito

El plan existente contempla Dummy, Ridge, Random Forest, Gradient Boosting y XGBoost; este último sigue pendiente de implementación/evaluación real. No se afirma que estén entrenados sobre personas. ElasticNet solo sería adicional si se justifica y acuerda su coste.

Para una etiqueta y un outer split, cinco modelos por nueve configuraciones —RAW, RAW+PAIR y siete ablaciones— implicarían **45 ajustes de referencia**, si se ejecutaran todos sin búsqueda. Con K outer splits serían 45K; con los cuatro modelos sintéticos previos, 36K y 180 al usar sus cinco splits. Es un cálculo de planificación, no un compromiso de K real ni una corrida nueva.

Las búsquedas internas añaden su multiplicador por candidatos y inner splits. Declarar antes de la corrida: modelos/configuraciones elegidos, parámetros fijos o espacio/candidatos de búsqueda, criterio de selección, límites de cómputo y semillas. Dar un presupuesto comparable y justificar cualquier excepción; el test no decide qué modelos reciben más intentos. No se inventa ahora un tamaño de rejilla, número de réplicas o horas realizadas.

Las alternativas de Q multiplican el trabajo y cambian la etiqueta. A/G/H/mínimo son sensibilidades de significado diferente; no hay obligación de ejecutar todas sin decidir su interés. Mantener inputs/particiones comparables, informar baselines propios por etiqueta y no declarar que menor MAE entre targets elige la medida psicológica correcta. Cambiar ventana requiere respuestas realmente recogidas para esa ventana.

## 5. Incertidumbre que respeta la dependencia

Propuesta compatible con el plan existente: resumir diferencias pareadas de error sobre las mismas relaciones y estimar incertidumbre remuestreando **componentes completas**, con el mismo conjunto remuestreado para ambos modelos. No remuestrear filas correlacionadas como si fueran independientes, ni tratar cinco scores de fold como cinco observaciones para un test simple.

Antes de congelar deben fijarse estimando del resumen, nivel/tipo de intervalo, número de réplicas y procedimiento exacto. Un intervalo condicional sobre predicciones OOF ya calculadas no equivale a repetir toda la selección/entrenamiento; identificar qué variabilidad incorpora. Si hay pocas componentes, gran concentración o celdas sin soporte, declarar la limitación; bootstrap o validación cruzada no crean información independiente. No convertir una diferencia pequeña en superioridad estable por ser el mejor promedio.

## 6. Análisis principal, sensibilidad y exploración

| Nivel | Contenido previsto | Condición |
| --- | --- | --- |
| Principal, candidato confirmatorio | Modelos tabulares, RAW/PAIR y conjunto de comparaciones acordado | Dataset, etiqueta, población, particiones y procedimiento congelados antes del análisis |
| Sensibilidad | Agregación Q, estado, desfase, duración y alternativas justificadas disponibles | Reglas previas; no elegir a posteriori el corte favorable |
| Exploratorio | Nuevas selecciones/representaciones o propuestas del acta no especificadas | Declarar que generan hipótesis y requieren confirmación independiente |
| Visual/ranking/Hopfield | Preguntas complementarias de F1.14/EXP-007–009 | Etiquetas, candidatos y protocolo propios; Q histórico no valida automáticamente ranking de desconocidos |

El muestreo estratificado del acta necesita distinguir captación de evaluación. No se fija una cuota demográfica o umbral de publicación de subgrupo sin justificación/tamaño. Estado, duración, canal, versión y desfase son controles de interpretación, no atajos T0 del predictor. Permutation importance u otra interpretación se evaluará fuera de train; correlación entre variables y tamaño pequeño limitan las conclusiones.

## 7. Paquete de congelación y puertas de ejecución

La [lista estructurada](ANALYSIS_FREEZE_CHECKLIST.json) mantiene campos pendientes en null y `execution_ready=false`. Debe rellenarse con acuerdos y evidencias antes de una corrida real. Registrar:

- Población, inclusión/exclusiones, episodio, consentimiento y referencia temporal.
- Copia/clave/omisiones, transformación/normalización, Q y sensibilidad.
- Versiones de formulario/importación/esquema/features; datos autorizados y hash privado.
- Resolución de identidades, componentes, algoritmo/semilla y auditoría de cada split.
- Comparaciones, modelos, tuning interno, métricas, ponderación e incertidumbre.
- Protocolo de cambios, resultados/artifactos, entorno/semillas y revisión previa.

Una modificación posterior conserva versión, motivo, fecha, impacto y qué resultados se vuelven exploratorios o requieren repetición. No sobrescribir la congelación para aparentar que una decisión posterior era previa. No usar un archivo de muestra o un checklist completo como autorización institucional de recogida.

## 8. Cobertura de F1.12 y límites

Se especifican particiones/preprocesamiento y ajuste interno; métricas, presupuesto y esquema de incertidumbre coherente con dependencia; congelación/versionado y contingencias de muestra pequeña. Quedan valores científicos explícitos por cerrar, no sustituidos por defaults de ingeniería. La entrega documental no congela realmente el análisis, no ejecuta modelos y no permite concluir utilidad en desconocidos a partir de sintéticos.

Fuentes: [EXPERIMENTS](EXPERIMENTS.md), [estado del arte](../02_bibliografia_y_estado_del_arte/STATE_OF_THE_ART.md), [F1.05](../06_modelos_y_variable_objetivo/TARGET_AGGREGATION_COMPARISON.md), [F1.06](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md), Roberts et al. (2017), [validación con dependencia](https://doi.org/10.1111/ecog.02881), y documentación oficial de [errores de preprocesamiento/fugas](https://scikit-learn.org/stable/common_pitfalls.html) y [validación cruzada](https://scikit-learn.org/stable/modules/cross_validation.html). Las fórmulas de presupuesto y las puertas de ejecución son desarrollo del proyecto, no resultados empíricos.
