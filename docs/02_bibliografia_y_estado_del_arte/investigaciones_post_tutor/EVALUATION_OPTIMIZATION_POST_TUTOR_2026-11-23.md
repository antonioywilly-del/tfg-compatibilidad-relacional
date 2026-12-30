# Muestreo, evaluación y optimización después de la revisión con el tutor

**23-11-2026. Investigación focalizada y propuesta operativa, sin ejecución de experimentos.** Se mantiene [el anteproyecto de 296 horas](../../01_gestion_y_alcance/PROJECT_SCOPE.md) y el plan de evaluación actual de R15. La dirección comunicada es estudiar muestreo estratificado y un algoritmo genético; los detalles de visual/Hopfield se posponen. Este informe concreta cómo desarrollar esas líneas sin convertirlas en nuevas tareas científicas obligatorias no definidas ni redistribuir horas por iniciativa propia.

Se incorporan las aclaraciones posteriores del investigador: **TIPI de diez ítems por persona**, selección estadística de ítems con los datos del TFG, **duración mínima de tres meses** y, para finalizadas, **máximo doce meses desde la ruptura**. Son instrucciones del investigador comunicadas al equipo; no se presentan como resultados de los artículos. La implementación/versionado pertenece a los documentos y tareas responsables. Estos criterios no resuelven por sí mismos instrumento de satisfacción, Q o ventanas de referencia que no se hayan especificado.

El [registro de fuentes](EVALUATION_OPTIMIZATION_POST_TUTOR_2026-11-23_SOURCES.json) identifica DOI/URL, autores, año, lectura efectuada, aporte, límites, prioridad y reutilización. Se consultan fuentes primarias/editoriales y documentación oficial. No se declara lectura íntegra donde solo se recuperó resumen o metadatos; tampoco se incorporan automáticamente nuevas fichas a Notion.

## 1. Cuatro problemas diferentes que conviene resolver por separado

| Problema | Unidad | Qué puede aportar estratificar | Qué no resuelve |
|---|---|---|---|
| Captación | Personas invitadas y relaciones elegibles que autorresponden bilateralmente | Vigilar cobertura y buscar grupos poco cubiertos mediante canales permitidos | Representatividad probabilística sin marco de muestreo/probabilidades conocidas; falta de respuesta del otro miembro |
| Construcción de folds | Componentes conexas de personas, no filas sueltas | Intentar equilibrar descriptores sin partir componentes | Falta de componentes independientes o un grafo casi completamente conectado |
| Análisis de subgrupos | Relaciones de grupos definidos previamente | Describir dónde hay soporte y cómo varía el error | Potencia, causalidad o equidad garantizadas por que las tablas estén equilibradas |
| Recuerdo retrospectivo | Autoinforme sobre un periodo anterior | Analizar desfase y estado si existe información suficiente | Reconstruir el T0 verdadero o eliminar recuerdo contaminado por el desenlace |

