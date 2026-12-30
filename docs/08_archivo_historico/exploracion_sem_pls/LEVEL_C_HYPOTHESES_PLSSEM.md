# Hipótesis de nivel C: fundamento, medida y posibles módulos PLS-SEM

**18-12-2026 · DEC-067.** [S15 y S16](../custodia_y_piloto_previos/PILOT_S15_S16_20261217.md). Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. Las propuestas temporales anteriores quedan como historial. [Reglas de elegibilidad](../../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md).

**9 de diciembre de 2026 · Documento de propuesta · DEC-053.** Ampliación de E01–E07 del [banco de relaciones candidatas](CANDIDATE_CAUSAL_RELATIONS.md), solicitada por el investigador. Ahora se explican opciones concretas de medida e incorporación modular. No se adopta un modelo final ni se modifica el cuestionario, el dataset o los prototipos.

[Versión en Notion](https://app.notion.com/p/431512f7b51281499556d170505fe47e) · [Decisión, numeración Notion DEC-035 / repositorio DEC-053](https://app.notion.com/p/431512f7b512812bbad7c470e678dd4d) · [Registro de evidencia y comprobaciones](mapa_constructos_pls/LEVEL_C_REVIEW_2026-12-09.json).

La recomendación es **conservar las siete preguntas de investigación, pero no añadir siete factores latentes**. La mayoría de sus columnas actuales son características o preferencias observadas. Las variables latentes nuevas serían procesos psicológicos distintos, con indicadores todavía por desarrollar y validar.

## 1. Qué respaldo permite realmente la bibliografía del proyecto

El nivel C significa que la relación concreta aún tiene respaldo insuficiente para una hipótesis confirmatoria direccional. Ampliar su explicación no cambia automáticamente su nivel. En cada módulo se distingue fuente, razonamiento propuesto y representación estadística.

Fuentes principales ya incorporadas:

| Fuente | Aportación consultada | Límite para estas hipótesis |
| --- | --- | --- |
| **N03: Finkel et al. (2012)** | La revisión distingue características previas, procesos relacionales y contexto. Advierte sobre la evidencia desigual de similitud y preferencias; considera necesidades y oportunidades de autoexpansión. | Lectura focal del cuerpo editorial, no revisión íntegra nueva. Una revisión crítica no valida los ítems propios ni cada flecha propuesta. [Texto editorial accesible](https://journals.sagepub.com/stoken/rbtfl/cK9EB6/4zQ0AM/full). |
| **LOCAL-07: Großmann et al. (2019)** | Su síntesis de metas/valores es heterogénea; su comparación predictiva no obtuvo ganancia incremental de pareja/similitud sobre actor. | Relaciones ya existentes, 192 personas y medidas distintas de las del TFG. No prueba ausencia universal de compatibilidad. [Fuente](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0213569). |
| **LOCAL-06: Joel et al. (2020)** | El conflicto y otras percepciones relacionales destacan entre predictores de calidad en parejas existentes; el cambio es más difícil de predecir. | No convierte conducta durante la relación en información T0. [Fuente](https://doi.org/10.1073/pnas.1917036117). |
| **LOCAL-14: Li y Chan (2012)** | Diferencia asociaciones de apego con apoyo, conexión y conflicto. | No valida una escala nueva de comunicación ni una mediación con el inventario actual. [Fuente](https://doi.org/10.1002/ejsp.1842). |
| **LOCAL-15: Le y Agnew (2003)** | Distingue satisfacción, inversión, alternativas y compromiso. | No demuestra que coincidir en deseos de hijos o matrimonio cause satisfacción; compromiso no sustituye al objetivo. [Fuente](https://doi.org/10.1111/1475-6811.00035). |

Las explicaciones siguientes son **derivaciones para este proyecto**, no resultados adicionales atribuidos a esos artículos. Las fuentes permiten justificar una pregunta y también sus posibles resultados nulos. En E01 y E04, especialmente, falta evidencia directa específica en el corpus revisado.

## 2. Dos usos que deben mantenerse separados

| Uso | Información disponible | Qué se puede proponer |
| --- | --- | --- |
| **Predicción previa del TFG** | Características T0 anteriores al inicio, recordadas hoy | Módulos que relacionan características propias/de la pareja y sus combinaciones con satisfacción posterior |
| **Explicación del funcionamiento de una relación existente** | Procesos vividos después de iniciarse, medidos adicionalmente | Coordinación, respuesta a necesidades o experiencias compartidas como posibles mecanismos |

Un proceso ocurrido antes de T1 pero después de iniciarse la pareja **sigue sin ser T0**. Para una mediación temporal haría falta especificar una medición intermedia anterior al resultado, no renombrar parte de T1. *(Nota vigente `DEC-039`/`DEC-067`: T1 cubre la relación completa sin ventana fija de 30 días, con duración mínima de tres meses y ruptura ≤ 12 meses; si mediador y satisfacción global se reconstruyen retrospectivamente en el mismo cuestionario, solo se estudiaría una asociación indirecta compatible con varias direcciones.)*

Se mantienen dos resultados individuales, `S_H` y `S_M`. No se añade un factor global de compatibilidad ni se decide Q. Las flechas propuestas no identifican causalidad: permanecen confusión, recuerdo retrospectivo, selección de relaciones formadas y dependencia entre personas.

## 3. E01 — Coherencia entre proyectos y satisfacción

**Hipótesis de trabajo:** determinadas combinaciones de proyectos T0 podrían asociarse con la satisfacción posterior, más allá de los deseos de cada miembro por separado. No se presupone que cualquier coincidencia beneficie por igual.

**Fuente del proyecto:** LOCAL-07, §1.2, permite situar la investigación de metas dentro de una evidencia inconsistente sobre semejanza. LOCAL-15 ayuda a evitar confundir querer formalizar una relación con estar satisfecho. Ninguna de las dos fuentes demuestra el efecto causal específico del deseo de hijos del inventario.

**Razonamiento propuesto.** Coincidir en una decisión de futuro puede reducir la necesidad de que uno renuncie a un objetivo importante. El efecto dependería de su relevancia, del momento en que deba decidirse y de la disposición a negociar. Una discrepancia sobre hijos podría ser relevante y una diferencia sobre matrimonio no serlo para una pareja que no prioriza formalizar. Dos personas indecisas tampoco equivalen necesariamente a dos personas con un acuerdo claro. Por eso se necesita representar el contenido de cada combinación.

**Variables actuales:** `modelo_relacion`, `deseo_hijos`, `actitud_matrimonio`, para H y M. No son tres manifestaciones intercambiables de un factor «proyecto vital». Son categorías con significados distintos; las etiquetas y la indecisión se conservan.

**Incorporación propuesta.** Empezar por un dominio, por ejemplo deseo de hijos: crear indicadores de sus categorías, añadir los niveles de H y M a las dos ecuaciones de satisfacción y después interacciones entre esas categorías. Comparar combinaciones concretas, conservando el efecto de los niveles. No usar una resta entre códigos de categorías ni una única variable «iguales/diferentes» que confunda perfiles distintos. Con tres categorías por persona, un modelo completo usa dos indicadores por rol y cuatro interacciones: ocho términos por resultado antes de otros predictores. Las celdas raras pueden hacerlo inviable.

**¿Variable latente nueva?** No es necesaria con el banco actual. Una alternativa explicativa sería **Coordinación de metas percibida**, medida durante la relación. Sus indicadores tendrían que referirse a cómo se explicitan, negocian y coordinan prioridades, no a si ambos desean hijos. Esa sería otra medida, no una transformación automática de las tres preguntas actuales.

**Propuesta de contraste:** investigar qué perfiles presentan asociaciones distintas. Una dirección «coherencia positiva» debe especificar dominio, categorías y comparación antes del análisis. No hay un signo único científicamente defendible para todas las celdas.

## 4. E02 — Cercanía deseada, disponibilidad y satisfacción

**Hipótesis de trabajo:** la asociación entre cercanía deseada y satisfacción puede depender de los deseos y posibilidades de ambos miembros. La disponibilidad del otro no equivale al contacto realmente recibido.

**Fuente del proyecto:** N03, discusión de orientación comunitaria y necesidades, proporciona un fundamento indirecto para considerar lo que una persona necesita dentro del vínculo. LOCAL-14 distingue cercanía/apoyo y apego. Ninguna fuente valida una regla «más encuentros = más satisfacción» ni estas preguntas propias.

**Razonamiento propuesto.** Si una persona desea encuentros frecuentes y la otra tiene poco tiempo disponible, podrían aparecer dificultades de coordinación. Si ambas prefieren un contacto menos frecuente, esa misma frecuencia podría ser suficiente. Además, estar disponible no implica querer usar ese tiempo con la pareja, y muchos encuentros no implican atención o apoyo. La hipótesis es una combinación condicionada por necesidades, deseos y restricciones, no una comparación entre personas más o menos afectuosas.

**Variables actuales:** `contacto_deseado`, `encuentros_deseados`, `independencia_deseada`, `contacto_habitual`, `encuentros_disponibles` y `ritmo_relacion`. No deben sumarse como una escala reflexiva de cercanía: mezclan deseos, hábitos y capacidad.

**Incorporación propuesta.** Para un módulo mínimo, utilizar `encuentros_deseados` y `encuentros_disponibles` de ambos. Incluir sus niveles actor/pareja y, si la hipótesis se concreta, la interacción entre lo deseado por H y la disponibilidad de M, y su contraparte direccional. Los conteos deben compartir definición de encuentro y periodo —por ejemplo, encuentros por semana—. No comparar ordinales de contacto con números de encuentros como si fueran la misma unidad.

Una superficie de deseado frente a disponible puede explorar no linealidad, pero **no es automáticamente una prueba DRSA de semejanza entre el mismo rasgo**: deseo y capacidad son conceptos diferentes. Tampoco se sabe que el máximo de satisfacción esté donde ambas cifras coincidan. Una diferencia simple perdería esa información.

**¿Variable latente nueva?** No hace falta para contrastar la combinación T0. Para estudiar el mecanismo podría proponerse **Respuesta percibida a las necesidades de cercanía**, con preguntas sobre conductas de escucha y disponibilidad vivida. Es un proceso posterior, no un predictor previo. Debe distinguirse de ECR y del ítem de necesidades de RAS para evitar explicar satisfacción con una reformulación de satisfacción.

**Propuesta de contraste:** un efecto condicionado de deseos y disponibilidad, sin imponer que contacto alto sea siempre favorable. El vínculo mediador seguirá siendo una propuesta hasta contar con medida y orden temporal adecuados.

## 5. E03 — Prioridades de valores y satisfacción

**Hipótesis de trabajo:** la asociación de una prioridad personal con satisfacción puede depender de la prioridad correspondiente en la pareja. Se estudiaría un valor concreto cada vez, no una similitud global de ocho valores.

**Fuente del proyecto:** N03, apartado de actitudes y valores, ofrece precisamente contraevidencia y heterogeneidad; LOCAL-07 mantiene esa cautela. F110SEM-02 proporciona el método para contrastar una hipótesis específica de semejanza, no evidencia sustantiva a su favor.

**Razonamiento propuesto.** Una prioridad podría afectar decisiones sobre tiempo, dinero o vida familiar. Cuando dos personas conceden relevancia parecida al mismo asunto, podrían encontrar más fácilmente algunas decisiones comunes. Sin embargo, también podrían coordinarse respetando prioridades diferentes. Valorar ambos mucho la independencia puede funcionar de manera distinta de valorarla ambos poco. Por ello, una aparente ventaja de semejanza puede ocultar un efecto de nivel: que cierta prioridad de cada miembro sea favorable, con independencia de coincidir.

**Variables actuales:** `valor_familia`, `valor_independencia`, `valor_aventura`, `valor_crecimiento_personal`, `valor_estabilidad`, `valor_salud`, `valor_situacion_economica`, `valor_vida_social` de H y M.

**Incorporación propuesta.** Seleccionar por teoría un valor, como `valor_familia`. Añadir sus niveles H/M; solo si tiene sentido una aproximación métrica, comparar la extensión polinómica con cuadrados e interacción. Con pocas categorías ordinales, justificar esa aproximación o utilizar representaciones categóricas/sensibilidades. No ajustar ocho superficies por defecto ni seleccionar el valor por su mejor resultado en el test.

**¿Variable latente nueva?** Ninguna a partir de estos ocho campos. Familia, salud y aventura no son tres ítems repetidos de una misma prioridad. Si se quisiera un factor específico, habría que elegir una medida validada con varios indicadores del mismo dominio; no fabricar «valores compartidos» usando las ocho columnas como reflexivas. Tampoco se supone un compuesto formativo global sin definir qué aporta cada prioridad y qué significaría su total.

**Propuesta de contraste:** primero niveles actor/pareja; después una superficie de un dominio preseleccionado. Un término de interacción positivo o una curvatura negativa, por sí solos, no demostrarían semejanza beneficiosa.

## 6. E04 — Horarios, ocio y oportunidades de coordinación

**Hipótesis de trabajo:** algunas combinaciones de disponibilidad y hábitos podrían facilitar oportunidades de encuentro y asociarse con satisfacción. Tener horarios idénticos no se plantea como una ventaja universal.

**Fuente del proyecto:** N03 sitúa el contexto y los procesos de interacción dentro de la explicación relacional. Es apoyo conceptual indirecto, no una validación de la combinación concreta `horario_vital` × `frecuencia_ocio_nocturno`. No se ha localizado en el corpus revisado una prueba directa que permita fijar su efecto.

**Razonamiento propuesto.** Las restricciones de trabajo y descanso pueden reducir oportunidades de verse, incluso existiendo deseo de contacto. Pero horarios distintos también podrían permitir acuerdos funcionales. El cronotipo no determina turnos de trabajo, disponibilidad real o conducta de ocio. La coincidencia de etiquetas sería, por tanto, un indicador imperfecto de la oportunidad que se quiere investigar.

**Variables actuales:** `horario_vital`, `frecuencia_ocio_nocturno` y, como capacidad distinta, `encuentros_disponibles`. La etiqueta técnica ordinal de un horario no autoriza a interpretar los códigos como horas equidistantes; tampoco se trata el reloj como una recta sin considerar su naturaleza circular.

**Incorporación propuesta.** Representar categorías de horario con indicadores y combinaciones concretas, conservando los niveles de ambos. Analizar ocio por separado. Una ampliación factual posible sería preguntar por franjas de disponibilidad T0 y calcular su intersección definida, por ejemplo número de franjas semanales comunes. Esa intersección sería una variable observada, no un factor psicológico ni tiempo efectivamente compartido. Las franjas todavía no están recogidas y no se añaden al cuestionario por esta propuesta.

**¿Variable latente nueva?** No se necesita un factor «compatibilidad horaria». Para la explicación durante la relación cabría **Coordinación cotidiana**, con indicadores de ajuste de planes y organización conjunta. Debe distinguirse de las condiciones físicas del calendario y de la evaluación global de la relación.

**Propuesta de contraste:** investigar oportunidades de encuentro y combinaciones de hábitos; mantener abierto el signo cuando no existe una hipótesis de perfil concreta.

## 7. E05 — Intereses compartidos y experiencias de la pareja

**Hipótesis de trabajo:** compartir un interés podría facilitar algunas actividades conjuntas, pero no basta para anticipar satisfacción. También es plausible que intereses diferentes permitan experiencias enriquecedoras.

**Fuente del proyecto:** N03 considera la autoexpansión como alternativa al supuesto de semejanza siempre favorable. LOCAL-07 añade un límite predictivo a los índices de similitud. Es fundamento para contrastar mecanismos rivales, no evidencia de que sumar aficiones coincidentes cause satisfacción.

**Razonamiento propuesto.** Disfrutar ambos de la naturaleza puede facilitar excursiones si hay tiempo, accesibilidad y deseo de compartirlas. Dos aficionados al cine pueden preferir disfrutarlo por separado. Además, alguien puede descubrir una afición gracias a su pareja. La oportunidad de hacer algo juntos, su realización y la experiencia que produce son tres cosas diferentes. El inventario solo cubre la primera de forma parcial.

**Variables actuales:** los trece indicadores `interes_*`. Mascotas es uno de ellos; expresa interés, no tenencia factual. Un bloque no respondido se conserva ausente, no como trece negativas.

**Incorporación propuesta.** Para un dominio preseleccionado, utilizar `I_H`, `I_M` e `I_H × I_M`, siendo cada I una respuesta 0/1. Los dos niveles distinguen afición propia/de la pareja; el producto representa la asociación adicional de que ambos la indiquen. Eso contrasta una oportunidad conjunta, no una ventaja general de semejanza —ambos sin interés también son semejantes—. Repetirlo para los trece dominios crearía demasiados términos sin priorización.

Una suma de coincidencias positivas solo podría usarse como **índice observado definido**, con cobertura y pesos justificados, no como escala reflexiva. Su interpretación debe considerar cuántos intereses indica cada miembro: quienes seleccionan muchos tienen más oportunidades de coincidir. No se propone Jaccard como predictor único de compatibilidad.

**¿Variable latente nueva?** Para explicar el proceso cabría **Autoexpansión relacional percibida**, con indicadores de aprendizaje, perspectivas y experiencias nuevas a través del vínculo. Es distinta de compartir intereses y exige medida nueva durante la relación. La posible ruta `intereses T0 → autoexpansión → satisfacción` se mantiene exploratoria, incluida la dirección de su primer tramo.

## 8. E06 — Preferencias previas y características de la pareja

**Hipótesis de trabajo:** el encaje entre una preferencia previa de H y una característica de M podría asociarse con `S_H`; el encaje de M con H es otra relación. No se identifica con la semejanza de las preferencias de ambos.

**Fuente del proyecto:** N03 distingue preferencias declaradas y respuestas a personas reales. Es una cautela central: un encaje que parece atractivo al describir un perfil no garantiza mejores resultados con la persona. N02, en su resumen editorial, también limita la predicción del deseo específico; no evalúa directamente la satisfacción RAS posterior.

**Razonamiento propuesto.** Una condición que la persona consideraba necesaria puede influir en su disposición a convivir con una característica concreta. El efecto no tiene por qué ser lineal: aceptar una edad dentro de un intervalo no implica preferir siempre a quien se acerque a su centro. Algunas condiciones funcionan como límites de aceptación y otras como prioridades flexibles. Además, el recuerdo de lo deseado puede adaptarse a la pareja actual. Hay que separar el valor de una característica en general del beneficio particular de que encaje con lo que esa persona pedía.

| Preferencia del inventario | Perfil que haría falta comparar | Precaución |
| --- | --- | --- |
| `preferencia_edad_min/max` | Edad T0 del otro miembro | Intervalo de aceptación, no punto ideal ni diferencia absoluta entre edades |
| `distancia_maxima_km` | Distancia previa comparable | Zona no aporta automáticamente kilómetros; no pedir direcciones exactas para resolverlo |
| `preferencia_hijos` | Depende de si pregunta por deseo futuro o hijos ya existentes | Solo comparar con `deseo_hijos` si su significado es deseo futuro; para hijos existentes falta el perfil factual pertinente |
| `preferencia_ocio_nocturno_pareja` | Frecuencia previa del otro | Cotejar categorías y qué se acepta |
| `preferencia_mascotas` | Perfil factual definido de convivencia/tenencia | `interes_mascotas` no lo sustituye |
| `preferencia_rutina_pareja` | Conducta rutinaria factual bien definida | `horario_vital` no es equivalente por su nombre |
| `preferencia_valor_familia_pareja` | Prioridad familiar del otro en métrica compatible | Aclarar conjunto de categorías aceptadas frente a intensidad del valor |

**Incorporación propuesta.** Elegir un dominio con datos suficientes, conservar preferencia y perfil factual e incluir su combinación direccional. Para rangos/categorías, definir aceptación por contenido; para una preferencia y un perfil realmente métricos, estudiar interacción o superficie preservando niveles. Los dos resultados incluyen los ajustes pertinentes de H→M y M→H con coeficientes libres. Una característica deseable para casi todos no debe confundirse con un efecto personalizado de encaje.

**¿Variable latente nueva?** No es necesaria para el ajuste factual. No agrupar edad, mascotas y ocio como indicadores reflexivos de un factor «pareja ideal». Tampoco recomiendo añadir «cumplimiento global de expectativas» para explicar RAS: puede solaparse con el contenido del propio resultado. Los perfiles factuales ausentes son un pendiente de definición, no evidencia latente recuperable por PLS.

## 9. E07 — Gestión previa de los desacuerdos y satisfacción

**Hipótesis de trabajo:** una mayor disposición previa a gestionar los desacuerdos de forma constructiva podría asociarse con satisfacción posterior propia y de la pareja. Las categorías actuales de estilo no equivalen todavía a esa puntuación.

**Fuente del proyecto:** LOCAL-14 permite distinguir procesos vinculados a apego; LOCAL-06 identifica conflicto dentro de resultados predictivos en parejas existentes. El paso desde esos procesos a una disposición recordada anterior es una inferencia adicional, no una validación del ítem `estilo_conflicto`.

**Razonamiento propuesto.** Escuchar, aclarar el desacuerdo y negociar podrían facilitar acuerdos ante fricciones. No obstante, la forma de actuar puede depender del otro miembro y del asunto. Una persona que evita discutir en unas situaciones puede afrontar otras activamente. La ausencia de discusiones tampoco prueba una buena gestión: podría reflejar silencio o poca interacción. La combinación de respuestas de ambos es relevante y no queda resumida por una única etiqueta individual.

**Variable actual:** `estilo_conflicto_H/M`, nominal. Usarla mediante indicadores de categoría y efectos actor/pareja; añadir combinaciones solo si la muestra y la hipótesis lo permiten. No ordenar arbitrariamente categorías de 1 a 5, ni tratar una combinación «demanda-retirada» como si estuviera observada por tener dos autodescripciones generales.

**¿Variable latente nueva?** Si se quiere medir una disposición psicológica, la opción más defendible de este banco es **Gestión constructiva del desacuerdo T0**, con varios indicadores conductuales del mismo dominio y referente previo claro. Se necesitan una escala apropiada, comprensión y evaluación de medida; los ejemplos de la sección siguiente no constituyen una escala validada.

**Incorporación propuesta.** Para un factor nuevo `G_H/G_M`, añadir cuatro rutas: `G_H → S_H`, `G_M → S_M` (actor) y `G_M → S_H`, `G_H → S_M` (pareja), con efectos libres por rol. No suponer que la gestión constructiva sea exactamente el inverso de hostilidad o retirada. Si se mide conducta durante esta relación, pasa al módulo explicativo posterior y no al predictor T0.

## 10. Variables latentes nuevas: menú acotado y carga

Ninguna de estas cinco medidas está actualmente disponible como escala validada del banco. **No propongo administrar las cinco.** Se muestran para decidir qué mecanismo merece medirse y qué coste tendría.

Los contenidos siguientes son **borradores de indicadores por desarrollar**, no textos originales de los autores, instrucciones finales o ítems que puedan sumarse desde hoy. Contar con tres preguntas no demuestra unidimensionalidad, fiabilidad o validez.

| Candidato | Periodo y utilidad | Tres contenidos de indicadores propuestos | Riesgo que revisar |
| --- | --- | --- | --- |
| `CM`: Coordinación de metas percibida | Posterior, mecanismo de E01 | Explicitar prioridades; negociar decisiones futuras; coordinar planes ante prioridades distintas | No confundir proceso de acuerdo con coincidencia de deseos ni compromiso |
| `RC`: Respuesta a necesidades de cercanía | Posterior, mecanismo de E02 | Atención al pedir contacto; escucha al solicitar cercanía; disponibilidad emocional ante peticiones | Solapamiento con apoyo, apego y necesidades en RAS; evitar preguntas de satisfacción general |
| `CC`: Coordinación cotidiana | Posterior, mecanismo de E04 | Organizar momentos comunes; ajustar planes; resolver cambios de agenda | Diferenciar capacidad coordinadora de tiempo disponible y resultado satisfecho |
| `AE`: Autoexpansión relacional percibida | Posterior, mecanismo de E05 | Aprender cosas nuevas; ampliar perspectivas; descubrir experiencias a través del vínculo | No confundir crecimiento vivido con aficiones coincidentes o agrado global |
| `GC`: Gestión constructiva del desacuerdo | T0 habitual previo, extensión de E07 | Escuchar antes de responder; aclarar necesidades; buscar acuerdos en desacuerdos | Referente previo, personas sin experiencia previa, recuerdo y posible multidimensionalidad |

El supuesto reflexivo sería que una disposición/proceso definido se manifiesta en esas respuestas. Si los contenidos forman facetas diferentes, no se fuerzan a un factor solo por conveniencia. Primero se busca una medida validada pertinente; si se desarrollan ítems propios, se aplican revisión de contenido, comprensión y evaluación empírica. [F110SEM-06: Boateng et al.](https://doi.org/10.3389/fpubh.2018.00149).

Una extensión de tres ítems por miembro añade **seis respuestas por díada**. Las cinco añadirían 30 a las 58 psicométricas actuales: **88 respuestas**, sin contar las demás preguntas. Es una consecuencia de carga, no una recomendación ni un tiempo estimado de administración.

**Prioridad propuesta:** si el objetivo sigue siendo predecir desde T0, investigar primero E07 con una medida apropiada y E02/E01 con datos observados bien definidos. Reservar los procesos posteriores para una pregunta explicativa específica. E03 merece un dominio preseleccionado; E04 necesita mejores datos de disponibilidad; E05/E06 requieren evitar índices globales y completar significados/perfiles. Esta priorización es una propuesta para revisión, no una selección empírica ejecutada.

## 11. Cómo incorporar un módulo al PLS-SEM

### 11.1. Especificación de la medida antes de las flechas

| Tipo de información | Representación | Qué no debe suponerse |
| --- | --- | --- |
| Categoría, conteo o perfil factual | Variable observada; indicadores de categorías cuando corresponda | El código numérico no crea una escala psicológica |
| Índice con componentes definidos, por ejemplo franjas comunes | Cálculo observado con significado y pesos explícitos | Una puntuación única no se convierte en factor por dibujar un óvalo |
| Compuesto formativo realmente definido | Componentes → compuesto; justificar cobertura/pesos y colinealidad | No imponer alfa/AVE reflexivos ni eliminar componentes por baja correlación |
| Factor psicológico reflexivo nuevo | Factor → indicadores del mismo dominio, tras comprobar su medida | Tres columnas no garantizan la existencia del factor |

La distinción entre factor común y compuesto procede de F110SEM-03 y F110SEM-04. PLS estándar y PLSc no son nombres intercambiables. Si la interpretación es de factores comunes, revisar la corrección consistente y sus supuestos; no anunciar que PLSc soluciona cualquier error correlacionado o la ordinalidad. [Hair et al., 2021](https://doi.org/10.1007/978-3-030-80519-7_1); [Dijkstra y Henseler, 2015](https://doi.org/10.25300/MISQ/2015/39.2.02).

Una variable observada puede introducirse mediante un bloque de un indicador si el programa lo exige. Eso no estima por sí solo un factor latente libre de error: trata ese indicador según las convenciones del algoritmo. La corrección de fiabilidad necesita información defendible; no se fija una fiabilidad inventada.

### 11.2. Estructura actor/pareja y módulos

Para un predictor individual `X`, la propuesta mínima conserva:

`S_H = intercepto_H + a_H·X_H + p_H·X_M + otros predictores predefinidos + error_H`

`S_M = intercepto_M + a_M·X_M + p_M·X_H + otros predictores predefinidos + error_M`

`a` identifica asociación actor y `p`, pareja. La extensión nueva se añade a un modelo base **ya revisado**, manteniendo medida y objetivo comparables. Los predictores previos no se eligen como controles automáticos: ajustar por un mediador o una consecuencia de la ruptura puede cambiar la pregunta o introducir sesgo.

E01/E04: categorías y combinaciones; E02: deseos/capacidad y sus interacciones dirigidas; E03: un valor y, si procede, su superficie; E05: niveles binarios y producto de un interés; E06: preferencia/perfil y ajuste direccional; E07: categorías o el nuevo factor `GC` cuando exista una medida aceptable. Son siete **alternativas modulares**, no una orden de acumularlas en una sola ecuación.

### 11.3. Superficie para un mismo valor comparable

Para un dominio preseleccionado y una métrica común, definir `x = valor_H − c`, `y = valor_M − c`, con el **mismo centro c**. En predicción, obtenerlo solo en entrenamiento. Añadir a cada ecuación `x`, `y`, `x²`, `xy`, `y²`:

`S_r = b0_r + b1_r·x + b2_r·y + b3_r·x² + b4_r·xy + b5_r·y² + ...`

Para la ecuación de M se conserva esta convención de coordenadas H/M; no se intercambian etiquetas sin ajustar la interpretación. Se evalúa la superficie y la incertidumbre de sus características, no solo el producto `xy`. Las combinaciones habituales de coeficientes son `a1=b1+b2`, `a2=b3+b4+b5`, `a3=b1−b2`, `a4=b3−b4+b5`. Un `a4` negativo no basta: comprobar posición/orientación de la cresta, niveles y soporte observado. [F110SEM-02](https://doi.org/10.1002/per.2169).

Si el programa estandariza cada término por separado, recuperar coeficientes en la **métrica común de construcción** antes de aplicar esas combinaciones. No sumar sin más betas estandarizadas de niveles, cuadrados y productos. No se presenta esto como un algoritmo PLS especial ya implementado: es una especificación polinómica que requiere estimación y remuestreo adecuados.

### 11.4. Procesos posteriores e indirectos

Una futura pregunta explicativa podría proponer `combinación T0 → proceso posterior → satisfacción`. Debe conservar la ruta directa si se estudia una mediación parcial y especificar actor/pareja para cada tramo. Sin precedencia temporal e identificación, el producto de coeficientes es una asociación indirecta, no un mecanismo causal demostrado.

Para evitar circularidad, no medir un supuesto mediador con frases como «estoy satisfecho con lo que me aporta» o «cumple mis expectativas», si esos contenidos ya forman parte del objetivo RAS. Revisar contenido y validez discriminante, no solo significación de flechas. [F110SEM-05: Henseler et al.](https://doi.org/10.1007/s11747-014-0403-8).

### 11.5. Pasos prácticos y evaluación

1. **Elegir una pregunta y un módulo**, con categorías, roles, periodo y contraste explícitos. No desplegar todos para buscar el menor p.
2. **Cerrar el banco de medida**: copia RAS y ECR, inversiones, referentes, omisiones; evaluar contenido y medida antes de interpretar la estructura. Los factores nuevos requieren trabajo propio.
3. **Preparar una fila por relación** con columnas H/M. Convertir nominales en indicadores, verificar celdas, rangos, colinealidad y perfiles ausentes. Los IDs no entran como predictores.
4. **Representar los bloques**: escalas reflexivas, compuestos definidos y observados según su naturaleza; añadir las rutas del módulo a los dos resultados, con parámetros libres por rol.
5. **Comparar PLS/PLSc de forma justificada** y documentar el tratamiento ordinal. Las 250–400 relaciones previstas no garantizan potencia para un modelo con muchos términos. Simular el módulo con la calidad de medida y dependencia esperadas antes de fijar su complejidad.
6. **Remuestrear unidades independientes**. Una fila completa preserva H/M cuando las relaciones son independientes. Si una persona aparece en varias relaciones, emplear componentes de personas y un plan de bootstrap por conglomerados viable. No asumir que el bootstrap automático por filas hace esa corrección. Reestimar preprocesamiento, pesos y modelo dentro de cada réplica pertinente.
7. **Comparar efectos por rol en el mismo remuestreo**, estimando `a_H−a_M` o `p_H−p_M`. Que uno sea significativo y otro no no demuestra diferencia. H y M no son dos grupos independientes para un MGA convencional; la comparabilidad de medida por roles se estudia preservando el emparejamiento.
8. **Evaluar calidad de medida y estructura**: contenido/cargas/fiabilidad/validez discriminante para reflexivos; cobertura, pesos y colinealidad para formativos; coeficientes e intervalos para las rutas. No eliminar preguntas solo para mejorar un corte numérico.
9. **Evaluar aportación predictiva fuera de muestra**, con personas disjuntas, baselines y selección dentro de train. Usar el mismo criterio T1 y calibración comparable entre módulos: si cada modelo redefine el score RAS para favorecer sus X, la comparación de predicción cambia también de objetivo. La suma/media RAS verificada sería un comparador observado; no se adopta como Q por esta nota.

La [documentación de bootstrap de SmartPLS](https://smartpls.com/documentation/algorithms-and-techniques/resampling-and-inference/bootstrapping/) describe el remuestreo de casos estándar; el agrupamiento por personas es una exigencia del diseño del TFG que debe programarse o comprobarse aparte. La [documentación PLSc](https://smartpls.com/documentation/algorithms-and-techniques/core-algorithm/consistent-pls/) explica su corrección, no una solución general a dependencia, falta de validez o causalidad.

**Límite importante al trasladar el AFC/APIM previo:** el PLS de caminos estándar no reproduce automáticamente la covarianza de perturbaciones `RAS_H ~~ RAS_M` ni los errores de ítems homólogos del AFC diádico. El remuestreo conjunto ayuda a la inferencia bajo el diseño adecuado, pero no especifica esas covarianzas de medida. Mantener el AFC diádico y un APIM CB-SEM como referencia; comprobar capacidades del software antes de afirmar equivalencia entre ambos modelos. No se añaden flechas recíprocas entre satisfacciones para suplir esa limitación.

## 12. Matriz de decisión resumida

| Hipótesis | Ampliación inmediata posible con el inventario | Latente nueva necesaria | Pendiente principal |
| --- | --- | --- | --- |
| E01 | Combinaciones categóricas de un proyecto | No; `CM` solo como proceso posterior opcional | Evidencia específica, categorías y tamaño de celdas |
| E02 | Deseos/capacidad de ambos y combinación dirigida | No; `RC` posterior opcional | Unidades comunes y referente de las preguntas |
| E03 | Niveles de un valor; superficie si la métrica lo permite | No | Hipótesis de dominio y tratamiento ordinal |
| E04 | Perfiles de horario/ocio, con límites | No; `CC` posterior opcional | Distinguir horario de disponibilidad; faltan franjas |
| E05 | Un interés binario de ambos y producto | No; `AE` posterior opcional | Interés no equivale a actividad compartida |
| E06 | Un ajuste direccional con perfil factual completo | No | Semántica de preferencias y perfiles ausentes |
| E07 | Categorías de estilo, sin orden artificial | `GC` solo si se quiere medir una disposición latente | Medida apropiada y temporalidad |

**Conclusión de trabajo:** justificar una extensión significa identificar qué información puede sostenerla y qué resultado la refutaría, no multiplicar óvalos. Estas propuestas siguen siendo exploratorias y no cambian de nivel por aparecer en un diagrama PLS-SEM.

## 13. Trazabilidad y documentación asociada

Fuentes metodológicas reutilizadas: N12 (APIM), N26/N28 (evaluación y selección), PTB-06/F118-03 (potencia/simulación), F110SEM-02/03/04/05/06/08/09. Se conservan sus alcances de lectura en el [catálogo](../../02_bibliografia_y_estado_del_arte/catalog.json). No se declara lectura íntegra nueva de las referencias citadas por las revisiones ni se cuentan como estudios independientes.

La consulta nueva focal de N03 comprende el cuerpo editorial accesible: apartados de preferencias declaradas, modelos relacionales, actitudes/valores y autoexpansión. Se registra como ampliación de evidencia, manteniendo el estado de lectura del usuario y los 75 registros bibliográficos. E01/E04 conservan una laguna de evidencia directa; se explicita en vez de rellenarla con una afirmación causal.

Recursos del proyecto: [inventario extraído](mapa_constructos_pls/SOURCE_METADATA.json), [marco de constructos](ITEM_SELECTION_PLS_THEORY.md), [guía de escalas](../../03_diseno_metodologico_y_datos/SCALES_AND_SCORING_GUIDE.md), [F1.19](../../03_diseno_metodologico_y_datos/F1_19_ITEM_SELECTION_PROTOCOL.md), [F1.20](../../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md), [SEM H/M](SEM_DYADIC_HM.md), [síntesis SEM/PLS](../../02_bibliografia_y_estado_del_arte/SEM_PLS_UPDATE_2026-12-07.md), [alcance](../../01_gestion_y_alcance/PROJECT_SCOPE.md) y [decisiones](../../01_gestion_y_alcance/DECISIONS.md).

DEC-053 registra el encargo de explorar medida y módulos concretos, precisando el límite anterior de DEC-051/052. No ratifica las extensiones, indicadores o mediaciones como modelo final. Se conservan el anteproyecto, siete objetivos, cuatro entregables, diez fases y 296 horas; no se publica Forms, se recoge, estima con personas o sustituye el stack principal.
