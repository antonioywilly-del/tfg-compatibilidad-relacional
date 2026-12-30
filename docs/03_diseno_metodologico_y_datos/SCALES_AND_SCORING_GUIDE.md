# Guía de las escalas del cuestionario: TIPI10, ECR12 y RAS7

**29-12-2026 · DEC-074:** se revisan cinco enunciados de TIPI (A20, A21, A23, A25 y A28) para aproximar el vocabulario de la versión TIPI-SPA v2 y regularizar su grafía. La especificación v1.2 queda pendiente de verificación API y ratificación del tutor. No se alteran claves, puntuaciones ni RAS/ECR; el referente retrospectivo sigue constituyendo una adaptación.

**28-12-2026 · DEC-071 (`PILOT_S16` alineado con `PILOT_CSV_20261219.json`).** El investigador adopta como **principal** la redacción variada vigente de **Google Forms A** (en `RAS-7` combina presente/pasado, compara la *relación* en `ras7_03` y omite *«que tenías al empezar»* en `ras7_05`; en `TIPI-7` conserva `7. Comprensiva, calido/a.`, frente al texto literal «Comprensiva, amable.» de Renau et al., 2013; corrección opcional de la tilde pendiente si se edita el formulario).

**27-12-2026 · DEC-066, DEC-067 y DEC-070 (`F4.01`).** El scoring determinista de las tres escalas está implementado y verificado en [src/tfg/data/scoring.py](../../src/tfg/data/scoring.py) (sin imputación ni redondeo previo). Se utiliza **TIPI-SPA v2** (10 ítems, 1–7), **Spanish ECR-12** orden 2023 (12 ítems, 1–7, referente general a relaciones anteriores) y **RAS-7 de Moral (2008) adaptada** a toda la relación (7 ítems, 1–5, inversión única `6 − x` en ítems 4 y 7; ver [PILOT_S16_20261218.json](../04_formulario_y_custodia/esquemas_piloto/PILOT_S16_20261218.json)). **Pendiente antes de abrir recogida** ([PILOT_QA_20261219.md](../08_archivo_historico/custodia_y_piloto_previos/PILOT_QA_20261219.md)): fijar la regla definitiva de incompletos.

**Documento base · 7 de diciembre de 2026.** Guía para comprender qué mide cada escala, qué variables genera y cómo calcular sus puntuaciones. No sustituye el cierre del protocolo ni valida psicométricamente la adaptación retrospectiva.

