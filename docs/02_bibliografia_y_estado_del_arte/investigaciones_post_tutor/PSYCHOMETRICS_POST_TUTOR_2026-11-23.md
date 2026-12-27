# Psicometría tras la revisión con el tutor

**23 de noviembre de 2026. Investigación focalizada para concretar las nuevas indicaciones.** Marco: [anteproyecto presentado](../../01_gestion_y_alcance/PROJECT_SCOPE.md), ambos miembros autorresponden, T0 reconstruido retrospectivamente y evaluación por personas disjuntas. Las instrucciones posteriores del investigador prevalecen sobre las candidaturas documentales anteriores; no se presenta el contenido del acta como una implementación ya terminada.

Este informe investiga tres asuntos: usar ecuaciones estructurales para obtener el resultado relacional; pasar a TIPI español; y seleccionar estadísticamente ítems de personalidad, apego y satisfacción con los datos del TFG. No añade constructos a calidad, no selecciona ahora un subconjunto de preguntas ni ajusta un modelo. El [registro de fuentes](PSYCHOMETRICS_POST_TUTOR_SOURCES_2026-11-23.json) distingue siete artículos candidatos nuevos, material técnico del autor y bibliografía ya existente, con lectura real y límites.

## 1. Qué dirección está aceptada y qué falta concretar

El encargo incorpora los textos del acta comunicados por el agente principal: R01 recomienda análisis estructural/ecuaciones estructurales para obtener un valor único; R02 indica mantener la propuesta actual de satisfacción; R03 pide pasar de BFI de 30 a «TIPI-SPA 20»; R04 y la nota adicional piden minimizar ítems, seleccionándolos estadísticamente dentro del estudio. El investigador ha aclarado que **TIPI 20 significa diez ítems por persona**, y que desea la selección con datos del TFG, en lugar de resolverla sustituyendo automáticamente por formas breves ya validadas.

| Dirección aceptada | Consecuencia para el trabajo | Especificación que todavía necesita el protocolo |
| --- | --- | --- |
| Investigar y desarrollar SEM para Q | Preparar un modelo de medida diádico y comprobar identificación/viabilidad | Qué representa el factor, indicadores, restricciones, estimador, calibración, puntuación y evaluación; no existe aún un SEM definido |
| Mantener la línea actual de satisfacción | La documentación anterior priorizaba RAS de siete ítems como punto de partida, con copia española por fijar | Distinguir el banco inicial y su scoring de la forma experimental reducida que resulte; el «mantener» no resuelve por sí solo todos sus detalles |
| TIPI de diez ítems por persona | Veinte respuestas por relación, con cinco dominios por cada miembro | Traducción/copia española exacta, encuadre T0, omisiones y conservación de datos a nivel de ítem |
| Selección estadística de ítems con datos del TFG | Preparar banco, criterio y evaluación antes de seleccionar | Qué significa «significativo», límites de contenido y longitud, particiones y tratamiento separado de predictores y resultado |

También se incorporan como contexto las decisiones explícitas de **duración mínima de tres meses** y **ruptura como máximo hace doce meses** para relaciones finalizadas. Acotan población y disponibilidad; no prueban validez del recuerdo ni equivalencia temporal entre relaciones vigentes y finalizadas. La ventana T1 concreta y su instrumento siguen necesitando especificación.

La antigua preferencia documental por BFI-2-S deja de ser la dirección operativa de personalidad tras la elección de TIPI. Conservar su historia sirve para explicar el cambio, no para deshacerlo. Tampoco se administrarán BFI-30 y TIPI conjuntamente por iniciativa de este informe: si «aplicar también a BFI» pretende comparar bancos, habría que explicitar ese trabajo y su carga.

## 2. SEM puede modelar una parte compartida, pero primero hay que definirla

### Tres usos distintos

| Uso | Qué trata de representar | Qué no resuelve automáticamente |
| --- | --- | --- |
| Modelo de medida individual con ítems | Satisfacción de A y satisfacción de B, conservando su identidad | Cómo se combinan en una prioridad bilateral |
| Common Fate Model, CFM | Un componente diádico común que se manifiesta en las respuestas de ambos | Que toda diferencia entre miembros sea un error irrelevante o que el factor sea «éxito» |
| APIM u otro modelo estructural diádico | Asociaciones entre características propias/de la pareja y resultados individuales dependientes | Una etiqueta única de calidad o relaciones causales en este diseño retrospectivo |

