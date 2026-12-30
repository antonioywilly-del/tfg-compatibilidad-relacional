# F1.14 — Preguntas de atracción visual, ranking y Modern Hopfield

**19-12-2026 · DEC-069.** B se plantea como estudio independiente de 40–80 adultos, con una foto propia por persona y atracción de 1 a 5. Se reutilizarán componentes de A. El [expediente](../05_etica_y_privacidad/ETHICS.md) propone una exposición aleatoria de cada imagen ajena autorizada, con omisión posible y sin vinculación personal con A. Quedan abiertas la arquitectura y la validación del ordenamiento.

**Vigencia 23-11-2026, posterior al acta y a las aclaraciones del investigador:** TIPI-SPA10 por persona, selección estadística de ítems con datos TFG, duración mínima3 meses y ruptura máxima12 meses; T0 anterior al inicio, una observación por par y estudio SEM para Q. RAS7 se mantiene como línea. Copias, ventanaT1 y modelo exacto siguen por concretar. [Consolidación y orden de trabajo](../08_archivo_historico/cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). El prototipo v0.1 es legado de ingeniería y no habilita recogida real.

**23 de noviembre de 2026. Delimitación documental de OBJ-05/06 y EXP-007–009.** [Tarea F1.14](https://app.notion.com/p/400512f7b512813eb196f51d348e3b61). El objetivo es dejar claro qué aportación se intentará comprobar y qué datos permitirían hacerlo. Las consultas, memorias y comparaciones de este informe son alternativas para sus fases; no seleccionan una CNN, arquitectura Hopfield, escala, pesos de fusión o un nuevo estudio.

## 1. El problema experimental que se quiere resolver

El estudio principal estimará un resultado relacional a partir de información anterior a la relación. La decisión del investigador del 23-11-2026 mantiene **autorrespuesta de ambos miembros** en ese estudio. Esto no proporciona por sí solo valoraciones visuales ni respuestas sobre todos los candidatos que esas personas podrían haber conocido.

El [anteproyecto presentado](../01_gestion_y_alcance/PROJECT_SCOPE.md) compromete un experimento visual complementario, la comparación con Modern Hopfield y matching bipartito cuando proceda. Sus resultados pueden ser negativos o depender de los datos disponibles: no hay una mejora asumida por incorporar imágenes o memoria asociativa. F1 delimita las preguntas; F6–F8 concretarán arquitectura, implementación y evaluación dentro del alcance y las 296 horas previstas.

La pregunta guía es: **¿aporta una señal visual o un mecanismo de recuperación/ordenación una ventaja verificable frente a ordenar directamente los mismos candidatos con las señales disponibles?** Hay que precisar el resultado observado que significa «ventaja». Mejorar interés bilateral, recuperar elementos de un banco y predecir satisfacción posterior son resultados distintos.

## 2. Cuatro resultados que deben conservar su significado

| Concepto | Qué se observa o estima | Unidad y momento | Lo que no demuestra por sí solo |
| --- | --- | --- | --- |
| Atractivo medio de una imagen | Valoración agregada de varios observadores sobre una imagen/persona | Imagen e identidades de los observadores, en un evento visual | A quién le gustará de forma particular ni calidad futura de una relación |
| Preferencia personal dirigida | Valoración o interés de A hacia B bajo una exposición concreta | A→B; puede diferir de B→A | Que B corresponda, acepte conocer a A o mantenga una relación satisfactoria |
| Interés bilateral | Ambas direcciones observadas de interés/aceptación, con su definición acordada | Par expuesto y momento de decisión; conservar cada dirección | Satisfacción posterior, formación efectiva de pareja o un Q bilateral observado |
| Calidad relacional operacional | Satisfacción individual S_A/S_B y regla Q que se acuerde para una relación histórica | Relación que llegó a existir y periodo T1 identificado | Resultado de pares desconocidos, preferencias dirigidas observadas o validez prospectiva del ranking |

Las etiquetas son inseparables de su contexto: una fotografía distinta puede cambiar la impresión; un contacto de plataforma no equivale a satisfacción; una puntuación simétrica de pareja no crea dos respuestas observadas. El atractivo medio estudiado por Lin et al. y las preferencias con historial de ImRec ilustran preguntas diferentes. La literatura recíproca fundamenta considerar a ambas partes, pero no determina una regla universal de combinación. [Lin et al., 2019](https://doi.org/10.24963/ijcai.2019/119); [Neve y McConville, 2020](https://doi.org/10.1145/3383313.3411476); [Palomares et al., 2021](https://doi.org/10.1016/j.inffus.2020.12.001).

Los papeles conceptuales se pueden resumir así:

```mermaid
flowchart TD
    T["Perfiles previos T0"] --> Q["Predicción del Q acordado"]
    I["Imágenes y señales disponibles"] --> V["Señal visual: media o dirigida"]
    Q --> R["Ordenación directa o combinación propuesta"]
    V --> R
    T --> H["Hopfield como alternativa de recuperación u ordenación"]
    I -. "si hay correspondencia y datos adecuados" .-> H
    R --> E["Comparación con referencia independiente"]
    H --> E
    R -. "si existe un problema global apropiado" .-> M["Asignación bajo restricciones"]
```

Las flechas describen opciones de trabajo. La salida Q predicha y una señal visual no crean la referencia independiente de E. Hopfield tampoco es un paso obligatorio entre el predictor y el ranking.

## 3. Datos disponibles y condiciones de cada experimento

| Conjunto o recurso | Qué puede permitir | Qué falta para responder la pregunta científica |
| --- | --- | --- |
| Relaciones históricas bilaterales previstas | Comparar predicción T0→Q en las relaciones observadas | Instrumentos, Q, ventanas, protocolo y recogida; el código sintético no los valida |
| Imágenes con valoraciones agregadas, si se identifican y pueden usarse | Evaluar predicción de atractivo medio en ese dominio | Procedencia, condiciones de uso y separación por identidad; no aportan automáticamente gustos individuales |
| Valoraciones dirigidas del experimento visual previsto | Estudiar A→B, B→A y, si están observadas, su relación bilateral | Protocolo, exposición, respuesta negativa explícita, faltantes y escenario de nuevas personas |
| Historial/calibración personal, si se prevé | Estudiar personalización con esa cantidad de información | Definir qué está disponible antes de cada consulta; pocos ejemplos no significa cero historial |
| Banco de candidatos con perfiles/imágenes utilizables | Comparar recuperación y ordenación sobre el mismo catálogo | Elegibilidad, cobertura, correspondencia de modalidades y referencia externa para candidatos |

Los acuerdos operativos previos de 20–40 participantes visuales y valoraciones 1–5 no son parámetros literales del PDF ni prueba de suficiencia. El número de ratings puede crecer al cruzar observadores e imágenes sin aumentar en la misma proporción las identidades independientes. La recogida visual conserva su protocolo y fase propios; F1.14 no añade ahora una campaña o seguimiento.

ImRec parte de historial de expresiones de preferencia y emplea una red siamesa y agregación recíproca. Es un antecedente de personalización, no una justificación para asumir que se podrán aprender gustos personales sin historial con el tamaño del TFG. Su evaluación de preferencias tampoco valida satisfacción relacional posterior. La consulta actual del PDF cubre resumen e introducción de sus primeras páginas; los límites más amplios están trazados en el [estado del arte](../02_bibliografia_y_estado_del_arte/STATE_OF_THE_ART.md).

## 4. Qué tendría que comprobar la parte visual

Se proponen tres preguntas, cuya viabilidad se resolverá antes de ejecutar EXP-007:

1. **Atractivo promedio:** ¿una representación CNN con transferencia predice valoraciones agregadas mejor que una referencia simple? Como baselines candidatos: media de entrenamiento y una representación preentrenada congelada con predictor sencillo. No hay una CNN elegida ni se presupone que ajustar capas mejore el resultado.
2. **Preferencia dirigida:** si se recogen ratings A→B y señales personales suficientes, ¿el modelo distingue gustos particulares además de popularidad del candidato? Comparar con atractivo medio y, cuando sean calculables sin usar el resultado de prueba, tendencias del evaluador/candidato. Una referencia por usuario requiere historial o calibración definidos.
3. **Reciprocidad:** cuando existan ambas respuestas, ¿se estima mejor el resultado bilateral que utilizando una sola dirección? Conservar los componentes y acordar la definición de interés positivo antes de convertir ratings en etiquetas. No llamar aceptación a una puntuación de atractivo sin que el protocolo pregunte aceptación.

El escenario de evaluación debe indicar si son nuevos el rostro, su fotografía, el observador o ambos, y si se admite calibración del nuevo observador. Fotografías o aumentos de la misma identidad no se reparten como sujetos independientes. Los datos de calibración, si existen, deben preceder y estar separados de los juicios que se evalúan. La comparación usa exposición, candidatos y disponibilidad de señales equivalentes.

Un catálogo visual sin historial puede permitir estudiar atractivo promedio o transferencia entre identidades. Si no permite demostrar personalización, se informa esa limitación; no se inventan gustos, negativos o historiales. Una foto actual tampoco se convierte en apariencia T0 de una relación pasada. Estas distinciones proceden de comparar [ImRec](https://doi.org/10.1145/3383313.3411476), [AaNet](https://doi.org/10.24963/ijcai.2019/119) y el [efecto de imagen estudiado por Todorov y Porter](https://doi.org/10.1177/0956797614532474).

## 5. Alternativas concretas para Modern Hopfield

Ramsauer et al. presentan memoria asociativa de estados continuos: una consulta puede recuperar un patrón o una combinación de patrones; sus capas pueden utilizar entradas, representaciones intermedias o prototipos aprendidos. La relación con atención ofrece una herramienta computacional, no comprensión de atracción humana ni garantía de una asignación óptima de parejas. Sus propiedades teóricas dependen de condiciones del modelo y no son un resultado de este TFG. [Ramsauer et al., 2021](https://arxiv.org/abs/2008.02217).

Las siguientes configuraciones son **posibles tareas**, sin orden de preferencia adoptado:

| Alternativa | Consulta posible | Memoria o banco posible | Salida que habría que definir | Referencia para comparar y dato necesario |
| --- | --- | --- | --- | --- |
| Recuperación por perfil previo | Perfil T0 de la persona y preferencias disponibles | Representaciones de candidatos o prototipos, con codificación fijada en entrenamiento | Elementos recuperados y puntuación/orden asociado; no asumir que el peso interno es Q | Similitud directa o vecinos sobre la misma representación; ranking directo por Q. Para utilidad humana, relevancia independiente de esos candidatos |
| Reordenación de una lista fija | Persona, contexto permitido y representaciones de pares candidatos | Patrones/prototipos ajustados con entrenamiento, más catálogo disponible según el escenario | Lista reordenada sobre el mismo conjunto, cobertura y coste | Ordenación directa con las mismas señales y presupuesto de ajuste; labels externas equivalentes |
| Recuperación visual o multimodal condicionada a datos | Perfil o representación de preferencias personales, si existe, y modalidades alineadas | Embeddings de imágenes/perfiles o prototipos; historial permitido definido | Recuperación/ordenación de candidatos; separar preferencia dirigida de resumen bilateral | Similitud visual, atractivo medio y fusión directa con las mismas entradas. Requiere correspondencia y juicios independientes |

En todas las alternativas hay que decidir cómo un estado recuperado o un vector de pesos se transforma en una lista de personas. **Un vector promedio no es una persona candidata** y un peso de atención no es una probabilidad calibrada de aceptación. La respuesta experimental será si esa transformación aporta valor o coste razonable, no si se puede insertar una capa.

### Memoria aprendida y catálogo de consulta

Se deben distinguir dos recursos:

- **Parámetros, proyecciones y prototipos aprendidos:** se ajustan solo con entrenamiento; ni etiquetas de prueba ni resultados de evaluación se usan para afinarlos.
- **Catálogo disponible al recomendar:** contiene perfiles/imágenes que el escenario permite consultar, posiblemente de candidatos nuevos. Si se carga como patrones durante inferencia, debe describirse como catálogo de consulta, no como datos de entrenamiento. Nunca incluye resultados de prueba ni permite reentrenar con ellos.

Una memoria formada únicamente por identidades de entrenamiento no puede devolver sin otro mecanismo a una identidad nueva que no está representada en ella. Por eso «memoria solo de entrenamiento» no basta para definir cómo se recomendarán candidatos nuevos. F1.14 deja esta cuestión explícita sin elegir una arquitectura: antes de evaluar habrá que fijar banco, consulta, ajuste permitido y personas reservadas. Las alternativas compartirán catálogo y señales para que no se atribuya a Hopfield una ventaja debida a acceder a más información.

## 6. Ranking individual y asignación global

| Tarea | Salida | Comparación apropiada | Límite de interpretación |
| --- | --- | --- | --- |
| Ranking para una persona | Lista ordenada; una persona puede aparecer en listas de otras | Orden directo por score, similitud y referencia simple/aleatoria sobre el mismo pool elegible | Ordenar bien una referencia externa no prueba calidad futura salvo que esa sea la referencia observada |
| Asignación de un grupo | Conjunto de emparejamientos bajo restricciones | Greedy y, si el problema es bipartito y el objetivo corresponde, solver de asignación de peso máximo | Optimalidad respecto de pesos predichos no equivale a parejas realmente satisfactorias |
| Estabilidad de una asignación | Ausencia de pares bloqueantes según preferencias definidas | Un procedimiento de estabilidad bajo sus supuestos | No es maximizar la suma de scores ni duración/estabilidad real de la relación |

No se crean dos copias artificiales de la misma población para justificar bipartición, ni se asignan posiciones por género por defecto. Habrá que definir elegibilidad, autorrelaciones prohibidas, exclusividad/capacidad y posibilidad de no asignar según el problema real. Las restricciones y la función objetivo deben ser iguales entre comparadores. [Kuhn, 1955](https://doi.org/10.1002/nav.3800020109); [Gale y Shapley, 1962](https://doi.org/10.1080/00029890.1962.11989827).

El acta disponible contiene una anotación sobre un **algoritmo genético**, cuya tarea no está suficientemente precisada. No se adopta como clasificador, asignador o competidor adicional. Si se aclara que busca una asignación, habrá que definir objetivo/restricciones y compararlo con métodos apropiados; si busca grupos o selección de variables, es otro problema. Solo se incorporaría tras precisar utilidad, coste y encaje en el alcance, sin crear por esta mención un EXP-010 o una arquitectura obligatoria.

## 7. Relevancia independiente y métricas que podrían ser interpretables

Antes de ejecutar EXP-008/009 se necesita identificar qué informa cada etiqueta:

| Referencia externa candidata | Qué permitiría evaluar | Condición y límite |
| --- | --- | --- |
| Valoración dirigida A→B reservada para prueba | Preferencia personal bajo la exposición definida | No usarla en historial, calibración o selección de esa misma consulta |
| Ambas decisiones observadas de interés/aceptación | Relevancia bilateral en ese contexto | Definición y tiempo de ambas direcciones; ausencia de una no se rellena como rechazo |
| Resultado relacional posterior de pares realmente observados | Calidad según la medida/ventana acordadas para esos pares | No está disponible para todo el catálogo de desconocidos; no lo genera el score |
| Patrón correcto en una recuperación construida para pruebas técnicas | Exactitud/coste de recuperación del mecanismo | Evidencia de ingeniería, sin validar recomendación romántica |

Una relación histórica con Q observado no ofrece automáticamente el Q de todos los candidatos alternativos para esa persona. **Par desconocido, no expuesto, no contestado y rechazo explícito son estados diferentes.** No generar parejas aleatorias y etiquetarlas como fracasos. Ordenar por Q predicho y evaluar contra ese mismo orden solo comprueba coherencia o imitación.

NDCG@K sería candidata si existe relevancia graduada independiente y un conjunto de candidatos evaluable. Recall@K exige definir positivos, catálogo y cobertura de juicios; no usar como denominador «todos los positivos» cuando se ignoran los pares no observados. La etiqueta binaria, sus cortes, K y manejo de empates siguen pendientes. El muestreo de candidatos puede alterar las comparaciones: mantener pools equivalentes e informar exclusiones, exposición, desconocidos y cobertura. Esto se apoya en la revisión del corpus de [Krichene y Rendle](https://doi.org/10.1145/3394486.3403226), sin atribuir al artículo una receta específica para el TFG.

Además del resultado sobre la referencia acordada, conviene comparar latencia, uso de memoria y fracción de candidatos realmente recuperables, con condiciones de medición documentadas. Un mejor coste es una aportación de ingeniería; no se transforma en evidencia de interés o calidad. Las métricas y presupuestos se concretarán en F1.12/F6–F8.

### Si faltan las etiquetas necesarias

Se puede comprobar que el código recupera patrones, respeta restricciones, produce rankings reproducibles y funciona con sintéticos. Puede mostrarse una demo de ordenación y explicarse su procedencia. No se podrá afirmar que la fusión o Hopfield mejora la recomendación humana. El plan registrará qué comparación científica queda no evaluable con esos datos, sin convertir proxies del propio modelo en resultados observados ni dar por validado el entregable por su interfaz.

## 8. Cuándo tendría sentido combinar modalidades

EXP-008 debe comparar compatibilidad estimada, señal visual y combinación **sobre las mismas consultas, candidatos y etiquetas** que corresponda. Un dataset de calidad histórica y otro de imágenes de personas distintas permiten dos estudios relacionados; no bastan para validar una predicción multimodal de calidad. Si se define un objetivo de ranking que combina prioridades distintas, deberá explicarse ese significado y evaluarse contra una referencia externa apropiada.

Normalizar Q a 0–1 y una valoración visual a 0–1 no iguala los constructos ni fija un peso. Los pesos de fusión no se seleccionan por el test y no se aprenden contra un índice creado con esos mismos pesos para declararlos correctos. Si no hay datos alineados y suficientes, la integración puede quedar como demostración técnica delimitada, mientras el análisis científico mantiene las modalidades separadas. La taxonomía multimodal de [Baltrušaitis et al.](https://doi.org/10.1109/TPAMI.2018.2798607) ayuda a formular esa alineación; no selecciona una fusión para el proyecto.

La A de satisfacción media sigue siendo propuesta documental y H sigue operativa en el prototipo. Las agregaciones recíprocas de preferencias y los pesos de fusión son decisiones diferentes de la fórmula Q. La anotación de SEM del acta tampoco constituye una etiqueta conjunta validada ni una decisión operativa. Véanse [F1.05](../06_modelos_y_variable_objetivo/TARGET_AGGREGATION_COMPARISON.md) y [F1.06](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md).

## 9. Preguntas que deben quedar resueltas antes de sus fases

| Pregunta concreta | Decisión/evidencia necesaria | Dónde se concretará |
| --- | --- | --- |
| ¿Qué representa el rating visual? | Atractivo medio, preferencia dirigida o decisión de interés; escala y contexto | DT08/Q12; protocolo y F6 |
| ¿Qué persona o imagen será nueva? | Separación por identidad/observador y calibración permitida | F1.12/F1.14 y F6 |
| ¿Qué referencia evaluará ranking y fusión? | Exposición, ambos sentidos, juicios desconocidos, pool y cobertura | Q12; F1.11/F1.12 y F7 |
| ¿Consulta, memoria y salida de Hopfield? | Una de las tareas alternativas o una variante justificada; transformación a candidatos | Q08/Q12; F8 |
| ¿Qué significa «mejor» frente a ranking directo? | Resultado externo, incertidumbre, cobertura y coste con iguales señales/candidatos | F1.12 y F8 |
| ¿Se cumplen las condiciones de asignación? | Grafo, preferencias, objetivo y restricciones legítimos; posibilidad de no asignar | Q12; F7 |
| ¿Qué quiere resolver el genético anotado? | Aclaración de tarea y presupuesto; comparación solo si procede | Acta pendiente de precisión; F1.14/F7–F8 |
| ¿Se pueden alinear modalidades y resultados? | Casos, tiempos y etiquetas comparables; permisos y procedencia | F1.11/F1.15 y F6–F7 |

No es necesario cerrar ahora detalles de arquitectura que corresponden a F6–F8. Sí es necesario conservar estas condiciones para no plantear una comparación imposible o circular.

## 10. Cobertura de la tarea y evidencia

Los tres criterios documentales quedan cubiertos: el apartado 2 distingue los cuatro conceptos; los apartados 5–6 definen consultas/memorias/salidas alternativas, baselines y objetivos de ranking/asignación; los apartados 3–4 y 7–9 especifican relevancia independiente, desconocidos, disponibilidad y límites. Las decisiones científicas permanecen abiertas. No se han entrenado modelos, recogido valoraciones o cambiado contratos en esta tarea.

Fuentes primarias del proyecto: [Ramsauer et al., 2021](https://arxiv.org/abs/2008.02217), [Palomares et al., 2021](https://doi.org/10.1016/j.inffus.2020.12.001) —con autoría corregida que incluye a James Neve—, [ImRec](https://doi.org/10.1145/3383313.3411476), [AaNet](https://doi.org/10.24963/ijcai.2019/119) y las referencias metodológicas indicadas en cada apartado. Se revisaron directamente resumen e introducción de los PDF locales de Ramsauer, ImRec y Palomares; para el resto se reutiliza el nivel de lectura documentado en [F1.10](../02_bibliografia_y_estado_del_arte/STATE_OF_THE_ART.md). No se atribuye una lectura íntegra nueva al corpus ni validación de estas tareas en el dominio romántico.