[Versión en Notion](https://app.notion.com/p/42f512f7b512818da6acf09f23ba93e1) · [Comprobación de los ejemplos ficticios](seleccion_items/SCALES_GUIDE_CHECK_2026-12-07.json).

## 1. Qué se va a medir

La personalidad y el apego describen a cada participante. La satisfacción describe cómo esa persona valora la relación concreta que se estudia. Cada miembro responde sobre sí mismo; no contesta en nombre del otro.

| Escala | Qué mide | Ítems por persona | Resultado por persona | Periodo previsto en el TFG |
| --- | --- | ---: | --- | --- |
| TIPI10, copia TIPI-SPA v2 | Cinco grandes rasgos de personalidad | 10 | Cinco puntuaciones separadas | T0: cómo se era antes del inicio, recordado al responder |
| Spanish ECR-12, selección 2020 y orden 2023 | Ansiedad y evitación del apego romántico | 12 | Dos puntuaciones separadas | T0: referente previo por concretar en las instrucciones |
| RAS7 de Moral (2008) adaptada | Satisfacción general con la relación | 7 | Una puntuación individual | T1, relación completa |
| **Total de estos bloques** | Personalidad, apego y satisfacción | **29** | **Ocho puntuaciones** | T0 y T1 se conservan separados |

Por pareja son **58 respuestas a ítems y 16 puntuaciones individuales**, antes de cualquier modelo o agregación. No son 58 participantes ni la longitud total del formulario: faltan preguntas propias, consentimiento y controles.

Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. La aplicación a relaciones finalizadas y la comparabilidad entre estados quedan en revisión.

### Estado de la documentación

| Escala | Lo que ya está identificado | Lo que falta antes de congelar el formulario |
| --- | --- | --- |
| TIPI10 | Copia TIPI-SPA v2 de Renau et al. (2013), orden y clave | Instrucción retrospectiva, etiquetas españolas de las siete respuestas y regla de omisiones |
| ECR12 | Selección española de Guzmán-González et al. (2020), correspondencia y orden publicado en 2023 | Copia de administración, instrucciones/referente previo, condiciones de uso y omisiones |
| RAS7 | Moral (2008) adaptada, 1–5, invertir 4 y 7 al orientar | Revisión de comprensión, incompletos y comparabilidad entre estados |

**Cómo usar esta guía.** Aplicar la decisión específica de cada escala. Las variantes alternativas de RAS que siguen se conservan para comparar su puntuación.

## 2. Tres conceptos para entender los cálculos

| Concepto | Explicación sencilla | Ejemplo |
| --- | --- | --- |
| Ítem | Una pregunta o pareja de descriptores con una respuesta | `tipi_01` recibe un número |
| Dimensión o rasgo | La característica que se resume con varios ítems | Extraversión se calcula con dos ítems TIPI |
| Puntuación | El resultado numérico después de orientar y combinar respuestas | Una media de extraversión de 5,5 sobre el rango 1–7 |

**Invertir** significa cambiar el sentido numérico de un ítem. Una frase puede describir el extremo contrario del rasgo; al invertirla se consigue que las respuestas que se promedian apunten en la misma dirección.

La regla general es **respuesta invertida = mínimo + máximo − respuesta original**. En 1–7 se usa `8 − x`; en 1–5, `6 − x`.

| Respuesta original | Inversa si el rango es 1–7 | Inversa si el rango es 1–5 |
| ---: | ---: | ---: |
| 1 | 7 | 5 |
| 2 | 6 | 4 |
| 3 | 5 | 3 |
| 4 | 4 | 2 |
| 5 | 3 | 1 |
| 6 | 2 | No pertenece a este rango |
| 7 | 1 | No pertenece a este rango |

Se guarda siempre la respuesta original. La inversión se calcula en una copia para puntuar y se aplica **una sola vez**. La letra `R` en una fórmula indica un ítem ya invertido. No volver a restarlo de 8 o de 6.

## 3. TIPI10: personalidad

### 3.1. Qué versión se utiliza como referencia

La copia documentada es **TIPI-SPA v2**, apéndice de Renau, Oberst, Gosling, Rusiñol y Chamarro (2013), página impresa 97. Contiene diez pares de descriptores: cada par recibe una respuesta, no dos. Se respeta el orden del apéndice. [Fuente institucional](https://dau.url.edu/handle/20.500.14342/2035?show=full) y copia local en `MANUAL/Bibliografía/01. Principal/02. Diseño del dataset/Renau_2013_TIPI_SPA_CAT_DAU_licensed.pdf` (excluida de Git).

Las respuestas de trabajo son enteros **1–7**, de menor a mayor acuerdo con la descripción. La redacción definitiva de las siete etiquetas españolas debe documentarse; no se presenta una traducción nueva de anclajes como si fuera el original.

### 3.2. Ítems y correspondencia con los rasgos

La frase introductoria es «Me veo a mí mismo/a como a una persona…». La referencia temporal del TFG se añadirá como adaptación documentada.

| Variable sin sufijo | Ítem de TIPI-SPA v2 | Rasgo nativo | Orientación para ese rasgo |
| --- | --- | --- | --- |
| `tipi_01` | Extravertida, entusiasta. | Extraversión | Directa |
| `tipi_02` | Colérica, discutidora. | Afabilidad | Inversa: `8 − x2` |
| `tipi_03` | Fiable, auto-disciplinada. | Responsabilidad | Directa |
| `tipi_04` | Ansiosa, fácilmente alterable. | Estabilidad emocional | Inversa: `8 − x4` |
| `tipi_05` | Abierta a nuevas experiencias, polifacética. | Apertura a la experiencia | Directa |
| `tipi_06` | Reservada, callada. | Extraversión | Inversa: `8 − x6` |
| `tipi_07` | Comprensiva, amable. *(en Forms A, redacción principal `DEC-071`: «7. Comprensiva, calido/a.»)* | Afabilidad | Directa |
| `tipi_08` | Desorganizada, descuidada. | Responsabilidad | Inversa: `8 − x8` |
| `tipi_09` | Serena, emocionalmente estable. | Estabilidad emocional | Directa |
| `tipi_10` | Tradicional, poco imaginativa. | Apertura a la experiencia | Inversa: `8 − x10` |

Atribución de esta reproducción: Renau et al. (2013), *Translation and validation of the Ten-Item-Personality Inventory into Spanish and Catalan*, Aloma, 31(2), 85–97, bajo [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es). Se omite el guion bajo tipográfico previo al ítem 10 y se presenta la correspondencia en una tabla; se conserva el vocabulario de los ítems. La tilde de «mí» se regulariza en la frase introductoria.

### 3.3. Qué significa cada resultado y cómo calcularlo

`x1` significa la respuesta original a `tipi_01`, y así sucesivamente. Cada fórmula obtiene una **media de dos respuestas orientadas**, no una suma de toda la personalidad.

| Resultado | Contenido que resume | Fórmula en rango 1–7 | Variable del dataset |
| --- | --- | --- | --- |
| Extraversión | Tendencia a la interacción y expresión social | `(x1 + (8 − x6)) / 2` | `big_five_e` |
| Afabilidad | Disposición comprensiva y trato cooperativo | `((8 − x2) + x7) / 2` | `big_five_a` |
| Responsabilidad | Constancia, orden y autodisciplina | `(x3 + (8 − x8)) / 2` | `big_five_c` |
| Estabilidad emocional, `ES` | Calma y equilibrio emocional | `((8 − x4) + x9) / 2` | Resultado intermedio si se conserva N |
| Apertura | Interés por experiencias e ideas nuevas | `(x5 + (8 − x10)) / 2` | `big_five_o` |

**La dimensión emocional necesita una aclaración:** TIPI puntúa estabilidad emocional, mientras que la plantilla usa `big_five_n`, neuroticismo. Representan orientaciones opuestas de la misma dimensión. Se obtiene **`N = 8 − ES`**, equivalente a `(x4 + (8 − x9)) / 2`. Una N alta indica más emocionalidad negativa; una ES alta indica más estabilidad. No son dos rasgos independientes que deban añadirse juntos al modelo.

Todas las medias nativas quedan entre 1 y 7. Un valor mayor expresa más del rasgo nombrado, no una personalidad globalmente mejor. No se calcula un total TIPI sumando los cinco rasgos. [Clave del autor](https://gosling.psy.utexas.edu/scales-weve-developed/ten-item-personality-measure-tipi/).

### 3.4. Ejemplo completo con respuestas ficticias

| Ítem | Respuesta original | Respuesta orientada al rasgo nativo |
| --- | ---: | ---: |
| 1 | 6 | 6 |
| 2 | 2 | `8 − 2 = 6` |
| 3 | 5 | 5 |
| 4 | 2 | `8 − 2 = 6` |
| 5 | 6 | 6 |
| 6 | 3 | `8 − 3 = 5` |
| 7 | 6 | 6 |
| 8 | 2 | `8 − 2 = 6` |
| 9 | 6 | 6 |
| 10 | 3 | `8 − 3 = 5` |

| Variable final | Operación | Resultado |
| --- | --- | ---: |
| `big_five_e` | `(6 + 5) / 2` | 5,50 |
| `big_five_a` | `(6 + 6) / 2` | 6,00 |
| `big_five_c` | `(5 + 6) / 2` | 5,50 |
| `big_five_o` | `(6 + 5) / 2` | 5,50 |
| `big_five_n` | `8 − ((6 + 6) / 2)` | 2,00 |

La persona del ejemplo se describe hacia el extremo de mayor extraversión, afabilidad, responsabilidad y apertura, y con estabilidad emocional 6,00, equivalente a neuroticismo 2,00. No se asignan percentiles ni etiquetas clínicas a partir de estos números.

## 4. ECR12: apego

### 4.1. Qué mide y qué versión corresponde

Se documenta **Spanish ECR-12 de Guzmán-González et al. (2020), con el orden abreviado publicado en 2023**. No intercambiar esta clave con ECR-R, ECR-S, ECR-RS u otra selección de doce ítems. [Validación 2020](https://doi.org/10.1186/s41155-020-00145-w); [orden de 2023, tabla 1, p. 46](https://teps.cl/index.php/teps/article/download/592/404/2910).

| Dimensión | Explicación sencilla | Ítems del orden abreviado | Resultado |
| --- | --- | --- | --- |
| Ansiedad de apego | Preocupación por rechazo y disponibilidad afectiva | 2, 3, 7, 8, 10 y 12 | Media de seis respuestas |
| Evitación de apego | Incomodidad con la intimidad y la apertura emocional | 1, 4, 5, 6, 9 y 11 invertido | Media de seis respuestas orientadas |

La selección de 2020 contempla contenido de rechazo, aprobación y malestar ante indisponibilidad en ansiedad; intimidad y apertura personal en evitación. Son contenidos dentro de **dos dimensiones**, no cinco subescalas adicionales. La autosuficiencia excesiva no quedó representada en los ítems seleccionados de evitación; no equiparar esa puntuación con cualquier deseo de autonomía.

### 4.2. Componentes e ítems

La columna de contenido contiene **resúmenes explicativos propios**, no el texto que debe copiarse a Forms. Las correspondencias y la clave sí se refieren al orden específico identificado.

| Variable | Contenido resumido | Dimensión | Ítem del ECR de 36 posiciones | Inversión |
| --- | --- | --- | ---: | --- |
| `ecr12_01` | Cerrarse ante mayor intimidad | Evitación | 5 | No |
| `ecr12_02` | Temor a un interés afectivo desigual | Ansiedad | 6 | No |
| `ecr12_03` | Miedo a perder el vínculo | Ansiedad | 8 | No |
| `ecr12_04` | Dificultad para abrirse emocionalmente | Evitación | 9 | No |
| `ecr12_05` | Tensión ante intimidad emocional intensa | Evitación | 13 | No |
| `ecr12_06` | Evitar una conexión demasiado íntima | Evitación | 17 | No |
| `ecr12_07` | Buscar confirmación frecuente del amor | Ansiedad | 18 | No |
| `ecr12_08` | Exigir más expresión afectiva o compromiso | Ansiedad | 20 | No |
| `ecr12_09` | Preferir mantener distancia emocional | Evitación | 23 | No |
| `ecr12_10` | Enfadarse al no recibir interés | Ansiedad | 24 | No |
| `ecr12_11` | Compartir preocupaciones personales | Evitación | 27 | **Sí: `8 − x11`** |
| `ecr12_12` | Frustrarse por una atención insuficiente | Ansiedad | 30 | No |

### 4.3. Cómo calcular las dos puntuaciones

Las respuestas son de **1 a 7**. Con esta numeración solo se invierte el ítem 11.

1. Comprobar las doce respuestas y su rango.
2. Calcular `x11R = 8 − x11`.
3. Promediar los seis ítems de ansiedad.
4. Promediar los seis ítems de evitación, usando `x11R` en lugar de la respuesta original.

| Variable final | Fórmula | Rango e interpretación |
| --- | --- | --- |
| `apego_ansiedad` | `(x2 + x3 + x7 + x8 + x10 + x12) / 6` | 1–7; mayor resultado, mayor ansiedad de apego |
| `apego_evitacion` | `(x1 + x4 + x5 + x6 + x9 + (8 − x11)) / 6` | 1–7; mayor resultado, mayor evitación |

Se conservan ambas puntuaciones. **No se promedian entre sí para crear un total ECR12**, ni se convierten automáticamente en cuatro estilos. La evidencia chilena y sus valores de referencia no se trasladan como puntos de corte al uso retrospectivo del TFG en España.

### 4.4. Ejemplo completo con respuestas ficticias

| Ítem | Respuesta original | Dimensión | Valor utilizado |
| --- | ---: | --- | ---: |
| 1 | 2 | Evitación | 2 |
| 2 | 5 | Ansiedad | 5 |
| 3 | 4 | Ansiedad | 4 |
| 4 | 3 | Evitación | 3 |
| 5 | 2 | Evitación | 2 |
| 6 | 2 | Evitación | 2 |
| 7 | 5 | Ansiedad | 5 |
| 8 | 4 | Ansiedad | 4 |
| 9 | 3 | Evitación | 3 |
| 10 | 5 | Ansiedad | 5 |
| 11 | 6 | Evitación | `8 − 6 = 2` |
| 12 | 4 | Ansiedad | 4 |

| Resultado | Operación | Valor |
| --- | --- | ---: |
| Ansiedad | `(5 + 4 + 5 + 4 + 5 + 4) / 6` | **4,50** |
| Evitación | `(2 + 3 + 2 + 2 + 3 + 2) / 6` | **2,33** |

Estos números describen respuestas a dimensiones diferentes. No indican un diagnóstico ni permiten decir que la persona tiene un porcentaje concreto de apego inseguro. Tampoco una misma puntuación implica exactamente lo mismo en una aplicación contemporánea y en una reconstrucción retrospectiva.

## 5. RAS7: satisfacción con la relación

### 5.1. Qué representa

RAS es una medida de **satisfacción individual con la relación**. Sus siete contenidos se emplean para una valoración global; no generan siete factores independientes. No mide directamente duración, continuidad o una probabilidad de éxito.

Se adopta para S16 la RAS de Moral (México, 2008) adaptada. Las demás opciones se mantienen para documentar la comparación anterior a DEC-066.

### 5.2. Los siete contenidos de referencia

La tabla resume los contenidos originales de Moral (2008). Los **enunciados principales vigentes del piloto (`DEC-071`)** son los de Google Forms A, sincronizados en [PILOT_S16_20261218.json](../04_formulario_y_custodia/esquemas_piloto/PILOT_S16_20261218.json) y [PILOT_CSV_20261219.json](../04_formulario_y_custodia/esquemas_piloto/PILOT_CSV_20261219.json), manteniendo el orden de la [tabla 1, p. 6](https://dialnet.unirioja.es/descarga/articulo/2585639.pdf#page=6).

| Posición en ese antecedente | Contenido resumido | Sentido de una respuesta mayor |
| ---: | --- | --- |
| 1 | Necesidades atendidas por el cónyuge | Más favorable |
| 2 | Evaluación general del matrimonio | Más favorable |
| 3 | Valoración del cónyuge frente a otros | Más favorable |
| 4 | Deseo de no haberse casado | Menos favorable |
| 5 | Expectativas iniciales cumplidas | Más favorable |
| 6 | Amor hacia el cónyuge | Más favorable |
| 7 | Problemas en la relación marital | Menos favorable |

El antecedente tiene anclajes diferentes según la pregunta; no convertir todos en «totalmente en desacuerdo–totalmente de acuerdo» sin justificar una adaptación. El proyecto reserva las variables `ras7_01`–`ras7_07`, pero su nombre no confirma el enunciado, orden o rango.

### 5.3. Qué cálculo corresponde a cada rango

González-Rivera (2020) informa de una RAS de siete ítems con respuestas 1–5 e inversión de 4 y 7. Es una referencia de puntuación de esa variante, no una adopción para el TFG. [Método, p. 14](https://revistas.upb.edu.co/index.php/informespsicologicos/article/download/132/47).

| Configuración | Inversión | Puntuación suma | Puntuación media | Condición |
| --- | --- | --- | --- | --- |
| Variante documentada 1–5, orden con 4 y 7 negativos | `x4R = 6 − x4`; `x7R = 6 − x7` | Siete valores orientados: 7–35 | Suma dividida entre 7: 1–5 | Clave de esa variante, no trasladar a otro orden sin cotejo |
| Posible copia 1–7 | `8 − x` en los ítems que su clave confirme | Siete valores orientados: 7–49 | Suma dividida entre 7: 1–7 | Aritmética condicionada; clave y orden españoles completos pendientes |

**Receta operativa vigente (`DEC-066`/`DEC-067`/`DEC-071`, rango 1–5 e inversión de 4 y 7):**

`S = (x1 + x2 + x3 + (6 − x4) + x5 + x6 + (6 − x7)) / 7`

*(Si en el futuro se comparase con una copia alternativa en escala 1–7 del mismo orden, las inversiones usarían `8 − x` y el denominador seguiría siendo 7.)*

La media y la suma son dos formas aritméticamente equivalentes de expresar una misma receta completa. Conviene conservar ambas con nombre y rango explícitos; aquí la media facilita explicar el resultado. No se fija con ello el scorer definitivo ni una transformación del target.

### 5.4. Ejemplo didáctico en una RAS 1–5

Este ejemplo **solo enseña la receta 1–5 con 4 y 7 negativos**. No son respuestas reales ni la adopción de esa variante.

| Ítem | Respuesta original | Operación | Valor orientado |
| --- | ---: | --- | ---: |
| 1 | 4 | Mantener | 4 |
| 2 | 5 | Mantener | 5 |
| 3 | 4 | Mantener | 4 |
| 4 | 2 | `6 − 2` | 4 |
| 5 | 4 | Mantener | 4 |
| 6 | 5 | Mantener | 5 |
| 7 | 2 | `6 − 2` | 4 |

**Suma = 30; media = 30 / 7 = 4,29 en rango 1–5.** Las respuestas están orientadas hacia una valoración favorable. Este resultado no es un punto de corte clínico ni un porcentaje de probabilidad de mantener la relación.

Para cada miembro se conservaría una puntuación distinta: `satisfaccion_ras_H` y `satisfaccion_ras_M`. Sus valores no se combinan aquí en una media, mínimo, media armónica o factor común. La definición de **Q bilateral** sigue siendo una decisión separada del cálculo individual RAS.

## 6. Cómo guardar los resultados en el dataset H/M

Los nombres sin sufijo de esta guía se repiten con `_H` y `_M` en la plantilla distinguible: por ejemplo, `tipi_01_H`, `ecr12_11_M` y `ras7_03_H`. Se conserva una fila por relación, con identidad personal estable y dependencia entre observaciones cuando una persona participa en varias relaciones.

| Nivel | Columnas del proyecto | Qué se conserva |
| --- | --- | --- |
| Ítems TIPI | `tipi_01`–`tipi_10`, con sufijo | Diez respuestas originales por persona |
| Puntuaciones TIPI | `big_five_e`, `big_five_a`, `big_five_c`, `big_five_n`, `big_five_o`, con sufijo | Cinco rasgos; N expresa neuroticismo |
| Ítems ECR | `ecr12_01`–`ecr12_12`, con sufijo | Doce respuestas originales por persona |
| Puntuaciones ECR | `apego_ansiedad`, `apego_evitacion`, con sufijo | Dos medias; no un total global |
| Ítems RAS | `ras7_01`–`ras7_07`, con sufijo | Valores brutos 1–5 o blanco según S16 |
| Puntuación RAS | `satisfaccion_ras`, con sufijo | Resultado individual calculable cuando la receta esté verificada |
| Metadatos de versión | `tipi_version`, `ecr12_version`, `ras7_version` y versión de puntuación | Copia, instrucciones, rango y receta realmente utilizados |

En los prototipos SEM, los nombres `ANX_H/M`, `AVO_H/M` y `RAS7_H/M` identifican **factores latentes**, no las medias observadas de esta guía. Un score factorial o compuesto PLS se estima bajo un modelo y no se obtiene aplicando estas medias. No introducir el total calculado como otro indicador junto a todos los ítems que lo generan. [Antecedente SEM H/M](../08_archivo_historico/exploracion_sem_pls/SEM_DYADIC_HM.md).

## 7. Transformar a 0–1 o 0–100, si se acuerda

Para cambiar únicamente la unidad se resta el mínimo posible y se divide entre la amplitud del rango. Después se multiplica por 100 si se quiere una presentación 0–100. Se conserva siempre la puntuación nativa.

| Puntuación de partida | Transformación a 0–1 | Transformación a 0–100 |
| --- | --- | --- |
| Media en 1–7 | `(media − 1) / 6` | `100 × (media − 1) / 6` |
| Media RAS en 1–5 | `(media − 1) / 4` | `100 × (media − 1) / 4` |

Ejemplos: extraversión 5,50 pasa a 0,75 o 75; neuroticismo 2,00 pasa a 0,1667 o 16,67; RAS del ejemplo 30/7 pasa a 0,8214 o 82,14. Un 82,14 en esa transformación **no es un 82,14 % de compatibilidad**, de satisfacción absoluta o de probabilidad de éxito. Tampoco normalizar equipara psicométricamente las copias RAS de cinco y siete categorías.

La transformación no cambia el significado de la dirección: una ansiedad normalizada alta sigue significando más ansiedad, no mejor relación. Se documenta como una transformación posible, no como una agregación o fórmula Q adoptada.

## 8. Respuestas incompletas y comprobaciones

No se ha verificado una regla de omisiones aplicable a todas estas copias. La siguiente es la **propuesta conservadora ya documentada en el proyecto**, pendiente de ratificación; no una regla publicada que se atribuya a los autores.

| Situación | Tratamiento propuesto |
| --- | --- |
| TIPI: falta uno de los dos ítems de un rasgo | Dejar ausente ese rasgo y conservar los demás que estén completos |
| ECR: falta un ítem de una dimensión | Dejar ausente esa dimensión; conservar la otra si tiene sus seis respuestas |
| RAS: falta uno de los siete ítems | Dejar ausente la puntuación individual bajo la receta completa |
| «No recuerdo», «no respondo» o respuesta inválida | Registrar el motivo; no convertirlo en cero, punto medio o respuesta de la pareja |

La exclusión de una relación y la imputación de predictores para ML son decisiones distintas del cálculo de la escala. No se imputa T1 por comodidad para fabricar el resultado. Una imputación de entradas se aprende dentro del entrenamiento pertinente y no transforma una respuesta imputada en una observación psicológica real.

Antes de calcular, comprobar copia/rango/orden, que cada respuesta pertenezca a su rango, que las inversiones se apliquen una vez y que el conjunto esté completo según la regla acordada. Después comprobar que las medias permanezcan en su rango y que las variables de H/M no se hayan mezclado. Guardar precisión completa en el cálculo y redondear solo al mostrar.

## 9. Qué resultados se podrán comunicar

| Escala | Resultado que tiene sentido comunicar | Interpretación que no queda justificada |
| --- | --- | --- |
| TIPI | Perfil de cinco rasgos por persona | Un total de personalidad, diagnóstico o medida automática de compatibilidad |
| ECR | Dos dimensiones de apego por persona | Clasificar estilos mediante cortes inventados o aplicar automáticamente baremos chilenos |
| RAS | Satisfacción de cada miembro, indicando versión, rango y periodo | Probabilidad de ruptura, éxito o target bilateral ya validado |

Estos cálculos producen puntuaciones observadas. Su fiabilidad, contenido, comparabilidad entre roles y adecuación retrospectiva requieren evaluación; no quedan demostrados al obtener una media. La eventual reducción de ítems produce una forma experimental que no hereda automáticamente las propiedades de la completa. Se mantiene la evaluación reservada, las personas disjuntas y la separación de medida y estructura; los ejemplos ficticios solo comprueban la aritmética.

## 10. Fuentes y recursos del proyecto

| Recurso | Uso en la guía |
| --- | --- |
| Renau et al. (2013), TIPI-SPA v2, apéndice p. 97; ficha bibliográfica PTB-09 | Texto de los diez ítems, orden y clave. Copia local licenciada citada en §3 |
| Gosling, documentación original TIPI | Clave y explicación de las cinco puntuaciones. [Página del autor](https://gosling.psy.utexas.edu/scales-weve-developed/ten-item-personality-measure-tipi/) |
| Guzmán-González et al. (2020); LOCAL-05 | Selección española ECR-12, dos dimensiones y contenido. [DOI](https://doi.org/10.1186/s41155-020-00145-w) |
| Guzmán-González et al. (2023), tabla 1, p. 46 | Orden abreviado y contenido de referencia. Se reutiliza la fuente ECR2023 del anexo F1.19; no se adoptan sus baremos. [DOI](https://doi.org/10.4067/S0718-48082023000100039) |
| Moral (2008), tabla 1, p. 6 | Contenidos RAS del antecedente marital 1–5; resúmenes propios, sin adoptar el formulario. Fuente MORAL2008 del anexo. [DOI](https://doi.org/10.17811/rema.13.1.2008.1-12) |
| González-Rivera (2020), método p. 14 | Referencia de la variante RAS 1–5 e inversión 4/7; fuente GONZALEZ2020 del anexo. [Artículo](https://revistas.upb.edu.co/index.php/informespsicologicos/es/article/view/132) |
| Molero et al. (2016) y Bretaña et al. (2019/2022) | Antecedentes españoles y discrepancia documental de rango; detalle en el anexo, sin sustituir sus formularios por el antecedente mexicano |
| [F1.19](F1_19_ITEM_SELECTION_PROTOCOL.md), [fuente TIPI](seleccion_items/TIPI_SOURCE_SPEC_2026-11-25.md) y [pool de apego/satisfacción](seleccion_items/ATTACHMENT_SATISFACTION_POOL_2026-11-25.md) | Procedencia, claves cotejadas, propuestas de omisiones y pendientes |
| [Marco de constructos](../08_archivo_historico/exploracion_sem_pls/ITEM_SELECTION_PLS_THEORY.md), [relaciones candidatas](../08_archivo_historico/exploracion_sem_pls/CANDIDATE_CAUSAL_RELATIONS.md) y [dataset H/M](../08_archivo_historico/dataset_legado/DATASET_HM_DESIGN.md) | Relación entre contenido, hipótesis y nombres de columnas |
| [PROJECT_SCOPE](../01_gestion_y_alcance/PROJECT_SCOPE.md), [DECISIONS](../01_gestion_y_alcance/DECISIONS.md) y [catálogo](../02_bibliografia_y_estado_del_arte/catalog.json) | Alcance presentado, acuerdos posteriores e identificadores bibliográficos |

Se reutilizan fuentes ya documentadas en el catálogo o en el anexo F1.19, sin presentar ese anexo como nuevas altas del catálogo ni modificar estados de lectura. Las tablas ECR y RAS son resúmenes explicativos; sus fuentes completas conservan las condiciones de uso propias. La selección de TIPI10/ECR12/RAS7 procede de las decisiones existentes, no de una nueva aprobación del tutor. Esta entrega no altera el anteproyecto, las diez fases o las 296 horas, ni cierra el formulario, el target Q o la recogida.
