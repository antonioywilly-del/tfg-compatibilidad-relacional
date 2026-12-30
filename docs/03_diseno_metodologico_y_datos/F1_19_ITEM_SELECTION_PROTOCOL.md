# F1.19 — TIPI y protocolo de selección empírica de ítems

**Guía explicativa — 07-12-2026:** [TIPI10, ECR12 y RAS7: tablas, componentes y cálculos](SCALES_AND_SCORING_GUIDE.md) reúne las claves documentadas y ejemplos ficticios comprobados; [versión en Notion](https://app.notion.com/p/42f512f7b512818da6acf09f23ba93e1). Conserva pendientes la copia RAS completa, instrucciones/omisiones y adaptación temporal. No cambia este protocolo ni representa selección o validación empírica.

**Dependencia documental desarrollada — 01-12-2026:** [F1.18: medida SEM / viabilidad](../08_archivo_historico/exploracion_sem_pls/F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md) especifica Q candidato, restricciones, ancla y calibración interna, con comprobación estructural ficticia. La entrega no ratifica target o scorer ordinal. La selección de ítems aquí descrita mantiene `execution_ready=false`; siguiente definición T1 en F1.20 y cierre de copias antes de implementar. El orden del cuerpo 25-11 es histórico.

**25-11-2026 · Entrega documental.** Se especifican la fuente de TIPI-SPA10, las candidatas de apego/satisfacción y un procedimiento evaluable de reducción. No hay selección realizada con personas, forma breve validada ni autorización de recogida. Se desarrolla el encargo de DEC-036/038/040, sin cerrar F1.18 o F1.20 y sin modificar el contrato científico v0.1. Marco: [anteproyecto](../01_gestion_y_alcance/PROJECT_SCOPE.md), [acta y aclaraciones](../08_archivo_historico/cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md).

## 1. Resultado y recomendación

La ruta más defendible es **recoger inicialmente los ítems de las formas completas que finalmente se aprueben, conservar sus respuestas y estudiar la reducción dentro del entrenamiento**. Sin respuestas a las preguntas descartadas no se puede contrastar la forma reducida con la referencia completa en los mismos participantes. El posible ahorro se refiere a una administración posterior; no reduce retrospectivamente la carga de la muestra de desarrollo. No se promete una segunda cohorte o recogida fuera de las 296 horas del anteproyecto.

El encargo de seleccionar con datos del TFG se mantiene, pero no obliga a encontrar una reducción útil. TIPI ya dedica solo dos ítems a cada uno de cinco dominios. Conservar uno puede permitir un predictor experimental, pero deja de producir la puntuación original de ese dominio. Por ello se conserva la forma completa como comparador y resultado admisible.

Hay que separar tres preguntas: **M**, conservar una medida psicológica; **P**, elegir preguntas T0 que predicen Q; **Y**, construir o reducir el propio Q. La bibliografía distingue objetivos de medición y predicción; la separación M/P/Y y el algoritmo concreto siguientes son una propuesta del TFG, no un protocolo impuesto por esos artículos. [Gonzalez, 2021, online 2020](https://doi.org/10.1080/00273171.2020.1781585).

## 2. TIPI-SPA10: copia y puntuación documentadas

Referencia: Renau et al. (2013), *Translation and validation of the Ten-Item-Personality Inventory into Spanish and Catalan*, Aloma31(2),85–97. Se identifica **TIPI-SPA v2, apéndice p.97**, sin mezclarlo con la traducción española de Romero et al. (2012), TIPI-CAT o la versión1. La [ficha institucional de la copia concreta](https://dau.url.edu/handle/20.500.14342/2035?show=full) declara CC BY-NC-SA4.0; el archivo y sus hashes quedan en el [anexo de fuente](seleccion_items/TIPI_SOURCE_SPEC_2026-11-25.md). La copia del repositorio institucional y la enlazada por Gosling coinciden en texto, aunque sus binarios difieren.

La numeración de administración es la del apéndice, no el orden por factores de una tabla del cuerpo. El instrumento contiene diez pares de descriptores, diez respuestas por persona. **No son veinte preguntas por persona**. La clave de trabajo nativa es1–7, inversión `8−x`; cada dominio es la media de dos ítems orientados:

| Dominio | Posiciones | Orientación y rango |
| --- | --- | --- |
| Extraversión | 1,6R | Media1–7; mayor extraversión |
| Afabilidad | 2R,7 | Media1–7; mayor afabilidad |
| Responsabilidad | 3,8R | Media1–7; mayor responsabilidad |
| Estabilidad emocional | 4R,9 | Media1–7; mayor estabilidad |
| Apertura | 5,10R | Media1–7; mayor apertura |

La página del [autor original](https://gosling.psy.utexas.edu/scales-weve-developed/ten-item-personality-measure-tipi/) aporta formato y puntuación. El apéndice español no imprime una tabla completa de anclajes españoles1–7: la redacción final de las siete etiquetas se debe cotejar/documentar antes de Forms; no se atribuye una traducción propia a Renau.

El contrato legado usa `big_five_n`, orientado a emocionalidad negativa, no estabilidad: `N=8−ES` en1–7; si se normaliza, `N01=1−(ES−1)/6`. Para el resto, `(score−1)/6` es una transformación determinista propuesta, no un percentil ni baremo. No sumar cinco dominios en una personalidad total ni interpretar valores altos como mejores personas.

**Omisiones, regla conservadora propuesta para este proyecto:** puntuar un dominio únicamente cuando sus dos respuestas sean válidas1–7; en otro caso, `null`. Conservar en origen privado la distinción no recuerdo/no respondo/error; no asignar cero, punto medio o respuesta de la pareja. Un entero fuera del rango es inválido. Esta regla no es un prorrateo validado por Renau. La exclusión de una relación y la imputación de una entrada T0 son decisiones analíticas separadas. Un imputador aprende solo dentro de train y no convierte una puntuación imputada en una medida observada válida.

**Comprobación ficticia:** respuestas en orden `[6,2,5,2,6,3,6,2,6,3]` producen E5.5,A6,C5.5,ES6,O5.5 y N2. En0–1: E.75,A.8333,C.75,N.1667,O.75. Si falta el6, E queda ausente; las otras cuatro escalas siguen calculables. No es un resultado de participantes.

Las instrucciones para recordar cómo se era antes de iniciar la relación son una adaptación temporal del TFG. Ninguna validación citada prueba por sí sola ese uso retrospectivo. Deben conservarse como versión propia vinculada a DEC-032. Tampoco seleccionar por alfa de Cronbach máximo: con dos ítems y cobertura amplia, alfa no decide la validez de TIPI. [Nota metodológica de Gosling](https://gosling.psy.utexas.edu/scales-weve-developed/ten-item-personality-measure-tipi/a-note-on-alpha-reliability-and-factor-structure-in-the-tipi/).

## 3. Apego, satisfacción y carga candidata

El [anexo de candidatas](seleccion_items/ATTACHMENT_SATISFACTION_POOL_2026-11-25.md) y su JSON conservan identidades, posiciones y grado de verificación. Identificar una candidata no equivale a adoptarla.

**Apego principal a estudiar:** Spanish ECR-12, selección de Guzmán-González et al. (2020), orden abreviado cotejado en2023. En ese orden, ansiedad={2,3,7,8,10,12}; evitación={1,4,5,6,9,11R}. Son dos medias de seis respuestas1–7; solo11 invierte con8−x. No usar esa clave para otro ECR-12, ECR-R o ECR-S. La evidencia es chilena y de apego romántico; no demuestra equivalencia en España ni recuerdo T0. Copia/instrucciones/omisiones/condiciones de uso permanecen pendientes de adopción. [Artículo2020](https://doi.org/10.1186/s41155-020-00145-w), [tabla2023](https://teps.cl/index.php/teps/article/download/592/404/2910).

**Alternativa identificada:** bloque ECR-RS general de nueve ítems, que mide otro referente y requiere copia española específica verificada. No se administra junto al ECR-12 por defecto ni se convierte el promedio de varios vínculos en nueve preguntas. [Página del autor](https://labs.psychology.illinois.edu/~rcfraley/measures/relstructures.htm).

**Satisfacción:** sigue la línea RAS7 española Molero/Bretaña. Hay un problema documental real: Molero2016 describe siete respuestas1–7 pero no publica un formulario íntegro cotejable; Moral2008, antecedente citado, ofrece copia marital1–5. Bretaña2019 declara cinco puntos y publica media española6.13, superior a cinco. No se resuelve la discrepancia inventando una clave o combinando versiones. Se mantienen siete posiciones candidatas con texto/orden/clave sin verificar; **no son todavía un banco RAS ejecutable**. La copia puertorriqueña1–5 con inversos4/7 queda separada y no rellena esos huecos. [Molero, manuscritoUNED](https://oai.e-spacio.uned.es/server/api/core/bitstreams/29258e75-3dbd-473c-91ab-8089a0b625ee/content), [Moral2008](https://reunido.uniovi.es/index.php/Rema/article/download/9778/9521/16162), [Bretaña2019](https://www.psicologia.unam.mx/documentos/pdf/actas_ip/2019/articulos-c/06-Attachment.pdf).

| Escenario psicométrico condicionado | Por persona | Por díada | Uso temporal |
| --- | ---: | ---: | --- |
| TIPI10 + ECR12 | 22 | 44 | T0 recordado; candidatas a X |
| RAS7 | 7 | 14 | T1; indicadores candidatos de Y, excluidos de X |
| Total de ese escenario | **29** | **58** | No incluye el resto de Forms |
| Alternativa TIPI10 + ECR-RS9 + RAS7 | 26 | 52 | Otro referente de apego; no adoptada |

Los29 no incluyen preguntas propias, controles, elegibilidad, privacidad o consentimiento. No se estiman minutos sin un piloto adecuado. Hay29 posiciones de instrumento y58 respuestas diádicas, no58 muestras independientes. La auditoría anterior de225 campos es de variables/derivados agregados; no contiene este banco de respuestas crudas.

## 4. Qué significará seleccionar un ítem

| Ruta | Referencia y criterio | Conclusión permitida |
| --- | --- | --- |
| M — conservar medida | Puntuación completa válida fijada; error de reconstrucción por longitud, cobertura de contenido y estabilidad | Aproximación experimental a la referencia; el solapamiento parte–total limita su validación |
| P — predecir Q | Mismo Q_ref bilateral para full y reduced; MAE interna selecciona, MAE externa evalúa | Utilidad predictiva del conjunto, no que cada ítem sea indicador psicológico superior |
| Y — reducir/construir Q | Modelo de medida, indicadores T1 y calibración definidos enF1.18 | Calidad de medición del resultado; no elegir el Q más fácil de predecir |

No escoger ítems por p-valor aislado, correlación global con Q o importancia calculada sobre todos los datos. Esos procedimientos pueden ignorar redundancia, dependencia y sesgo de selección. En M, la forma completa reconstruye su propio score con error cero: si no se fija una longitud/coste o tolerancia defendibles, se presentan curvas error–carga por longitud, sin proclamar una forma reducida ganadora. No se inventa aquí margen de equivalencia.

Para P se propone mantener al menos una pregunta por cada dominio de personalidad y cada dimensión de apego, usando el mismo subconjunto en A y B. Es una restricción de cobertura del experimento, **no un mínimo psicométrico validado**. Bajar de dos ítems TIPI o de seis ECR por dimensión impide reutilizar sin matices los nombres y propiedades de la forma completa: las proxies llevarán IDs nuevos. Una exploración sin cobertura deberá declararse distinta y congelarse antes de mirar resultados.

## 5. Procedimiento P: selección interna, evaluación externa

**Configuración propuesta, pendiente de congelación:** eliminación secuencial hacia atrás de grupos homólogos A/B. Predictor simple Ridge `alpha=10`, tomando el parámetro fijo del baseline existente como referencia, sin trasladar su contrato agregado al nuevo banco. Misma representación, imputación/escalado y presupuesto para full/reduced. El código actual no ejecuta esta selección y no se modifica por esta entrega.

1. Resolver identidades, pares/episodios y elegibilidad; separar **componentes conexas de personas**. Personas compartidas conectan relaciones, no pueden aparecer en ambos lados. Elegir K externo/interno según tamaños y viabilidad, antes de comparar resultados; los cinco folds sintéticos no fijan K real.
2. En cada train externo, generar folds internos separados por componentes. Compartirlos para todos los candidatos. El test externo queda reservado a evaluar, sin elegir máscara, K, semillas o límites.
3. Empezar con las 22 preguntas T0 del escenario ECR-12; cada grupo contiene las respuestas del mismo ítem A/B. Guardar la máscara completa.
4. Para la máscara actual, evaluar cada eliminación individual legal usando la misma validación interna. Cada ajuste aprende imputación, escalado y predictor solo con innertrain. Registrar MAE interna por relación, cobertura, ítems y coste. Escoger la eliminación con menor MAE; desempatar de forma determinista por IDs estables. Repetir hasta que ninguna eliminación respete cobertura.
5. Entre todas las máscaras del camino, **incluida la completa**, elegir la de menor MAE interna. En igualdad exacta, preferir menor número de preguntas y luego IDs. La longitud se elige dentro de train; no se fuerza una reducción.
6. Reajustar en todo el train externo la receta seleccionada y la completa; evaluar ambas en el test externo con el mismo Q_ref y la misma población evaluable. No corregir la máscara a partir de este resultado.
7. Repetir por folds, conservar predicciones OOF y frecuencias de selección. Una máscara distinta por fold es esperable. La estimación externa corresponde al **procedimiento que selecciona**, no a una única lista final ya validada.
8. Tras evaluar el procedimiento, una lista final puede ajustarse con todo el desarrollo siguiendo exactamente la receta congelada. Su validación como forma fija requiere una evaluación reservada que no haya intervenido; su existencia/tamaño dependerá de la viabilidad y no se promete nueva muestra.

Los errores internos optimizan la búsqueda y pueden ser optimistas. La separación externa responde a ese riesgo descrito por [Cawley y Talbot2010](https://www.jmlr.org/papers/v11/cawley10a.html). Con modelo y parámetros fijos no se añade otra búsqueda. Si se introduce tuning, parámetros y máscara se seleccionan conjuntamente dentro del nivel interno; no se tuneará globalmente antes del CV.

**Comparadores:** full de ítems frente a reduced de ítems es la comparación principal para aislar carga. Un baseline con scores completos es referencia secundaria y cambia representación; no atribuir toda diferencia a la reducción. El resto de bloques T0 se mantiene idéntico y se audita su linaje. La rama reducida nunca recibe scores completos ni derivados PAIR que necesiten preguntas descartadas. Si se elimina TIPI6, no se le suministra la extraversión completa calculada con1/6. Recomputar solo proxies autorizadas desde respuestas disponibles. No permitir un input que dependa de T1.

El aumento A/B ocurre después del split, solo en train, con peso total1 por relación. Se conserva inferencia simétrica y se define el tratamiento del rango junto a Q; el clip0–100 legado no se exporta automáticamente a un SEM sin escala acordada.

**Presupuesto:**22 grupos con mínimo teórico7 grupos de cobertura permiten, como máximo, `1 + (22+21+…+8) =226` máscaras evaluadas en el camino por desarrollo externo; el número real puede ser menor. Los ajustes multiplican por Kinner y Kouter, más refits. La calibración Q de un mismo fold se comparte entre máscaras. No se multiplican innecesariamente modelos/semillas ni se amplían horas por esta estimación.

## 6. Q aprendido: condición decisiva para evitar circularidad

Si F1.18 adopta un SEM u otro calibrador aprendido, **también debe ajustarse dentro de cada innertrain**. Ajustarlo primero en todo outertrain permitiría que los indicadores T1 de innervalidation influyeran en la etiqueta usada para seleccionar. Dentro de cada fold, el calibrador completo de referencia será común a todas las máscaras; no dependerá de qué T0 se conserva. Para outertest se refit con outertrain y se aplica su regla fuera de muestra.

F1.18 debe asegurar identificación, puntuación aplicable fuera de muestra, anclaje/orientación y métrica comparable entre folds. Sin ello, no se promedian errores de escalas latentes incompatibles y **no se ejecuta la selección P**. No se rellena este vacío usando T0 para fabricar Q ni se usa la media armónica histórica por defecto. La reducción de indicadores RAS pertenece a Y y necesita validación de medida separada: entrenar para predecir el total que incluye esos mismos ítems no demuestra validez independiente.

## 7. Evaluación, omisiones y decisiones después de datos

MAE primaria propuesta, RMSE/R²/asociación secundarias segúnF1.12; mismos casos y mismoQ para comparaciones pareadas. Describir longitud, errores por estado si hay soporte, cobertura, frecuencia/estabilidad por ítem y patrón de faltantes. Informar cuántas relaciones, personas y componentes son evaluables. No ganar muestra cambiando la disponibilidad de Y entre brazos ni imputar satisfacción para fabricar una etiqueta completa.

La incertidumbre debe respetar componentes; remuestrear predicciones OOF ya calculadas solo representa incertidumbre condicional a esos ajustes, no toda la variabilidad de reentrenamiento/selección. No interpretar folds como muestras independientes. Nivel, réplicas y estimando se congelarán conF1.12 antes de ejecutar. Ausencia de diferencia significativa no demuestra equivalencia. Un margen de equivalencia exigiría significado sustantivo y fijación previa; permanece `null`.

La adaptación temporal, dos indicadores TIPI y la dependencia A/B limitan la psicometría. No se promete CFA de cinco factores de dos indicadores identificada sin restricciones, ni se usa alfa como único filtro. Para satisfacción/SEM, el tamaño necesario depende del modelo, calidad de indicadores y faltantes; 250–400 relaciones no garantizan viabilidad por regla universal. [Wolf et al. (2013)](https://doi.org/10.1177/0013164413495237).

## 8. Versionado, custodia e impacto en ética

El banco documental distingue copia/fuente, idioma/población, posición original y de administración, dominio, inversión/rango, rolT0/T1, permisos y estado de verificación. Respuestas crudas, códigos y manifest de participantes serán privados; no se guardan en Git o Notion. Los archivos de este informe contienen metadatos y ejemplos ficticios.

Cada ejecución futura registrará versión/hash del banco, instrucciones temporales, puntuación/omisiones, target/calibrador, máscaras/grupos, modelos, folds/semilla, elegibilidad, ambiente/código y resultados. Los hashes de datasets y tokens de split permanecerán en custodia privada; el registro público solo enlazará evidencia agregada segura. Cambiar texto/orden/anclajes, selección oQ crea nueva versión; no sobrescribe una congelación anterior. Una forma seleccionada tendrá nombre **experimental TFG**, población/condiciones y límites; no TIPI/ECR/RAS validada por herencia.

Este diseño aporta al expediente UMA la carga inicial condicionada58, la autorrespuesta bilateral y la finalidad de conservar ítems para estudiar reducción. **No modifica los PDF/ZIP del24-11**, que son una instantánea histórica. El banco final, preguntas propias, duración real y consentimiento deben cotejarse con el tutor/IP antes de presentar; retirar preguntas después no convierte una versión no revisada en versión autorizada. La aprobación institucional y las garantías de Forms siguen pendientes.

## 9. Criterios de F1.19 y próximos pasos

| Criterio original | Evidencia entregada | Límite conservado |
| --- | --- | --- |
| TIPI copia/clave/dominios/omisiones; candidatas apego/RAS | Secciones 2–3; anexos primarios TIPI y pool con JSON | Adoptar copias/instrucciones/anclajes/omisiones sigue en cierre de instrumentos |
| Pool, medir/predecir/construirQ y carga explícita | Secciones3–4;29/58 y26/52; rolesT0/T1 | No es el total definitivo de Forms ni selección efectuada |
| Seleccióntrain/calibración, validación y versiónexperimental | Secciones5–8; protocolo estructurado y verificación ficticia | Requiere Q/F1.18, T1/F1.20, viabilidad y congelación antes de datos |

**Siguiente paso sustantivo: F1.18**, modelo de medidaQ; en paralelo cerrar copia RAS y referente/copia de apego. Después integrarT1/filtrosF1.20 y banco/privacidad enF2.01/F2.03, revisar expediente y comprobar/pilotar versión autorizada antes de recoger. F1.19 se completa como especificación documental, F1/F2 permanecen En progreso y el cierre de instrumentos permanece Pendiente tutor. No se inicia por inferencia ninguna tarea adicional.

## Recursos entregados

- [TIPI: copia, clave y evidencia](seleccion_items/TIPI_SOURCE_SPEC_2026-11-25.md).
- [Apego/satisfacción: versiones, IDs y fuentes](seleccion_items/ATTACHMENT_SATISFACTION_POOL_2026-11-25.md).
- [Revisión estadística ampliada](seleccion_items/SELECTION_DESIGN_REVIEW_2026-11-25.md).
- [Protocolo estructurado](seleccion_items/ITEM_SELECTION_PROTOCOL_2026-11-25.json), [banco de posiciones por rol](seleccion_items/CANDIDATE_ITEM_BANK_2026-11-25.json), evidencia de entrega (`F1_19_EVIDENCE_2026-11-25.json`, *histórico en Git `4753e25`*).

Estas referencias desarrollan la bibliografía existente de F1.02/03/04 y la ampliación del 23-11; no se declara una lectura íntegra de todas las obras por citarlas. Las discrepancias se conservan con procedencia, sin cambiar las 63 fichas de lectura existentes.