En una recogida voluntaria por canales accesibles, «estratificar» puede significar **planificar cobertura o cuotas**, distinto de un muestreo probabilístico estratificado. Deben describirse el mecanismo realmente usado y sus límites. Bethlehem distingue problemas de cobertura y autoselección en encuestas web y examina correcciones; no demuestra que una cuota o ponderación elimine todos los sesgos. La aplicación a la colaboración de ambos miembros es una inferencia de diseño del TFG. [Bethlehem, 2010](https://doi.org/10.1111/j.1751-5823.2010.00112.x).

Neyman es una referencia histórica candidata para profundizar en la diferencia entre estratificación probabilística y selección intencionada; aquí se verificaron únicamente sus metadatos editoriales, sin atribuir una lectura del argumento completo. Su lectura tiene menor urgencia que especificar la captación real. [Neyman, 1934](https://doi.org/10.1111/j.2397-2335.1934.tb04184.x).

## 2. Conservar person-disjoint mientras se desarrolla la estratificación

Se mantiene [F1.08](../../03_diseno_metodologico_y_datos/IDENTITY_AND_SPLIT_PROTOCOL.md) y [F1.12](../../07_arquitectura_y_experimentos/EVALUATION_AND_FREEZE_PLAN.md): persona como nodo, relación como arista y **componente conexa como grupo indivisible**. Si se incluyen A–B y B–C, ambas relaciones van juntas. Separar solo por pareja o por la persona que aparece en la columna A dejaría a B en entrenamiento y prueba. Es una consecuencia del grafo del proyecto, no una receta literal extraída de un artículo de ecología.

Roberts y colaboradores es una fuente ya incorporada para validación con dependencia; la elección concreta de componentes adapta ese principio al diseño diádico. En esta consulta se verifican autoría y procedencia institucional; el acceso editorial falló y no se declara nueva lectura íntegra. [Roberts et al., 2017](https://doi.org/10.1111/ecog.02881).

La documentación oficial de `StratifiedGroupKFold` preserva grupos sin solapamiento e intenta conservar proporciones **de clases**. También advierte de límites si hay pocos grupos grandes y de que estratificar clases no resuelve por sí mismo un problema estadístico. Por tanto, no se aplicará directamente a Q continuo ni se convertirán artificialmente sus valores en una clasificación para justificar el splitter. Si se estudia balance por descriptores, habrá que definir cómo asignar **componentes completas** y auditar el resultado; usar bins de resultado sería otra decisión explícita, no un default. [Documentación oficial](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html).

Propuesta mínima compatible con R15:

1. Definir población/canales y descriptores de cobertura antes de mirar rendimiento; justificar qué datos hacen falta y minimizar celdas identificables.
2. Aplicar criterios de elegibilidad y resolver identidades/episodios. Auditar relaciones, personas, componentes, tamaños y concentración del grafo analítico.
3. Conservar la separación por componentes y el mismo conjunto de folds entre modelos. El equilibrio deseable de estado/edad/cohorte nunca autoriza romper una componente.
4. Si un equilibrio no es viable, documentar el desequilibrio y soporte; no buscar otra semilla porque produzca mejores métricas. No fijar K real copiando cinco folds sintéticos.
5. Establecer previamente subgrupos, comparaciones y criterio de publicación/agregación por suficiencia y privacidad. No elegir umbrales de edad o recuerdo después de observar dónde gana un modelo.

Una estratificación de captación no obliga a que todos los folds reproduzcan exactamente las cuotas. Estado, edad de cada miembro, edad media y cohorte no son intercambiables: antes de estratificar relaciones debe definirse cuál describe la unidad diádica. La disponibilidad de ambos miembros puede sesgar la muestra hacia relaciones con colaboración posible, incluso cuando las cuotas observadas se cumplan.

## 3. Efectos de tres meses de duración y doce meses desde ruptura

La duración mínima y el máximo desde ruptura delimitan una población más concreta: relaciones que alcanzaron tres meses y, si terminaron, cuyo final se sitúa dentro del límite indicado. Se excluyen relaciones breves y finales más antiguos; **no se puede generalizar sus resultados a esos grupos por equilibrar edades o estados**. La elegibilidad de relaciones vigentes y finalizadas tendrá distinto vínculo con el tiempo: una vigente puede haber comenzado hace muchos años aunque no exista ruptura que supere doce meses.

No confundir duración del episodio, antigüedad desde el inicio, tiempo desde la ruptura y distancia entre la ventana T1 y la respuesta. Se necesitarán reglas verificables de referencia, precisión y discrepancias A/B; el máximo de doce meses no fija una ventana T1 ni autoriza convertir meses automáticamente en un número de días no comunicado. El [protocolo F1.06](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md) ya separa estos conceptos.

Los antecedentes no respaldan un corte óptimo universal:

- McFarland y Ross compararon evaluaciones iniciales y recuerdos dos meses después; los recuerdos se desplazaban hacia las impresiones posteriores. Aquí se leyó el resumen editorial. Justifica cautela sobre la reconstrucción del pasado incluso con desfase relativamente corto, sin cuantificar el sesgo del TFG. [1987](https://doi.org/10.1177/0146167287132008).
- Karney y Coombs analizaron recuerdos y observaciones longitudinales durante veinte años en esposas; no es una validación de este formulario o de una regla de doce meses. Se consultó el resumen, que además distingue patrones según etapa. [2000](https://doi.org/10.1177/01461672002610006).
- Zygar-Hoffmann y Schönbrodt compararon satisfacción momentánea, global y retrospectiva en dos estudios de parejas, con periodos de dos/cuatro semanas. La reconstrucción de molestia contribuyó al sesgo negativo observado y la satisfacción global concurrente moderaba el recuerdo. No todos los ítems mostraban el mismo patrón. Se revisaron resumen, método focal y resultados RQ2/RQ3. No demuestra cómo se recuerdan rasgos T0 de exparejas ni valida el límite elegido. [2020](https://doi.org/10.1525/collabra.278).

El trabajo defendible es explicitar el límite acordado, registrar el desfase suficiente para auditarlo, revisar comprensión/no recuerdo y analizar diferencias descriptivas por estado y desfase si hay soporte. **Filtrar por reciente puede reducir cierto tiempo de recuerdo y simultáneamente cambiar selección y cobertura**; no se afirma que elimine o reduzca en una magnitud conocida el sesgo real. No corregir respuestas con un factor inventado de memoria ni convertir estado/duración en entradas predictivas.

## 4. Selección estadística de ítems: dependencia que afecta al plan actual

La dirección comunicada requiere disponer de **respuestas a un pool de ítems identificados y versionados**, no únicamente puntuaciones agregadas `big_five_*`. TIPI diez por persona resuelve la longitud indicada; cualquier pool adicional y la finalidad de seleccionar deben documentarse antes de recoger. No se presupone que todos los constructos puedan reducirse a una pregunta por el menor p-valor.

La selección con datos debe aprenderse **dentro de cada entrenamiento pertinente**: outer train para construir el predictor y, cuando se elija procedimiento/umbral/hiperparámetros, solo sus divisiones internas. Outer test no participa en elegir ítems, pesos, normalización aprendida o criterios. Folds person-disjoint internos y externos conservan componentes. Elegir un conjunto una vez con toda la muestra y luego hacer CV del modelo usaría los resultados de prueba para diseñar sus entradas.

Se deben distinguir dos preguntas: si un subconjunto mejora predicción fuera de muestra y si constituye una medida psicométrica adecuada. Una selección predictiva correcta no valida una escala recortada; tampoco su «significación» demuestra estabilidad, validez de constructo o equivalencia con TIPI/BFI. Cambiar instrumentos, scoring o target requiere la trazabilidad correspondiente. Aquí se explicita esta dependencia sin ejecutar selección, añadir ítems al formulario o ampliar el objetivo del estudio. La cautela coincide con [F1.09](../../08_archivo_historico/dataset_legado/VARIABLE_PAIR_FEATURE_AUDIT.md) y F1.12; el plan actual de evaluación se conserva.

## 5. Situar el algoritmo genético en una tarea comprobable

Se mantiene la dirección de desarrollar un **comparador genético**. Antes de implementarlo conviene dejar explícito su objeto: obtener una asignación de parejas, ordenar candidatos o seleccionar/ajustar un predictor son problemas distintos y requieren fitness y datos diferentes. **Propuesta operativa para concretar la comparación:** si el interés es el emparejamiento global, usar el genético como solver heurístico de la misma asignación bajo restricciones que una referencia exacta, manteniendo congelado el predictor. Si el tutor pretendía selección de ítems/hiperparámetros, debe registrarse ese objeto y situarse dentro de train; no se sustituye una intención por otra sin documentarla.

Chu y Beasley presentan un genético para **asignación generalizada**, con capacidades, codificación, factibilidad y mejora local. Es un antecedente útil para justificar el diseño de una heurística y su benchmark, pero no se trata del mismo problema que formar parejas uno-a-uno. Se recuperó su resumen editorial indexado; el acceso directo editorial devolvió 403. OR-Library del autor ofrece instancias y valores de referencia del problema generalizado, que servirían para estudiar ingeniería de optimización, sin representar preferencias humanas. [Artículo, 1997](https://doi.org/10.1016/S0305-0548(96)00032-9), [recurso del autor](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/gapinfo.html).

| Tarea | Entrada y salida | Comparación pertinente |
|---|---|---|
| Regresión del Q relacional | T0 de una relación → Q predicho | Baselines y errores fuera de muestra del plan actual; no llamarla clasificación sin definir clases |
| Ranking por persona | Consulta y catálogo → lista ordenada | Ranking directo y referencia de relevancia independiente; posible Hopfield en su fase |
| Asignación global | Utilidades y restricciones → conjunto factible de pares | Genético frente a solver exacto adecuado y una heurística simple, sobre la misma instancia |
| Estabilidad bilateral | Preferencias de ambas partes → ausencia de pares bloqueantes según definición | Otra propiedad distinta de maximizar suma de utilidades; no asumir que un máximo peso es estable |

Kuhn/Jonker–Volgenant y Gale–Shapley ya están en la bibliografía: reutilizarlos, no duplicarlos. Para una bipartición genuina, SciPy documenta la asignación lineal óptima, rectangular y maximización. No se inventarán dos copias de una misma población para justificar bipartición. En un pool no bipartito puede estudiarse matching general; la documentación de NetworkX precisa suma de pesos, cardinalidad y advertencias de precisión numérica. El solver elegido depende de la formulación, no del nombre comercial del algoritmo. [SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linear_sum_assignment.html), [NetworkX](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.matching.max_weight_matching.html).

Para el benchmark propuesto se debe fijar: nodos/candidatos elegibles, pares permitidos, máximo una pareja por persona, posibilidad de quedar sin asignar, utilidad, cardinalidad si importa y restricciones. No imponer orientación/género como partición por comodidad. También debe aclararse si un 0–100 predicho es una utilidad operativa y qué representa dejar sin pareja: maximizar suma no define por sí solo la decisión humana.

Comparar **las mismas utilidades y restricciones** con: factibilidad/violaciones, valor objetivo, diferencia frente al óptimo o cota válida cuando exista, tiempo y variación entre semillas bajo presupuesto comparable. Si el óptimo es cero o puede ser negativo, una brecha absoluta evita ratios indefinidos; informar la fórmula escogida. El genético no puede mejorar un óptimo exacto del mismo problema; sí permite medir cuánto lo aproxima, a qué coste y cómo responde a restricciones adicionales justificadas. Un mejor fitness construido con Q predicho prueba optimización de ese objetivo, no mejor calidad real o aceptación de las personas.

Hopfield conserva su fase y no se implementa ahora. Si después recupera candidatos, compararlo con ranking/recuperación; si se diseña para asignación, necesitará formular la misma tarea y evaluar sus restricciones. No confundir una memoria Modern Hopfield con la red histórica de optimización de Hopfield–Tank ni comparar métricas de tareas distintas. Ese límite ya está trazado en [F1.14](../../07_arquitectura_y_experimentos/VISUAL_RANKING_HOPFIELD_QUESTIONS.md).

## 6. Secuencia viable dentro del marco de 296 horas

1. **Ahora:** propagar aclaraciones de instrumentos/ítems y filtros de población con procedencia; mantener R15. Precisar cobertura/estratos y objeto/fitness del genético. La investigación presente prepara estos pasos, sin asignar horas reales o fechas.
2. **Antes de recogida/evaluación:** identificar pool/copia y scoring; reconciliar tiempos/metadatos; resolver protocolo institucional y circuito de ambos informantes; comprobar formulario/importación y el alcance de piloto acordado. No recopilar participantes por completar estas notas.
3. **Con datos autorizados:** auditar elegibilidad, identidades, componentes, soporte y faltantes; congelar análisis/subgrupos. Ejecutar el núcleo tabular con selección interna cuando proceda y comparaciones pareadas sobre los mismos folds.
4. **En integración/matching:** formular una única tarea de asignación y añadir el comparador genético acotado con referencia óptima/heurística. Decidir población/tamaño de instancias y presupuesto antes del benchmark, evitando búsquedas extensas de variantes sin hipótesis.
5. **Después, en sus fases:** concretar visual/Hopfield a partir de datos y etiquetas realmente disponibles, con comparación de tarea equivalente. Conservar demo/memoria y el total de horas presentado; no crear una nueva campaña o arquitectura por esta investigación.

No se propone ampliar el presupuesto o sustituir los compromisos del anteproyecto. Prioridad de lectura adicional: **Bethlehem, Chu–Beasley y Zygar-Hoffmann/Schönbrodt** por las lagunas que cubren; documentación técnica para implementación; reutilizar Roberts, fuentes de memoria y matching ya presentes. Neyman queda como antecedente de menor urgencia. No hay entrenamiento, nueva recogida, selección de variables o adopción automática de hiperparámetros en esta entrega.
