# F1.05 — Alternativas para definir y calcular el target Q

**18-12-2026 · DEC-067.** [S15 y S16](../08_archivo_historico/custodia_y_piloto_previos/PILOT_S15_S16_20261217.md). Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. Las propuestas temporales anteriores quedan como historial. [Reglas de elegibilidad](../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md).

**Desarrollo F1.18 — 01-12-2026:** [Especificación SEM y viabilidad](../08_archivo_historico/exploracion_sem_pls/F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md) completa el encargo documental de DEC-035; Q compartido candidato no equivale por definición a la media bilateral ni al mínimo. El target sigue sin ratificar y A/H/G/mínimo son historia/referencias; no se escoge por predictibilidad ni se activa fallback automático. *(Nota vigente: por `DEC-073` se fija `M05_025` como principal provisional, `M01` como baseline y `PLS-SEM` como exploratorio, pendientes de ratificación del tutor.)*

Acceso: [informe Notion](https://app.notion.com/p/405512f7b51281b0a67dcf0870346a66) · [anexo/CSV](https://app.notion.com/p/405512f7b51281159972d8770d8f5f90) · [PROV-001](https://app.notion.com/p/405512f7b51281e7b49dca345f305814).

Informe del **26 de octubre de 2026**. [F1.05 en Notion](https://app.notion.com/p/400512f7b5128169ba2bd0ff71b9c25c). Marco: [P0](https://app.notion.com/p/3fa512f7b51281ed91faee1dec0d8aa6); antecedentes: [P1](https://app.notion.com/p/403512f7b512819f8260cc0264ca0ac0), [P2](https://app.notion.com/p/403512f7b51281e4937bcb2dd3a15665) y [P3](https://app.notion.com/p/3ea512f7b5128180904be28afae5a5c7). Resultado documental para discusión con el tutor; no modifica el scorer o contrato v0.1, no selecciona instrumento ni cierra la ventana T1.

## 1. Propuesta principal y significado

**Proponer como referencia principal la media aritmética de las satisfacciones individuales normalizadas, si el tutor acuerda que el resultado debe representar la satisfacción media de ambos miembros.** Su nombre interpretativo sería «índice medio de satisfacción bilateral», usado como operacionalización inicial de calidad relacional. No es una escala conjunta validada, porcentaje de satisfacción o probabilidad de éxito.

La recomendación matiza PROV-001: la armónica sigue siendo la fórmula implementada del prototipo y una alternativa de sensibilidad, pero no se prioriza por defecto para medir satisfacción solo porque aparezca en recomendación recíproca. Aritmética, geométrica, armónica y mínimo responden a criterios diferentes. Se propone conservar además la discrepancia absoluta entre miembros como **descripción T1**, sin introducirla en T0 ni añadirla automáticamente a Q.

La media aritmética ofrece una interpretación directa y no cambia su significado operacional al trasladar conjuntamente el origen numérico. Permite, sin embargo, que una respuesta alta compense otra baja. Si la finalidad acordada fuese representar al miembro menos satisfecho, el mínimo sería más transparente; si se desea una penalización gradual del desequilibrio, H/G son índices convencionales posibles con sus consecuencias explícitas. Esta elección requiere una decisión sobre lo que importa, no encontrar la fórmula que prediga mejor el modelo.

Se mantienen abiertas **PROV-001, PROV-004 y PROV-005; Q03–Q05, Q09 y Q13**. La propuesta no afirma intervalos psicológicos iguales: la aritmética también necesita justificar una lectura aditiva aproximadamente comparable. La normalización no resuelve por sí sola la validez de medida.

## 2. Separar cuatro operaciones

**Primero, medir a cada persona.** A y B responden personalmente a la misma versión de satisfacción sobre la misma relación y una ventana acordada. Los ítems se orientan y puntúan con su clave. No se pide una nota consensuada ni se sustituye una respuesta por la de la pareja.

**Segundo, transformar cada puntuación individual.** Si r es la puntuación nativa y L/U sus límites teóricos, la transformación propuesta es s=(r−L)/(U−L). Se conservan r, versión, instrucciones, ventana y faltantes en la fuente privada. Los límites no se estiman con mínimos/máximos observados en toda la muestra.

**Tercero, agregar dos puntuaciones válidas.** Aplicar una regla bilateral explícita a s_A y s_B. La agregación pierde información: muchos pares diferentes pueden dar el mismo Q. Por eso se conservan ambos componentes y se examina su discrepancia.

**Cuarto, expresar el resultado en escala de trabajo.** Q=100·f(s_A,s_B). Multiplicar por 100 cambia unidades; no añade validación, significado probabilístico ni una propiedad compartida directamente observada. Una relación es una observación y sus dos autoinformes no son dos relaciones independientes.

Esta separación procede de la lectura conjunta de las medidas individuales, los trabajos diádicos y el diseño del proyecto: [R1](https://couples-research.com/wp-content/uploads/2017/06/FunkRogge2007.pdf), [R2](https://revistas.upb.edu.co/index.php/informespsicologicos/article/download/132/47), [R3](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2021.794942/full). Ninguna de estas fuentes valida una agregación específica del TFG.

## 3. Normalización y versiones

La escala se elige antes de fijar la fórmula real. Los rangos siguientes son referencias para versiones identificadas, no autorización para mezclar ítems o anclajes:
| Puntuación nativa orientada | Transformación individual propuesta | Condición |
| --- | --- | --- |
| CSI-4, suma 0–21 | s=r/21 | Clave original: un ítem 0–6 y tres 0–5; confirmar copia española elegida. [R1](https://couples-research.com/wp-content/uploads/2017/06/FunkRogge2007.pdf) |
| RAS7, media 1–5 o suma 7–35 | s=(media−1)/4 = (suma−7)/28 | Versión de González-Rivera; no trasladar su clave a cualquier RAS. [R2](https://revistas.upb.edu.co/index.php/informespsicologicos/article/download/132/47) |
| RAS7 con respuestas1–7: media1–7 o suma7–49 | s=(media−1)/6 = (suma−7)/42 | Aritmética del rango; la clave/copia española completa sigue pendiente. [R3](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2021.794942/full) |

Suma y media de los mismos ítems orientados dan el mismo s si se usan sus límites correspondientes. No ocurre lo mismo al cambiar de instrumento, número de ítems, versión, lengua o referencia temporal. Compartir un rango0–1 no prueba equivalencia. La tabla 1 de Funk/Rogge no se usa para fijar la RAS concreta: presenta una discrepancia de rango respecto de versiones que detallan sus propios límites.

Los extremos transformados 0 y1 indican mínimo y máximo teóricos de esa codificación. **El cero no demuestra ausencia absoluta de satisfacción**, y .8 no significa el doble de satisfacción psicológica que .4. No usar puntuaciones tipificadas negativas o z-scores en H/G: sus dominios y significado serían otros. No recortar valores fuera de rango para hacerlos encajar; revisar su causa antes de puntuar.

## 4. Cuatro definiciones bilaterales

Para a=s_A y b=s_B, ambos en 0–1:
| Regla | Definición; Q multiplica por 100 | Interpretación | Límite decisivo |
| --- | --- | --- | --- |
| Aritmética | A=(a+b)/2 | Satisfacción media; aportación simétrica de ambos. | Compensación completa: (0,1) y(.5,.5) tienen A=.5. |
| Geométrica | G=√(a·b) | Índice que reduce el resultado con desequilibrio a igual media. | Cualquiera en cero lleva G a cero; origen numérico relevante. |
| Armónica | H=2ab/(a+b) si a+b>0; H(0,0)=0 | Penalización mayor que G a igual media, según nivel y discrepancia. | Un cero absorbe la puntuación; no está validada por la reciprocidad. |
| Mínimo | N=min(a,b) | Menor satisfacción individual medida. | No registra mejoras del miembro con puntuación mayor mientras siga por encima. |

Son cálculos propios, no hallazgos empíricos. Las cuatro reglas son simétricas en A/B, permanecen entre sus entradas y coinciden cuando ambas respuestas son iguales. Para valores no negativos, con la extensión de H en(0,0):

`mínimo ≤ H ≤ G ≤ A ≤ máximo`.

Dar números más bajos no equivale a ser más realista, conservador en sentido estadístico o válido. La simetría evita un privilegio de las posiciones arbitrarias A/B, pero no valida la función. El factor1/2 de A expresa ese tratamiento simétrico; no es un peso aprendido ni una validación de igual precisión de medidas.

H/G no son medidas puras de acuerdo. Definiendo M=(a+b)/2 y d=|a−b|/2, se obtiene:

`A=M; G=√(M²−d²); H=M−d²/M si M>0; mínimo=M−d`.

Al mantener M fijo, aumentar d reduce G/H/mínimo; A no cambia. Al cambiar también M, una pareja más equilibrada puede obtener una puntuación menor. Esta identidad muestra qué criterio se introduce, sin convertir el desequilibrio en enfermedad o fracaso.

## 5. Ejemplos numéricos y cambios de orden

Son doce pares ficticios de puntuaciones, **no participantes, datos recogidos o resultados de un experimento psicológico**. Valores en 0–100 redondeados solo para mostrar; no se redondean etiquetas antes del análisis.
| Caso | S_A / S_B | Q_A | Q_G | Q_H | Q_min | Lectura |
| --- | --- | --- | --- | --- | --- | --- |
| E01 | 0 / 0 | 0,00 | 0,00 | 0,00 | 0,00 | Ambos en el mínimo codificado |
| E02 | 0 / 1 | 50,00 | 0,00 | 0,00 | 0,00 | Un miembro en mínimo y otro en máximo |
| E03 | 0.1 / 0.1 | 10,00 | 10,00 | 10,00 | 10,00 | Nivel bajo y acuerdo |
| E04 | 0.2 / 0.8 | 50,00 | 40,00 | 32,00 | 20,00 | Media .5 y desequilibrio alto |
| E05 | 0.4 / 0.6 | 50,00 | 48,99 | 48,00 | 40,00 | Media .5 y desequilibrio moderado |
| E06 | 0.3 / 0.3 | 30,00 | 30,00 | 30,00 | 30,00 | Acuerdo con menor nivel |
| E07 | 0.2 / 0.9 | 55,00 | 42,43 | 32,73 | 20,00 | Sube solo el miembro con puntuación mayor |
| E08 | 0.8 / 0.8 | 80,00 | 80,00 | 80,00 | 80,00 | Nivel alto y acuerdo |
| E09 | 0.5 / 0.5 | 50,00 | 50,00 | 50,00 | 50,00 | Media .5 sin discrepancia |
| E10 | 0.4 / 1 | 70,00 | 63,25 | 57,14 | 40,00 | Ejemplo de cambio de orden entre índices |
| E11 | 0.65 / 0.65 | 65,00 | 65,00 | 65,00 | 65,00 | Comparación con E10 |
| E12 | 1 / 1 | 100,00 | 100,00 | 100,00 | 100,00 | Ambos en el máximo codificado |

E02/E04/E05/E09 mantienen M=.5: H pasa de0 a32,48 y50 conforme disminuye la discrepancia. En cambio E04 tiene H=32 y E06 H=30: el segundo es más equilibrado, pero su nivel es menor. E04/E07 empatan con el mínimo aunque mejore el miembro con puntuación mayor.

También cambia el orden: A sitúa E10 por encima de E11 (70 frente a65), mientras H lo sitúa por debajo (57,14 frente a65). G y mínimo también invierten ese ejemplo. No es una reexpresión monótona de un mismo resultado: se están definiendo prioridades distintas.

Para la propuesta A, conservar la discrepancia |a−b| permite ver que un Q medio puede ocultar respuestas divergentes. Esa discrepancia es resultado T1, útil para interpretación y auditoría; no se propone sumarla, restarla o usarla como predictor sin otro acuerdo.

## 6. El origen importa: dos rutas que no siempre conmutan

Las cuatro reglas son homogéneas ante multiplicar ambas entradas por una constante positiva. Por ello agregar 0–1 y multiplicar por 100 equivale a agregar en 0–100. **El problema no es ese cambio multiplicativo.**

A y mínimo también son equivariantes ante una transformación afín común αx+β, con α>0: agregar después del cambio equivale a cambiar el agregado. G/H no cumplen esa identidad en general. En consecuencia, normalizar a cada miembro y después agregar no es la misma definición que agregar puntuaciones nativas y normalizar al final.

Ejemplo hipotético con medias1–5: N01=(1,5) y N02=(11/7,11/7). El segundo par podría ser una media de siete ítems, pero aquí solo ilustra aritmética; no se selecciona una versión RAS ni se usan respuestas reales.
| Caso | Puntuaciones nativas | Ruta | Q_A | Q_G | Q_H | Q_min |
| --- | --- | --- | --- | --- | --- | --- |
| N01 | 1 / 5 | Normalizar primero | 50,00 | 0,00 | 0,00 | 0,00 |
| N01 | 1 / 5 | Agregar nativo primero | 50,00 | 30,90 | 16,67 | 0,00 |
| N02 | 1.57143 / 1.57143 | Normalizar primero | 14,29 | 14,29 | 14,29 | 14,29 |
| N02 | 1.57143 / 1.57143 | Agregar nativo primero | 14,29 | 14,29 | 14,29 | 14,29 |

Para N01, H nativa=5/3; normalizarla después da Q=16,67. Normalizar primero produce(0,1) y Q_H=0. N02 da14,29 en ambas rutas. Incluso se invierte el orden entre N01/N02. A y mínimo coinciden por ambas rutas.

La objeción tiene un límite importante: **si se fija normalizar individualmente con L/U teóricos, recodificar positivamente la escala y sus dos límites deja s idéntico**, y por tanto también H(s). No hay una incoherencia computacional inevitable ni una prohibición matemática de H/G. Hay que justificar la definición del índice, el origen que se adopta y la consecuencia de hacer cero cuando un miembro está en el mínimo. La normalización es parte del target, no un detalle intercambiable del preprocesamiento.

## 7. Ceros, omisiones y comparación bilateral

H en(0,0) usa la extensión continua0; la fracción aislada sería0/0. Con(0,b>0), H, G y mínimo valen0 aunque aumente b. Un cero válido se mantiene como cero. No se añade epsilon para evitarlo: sumar una constante cambia el índice y debe justificarse/versionarse si alguna vez se propone.

Un faltante no es cero, punto medio ni respuesta de la otra persona. Las omisiones dentro de una escala se resuelven con la regla de la copia acordada antes de obtener S_A/S_B. **Sin ambas puntuaciones individuales válidas no se calcula el Q bilateral principal**: no media de «lo disponible», imputación de T1 o respuesta por proxy. La exclusión y los motivos se contabilizan según el protocolo, sin borrar casos de los usos que estén permitidos.

No se mezclan A/B de distintas versiones o ventanas suponiendo que normalizar basta. Actual frente a último mes previo a ruptura sigue siendo PROV-005; F1.06 y el tutor deben resolver su comparabilidad. No se agrega compromiso/confianza con .70/.20/.10: introduciría dimensiones, instrumentos y pesos sin validar, que no completa elegir una media de satisfacción. Duración y ruptura tampoco se convierten en patrón oro de calidad.

## 8. Plan de sensibilidad propuesto antes de mirar resultados

La sensibilidad no pretende elegir la fórmula más fácil de predecir. Se propone acordar y preregistrar este procedimiento antes del análisis confirmatorio real:

1. Definir el estimando principal y fijar instrumento/copia, puntuación, L/U, reglas de omisión y ventana por grupo. Documentar qué supuesto aditivo se acepta y cuál es la prioridad bilateral.
2. Conservar el mismo conjunto de relaciones con ambas satisfacciones válidas para las cuatro variantes. No cambiar casos o exclusiones para favorecer una fórmula.
3. Calcular Q_A, Q_G, Q_H y Q_min desde los mismos S_A/S_B, junto a nivel medio y discrepancia descriptiva. Versionar definición completa, entradas y etiquetas; no sobreescribir la corrida anterior.
4. Comparar distribuciones, suelo/techo, empates y cambios de orden, con tratamiento explícito de empates. Correlaciones o proporción de ordenaciones cambiadas describen concordancia, no validez externa.
5. Si se estudia predictibilidad, usar los mismos inputs T0, particiones por componentes de personas, semillas, baselines y presupuesto de ajuste. Entrenar/evaluar cada definición contra **su propia etiqueta**; ajustes y transformaciones aprendidos solo dentro de train. Esta tarea no ejecuta esos entrenamientos.
6. Informar MAE y otras métricas dentro de cada definición y su comparación con el baseline correspondiente. Un MAE menor entre etiquetas puede proceder de compresión, empates o ceros. R² tampoco demuestra validez psicológica. El mismo rango0–100 no convierte esas métricas en una competición sobre un mismo resultado.
7. Comprobar si las conclusiones sobre bloques y modelos cambian con la definición; describir incertidumbre y dependencia por personas. Estado, duración o discrepancia T1 pueden describir análisis externos permitidos, nunca entrar en el predictor T0 por esta vía.
8. Si se pretende validar que Q representa calidad relacional, se necesita evidencia externa independiente y un diseño adecuado. No aprender pesos contra Q construido con esos mismos componentes, elegir fórmula por el test ni evaluar rankings con sus propios scores.

Se trata de un plan metodológico. La tabla de ejemplos y la comprobación aritmética no validan ingeniería de recogida, instrumentos, utilidad del modelo ni recomendaciones entre desconocidos.

## 9. Relación con reciprocidad y evidencia del proyecto

La revisión recíproca fundamenta considerar preferencias en ambas direcciones y operadores alternativos. Sus resultados de contactos/interacciones no son satisfacción posterior de la relación. Tampoco «satisfacción con el recomendador» es este resultado psicológico. Por eso su uso de H motiva comparar una penalización bilateral, pero no valida transferirla a S_A/S_B. Fuente: [R4](https://doi.org/10.1016/j.inffus.2020.12.001).

Las medidas de satisfacción individual fundamentan obtener respuestas separadas y conservar su versión. El trabajo diádico español permite distinguir respuesta propia y de la pareja; no convierte cualquier agregado en medida común validada. Fuentes: [R1](https://couples-research.com/wp-content/uploads/2017/06/FunkRogge2007.pdf), [R2](https://revistas.upb.edu.co/index.php/informespsicologicos/article/download/132/47), [R3](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2021.794942/full). La propuesta A/H/G/mínimo es una inferencia matemática/metodológica de este informe, no una recomendación atribuida a esos autores.

**Precisión bibliográfica del 26-10-2026.** En revisiones anteriores se escribió que CSI había incluido un único miembro por díada. La nota 2 de p. 573 aclara que el estudio no comprobó directamente si habían participado ambos miembros y admite posible dependencia no modelada. Se corrige a «autoinformes sin identificación directa de posibles díadas para validar una agregación bilateral». Se conserva el historial de la rectificación y permanece la conclusión: el artículo no valida el Q bilateral del TFG. No se altera por ello la puntuación CSI-4 ni se descarta su candidatura.

## 10. Propuesta para el tutor e impacto de una elección posterior

Se propone priorizar documentalmente A para satisfacción media bilateral y mantener H/G/mínimo como sensibilidad. El estimando determina la regla: si el tutor desea explícitamente representar al peor situado, debe registrarse esa decisión y valorar mínimo como principal. Si prefiere H/G, registrar por qué se acepta la penalización y el origen teórico. No se elige por predicción favorable o por el nombre «recíproco».
| Acuerdo pendiente | Propuesta preparada | Trazabilidad |
| --- | --- | --- |
| Constructo | Satisfacción individual como operacionalización inicial, sin afirmar cobertura de toda la calidad. | Q04; DT01; PROV-001 |
| Instrumento y puntuación | Copia exacta y clave antes de normalizar; conservar nativo y ambos miembros. | Q03/Q13; PROV-004; F1.04 |
| Regla principal | A si se acuerda satisfacción media; mínimo si se prioriza miembro peor situado; H/G si se justifica índice penalizado. | Q05; PROV-001; F1.05 |
| Referencia temporal | Resolver ventanas y encuadre de actuales/finalizadas. | Q09/Q15; PROV-005; F1.06 |
| Sensibilidad y cierre | Fijar antes del análisis las cuatro definiciones, casos y comparaciones; registrar fuente/fecha del acuerdo. | Cierre de target y ventana; F1.11/F1.12 |

**Prototipo preservado.** `target.py` permite cuatro métodos pero H es su valor predeterminado. El validador, generador sintético, configuración de baseline y CLI fijan esa definición v0.1. Cambiar solo un argumento no basta para adoptar otra fórmula. Una elección posterior exige versionar contrato/configuración/identidad del target, recalcular etiquetas desde fuentes, validar coherencia y repetir entrenamientos que dependan de ellas en una ejecución separada. No se reinterpretan resultados históricos ni se lanza la CLI para sobrescribir el dataset previo. La armónica de ajuste de preferencias del par cumple otro papel y no cambia automáticamente al cambiar Q.

**F1.05 queda completa como preparación documental.** Se verifican sus tres criterios: separar puntuación/agregación/transformación; comparar A/G/H/mínimo con ejemplos y problemas de cero/origen; y proponer principal/sensibilidad sin pesos inventados, imputación T1 o selección por menor error. PROV-001 sigue Provisional y el cierre de target/ventana conserva Pendiente tutor. F1 permanece En progreso, 35 horas previstas; no se han recogido datos ni ejecutado nuevos modelos.

## 11. Recursos y nivel de consulta

Se reutilizan fuentes del proyecto y cuatro consultas primarias focalizadas el 26-10-2026. No se presenta como revisión sistemática, nueva validación de escalas o evidencia empírica de las fórmulas. Los ejemplos y propiedades algebraicas son cálculos propios verificables.

- **P0 — Anteproyecto presentado y alcance.** [P0](https://app.notion.com/p/3fa512f7b51281ed91faee1dec0d8aa6). Marco de objetivos; no determina fórmula de Q.

- **P1 — F1.04 — Comparación de satisfacción.** [P1](https://app.notion.com/p/403512f7b512819f8260cc0264ca0ac0). Versiones, puntuación, omisiones y temporalidad; incorpora la precisión documental del 26-10-2026.

- **P2 — F1.01 — Matriz de constructos y tiempos.** [P2](https://app.notion.com/p/403512f7b51281e4937bcb2dd3a15665). Separa satisfacción individual, Q, controles, T0 y T1.

- **P3 — F1.10 — Estado del arte.** [P3](https://app.notion.com/p/3ea512f7b5128180904be28afae5a5c7). Síntesis del corpus original; no revisión sistemática ni validación del índice bilateral.

- **R1 — Funk y Rogge (2007), Couples Satisfaction Index.** [R1](https://couples-research.com/wp-content/uploads/2017/06/FunkRogge2007.pdf). Lectura primaria focal actual: métodos, nota 2 p. 573, tabla 1 p. 579, apéndice pp.582–583. Autoinformes sin identificación directa de posibles díadas; no valida Q bilateral.

- **R2 — González-Rivera (2020), RAS en mujeres puertorriqueñas.** [R2](https://revistas.upb.edu.co/index.php/informespsicologicos/article/download/132/47). Lectura primaria focal actual: medida/puntuación p.14 y límites. Siete ítems 1–5, inversiones 4/7, media 1–5 o suma 7–35; población y versión específicas.

- **R3 — Bretaña et al. (2022), modelo diádico de apego, conflicto y satisfacción.** [R3](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2021.794942/full). Lectura primaria focal actual: participantes, instrumentos y análisis; 175 parejas, RAS de siete ítems y siete categorías, resultados individuales. No valida H como calidad compartida.

- **R4 — Palomares et al. (2021), Reciprocal Recommender Systems.** [R4](https://doi.org/10.1016/j.inffus.2020.12.001). Lectura primaria focal actual del depósito institucional: §3.2, tabla 3 y §5.4. Agregación de preferencias dirigidas y evaluación de interacciones. El PDF es anterior a la corrección de autoría que incorpora a James Neve; se mantiene la autoría corregida del proyecto.

- **I1 — Contrato e implementación del prototipo v0.1.** [I1](https://app.notion.com/p/aad5f6d4d4bf429ba2fa09bcbd958b92). DATASET, target.py, schema.py, synthetic.py, CLI y baseline.json leídos. H está implementada, sin equivaler a elección científica confirmada.

Las casillas de acuerdos del tutor siguen sin completar. La fecha identifica esta revisión, no una reunión ni aprobación.
