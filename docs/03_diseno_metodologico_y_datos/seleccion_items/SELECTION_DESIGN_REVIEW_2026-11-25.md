# F1.19 — Revisión del diseño de selección empírica de ítems

**25-11-2026. Protocolo estadístico propuesto, sin entrenamiento, selección de una lista final ni adopción de márgenes científicos.** Desarrolla DEC-036/038/040 y los documentos de [alcance](../../01_gestion_y_alcance/PROJECT_SCOPE.md), [evaluación](../../07_arquitectura_y_experimentos/EVALUATION_AND_FREEZE_PLAN.md) y [psicometría posterior al tutor](../../02_bibliografia_y_estado_del_arte/investigaciones_post_tutor/PSYCHOMETRICS_POST_TUTOR_2026-11-23.md). Los parámetros siguientes son una configuración recomendada para convertir el encargo en un procedimiento implementable; deben quedar congelados antes de usar datos reales. Se mantiene el presupuesto presentado de 296 horas.

## 1. Resultado de la revisión

La propuesta de **eliminación hacia atrás por grupos homólogos A/B, con MAE interna y modelo fijado**, es defendible para seleccionar entradas que predicen un Q de referencia. La búsqueda de máscaras ocurre dentro del entrenamiento externo; cada candidato se evalúa en las mismas divisiones internas, ajustando allí preprocesamiento, predictor y, si procede, medición SEM. El test externo evalúa el procedimiento completo, nunca elige la máscara.

Esa regla no basta para acortar una medida conservando su puntuación: la forma completa se reproduce a sí misma con error cero. Hace falta un tamaño/coste aceptable o una tolerancia fijados previamente para preferir una reducción. Sin ellos se entregarán curvas error–carga y estabilidad, no una falsa forma ganadora. Reducir satisfacción tampoco permite redefinir Q para que resulte más fácil de predecir.

El [JSON asociado](SELECTION_DESIGN_REVIEW_2026-11-25.json) recoge algoritmo, pérdidas, configuración propuesta, dependencias y contingencias. La ejecución y las conclusiones de equivalencia permanecen bloqueadas cuando no estén resueltas sus condiciones; ello no impide completar el diseño documental de F1.19.

## 2. Banco, unidades y tres preguntas distintas

La configuración de trabajo **condicional** TIPI10 + ECR12 + RAS7 suma **29 respuestas a ítems por persona y 58 por díada**: 22 T0 por persona, 44 por díada, y siete RAS T1 por persona, 14 por díada. No equivale al formulario completo: faltan preguntas propias, contexto, consentimiento y controles. No son 58 observaciones independientes. Versiones, claves y omisiones de cada copia deben verificarse en los informes de instrumentos antes de programar. La longitud TIPI10 está confirmada; el recuento no adopta automáticamente una copia ECR/RAS o una instrucción retrospectiva validada.

El estudio conserva ambos autoinformes, T0 anterior al inicio recordado, mínimo tres meses de relación, finalizadas hasta doce meses desde ruptura, 18+ al inicio/al responder y recogida en España. Los cortes tres/doce son elegibilidad; no definen ventana T1 ni eliminan recuerdo/selección. Aproximadamente 250–400 relaciones no se convierten en 500–800 unidades independientes: una persona puede aparecer en varias relaciones y conectar componentes.

| Ruta | Pregunta/criterio | Qué se mantiene separado |
|---|---|---|
| **M: reducir medida X o satisfacción** | ¿Qué error, contenido y estabilidad tiene cada longitud frente a una referencia completa fijada? | Recuperar un total que contiene los mismos ítems seleccionados tiene solapamiento parte–total; no es validación externa del constructo. |
| **P: seleccionar predictores T0 de Q** | ¿Qué máscara homóloga minimiza MAE interna y cómo predice fuera de selección? | Un ítem predictivo no se convierte por ello en el mejor indicador de personalidad/apego. RAS no es X. |
| **Y: construir/reducir Q** | ¿Qué modelo de medida representa el resultado bilateral y permite puntuar con significado común? | Pertenece a F1.18. No elegir indicadores, escala o Q porque den menor MAE de un predictor T0. |