[Ledermann y Kenny (2012)](https://doi.org/10.1037/a0026624) es la referencia nueva más directa para estudiar CFM: desarrolla modelos para influencias compartidas y los distingue de APIM. La lectura recuperada cubre resumen, planteamiento y diagramas indexados del manuscrito del autor; no se declara revisado íntegramente. El [APIM ya documentado en el proyecto](../STATE_OF_THE_ART.md) conserva su función de reconocer dependencia y separar resultados individuales.

La inferencia para el TFG es que «una sola puntuación» debe empezar por una definición: satisfacción común, satisfacción media o una prioridad distinta. Un factor que explica covariación entre S_A y S_B captura una parte compartida. La satisfacción genuinamente específica de cada miembro puede quedar en su componente residual; llamarlo residual no demuestra que carezca de significado. No se añaden compromiso, confianza o duración como indicadores para conseguir más columnas: ese cambio ampliaría el constructo y necesita una decisión propia.

### Por qué dos totales no bastan para estimar libremente el factor

Considérese, **como derivación ilustrativa propia**, un modelo de covarianzas de un factor con dos puntuaciones continuas centradas:

\[
S_A=F+e_A,\qquad S_B=\lambda_B F+e_B.
\]

Se fija la carga de A en uno para dar escala a F. Si los errores no se correlacionan, se observan tres cantidades —dos varianzas y una covarianza—, pero se quieren estimar cuatro: \(\lambda_B\), varianza de F y las dos varianzas residuales. El factor aislado está subidentificado. Por ejemplo, estas dos soluciones reproducen exactamente varianzas 100/100 y covarianza 64:

| Solución ilustrativa | Carga B | Varianza F | Residual A | Residual B |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1 | 64 | 36 | 36 |
| 2 | 0,8 | 80 | 20 | 48,8 |

No son resultados de participantes. Muestran que la misma información observada admite distintas descomposiciones. Añadir más relaciones reduce incertidumbre muestral, pero no elimina una falta de identificación algebraica.

Imponer ambas cargas iguales a uno, manteniendo errores no correlacionados, deja tres parámetros de covarianzas para tres momentos: puede identificar ese modelo, si la solución es admisible. **Ese bloque aislado tiene cero grados de libertad**; reproducir perfectamente sus covarianzas no contrasta las restricciones impuestas. Introducir una covarianza residual libre vuelve a cambiar la identificación. El cómputo anterior no incluye medias, interceptos, umbrales de ítems ordinales o factores adicionales: sus condiciones deben analizarse en el modelo concreto. No se afirma que cualquier SEM con dos indicadores sea imposible; las restricciones o relaciones con otros factores pueden identificarlo. [Kenny, reglas de identificación](https://davidakenny.net/cm/identify_formal.htm).

Usar varios ítems por persona ofrece más información, pero no garantiza resolver un factor diádico de orden superior formado solo por dos factores individuales. Tampoco convertir cada ítem en indicador directo del factor común elimina por decreto método, redacción o dependencia de las respuestas de cada persona. Se debe dibujar el modelo y enumerar parámetros antes de programarlo.

### Una puntuación factorial tampoco es una etiqueta natural ni necesariamente distinta de A

La elección de método de puntuación y su determinación necesita evaluación. [Grice (2001)](https://doi.org/10.1037/1082-989X.6.4.430), consultado por su resumen original indexado, fundamenta revisar las puntuaciones factoriales antes de usarlas en análisis posteriores; no se atribuye a ese artículo una solución específica para parejas.

En el caso ilustrativo de cargas iguales, errores independientes de igual varianza y distribución normal, la esperanza condicional del factor es un múltiplo de la suma centrada de S_A y S_B. Por tanto, puede equivaler a una transformación lineal de su media con contracción. **Es una consecuencia de esas hipótesis, no una propiedad universal de SEM.** La nueva metodología no garantiza un target sustantivamente diferente o una mejor predicción por llamarlo latente.

Antes de sustituir Q operativo hay que acordar orientación, unidades, significado del cero, tratamiento de puntuaciones fuera de rango y regla reproducible. Un factor estandarizado no es por sí mismo 0–100 ni una probabilidad; no se transforma utilizando mínimo/máximo del test. La A documental y H operativa sirven para conservar trazabilidad y posibles referencias, sin revocar la nueva dirección SEM ni adoptarse aquí como su reemplazo. La superioridad de un target no se decide por cuál resulta más fácil de predecir.

## 3. TIPI: diez ítems por persona, sin confundir dominios con preguntas

La aclaración del investigador coincide con el [TIPI original de Gosling, Rentfrow y Swann (2003)](https://gosling.psy.utexas.edu/wp-content/uploads/2014/09/JRP-03-tipi.pdf): diez ítems, dos por dominio; cada ítem contiene dos descriptores. Se consultaron resumen, construcción de Study 2 y discusión de consistencia/contenido. Sus autores aceptan compromisos psicométricos por brevedad; no ofrecen garantía de equivalencia con instrumentos largos.

[Renau et al. (2013)](https://gosling.psy.utexas.edu/wp-content/uploads/2014/09/TIPI-SPA-CAT.pdf) proporciona versiones españolas y catalana, incluida la versión castellana revisada v2 del apéndice. Se revisaron resumen, método y material identificado en F1.02. Sus diez respuestas generan cinco puntuaciones, no un total de personalidad. Los resultados no validan instrucciones retrospectivas ni permiten mezclar traducciones; [Romero et al. (2012)](https://doi.org/10.1016/j.paid.2012.03.035) es otra adaptación española ya conocida por el proyecto.

Conservar diez ítems por persona reduce de 60 a 20 las respuestas bilaterales respecto de BFI-2-S30, **un ahorro aritmético de 40 respuestas**, no una duración medida. Si después se selecciona uno de los dos ítems de cada dominio, la forma resultante tendrá otra cobertura y dejará de ser TIPI íntegro. Tampoco contar cada adjetivo como una pregunta duplica la longitud administrada.

[Credé et al. (2012)](https://digitalcommons.unl.edu/managementfacpub/86/) compara medidas abreviadas en dos muestras y documenta pérdidas de validez especialmente con indicadores únicos. Se ha consultado el resumen depositado por los autores, no las tablas completas. Sirve para evaluar el coste de la reducción elegida; no para rechazarla de antemano ni imponer un número universal de ítems. En particular, maximizar alfa no basta para escoger los dos contenidos de un dominio amplio, ni un alfa no calculable para un ítem equivale a fiabilidad perfecta o nula.

## 4. «Significativo» debe convertirse en un objetivo de selección reproducible

La nueva instrucción permite seleccionar con datos propios; la condición metodológica es **definir qué se intenta conservar y evaluarlo fuera de la selección**. Hay tres problemas diferentes:

| Objetivo | Qué puede aportar una estadística de ítem | Qué sería una conclusión excesiva |
| --- | --- | --- |
| Medir un dominio de personalidad/apego o satisfacción | Cargas, información, cobertura, comportamiento de respuestas y relación ítem-total corregida | Que el menor p-valor identifica por sí solo el mejor contenido o una forma válida |
| Aproximar la puntuación del banco completo | Error y concordancia en personas reservadas, estabilidad del subconjunto | Que una correlación alta con un total que incluye el propio ítem demuestra validez externa |
| Predecir un resultado relacional definido | Aporte incremental fuera de muestra, con selección y ajuste internos | Que un predictor útil sigue midiendo íntegramente el constructo original o que su asociación es causal |

[Gonzalez (2021; publicación anticipada de 2020)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7858701/) compara selección psicométrica y procedimientos de ML, con ejemplo aplicado y comprobaciones de estabilidad. Se consultaron planteamiento, métodos de selección, procedimiento y discusión. Su distinción entre estimar el constructo y predecir un total es especialmente útil. No proporciona un umbral de ítems aplicable a los tres bloques del TFG ni evidencia romántica retrospectiva.

La propuesta de trabajo es fijar un criterio principal, restricciones de contenido y candidatos de longitud, sin inventar pesos numéricos en esta investigación. Comparar, por ejemplo, cobertura y error frente al número de preguntas permite expresar el compromiso. «Reducir al máximo» no obliga a aceptar una forma que ya no mide las dimensiones previstas. Deben conservarse las puntuaciones y respuestas originales para examinar qué se pierde, con trazabilidad de qué ítems pertenecen a cada dominio.

El banco tiene que existir **antes** de seleccionar. TIPI aporta diez preguntas por persona. Apego requiere concretar la copia y el referente a partir de la comparación existente; ansiedad y evitación no se convierten en un único rasgo por reducir. La línea RAS7 mantenida en satisfacción aporta un punto de partida de siete preguntas, pendiente de copia exacta. Esto no incorpora preguntas BFI adicionales ni fija por anticipado los subconjuntos finales.

### La reducción de satisfacción tiene evidencia directa, pero no valida cualquier selección

[Fülöp et al. (2022; online 2020)](https://link.springer.com/article/10.1007/s12144-020-00727-y) estudia RAS-1 con dos muestras transversales. Combina criterios de ítem y contenido; la comparación con RAS incorpora solapamiento entre ítem y total, y su estimación de fiabilidad depende de supuestos. Se consultaron medidas, análisis y limitaciones. Es una referencia pertinente para **diseñar** la selección propia, no una validación española o retrospectiva que pueda transferirse a ella.

[Niehuis et al. (2024; online 2022)](https://journals.sagepub.com/doi/10.1177/01461672221133693) ofrece un antecedente más próximo al diseño diádico: compara medidas de un ítem y varias preguntas, con una primera muestra de parejas seguida en tres ocasiones y otra encuesta transversal. El resumen informa resultados favorables para satisfacción, amor y compromiso, más débiles inicialmente para conflicto. Solo se ha leído resumen/metadatos; faltan ítems y análisis completos. No se añade por ello amor o compromiso al proyecto.

Ambos antecedentes impiden sostener que un ítem sea siempre inválido. Tampoco justifican elegir el de mayor asociación observada con Q en toda la muestra. Una forma experimental reducida puede resultar útil y seguirá necesitando describir validez de contenido, estabilidad, error y límites. No se denominará «escala validada» solo por obtener significación o buenos errores.

## 5. Selección y SEM sin fuga: qué debe ocurrir en cada partición

El principio de separación procede del marco vigente y de [Cawley y Talbot (2010)](https://www.jmlr.org/papers/v11/cawley10a.html), ya presente en el corpus. Su trabajo muestra el riesgo de ajustar repetidamente el criterio de selección y evaluar con él. La siguiente aplicación al TFG es una propuesta de procedimiento, no una ejecución:

1. **Antes de examinar resultados:** fijar población, banco de ítems, referente temporal, dimensiones, criterio de reducción, objetivo de medida y comparación principal. Auditar personas/componentes; dos miembros o varias relaciones de una misma persona no pueden repartirse como observaciones independientes.
2. **Partición externa por personas/componentes:** reservar relaciones para estimar generalización. No examinar sus asociaciones de ítems para escoger el subconjunto final, las cargas, los cortes o los hiperparámetros.
3. **Selección interna:** dentro del entrenamiento externo, usar validación interna compatible con esa dependencia para elegir ítems/longitud y ajustar transformaciones o modelos. Un p-valor calculado con toda la muestra antes del split ya utiliza información de evaluación. Ajustar multiplicidad no repara esa fuga.
4. **Aplicación reservada:** congelar el procedimiento aprendido y aplicarlo a las respuestas de evaluación. Reportar error, concordancia respecto a referencia fijada, cobertura y estabilidad del subconjunto entre particiones. La variabilidad de ítems elegidos es un resultado, no algo que se oculta eligiendo retrospectivamente la lista más favorable.
5. **Ajuste final posterior a evaluar:** si procede, construir la forma de trabajo con los datos autorizados para entrenamiento y etiquetarla como experimental. La evaluación externa realizada corresponde al procedimiento de selección, no necesariamente a una lista única que estuvo prefijada desde el inicio. Una validación independiente de esa lista definitiva es evidencia adicional, no se inventa como ya realizada.

### Especial cuidado cuando lo seleccionado es el resultado

Seleccionar personalidad o apego como X y reducir los ítems de satisfacción que definen Y no son operaciones intercambiables. Para satisfacción debe fijarse un objetivo de medida y una referencia antes de juzgar predictibilidad. El error de modelos con targets distintos no decide qué target mide mejor calidad. Si se usa recuperación de un total completo como criterio, informar el solapamiento y evaluar también contenido y evidencia externa disponible; no presentar recuperación del total como validación completa.

Para un **SEM que produzca etiquetas**, hay dos rutas metodológicas a concretar: calibración externa pertinente y congelada; o estimación de la medición dentro del entrenamiento de cada partición externa. En la segunda, el test aporta sus respuestas T1 solo para obtener su etiqueta mediante parámetros ya fijados; no sirve para reestimar cargas, interceptos, selección de indicadores o escalas. Usar T1 para medir el resultado reservado es legítimo; utilizarlo para decidir el procedimiento de medida antes de evaluar debe declararse como análisis global exploratorio o transductivo, no como referencia externa independiente.

Un ajuste SEM con todos los T1 del TFG puede ser un análisis psicométrico descriptivo global si se informa como tal. **No debe reutilizarse silenciosamente para producir el ground truth de una validación que se presenta completamente externa.** Tampoco se incorporan los T0 predictores al cálculo de la etiqueta de cada persona para después afirmar que esos mismos T0 la predicen: sería una circularidad adicional.

Los factores estimados por fold pueden diferir en signo, origen y escala. Comparar sus errores exige anclajes y una regla de puntuación/enlace definidos con entrenamiento o calibración externa; no basta concatenar scores estandarizados de cada fold y tratarlos como la misma regla Q. Si la solución cambia de estructura entre particiones o es inadmisible, se informa la inviabilidad; no se oculta usando un ajuste global favorable. Estos detalles deben formar parte de la especificación SEM, todavía inexistente.

## 6. Qué ahorro de formulario se puede conseguir realmente

| Ruta compatible con selección propia | Ventaja | Coste y evidencia que permite |
| --- | --- | --- |
| Administrar el banco acordado en la muestra TFG y evaluar la reducción mediante particiones | Permite comparar respuestas observadas de formas completa/reducida y estimar el procedimiento sin suponer ítems nunca recogidos | No ahorra a esos participantes las preguntas necesarias para seleccionar. Informa una forma reducida experimental útil para uso posterior; no equivale a haber administrado prospectivamente esa forma sola |
| Usar una primera parte para calibrar/seleccionar y congelar después la forma para una parte posterior | Puede reducir preguntas en la segunda parte | Debe planearse dentro de las 250–400 relaciones y el presupuesto, con menor muestra efectiva por etapa, personas disjuntas y versiones enlazables. No se impone una cohorte nueva o una campaña adicional |

El primer camino puede ser más sencillo de sostener como evaluación metodológica; el segundo sirve si el ahorro durante la propia recogida es una prioridad y la división resulta viable. **No se elige aquí una ruta ni se garantiza que alcance la precisión necesaria.** Seleccionar después de recoger solo una pregunta por dominio no permite estudiar qué ítem descartado habría sido mejor. Tampoco aplicar un formulario completo a los primeros participantes permite comparar automáticamente versiones posteriores sin resolver población, calendario y puntuación.

[Wolf et al. (2013)](https://doi.org/10.1177/0013164413495237), consultado por resumen, resultados y discusión indexados, muestra mediante simulación que necesidades de muestra dependen de cargas, estructura, efectos y faltantes. Sus números no son una garantía para este proyecto. El total de personas no convierte 250–400 relaciones en 500–800 díadas independientes; además los folds internos reducen los datos disponibles para calibrar. Reducir indicadores puede debilitar identificación/información, aunque ahorre preguntas. La viabilidad se valora sobre el modelo concreto y el N independiente, sin aplicar una regla universal de casos por parámetro.

La complejidad debe seguir cabiendo en las 296 horas presentadas. Elaborar una escala nueva, demostrar equivalencia retrospectiva y validar externamente un target latente son objetivos grandes; este TFG puede estudiar una reducción experimental y documentar sus límites sin afirmar esas validaciones completas. No se añade un seguimiento longitudinal para replicar los artículos nuevos.

## 7. Bibliografía prioritaria y reutilización sin duplicados

Se contrastaron el catálogo local de 42 referencias y las comparaciones F1.02/03/04. Los siete artículos siguientes no aparecen en esos archivos al corte de consulta; el agente principal comprobará la base viva antes de añadir fichas. No se han hecho escrituras en Notion ni cambiado estados personales de lectura.

| Prioridad | Referencia nueva | Función principal y lectura real |
| --- | --- | --- |
| Alta | Ledermann y Kenny, 2012, [CFM](https://doi.org/10.1037/a0026624) | Definir componente compartido frente a resultados individuales; resumen, planteamiento y diagramas indexados del autor |
| Alta | Gonzalez, 2021, [reducción psicométrica y ML](https://doi.org/10.1080/00273171.2020.1781585) | Definir objetivo y evaluación de la selección; texto completo focalizado, métodos/procedimiento/discusión |
| Alta | Credé et al., 2012, [costes de medidas Big Five muy breves](https://doi.org/10.1037/a0027403) | Interpretar la pérdida al seleccionar pocos ítems; resumen del depósito institucional de autores |
| Alta | Fülöp et al., 2022, [RAS-1](https://doi.org/10.1007/s12144-020-00727-y) | Diseñar reducción de satisfacción y sus límites; texto focalizado, medidas/análisis/limitaciones |
| Alta | Niehuis et al., 2024, [ítems únicos relacionales](https://doi.org/10.1177/01461672221133693) | Evidencia específica con parejas; resumen editorial y metadatos, sin lectura íntegra |
| Alta | Wolf et al., 2013, [muestra para SEM](https://doi.org/10.1177/0013164413495237) | Comprobar viabilidad según modelo; resumen y secciones indexadas de resultados/discusión |
| Media | Grice, 2001, [puntuaciones factoriales](https://doi.org/10.1037/1082-989X.6.4.430) | Determinación y evaluación de scores; resumen original indexado, texto íntegro no recuperado |

Se reutilizan, sin proponer duplicados: Gosling 2003, Renau 2013 y Romero 2012 de F1.02; la comparación española de Gallardo-Pujol 2022; ECR-12 de Guzmán-González 2020 en F1.03; la literatura RAS/CSI de F1.04; APIM N12 y Cawley–Talbot N28. La evidencia previa no se transforma en una nueva lectura íntegra. Las páginas oficiales de Kenny sobre [identificación](https://davidakenny.net/cm/identify_formal.htm) y [factor único](https://davidakenny.net/cm/1factor.htm) se usan como apoyo técnico del autor, distinguiéndolas de artículos revisados por pares.

## 8. Trabajo concreto que esta investigación permite preparar

Primero, fijar copias y banco a nivel de ítem, con dominio, dirección, rango, referente temporal y uso T0/T1. Las 225 columnas del inventario actual contienen puntuaciones resumidas, no las respuestas individuales necesarias para seleccionar preguntas: se requerirá un diseño versionado de recogida y scoring, sin tratarlas como 225 ítems disponibles.

Después, redactar una especificación breve de SEM: constructo diádico, dibujo de medida, parámetros/restricciones, identificación, supuestos, estimador, regla de puntuación y tratamiento de soluciones no admisibles. La dirección de usar SEM está aceptada; estas son condiciones para implementarla con significado, no una nueva consulta sobre si estudiarla.

Por último, concretar objetivo de selección, longitudes candidatas, restricciones de contenido y ruta de recogida/evaluación. El plan debe separar medición de satisfacción, construcción de Q y selección de predictores, con validación anidada por personas cuando la selección se aprende de los datos. No elegir formas por el error del test ni llamar validada a la reducción experimental. Esta investigación prepara esas decisiones e implementación, sin fingir haberlas ejecutado.