Gonzalez distingue estimar una medida y predecir su puntuación, e ilustra reducción mediante IRT, test adaptativo, genético y árboles. Su ejemplo es un cuestionario unidimensional distinto del TFG: aporta diseño y límites, no una selección o umbral para TIPI/ECR/RAS. Aquí se revisaron resumen, método, resultados y limitaciones accesibles/indexados, sin ejecutar su código ni consultar suplementos. [Gonzalez, 2021; online 2020](https://doi.org/10.1080/00273171.2020.1781585), [texto del autor](https://pmc.ncbi.nlm.nih.gov/articles/PMC7858701/).

## 3. Particiones y disponibilidad de información

1. Resolver elegibilidad, identidad, duplicados y regla de par/episodio con las normas previas. Mantener una observación por par no ordenado.
2. Construir el grafo de personas y agrupar componentes conexas antes de dividir. Una componente nunca se rompe para equilibrar edades, target o número de filas. Las dos orientaciones A/B se generan después del split.
3. Fijar `K_outer_real` y `K_inner_real` **después de auditar viabilidad por número/tamaño de componentes y antes de comparar resultados**. Ambos quedan en null en esta entrega; no adoptar K porque funcionara en sintéticos. La semilla `20260927` es referencia reproducible propuesta, no criterio para buscar el resultado favorable. Cinco/tres folds se usan más abajo solo como ejemplo de ingeniería para calcular coste, no como configuración real recomendada.
4. Reutilizar exactamente los mismos folds, población evaluable y referencia Q entre full/reduced y los comparadores pertinentes. OOF significa predicción de casos que quedaron fuera de todos los ajustes de ese fold.
5. Las claves publicadas y límites teóricos fijados son transformaciones deterministas; se documentan. Medianas, escalado, selección, calibración aprendida y cualquier parámetro estadístico se ajustan solo en el entrenamiento correspondiente.

En M se pueden apilar A y B con peso 0,5 por persona dentro de cada relación, conservando su componente. En P se conserva una fila diádica y, si se usa aumento A/B, cada orientación pesa 0,5. No se cuentan ambas como relaciones nuevas. La misma persona en distintos episodios conserva identidad y referencia T0 propia del episodio; no se deduplica su perfil por una igualdad de respuestas.

Los faltantes se distinguen de un valor bajo. No imputar T1 para fabricar Q o un total completo. Para M, la referencia completa debe ser calculable según la regla de omisiones de la copia: comparar métodos en el mismo conjunto evaluable por constructo, sin ganar muestra al cambiar de máscara. Las imputaciones de entradas T0 para P, si se permiten, se ajustan en train; no equivalen al prorrateo de una escala.

## 4. Procedimiento P recomendado: una búsqueda interna acotada

### Representación y comparadores

Un grupo es el mismo ítem en `A` y `B`; la máscara selecciona ambos o ninguno. Hay **22 grupos T0 máximos**, no 58 candidatos. Proponer como restricción de contenido para la primera implementación conservar al menos un ítem de cada uno de los cinco dominios TIPI y de las dos dimensiones ECR, una vez cotejada la clave. Es un límite operativo de cobertura, no una afirmación de que un único ítem sea una medida suficiente. La reducción deja de ser el instrumento íntegro.

Comparadores sobre el mismo Q de referencia:

- **Full-items:** los 44 ítems T0 y el mismo contexto T0 admisible, con idéntico modelo/preprocesado. Es el comparador principal para aislar selección.
- **Selected-items:** la máscara escogida dentro de entrenamiento, con ese contexto y procedimiento idénticos.
- **Full-measures:** puntuaciones completas por clave de cinco dominios TIPI y dos dimensiones ECR por persona, con contexto fijo. Es referencia de representación, no evidencia de que haya idéntico número de características.
- **Dummy:** referencia sencilla del plan existente, sin selección ni información de prueba.

Para acotar F1.19, recomendar un selector nuevo con Ridge y `alpha=10`, tomando como referencia de ingeniería [models.py](../../../src/tfg/compatibility/models.py), no de baseline.json. Ese código legado no acepta por ello el nuevo banco de ítems: no se ejecuta ni se modifica aquí. No se añade búsqueda de modelos/alfas en esta primera comparación ni se afirma que el valor sea óptimo. Los modelos tabulares del proyecto conservan su evaluación en la fase correspondiente; añadirlos aquí no es requisito automático.

Las pair features se tratarán de manera consistente: **ningún derivado puede conservar información de ítems eliminados**. Para el primer ensayo del selector se recomienda desactivarlas y aislar ítems/contexto. RAW/PAIR continúa como comparación del proyecto posterior, donde se deberán retirar o recalcular scores/derivados usando solo lo seleccionado y reglas entrenadas. No dejar una puntuación completa oculta como vía de entrada de los ítems descartados.

### Búsqueda exacta que se propone implementar

Para cada outer train:

1. Crear sus inner folds por componentes. Preparar por inner fold una referencia `Q_ref` completa, con parámetros de medida aprendidos únicamente en inner train; usarla igual para todos los candidatos. La referencia no depende de la máscara X.
2. Evaluar la máscara completa por inner CV. En cada inner train ajustar su pipeline y predictor; puntuar inner validation con transformaciones/Q ya congeladas.
3. En cada paso, evaluar las máscaras que eliminan **un grupo homólogo permitido** de la máscara actual. Escoger la de menor MAE interna agregada por relación; empate numérico exacto, ID canónico del grupo. No comparar p-valores ni seleccionar por significación de coeficientes.
4. Continuar hasta el mínimo de cobertura o el máximo de pasos previamente definido, aunque un paso empeore: una subida aislada no decide una parada ad hoc. Guardar todo el camino.
5. Elegir entre la máscara completa y las del camino la MAE interna mínima. En empate exacto, menor número de ítems y después orden canónico. No usar una tolerancia de empate inventada, regla one-SE o margen de pérdida no justificados.
6. Con la máscara elegida, reajustar medida Q y pipeline/predictor en outer train completo; aplicar a outer test. El outer test solo aporta T1 para puntuar el resultado mediante el modelo fijado; no se reestiman cargas, normalización o selección.
7. Ajustar comparadores en el mismo outer train y registrar predicciones externas pareadas, máscara, cargas, versiones e incidencias. **Full puede ser la salida elegida; no existe obligación de encontrar reducción.**

El camino es adaptativo a los scores internos: ese es el optimizador. Su MAE mínima interna es optimista y no se publica como rendimiento independiente. No hace falta un tercer nivel con el modelo fijado y toda la búsqueda dentro de outer train. Si después se tunearan modelos/parámetros, máscaras y parámetros formarían parte de la búsqueda interna completa; nunca preseleccionar globalmente y luego fingir independencia de la CV. [Cawley y Talbot, 2010](https://www.jmlr.org/papers/v11/cawley10a.html).

**Cota de planificación, no corrida:** con 22 grupos y mínimo operativo de siete, hasta 15 eliminaciones; como techo, `22+21+…+8=225` máscaras candidatas más full por outer train. En el ejemplo de ingeniería de 5×3 folds, que no fija K real, serían hasta 3.390 fits internos Ridge antes de cachés/restricciones, más ajustes finales/comparadores. No son horas consumidas ni un permiso para multiplicar modelos. Q_ref puede cachearse por inner fold porque es independiente de la máscara, sin aprenderlo de inner validation.

## 5. Ruta M: reducción de medida sin el truco del error cero

Para cada dominio/constructo, fijar una puntuación completa de referencia, versión, dirección y rango común. La propuesta operativa es construir caminos de eliminación con los datos de entrenamiento y evaluar cada longitud en personas/componentes reservadas. Puede ajustarse un calibrador sencillo desde los ítems retenidos a esa referencia completa, aprendido en el entrenamiento correspondiente y aplicado idénticamente a A/B. El producto sería una **aproximación calibrada experimental**, no la puntuación original de una escala amputada.

La pérdida primaria propuesta es MAE respecto a la referencia normalizada por límites teóricos; añadir sesgo medio, RMSE, colas de error y estabilidad. Correlación, alfa o carga factorial alta por sí solos no acreditan concordancia o cobertura. Mostrar resultados separados para los cinco dominios y dos dimensiones; un promedio no debe ocultar deterioro de una de ellas.

**Full reconstruye su total con MAE cero por definición.** Por eso no se selecciona una longitud M con la misma regla de mínimo error incluyendo full. Opciones que deben fijarse antes de resultados: longitud/coste máximo; utilidad error–carga; o menor longitud cuya pérdida quede dentro de un límite sustantivamente tolerable. Si no existe uno acordado, entregar curvas por longitud y estabilidad, conservando full como referencia. No inventar un delta clínico o elegir un corte después de ver la curva.

RAS7 se analiza por esta ruta M si se desea abreviar satisfacción: la referencia sigue siendo el **mismo RAS completo**, con su copia/puntuación resueltas. Una comparación parte–total informa recuperación del total y debe declararse como tal. No equivale a validación externa de calidad relacional, invariancia entre estados o validez retrospectiva. Una longitud de un ítem, si se estudiara, sería experimental y no se forzará como solución por la frase «más significativo».

## 6. Acoplamiento con Q y F1.18: evitar dos circularidades

F1.19 no sustituye F1.18. Si Q_ref se construye mediante SEM, congelar constructo, indicadores completos, identificación, orientación, escala, puntuación y regla para soluciones inadmisibles. No incluir T0 en el cálculo de la etiqueta para luego afirmar que esos mismos T0 la predicen.

**Contaminación interna frecuente:** ajustar SEM con todo outer train y entregar sus scores a inner CV permite que T1 de inner validation intervenga en la medición usada para seleccionar X. Se evita volviendo a ajustar el modelo de medida completo en **cada inner train**, o usando una calibración externa pertinente ya congelada. No basta excluir outer test.

Para comparar full/reduced RAS, puntuar la misma referencia completa `Q_ref` para cada caso. Un posible `Q_red` usa solo los indicadores retenidos y calibración de entrenamiento; compararlo contra Q_ref evalúa recuperación/medida. No comparar `MAE(X→Q_ref)` con `MAE(X→Q_red)` y elegir el menor: cambian etiqueta, variación y dificultad. Todas las máscaras X de un fold reciben la misma Q_ref.

Los scores SEM estimados por fold pueden diferir en signo, origen y escala. F1.18 debe fijar anclajes y enlace compatibles con puntuación común, aprendidos en train/calibración externa. No concatenar factores estandarizados por fold como si fueran una Q idéntica. Si no existe comparabilidad o la solución es inadmisible, **no ejecutar el selector supervisado contra esa Q**; informar la incidencia y usar solo comparadores de medida previamente especificados. A/H/G/mínimo son antecedentes/comparadores, no una sustitución automática de la dirección SEM ni un concurso por menor MAE.

## 7. Inferencia, equivalencia y estabilidad

La selección P usa pérdida predictiva; no un filtro de p-valores. El resultado externo principal será la diferencia pareada `MAE_selected−MAE_full-items`, en la misma Q y población. Informar tamaños de relaciones/personas/componentes, distribución de diferencias y estabilidad del procedimiento. Las frecuencias de selección, número de ítems, similitud de máscaras y variación entre folds son diagnósticos; no convierten a los ítems frecuentes en una nueva lista con rendimiento heredado de la CV.

**No hay equivalencia por p>0,05.** Para una futura conclusión formal deben predefinirse objetivo, margen sustantivamente justificado, estimando, alfa y análisis antes de ver resultados. Si se quiere no perder más de `delta_Q` en MAE, la pregunta es de **no inferioridad**: límite superior unilateral por debajo de delta. Equivalencia bilateral exige intervalo completo dentro de `[-delta,+delta]`; podría no cumplirse si el reducido fuera claramente mejor. Para M, equivalencia de sesgo medio tampoco asegura buen acuerdo individual: hacen falta límites de error/dispersión apropiados. No se asignan aquí valores numéricos de delta. [Lakens, Scheel e Isager, 2018](https://doi.org/10.1177/2515245918770963).

No usar un t-test sobre cinco folds como si fueran réplicas independientes, ni bootstrap de filas/personas A/B desconectadas del grafo. La incertidumbre debe respetar componentes y pesos. El bootstrap pareado de componentes sobre OOF ya fijado es **condicional** a ajustes y máscaras, y no incorpora toda la selección/reentrenamiento ni garantiza por sí solo el nivel nominal de una prueba de equivalencia.

La recomendación para una prueba formal, si la muestra/componentes lo permiten sin perjudicar el núcleo del TFG, es reservar componentes para evaluar el procedimiento final fijado, con Q_ref/calibración y márgenes ya congelados. No se impone ahora porcentaje, una muestra nueva o una campaña adicional. Otra vía más costosa sería remuestrear componentes y rehacer el procedimiento completo con un método inferencial justificado; sus duplicaciones conservarían la identidad original de componente para impedir clones entre train/test. Si ninguna ruta es viable, entregar diferencias e intervalos exploratorios/condicionales con límites; no concluir equivalencia por falta de potencia.

## 8. Condiciones de ejecución y salidas

Antes de ejecutar: banco/copia/clave/omisiones/tiempos y licencias identificados; correspondencia de IDs homólogos y dominios; pool realmente recogido con autorización; Q_ref definido/comparable; componentes suficientes; configuración y criterios congelados. El dataset v0.1 contiene puntuaciones resumidas: **no contiene ya los 58 ítems** ni permite seleccionar preguntas retrospectivamente no administradas. La migración y trazabilidad se preparan por separado, sin modificar código científico con este informe.

Registrar por versión/fold: hashes privados, fuentes de ítems, roles T0/T1, población evaluable, grupos, camino y score interno, máscara elegida, hiperparámetros fijos, Q/calibración/escala, predicciones externas, pérdidas, omisiones, incidencias y coste computacional. No guardar respuestas reales o identidades en Git/Notion. La lista final se reajusta solo tras evaluar el procedimiento y se etiqueta experimental; una lista única seleccionada después no hereda una validación independiente que no se realizó.

Se completa aquí una especificación razonada, no se recopilan personas, ejecuta CV, entrena SEM o seleccionan ítems. Se recomienda permitir **ninguna reducción** si la evidencia o la cobertura no la sostienen, manteniendo el encargo de estudiarla empíricamente.
