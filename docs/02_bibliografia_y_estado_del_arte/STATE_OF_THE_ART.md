# Estado del arte: predicción de calidad relacional y recomendación de emparejamientos

**Exploración posterior — 09-12-2026 (DEC-053):** [E01–E07: teoría, medida y posibles módulos PLS-SEM](../08_archivo_historico/exploracion_sem_pls/LEVEL_C_HYPOTHESES_PLSSEM.md). Amplía la consulta focal de N03 y distingue fuente, derivación y laguna de evidencia directa. Se reutilizan 75 registros; no se adopta el modelo final ni se modifica el estado Borrador del capítulo.

**Ampliación de hipótesis — 07-12-2026 (DEC-052):** [banco de relaciones candidatas](../08_archivo_historico/exploracion_sem_pls/CANDIDATE_CAUSAL_RELATIONS.md) derivado de las fuentes ya catalogadas. Diferencia diez hipótesis de apego/personalidad y siete preguntas exploratorias; las relaciones están propuestas para revisión, sin causalidad identificada o modelo PLS adoptado. No se añaden referencias ni se alteran estados de lectura. La restricción histórica de DEC-051 queda precisada por esta petición posterior.

**Ampliación vigente — 07-12-2026:** se incorporan medida/SEM diádico, APIM, DRSA y PLS-SEM candidato en §§16–24, con decisiones DEC-047–051 y nueve referencias nuevas. Se conserva el cuerpo23-10 como historial; catálogo actual75. El capítulo sigue Borrador, sin modelo PLS diseñado, Q ratificado o datos reales. [Detalle y cobertura](SEM_PLS_UPDATE_2026-12-07.md).

Síntesis crítica de F1.10. Versión de trabajo del 23 de octubre de 2026, preparada para su revisión académica. Marco: anteproyecto presentado; calidad relacional como objetivo principal, atracción visual complementaria y Modern Hopfield experimental.

## 1. Delimitar el problema antes de comparar algoritmos

La bibliografía del proyecto permite fundamentar un sistema experimental de predicción y recomendación, pero no ofrece una solución ya validada para elegir parejas duraderas entre desconocidos. Su aportación principal consiste en mostrar qué partes del problema disponen de evidencia y dónde cambia la pregunta: estimar satisfacción en una relación existente, anticipar interés por una persona y ordenar candidatos requieren resultados observados y diseños de evaluación diferentes. Una mejora en cualquiera de esas tareas no demuestra automáticamente una mejora en las demás.

La revisión de [Finkel et al. (2012)](https://doi.org/10.1177/1529100612436522) distingue acceso a posibles parejas, comunicación y selección algorítmica. Su crítica a la evidencia comercial disponible en 2012 ayuda a separar la utilidad de facilitar encuentros de la demostración de que un procedimiento produce mejores relaciones. No constituye una evaluación de todas las plataformas actuales ni una prueba de imposibilidad de la predicción. Para este TFG, su consecuencia es definir una aportación verificable: qué resultado se intenta anticipar, con qué información y frente a qué comparación.

Conviene distinguir cuatro conceptos. La **satisfacción** es la evaluación que una persona hace de su relación. El **atractivo consensuado** recoge cuánto suele gustar una persona o imagen a varios evaluadores. La **preferencia específica** representa el interés particular de un evaluador por un candidato, más allá de tendencias generales. El **interés bilateral** exige considerar ambas direcciones. En esta síntesis, «compatibilidad» designa el problema predictivo del anteproyecto; no se trata como una propiedad psicológica única directamente observada por todos los estudios.

El metaanálisis del modelo de inversión de [Le y Agnew (2003)](https://doi.org/10.1111/1475-6811.00035) añade otra distinción: satisfacción, inversiones, alternativas y compromiso están relacionados, pero no son intercambiables. Permanecer o romper no constituye por sí solo una medida de calidad. Por tanto, duración, continuidad e interés inicial no deben sustituir sin justificación la etiqueta del estudio principal.

## 2. Qué se ha predicho sobre la calidad de relaciones ya formadas

[Großmann, Hottung y Krohn-Grimberghe (2019)](https://doi.org/10.1371/journal.pone.0213569) utiliza Elastic Net y seguimiento a cuatro años para predecir resultados relacionales a partir de personalidad. El análisis final comprende 192 personas, no 192 parejas independientes. El modelo global alcanza aproximadamente R² = 0,37; no obtiene evidencia de una mejora incremental consistente de pareja y similitud sobre las variables del actor. Eso no significa que todas las cifras de sus modelos sean idénticas. El estudio justifica contrastar conjuntos de predictores y regularizar modelos complejos, pero sus relaciones ya existían al medir la información inicial. Además, 27 casos incorporan personalidad de un miembro recogida en el seguimiento. Su rendimiento no es una estimación de lo que conseguirá el TFG con desconocidos, escalas breves o información estrictamente anterior a la relación.

[Joel et al. (2020)](https://doi.org/10.1073/pnas.1917036117) amplía la evidencia mediante Random Forest en 43 estudios longitudinales, con 11.196 parejas. Las percepciones específicas de la relación predicen mejor su calidad que las diferencias individuales, y el cambio resulta mucho menos predecible que el nivel. El resultado de hasta un 45% de varianza al inicio de los estudios utiliza información de relaciones ya existentes; no equivale a un 45% de parejas correctamente recomendadas. Que los rasgos no añadan capacidad cuando se conocen percepciones relacionales tampoco demuestra que carezcan de utilidad cuando solo se admite información previa.

Ambos trabajos respaldan la investigación predictiva y, a la vez, acotan su traslado al anteproyecto. La similitud no puede darse por beneficiosa antes de evaluarla. Tampoco deben eliminarse de antemano las variables del otro miembro por la ausencia de incremento en determinadas comparaciones. La pregunta defendible es si los bloques del par mejoran la predicción fuera de muestra respecto a referencias individuales, bajo el protocolo concreto del TFG.

En el proyecto, T0 se reconstruirá después de conocer parte o todo el desenlace. Este diseño difiere de medir las características prospectivamente antes del encuentro. Como inferencia metodológica propia, un modelo histórico estima asociaciones en las relaciones que llegaron a formarse y fueron observadas; no identifica directamente qué habría ocurrido con todos los pares que nunca se conocieron. Separar personas entre entrenamiento y prueba ayuda a evaluar generalización dentro de ese contexto, pero no elimina selección de parejas ni reconstrucción sesgada del pasado. La aplicación a desconocidos continúa siendo una hipótesis de traslado que necesita evidencia adicional.

## 3. Medición de personalidad, apego y satisfacción

La calidad del resultado observado precede a la elección del algoritmo. [Funk y Rogge (2007)](https://doi.org/10.1037/0893-3200.21.4.572) desarrolla el Couples Satisfaction Index mediante teoría de respuesta al ítem con 5.315 participantes. Sus versiones de distinta longitud ofrecen evidencia de precisión para satisfacción individual. El estudio es transversal y no comprobó directamente si participaron ambos miembros de una relación: no valida una agregación de dos respuestas, un uso retrospectivo en exparejas ni una adaptación española. CSI-4 es un candidato fundamentado, cuya selección corresponde a la comparación instrumental de F1 y al acuerdo posterior.

En personalidad, [Soto y John (2017)](https://doi.org/10.1016/j.jrp.2017.02.004) estudia BFI-2-S y BFI-2-XS, de 30 y 15 ítems, frente al instrumento completo de 60. Las formas breves conservan parte de sus propiedades a cambio de precisión; XS no se recomienda para facetas. La recomendación de los autores de utilizar el completo cuando sea viable impide presentar la brevedad como superioridad general. Para el TFG, la decisión debe equilibrar precisión, número de constructos y carga bilateral, con una versión española identificada y sin presuponer validez retrospectiva.

La elección de apego requiere atender al objeto de la pregunta. [Fraley et al. (2011)](https://doi.org/10.1037/a0022898) distingue representaciones generales y específicas de cada vínculo. Una medida referida a esta pareja puede relacionarse estrechamente con resultados de esa relación, pero no por ello constituye una entrada válida anterior al inicio. [Guzmán-González et al. (2020)](https://doi.org/10.1186/s41155-020-00145-w) aporta evidencia psicométrica del ECR-12 español en seis muestras chilenas, con una excepción de invariancia parcial en la muestra gay/lésbica. Esa evidencia no demuestra equivalencia automática en España ni legitima cambiar las instrucciones para reconstruir T0 sin examinar sus consecuencias.

Los metaanálisis de [Candel y Turliuc (2019)](https://doi.org/10.1016/j.paid.2019.04.037) y [Li y Chan (2012)](https://doi.org/10.1002/ejsp.1842) respaldan asociaciones negativas entre inseguridad de apego y distintos resultados relacionales. El primero distingue asociaciones del actor y de la pareja; el segundo muestra que ansiedad y evitación se relacionan de forma diferente con satisfacción, apoyo, conexión y conflicto. Son antecedentes para incluir dimensiones candidatas, no para asignar destinos a tipos de personas. Predominan asociaciones observacionales; justificar una variable no equivale a demostrar su aporte incremental en un modelo predictivo. Los metaanálisis tampoco deben sumarse como si fueran estudios primarios independientes, pues sus muestras pueden solaparse.

La agregación bilateral plantea un problema adicional de validez. Dos puntuaciones individuales válidas no producen automáticamente una escala de calidad del par validada. Media aritmética, mínimo y medias geométrica o armónica priorizan aspectos diferentes del acuerdo y el desequilibrio. La armónica utilizada en recomendación recíproca penaliza unilateralidad, pero su procedencia no valida agregar satisfacción psicométrica del mismo modo. Además, la media armónica depende del origen de la escala: normalizar respuestas no demuestra que exista un cero absoluto ni que sus cocientes tengan significado psicológico. Esta objeción matemática exige justificar la operación, no descartar o aceptar una fórmula por costumbre. Esta conclusión surge de comparar constructos y operaciones de los estudios, no de un experimento que haya resuelto el target del proyecto. Deben conservarse las respuestas individuales antes de agregar y explicitar la interpretación de la regla elegida. Una salida de trabajo 0–100 no es una probabilidad de éxito.

## 4. Datos de dos personas y datos de muchas valoraciones

El APIM permite distinguir la relación entre características propias y resultado propio de la asociación entre características de una persona y resultado de su pareja. [Kenny y Ledermann (2010)](https://doi.org/10.1037/a0019651) desarrolla patrones de efectos diádicos y [Li y Huang (2010)](https://journal.psych.ac.cn/xlkxjz/EN/abstract/abstract2121.shtml) ofrece una introducción al marco. Para este último se ha consultado el resumen inglés; no se atribuye lectura crítica al cuerpo chino. APIM fundamenta conservar quién responde y reconocer dependencia; no determina la fórmula de Q ni transforma asociaciones en causas.

En valoraciones cruzadas, [Back y Kenny (2010)](https://doi.org/10.1111/j.1751-9004.2010.00303.x) presenta el Social Relations Model, que separa tendencias del evaluador, deseabilidad del evaluado y componente particular de la díada. Un sistema podría acertar quién suele gustar a todo el mundo sin identificar preferencias específicas. Esa distinción justifica baselines generales y personales en el experimento visual. Su identificación exige un diseño cruzado adecuado; con una única observación por díada el componente relacional se confunde con error. No basta con disponer de muchas filas.

La implicación para el proyecto es doble. Las respuestas A y B de una relación no son dos relaciones independientes. Si una persona aparece en varias relaciones, la dependencia se extiende más allá de cada pareja. Del mismo modo, cientos de valoraciones de un grupo reducido no representan cientos de identidades nuevas. Estas observaciones conducen a diseñar unidades de muestreo y validación coherentes, sin imponer APIM o SRM como arquitectura obligatoria del predictor.

## 5. Atracción inicial: resultados aparentemente contradictorios

[Joel, Eastwick y Finkel (2017)](https://doi.org/10.1177/0956797617714580) intenta anticipar deseo después de citas rápidas mediante rasgos y preferencias declarados antes de encontrarse. Sus modelos recuperan parte de las tendencias generales de desear y ser deseado, pero no predicen de forma útil el componente específico de la díada, pese a que este existe en los datos. Incluye pruebas entre muestras, además de estimaciones propias de Random Forest. Es evidencia crítica contra prometer personalización a partir de cualquier cuestionario; no demuestra imposibilidad universal ni evalúa la etiqueta histórica de calidad del TFG.

[Baxter et al. (2022)](https://doi.org/10.1073/pnas.2206925119) estudia tres muestras con 559 participantes y más de 6.600 citas. Las impresiones específicas y la deseabilidad consensuada tras interacciones de tres o cuatro minutos se asocian con interés y conductas posteriores. Este resultado no revoca el anterior: aquí ya se ha observado un encuentro. El desenlace es iniciación o interés posterior, no satisfacción duradera. Las primeras impresiones contienen información que no estaba disponible en el perfil previo.

La comparación resuelve una aparente contradicción importante para el anteproyecto. La presencia de una preferencia específica no implica que pueda anticiparse con las variables escogidas antes del contacto. Y que una impresión temprana prediga continuidad del interés no demuestra que una fotografía aislada anticipe calidad futura. Por ello deben documentarse por separado el momento de las entradas, el momento del resultado y la tarea de generalización.

## 6. Qué puede aportar una representación visual

[Lin et al. (2019)](https://doi.org/10.24963/ijcai.2019/119) propone AaNet y P-AaNet para estimar belleza facial en benchmarks como SCUT-FBP5500. Sus etiquetas agregadas permiten estudiar atractivo promedio; no describen a qué persona concreta le gustará cada rostro. [Todorov y Porter (2014)](https://doi.org/10.1177/0956797614532474) muestra, además, que diferentes imágenes de una misma identidad pueden producir impresiones diferentes. En atractivo, la variación entre personas supera a la variación entre fotos en su primer experimento: el hallazgo no autoriza generalizar a atractivo todos los patrones de otros juicios sociales. La foto y sus condiciones deben considerarse parte de la observación.

[He et al. (2016)](https://doi.org/10.1109/cvpr.2016.90) fundamenta las conexiones residuales de ResNet para facilitar la optimización de redes profundas. [Yosinski et al. (2014)](https://papers.neurips.cc/paper_files/paper/2014/hash/532a2f85b6977104bc93f8580abbb330-Abstract.html) estudia cómo cambia la transferencia según profundidad, especialización y coadaptación de capas. Ambos justifican explorar representaciones preentrenadas, pero sus resultados de reconocimiento de objetos no acreditan rendimiento en atracción. En el TFG, comparar un extractor congelado con ajustes limitados sería una propuesta metodológica proporcionada a la muestra; no una selección de arquitectura ya cerrada por estas referencias.

[Neve y McConville (2020)](https://doi.org/10.1145/3383313.3411476) conecta directamente imágenes y preferencias personales: ImRec aprende de valoraciones positivas y negativas y combina las direcciones. Su evaluación usa matches y rechazos observados de una plataforma. El estudio mejora frente a ciertos baselines y aventaja a LFRR con muy pocos ejemplos, mientras que LFRR lo supera al aumentar el historial. «Pocos datos por usuario» no significa ausencia de historial ni entrenamiento con pocas identidades. Su aportación al TFG es el diseño de personalización y reciprocidad; no una promesa de reproducir sus resultados con 20–40 participantes visuales.

De esta comparación se deriva una distinción operativa: un modelo de atractivo general puede servir como referencia, pero para demostrar personalización se necesita superar referencias que ya capturan popularidad y tendencias del evaluador. La evaluación debe especificar si la persona que valora es conocida, si se permite calibración y si los rostros son nuevos. Las fotos o aumentos de una identidad no deben repartirse como si fueran sujetos distintos.

## 7. Recomendación recíproca y significado de sus métricas

[Palomares et al. (2021)](https://doi.org/10.1016/j.inffus.2020.12.001) organiza los recomendadores recíprocos en torno a estimación de preferencias, combinación de ambas direcciones y evaluación de interés mutuo. Se utiliza su autoría corregida, que incorpora a James Neve. La revisión justifica formular reciprocidad; no demuestra un operador universal ni aporta un único porcentaje de mejora válido para todos los sistemas.

[Pizzato et al. (2010)](https://doi.org/10.1145/1864708.1864747) propone RECON y utiliza perfiles e interacciones para estimar preferencias bilaterales. [Akehurst et al. (2011)](https://www.ijcai.org/Proceedings/11/Papers/367.pdf) combina similitud de perfiles e historial de vecinos en CCR. El artículo de revista de [Pizzato et al. (2013)](https://doi.org/10.1007/s11257-012-9125-0) amplía la discusión a preferencias explícitas e implícitas, actividad, popularidad y transparencia. Estos enfoques muestran que considerar a ambas partes puede mejorar interacciones en sus plataformas. Las preferencias declaradas, la conducta observada y la exposición son señales diferentes, con disponibilidad desigual para personas nuevas.

Las tasas de éxito deben interpretarse con sus denominadores. En CCR, el éxito se calcula sobre recomendaciones con interacciones conocidas; no significa que el mismo porcentaje de todos los candidatos forme parejas satisfactorias. Un candidato no mostrado, una ausencia de respuesta y un rechazo explícito no son etiquetas equivalentes. Por ello, el conjunto histórico de relaciones del TFG no puede convertirse automáticamente en un grafo completo de aceptaciones y rechazos.

[Luo et al. (2022)](https://doi.org/10.1007/s00521-021-06749-2) utiliza grafos, vecinos recíprocos y aprendizaje contrastivo en conjuntos de interacciones mucho mayores que la muestra prevista. Su noción de atractivo describe un papel en la estructura de interacciones, no necesariamente belleza facial; incorporar fotografías figura como trabajo futuro. Es un antecedente de representación y contraste, cuya arquitectura no se vuelve necesaria por ser más reciente o compleja. Sus mejoras deben leerse según los baselines y configuraciones concretos, sin atribuirle superioridad universal.

La consecuencia para la recomendación del TFG es separar la validación del predictor de Q de la validación del ranking. Ordenar por un score y después considerar correcto ese mismo orden porque coincide con el score solo comprueba coherencia o imitación. Para sostener utilidad de recomendación hace falta una referencia independiente y adecuada a la pregunta. Si es interés bilateral, valida interés; si se pretende calidad posterior, requiere ese resultado posterior y un diseño que permita evaluarlo.

## 8. Datos pequeños: modelos, validación e incertidumbre

[Grinsztajn, Oyallon y Varoquaux (2022)](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0378c7692da36807bdec87ab043cdadc-Abstract-Datasets_and_Benchmarks.html) compara árboles y redes en tareas tabulares y aporta motivos para incluir modelos basados en árboles como referencias fuertes. Su benchmark descarta datasets de menos de 3.000 observaciones y no determina qué ganará con 250–400 relaciones dependientes. La combinación de ese trabajo y la regresión regularizada de Großmann respalda comparaciones proporcionadas, no declarar un vencedor previo. Regresión regularizada, Random Forest, Gradient Boosting y XGBoost pertenecen al plan del anteproyecto; Elastic Net sigue siendo una alternativa adicional por justificar.

[Roberts et al. (2017)](https://doi.org/10.1111/ecog.02881) muestra que la validación debe responder a la estructura de dependencia y al escenario de generalización. Agrupar componentes del grafo persona–relación es una adaptación del proyecto de ese principio, no una receta literal del artículo ecológico. Evita compartir personas entre entrenamiento y prueba, pero una componente grande puede limitar el número de grupos. En valoraciones cruzadas densas se necesita un diseño específico para reservar identidades: aplicar mecánicamente el mismo agrupamiento podría dejar una sola componente.

[Cawley y Talbot (2010)](https://www.jmlr.org/papers/v11/cawley10a.html) explica que también puede sobreajustarse el criterio utilizado para seleccionar modelos. Probar muchas alternativas y publicar la mejor cifra de la misma evaluación introduce optimismo. [Varoquaux (2018)](https://doi.org/10.1016/j.neuroimage.2017.06.061) documenta incertidumbre elevada de validación con muestras pequeñas y advierte que la dispersión entre folds puede subestimarla. Sus cifras de neuroimagen no son intervalos para el error de este TFG. Ajuste interno, evaluación exterior y una estimación de incertidumbre coherente con unidades dependientes son implicaciones metodológicas que deben concretarse antes del análisis real.

[Kapoor y Narayanan (2023)](https://doi.org/10.1016/j.patter.2023.100804) aporta una taxonomía de fuga y problemas de reproducibilidad. Para el proyecto, temporalidad, identidades, preprocesamiento y selección requieren auditorías distintas. No toda limitación retrospectiva es el mismo mecanismo de fuga, y corregir una partición no convierte un estudio observacional en causal. Se distingue la publicación final de su preprint, cuyas cifras de artículos revisados difieren; no se mezclan versiones para apoyar una misma afirmación.

En ranking, [Krichene y Rendle (2020)](https://doi.org/10.1145/3394486.3403226) muestra que evaluar con candidatos muestreados puede alterar las comparaciones entre recomendadores. La evidencia consultada combina el resumen original de KDD 2020 y su versión extendida de IJCAI 2021; no se declara lectura íntegra del KDD. Comparar sobre candidatos y cobertura equivalentes resulta necesario para interpretar métricas, además de disponer de relevancia independiente. No debe confundirse el muestreo de evaluación con el utilizado para entrenar.

## 9. Multimodalidad: alinear datos y objetivos antes de fusionar

[Baltrušaitis, Ahuja y Morency (2019)](https://doi.org/10.1109/tpami.2018.2798607) organiza el campo en representación, traducción, alineación, fusión y coaprendizaje. Esta taxonomía permite analizar más que la elección entre concatenar variables o combinar salidas. La utilidad depende de qué información aporta cada modalidad, de su ruido, de su disponibilidad y de si las observaciones se corresponden con el resultado que se pretende explicar.

La implicación específica para el anteproyecto es que un dataset de calidad histórica y otro de atractivo de personas distintas no constituyen por sí solos una validación multimodal de calidad. Tampoco una foto actual representa automáticamente la apariencia al inicio de una relación pasada. Si existen casos y etiquetas compatibles, la comparación tabular/visual/combinación puede comprobar aportación incremental. Si no existen, deben presentarse experimentos relacionados pero separados y limitar las afirmaciones de integración.

Combinar calidad predicha y atracción también puede definir un criterio de ordenación entre objetivos distintos. Esa operación requiere explicar normalización, interpretación y evaluación; no crea una nueva etiqueta observada de calidad. La complementariedad de información es una hipótesis que se contrasta, no una consecuencia automática de añadir una modalidad.

## 10. Hopfield, ranking y asignación global

[Ramsauer et al. (2021)](https://arxiv.org/abs/2008.02217) introduce Modern Hopfield continuo, con memoria asociativa y una actualización relacionada con atención. Sus garantías de recuperación y capacidad dependen de supuestos sobre patrones y separación; el análisis de convergencia se refiere a puntos estacionarios de una energía. Las tareas experimentales del artículo no son de emparejamiento romántico. La evidencia fundamenta estudiar recuperación o representación, no atribuir a la red comprensión automática de reciprocidad ni un óptimo global de parejas.

[Hopfield y Tank (1985)](https://doi.org/10.1007/bf00339943) utiliza redes continuas y penalizaciones para problemas de optimización, ilustrados con el viajante. Su enfoque histórico debe distinguirse de la memoria asociativa moderna. Un atractor es un concepto matemático; no constituye evidencia de atracción humana. La motivación de considerar a ambas personas procede de la literatura recíproca y el fundamento técnico de la red procede de su formulación computacional: conectar ambas líneas requiere especificar el experimento.

[Kuhn (1955)](https://doi.org/10.1002/nav.3800020109) y [Jonker y Volgenant (1987)](https://doi.org/10.1007/bf02278710) fundamentan métodos de asignación lineal para optimizar un objetivo global bajo una formulación válida. [Gale y Shapley (1962)](https://doi.org/10.1080/00029890.1962.11989827) estudia estabilidad mediante aceptación diferida: evitar pares bloqueantes no equivale a maximizar la suma de pesos, y el resultado favorece al lado proponente entre las soluciones estables. La bipartición, las preferencias, la elegibilidad y la posibilidad de no asignar deben justificarse. No procede crear dos copias artificiales de la misma población para eludir esas condiciones.

Por tanto, recuperación, ranking y asignación son comparaciones relacionadas pero diferentes. Hopfield puede compararse con recuperación por similitud o puntuación directa usando los mismos candidatos. Un solver exacto evalúa un objetivo de asignación cuando corresponde. La estabilidad precisa preferencias y otro criterio. Ninguna solución óptima respecto a scores predichos acredita por sí misma calidad relacional observada; sería necesario validar tanto el significado del score como el uso que se hace de él.

## 11. Sesgos, exposición y documentación

[Mehrabi et al. (2021)](https://doi.org/10.1145/3457607) distingue fuentes de sesgo en representación, medición y aprendizaje y describe tensiones entre criterios de equidad. [Jin et al. (2023)](https://doi.org/10.1016/j.inffus.2023.101906) extiende el problema a sistemas de recomendación y múltiples partes afectadas. Una persona puede recibir candidatos y aparecer en las listas de otras; el error predictivo y la exposición describen dimensiones diferentes. Igualar exposición sin atender al contexto no demuestra equidad, ni una demo sin uso real permite medir exposición efectivamente recibida.

[Buolamwini y Gebru (2018)](https://proceedings.mlr.press/v81/buolamwini18a.html) documenta disparidades interseccionales en clasificadores comerciales de género. El resultado respalda examinar cobertura y errores desagregados, pero sus tasas no pueden trasladarse a atractivo o compatibilidad y no justifican inferir atributos sensibles de fotografías. En la muestra del TFG, ausencia de diferencias detectadas no prueba ausencia de sesgo: deben informarse tamaños e incertidumbre y evitar conclusiones sobre subgrupos insuficientes.

[Gebru et al. (2021)](https://doi.org/10.1145/3458723) propone documentar motivación, composición, recogida, usos y mantenimiento mediante datasheets; [Mitchell et al. (2019)](https://doi.org/10.1145/3287560.3287596) propone model cards con propósito, evaluación y límites. Son marcos de trazabilidad, no certificados de anonimato, equidad o eficacia. Su aplicación permitirá explicar qué representan los datos históricos y visuales, para qué poblaciones hay evidencia y qué usos quedan sin validar. Las condiciones institucionales, el consentimiento y la gestión privada de datos siguen siendo un trabajo específico del proyecto.

## 12. Posición científica del TFG y cuestiones todavía abiertas

La aportación defendible del proyecto es evaluar de forma reproducible cuánta información aportan variables reconstruidas de T0 a un resultado relacional definido, y estudiar por separado las contribuciones de atracción, reciprocidad y recuperación asociativa. La literatura sostiene investigar esas piezas y compararlas con referencias sencillas. No sostiene prometer éxito romántico ni presentar una arquitectura compleja como prueba de compatibilidad personalizada.

La novedad debe formularse en relación con el protocolo y la evidencia producida, sin afirmar que ningún trabajo previo ha combinado estas técnicas: la búsqueda del proyecto es dirigida y no acredita esa ausencia en todo el campo. Un resultado de escaso incremento de características del par, ausencia de mejora multimodal o rendimiento equivalente de Hopfield también respondería a preguntas válidas, si la comparación fuese adecuada y su incertidumbre estuviera documentada.

La síntesis conduce a cuatro compromisos de interpretación: no confundir el instante inicial de un estudio con el inicio de la relación; no confundir popularidad con preferencia específica; no confundir aceptación bilateral con satisfacción posterior; y no confundir optimización de una función con validación de su significado. Estos compromisos articulan los objetivos del anteproyecto sin decidir todavía instrumentos, fórmula de Q, ventanas T1, pesos de fusión o arquitectura.

## 13. Matriz de contrastes: qué cambia entre los estudios

| Comparación | Diferencia que explica el resultado | Consecuencia para el TFG |
|---|---|---|
| Joel 2017 / Baxter 2022 | Rasgos antes del encuentro frente a impresiones después de interactuar; atracción específica frente a iniciación posterior. | No hay contradicción directa: cambian entradas e instante predictivo. |
| Großmann 2019 / Joel 2020 | Personalidad y resultados posteriores frente a amplios autoinformes de relaciones ya existentes; conjuntos y objetivos diferentes. | No comparar R² como rendimiento del mismo problema ni deducir inutilidad general de los rasgos. |
| CSI / target bilateral | Validación de satisfacción individual frente a una regla de agregación entre miembros. | La segunda necesita justificación propia. |
| AaNet / ImRec | Valoración agregada de belleza frente a preferencia personal apoyada en historial. | Predecir atractivo promedio no demuestra personalización ni funcionamiento sin historial. |
| RECON–CCR–DCRS / calidad histórica | Contactos, respuestas o interacciones frente a satisfacción relacional posterior. | Métricas y negativos observados no son intercambiables con Q o pares no observados. |
| Modern Hopfield / Hopfield–Tank / matching | Recuperación asociativa, optimización mediante energía y asignación bajo restricciones. | Definir objetivos separados y comparadores apropiados. |

Las filas resumen la lectura cruzada de las fuentes citadas en los apartados correspondientes; son interpretación de esta síntesis, no nuevos resultados empíricos.

## 14. Lagunas que afectan al protocolo y cómo se tratarán

| Cuestión pendiente | Evidencia disponible y límite | Trabajo que debe resolverla |
|---|---|---|
| Versiones españolas y condiciones de uso | Los originales de BFI, ECR y CSI no resuelven conjuntamente adecuación española, permisos e instrucciones retrospectivas. | F1.02–04 y cierre de instrumentos con el tutor. |
| Agregación de satisfacción | No se ha identificado en la bibliografía revisada una validación del Q bilateral concreto del proyecto. Esto no prueba inexistencia en toda la literatura. | F1.05 y cierre de target; conservar S_A/S_B y definir sensibilidad. |
| Ventana T1 | Las relaciones actuales y finalizadas pueden referirse a periodos no comparables. | F1.06 y acuerdo temporal. |
| Valores, expectativas, hábitos y conflicto T0 | Su inclusión procede del anteproyecto; las referencias revisadas no validan cada pregunta propia ni cada distancia como compatibilidad. | F1.01/F1.09 y revisión del formulario en F2. |
| Población, faltantes e identidad | La evidencia de otras muestras no define la captación ni resuelve personas repetidas en el proyecto. | F1.07/F1.08 y protocolo institucional. |
| Evaluación de ranking y fusión | Falta todavía una referencia bilateral independiente y correspondencia adecuada entre modalidades. | F1.11/F1.12/F1.14 y desarrollo posterior de EXP-007–009. |
| Textos y versiones con cobertura limitada | N11: resumen inglés, cuerpo chino no revisado; N12: resumen y documentación de autor; N26: fuente editorial, sin lectura íntegra registrada; N30: resumen KDD y extendido IJCAI, sin KDD íntegro. | Consulta focal si se requieren detalles no sustentados; no atribuirles pruebas o protocolos no leídos. |
| Discrepancias documentales | N29: cifras diferentes entre preprint y publicación; LOCAL-09: autoría corregida; LOCAL-14: total de participantes discordante dentro del PDF. | Citar versiones identificadas, mantener corrigendum y omitir la cifra discordante de participantes de LOCAL-14. |
| Generalización prospectiva | No hay todavía resultados del propio TFG ni validación de intervención sobre desconocidos. | Limitar conclusiones; una evaluación adicional futura necesitaría diseño y acuerdo propios. |

Una descarga local pendiente no equivale a ausencia de acceso al texto: los registros del 21–22 de octubre documentan consultas online de varios originales. Por el mismo motivo, disponer de un PDF no implica lectura íntegra ni réplica. La cobertura de cada referencia se conserva en el registro de evidencia asociado a esta síntesis.

## 15. Procedimiento de elaboración y alcance de la revisión

Se ha trabajado con las 42 referencias incorporadas a Bibliografía TFG, el catálogo y las fichas críticas del proyecto, y los 34 registros del repaso guiado. Se han contrastado las afirmaciones centrales en fuentes primarias accesibles y se han identificado versiones y correcciones relevantes. La síntesis organiza evidencia por preguntas y diferencias de diseño; no añade participantes, experimentos ejecutados ni resultados del TFG.

El corpus procede de una selección dirigida y contiene publicaciones de 1955 a 2023. La fecha de elaboración de 2026 no convierte este texto en una búsqueda exhaustiva de todas las publicaciones hasta 2026. No se presenta como revisión sistemática con protocolo exhaustivo, no se han replicado los estudios y no se atribuye revisión del tutor. El trabajo entrega una base argumentada para F1; la selección instrumental, los acuerdos metodológicos y la redacción final de la memoria conservan sus tareas propias.

## 16. Qué cambia al incorporar ecuaciones estructurales

El proyecto ya no necesita preguntar únicamente qué algoritmo predice mejor. Antes debe comprobar **qué significa satisfacción, cómo se mide y qué puede concluirse de las relaciones entre sus medidas y las características personales**. La incorporación de SEM desarrolla DEC-035 y DEC-048; no sustituye los objetivos supervisados, visuales o de emparejamiento del anteproyecto.

Conviene distinguir cuatro trabajos:

| Trabajo | Pregunta | Límite |
| --- | --- | --- |
| Medida | ¿Los indicadores representan los contenidos previstos y son comparables entre miembros? | Un buen ajuste no garantiza validez de contenido o adaptación retrospectiva. |
| Estructura asociativa | ¿Cómo se relacionan características propias y de la pareja con la satisfacción? | Una flecha estadística no demuestra causalidad. |
| Predicción | ¿Se anticipan resultados reservados usando información T0 admisible? | Ajuste dentro de muestra no es rendimiento fuera de muestra. |
| Recomendación | ¿Puede trasladarse lo aprendido a candidatos que no han formado pareja? | Las relaciones observadas no identifican todos los resultados contrafactuales. |

La separación entre medida y estructura tiene un antecedente clásico en [Anderson y Gerbing,1988; F110SEM-01](https://doi.org/10.1037/0033-2909.103.3.411). Su propuesta de dos pasos ayuda a revisar las medidas antes de interpretar rutas. No exige fijar las cargas estimadas como si se conocieran sin error: la especificación aceptada puede reestimarse conjuntamente en el SEM. El estimador ordinal y el tratamiento diádico actuales requieren justificación adicional.

El estado del arte previo sobre Joel, Großmann y recomendación recíproca mantiene su valor: SEM añade preguntas de medición y estructura, pero no convierte evidencia de parejas formadas en una demostración de recomendación eficaz entre desconocidos.

## 17. El banco de preguntas no es un conjunto de factores ya validados

DEC-051 toma `Variables_dtype.xlsx` como banco candidato. Sus nueve familias personales son **contexto previo, proyecto y deseos, cercanía deseada, valores mínimos, intereses, hábitos y conducta, preferencias de la pareja, personalidad y apego**. Satisfacción de la pareja es el objetivo conceptual. Estas carpetas no son automáticamente diez variables latentes unidimensionales ni diez escalas sumables.

La revisión del archivo distingue69 campos originales T0 y7 posiciones RAS T1 por persona, frente a153 filas de inventario y232 columnas en la representación H/M posterior. TIPI aporta10 ítems y5 puntuaciones calculadas; ECR,12 y2; RAS,7 y1. Un score derivado no es una pregunta adicional. El diccionario menciona12 intereses, pero enumera13; hábitos presenta una discrepancia entre `preferencia_rutina` y `horario_vital`. Son incidencias documentales, no justificaciones para eliminar contenido.

[Boateng et al.,2018; F110SEM-06](https://doi.org/10.3389/fpubh.2018.00149) fundamenta definir dominios y revisar contenido/comprensión antes de depurar estadísticamente. En el TFG, esto exige distinguir preguntas propias, adaptaciones y escalas identificadas; conservar qué contenido se pierde al retirar un ítem. Los criterios de medición y los de selección predictiva pueden conducir a conjuntos diferentes.

TIPI ya dedica dos ítems a cada dominio; una reducción no conserva automáticamente su puntuación original. Ansiedad y evitación de apego permanecen diferenciadas. La evidencia de una versión española o chilena no confirma por sí sola el uso en España, la nueva ventana temporal o el recuerdo de T0. Se conservan las comparaciones instrumentales previas y F1.19 como fuentes de procedencia.

## 18. Satisfacción bilateral, APIM e invarianza

La satisfacción de la pareja es el **objetivo conceptual confirmado**, no una fórmula bilateral ya ratificada. Cada miembro responde sobre su propia experiencia. Una puntuación individual validada no justifica automáticamente promediar, tomar el mínimo o crear un factor compartido. El modelo de destino común ya incorporado en PTB-01 es un antecedente distinto del APIM y no elimina los requisitos de identificación de un segundo orden con solo dos factores inferiores.

El APIM de Kenny y Ledermann [N12](https://doi.org/10.1037/a0019651) distingue asociaciones del actor y de la pareja. DEC-050 utiliza ese marco como propuesta H/M distinguible: parámetros inicialmente libres por rol y pruebas posteriores de igualdad, tras establecer una medida comparable. La igualdad no se presume; tampoco una diferencia de significación entre roles prueba que las pendientes difieran.

El AFC diádico propuesto mantiene indicadores de cada persona, errores homólogos correlacionados y dos satisfacciones relacionadas. En el SEM, la covarianza entre resultados pasa a expresar la relación entre sus perturbaciones una vez considerados los predictores. Esto recoge dependencia dentro del par, pero no resuelve automáticamente que una persona aparezca en varias relaciones.

[Wu y Estabrook,2016; F118-01](https://doi.org/10.1007/s11336-016-9506-0) muestra que la identificación de indicadores ordinales afecta a las pruebas de invarianza. Su aplicación al TFG exige revisar cargas, umbrales y normalizaciones; H/M son bloques dependientes de una fila, no muestras independientes. Comparar roles y comparar relaciones vigentes/finalizadas plantea cuestiones distintas. Se deja abierta la invarianza completa o parcial admisible, sin liberar parámetros para alcanzar un índice deseado.

El APIM básico libre puede reparametrizar las covarianzas entre predictores y resultados del AFC conjunto. Por tanto, que ambos ajusten de manera parecida es esperable y no verifica los efectos de interés. Las restricciones sobre rutas y sus intervalos aportan preguntas contrastables.

## 19. Similitud: de diferencias simples a hipótesis específicas

El inventario histórico contiene diferencias absolutas, coincidencias y ajustes. Su existencia no demuestra que similitud equivalga a compatibilidad. [Schönbrodt, Humberg y Nestler,2018; F110SEM-02](https://doi.org/10.1002/per.2169) presenta DRSA como alternativa polinómica para hipótesis diádicas de semejanza, superando limitaciones de puntuaciones de diferencia.

La consecuencia acordada en DEC-050 es conservar niveles propios/de pareja y reservar DRSA para dominios comparables con una hipótesis previa. No se aplica una superficie a códigos nominales arbitrarios ni se confunde preferencia→perfil con similitud entre preferencias. Una interacción significativa o una curvatura negativa aislada no demuestra una ventaja de semejanza. La propuesta requiere misma métrica, centro común, soporte suficiente y examen de la superficie; aquí no se añaden hipótesis nuevas.

## 20. CB-SEM, PLS-SEM y PLSc: una elección que sigue abierta

No todos los enfoques SEM estiman el mismo objeto. [Hair et al.,2021; F110SEM-03](https://doi.org/10.1007/978-3-030-80519-7_1) distingue teoría de medida y forma de estimación: especificar indicadores reflexivos no equivale por sí solo a estimar factores comunes. El PLS estándar construye compuestos; los modelos de factores comunes plantean otras suposiciones. Un bloque heterogéneo tampoco se convierte automáticamente en formativo por no ajustarse como reflexivo.

[Dijkstra y Henseler,2015; F110SEM-04](https://doi.org/10.25300/MISQ/2015/39.2.02) desarrolla PLSc para corregir estimaciones bajo supuestos de factores comunes. Es una alternativa metodológica relevante, no un algoritmo adoptado en esta entrega. [Rönkkö y Evermann,2013; F110SEM-08](https://doi.org/10.1177/1094428112474693) aporta un contrapunto crítico sobre creencias atribuidas a PLS. Su debate antecede a PLSc y no constituye una refutación automática de desarrollos posteriores. Juntos obligan a justificar la elección, en lugar de tratarla como una solución universal para muestras pequeñas.

| Enfoque | Qué interesa revisar | Qué no debe suponerse |
| --- | --- | --- |
| AFC/CB-SEM | Factores, errores, covarianzas, identificación, invarianza y adecuación global. | Buen ajuste implica causalidad o predicción útil. |
| PLS-SEM | Definición de compuestos, medida y evaluación predictiva apropiada. | Todo bloque del cuestionario forma una escala o tolera cualquier muestra. |
| PLSc | Correspondencia con supuestos de factores comunes y corrección de atenuación. | Corrige automáticamente errores de contenido, sesgo o dependencia. |
| Métodos ordinales | Cómo se representan categorías, umbrales y asociaciones entre respuestas. | Una columna entera tiene intervalos iguales o cualquier variante PLS ya es ordinal. |

[Schuberth, Henseler y Dijkstra,2018; F110SEM-09](https://doi.org/10.1007/s11135-016-0401-7) introduce OrdPLSc y compara comportamientos bajo simulación. Su aporte aquí es advertir que la ordinalidad requiere decisiones propias también en una vía PLS. No se trasladan sus resultados de simulación al tamaño o distribución del TFG ni se elige OrdPLSc por inferencia.

[Rosseel,2012; F110SEM-07](https://doi.org/10.18637/jss.v048.i02) documenta lavaan como herramienta de variables latentes. Los prototipos Ωnyx/lavaan del proyecto son antecedentes AFC/APIM, no una implementación PLS por cambiar el nombre del archivo. Las opciones actuales se cotejan en la [documentación oficial de ordinales](https://lavaan.ugent.be/tutorial/cat.html), asociada a la ficha de software. WLSMV y MLR son alternativas del prototipo correspondiente, no sinónimos de PLS.

## 21. Selección de ítems, validez y predicción: criterios complementarios

[Henseler, Ringle y Sarstedt,2015; F110SEM-05](https://doi.org/10.1007/s11747-014-0403-8) propone HTMT tras mostrar límites de criterios previos para detectar falta de validez discriminante. Su utilidad depende de las medidas y supuestos; no certifica por sí solo validez ni se convierte aquí en un filtro universal de eliminación. Conservar contenido, fiabilidad, dimensionalidad y distinción entre dominios sigue siendo necesario.

F1.19 y Gonzalez [PTB-02](https://doi.org/10.1080/00273171.2020.1781585) distinguen conservar una medida y buscar preguntas predictivas. Cawley y Talbot [N28](https://www.jmlr.org/papers/v11/cawley10a.html) ya fundamenta separar selección y evaluación. La implicación operativa propia del TFG se mantiene: las decisiones aprendidas, imputaciones y calibradores de satisfacción se ajustan dentro del entrenamiento pertinente, con personas disjuntas y una métrica de resultado enlazada. El SEM estructural condicionado a T0 no fabrica las etiquetas con las que se evalúan esos mismos predictores.

La evaluación debe distinguir contenido, ajuste, incertidumbre y predicción reservada. Ni una mejora de alfa ni una carga baja decide por sí sola qué retirar. Las puntuaciones de formación de un compuesto no son intercambiables con cargas reflexivas. En dimensiones formativas, eliminar componentes puede cambiar la definición del contenido. Las formas completas permanecen como referencia; no se promete que exista una reducción ventajosa.

## 22. Tamaño muestral y límites de la evidencia técnica

La propuesta prevé250–400 relaciones; no son500–800 casos independientes ni una muestra ya disponible. Wolf et al. [PTB-06](https://doi.org/10.1177/0013164413495237) y Muthén y Muthén [F118-03](https://doi.org/10.1207/S15328007SEM0904_8) fundamentan estudiar potencia, sesgo, cobertura y soluciones admisibles para la especificación concreta. La regla de diez veces no reemplaza ese trabajo. Los residuos diádicos correlacionados tampoco corrigen todas las dependencias entre relaciones.

El registro `docs/sem_hm/VERIFICATION.txt` documenta comprobaciones ficticias del código AFC/APIM/DRSA. Son evidencia de ejecución y controles, no de validez psicológica, potencia o efectos humanos. La revisión de capturas de Ωnyx corrigió direcciones de cargas, pertenencia H/M y etiquetas; una captura no permite certificar el estado libre/fijo de cada parámetro ni sustituye revisar XML/sintaxis y datos.

La reconstrucción retrospectiva de T0, captación bilateral, mezcla de relaciones vigentes/finalizadas y selección de parejas que llegaron a formarse siguen limitando las inferencias. Se conservan baselines supervisados y análisis de sesgos; no se añaden promesas de causalidad o éxito del matching por incorporar SEM.

## 23. Decisiones de las últimas sesiones y su estado

La fecha corresponde al registro de la petición, no a una aprobación del tutor. Las decisiones anteriores compatibles siguen vigentes; las propuestas operativas no adquieren rango de acuerdo por aparecer en un documento.

| Registro | Acuerdo explícito | Desarrollo y límites que permanecen |
| --- | --- | --- |
| DEC-046 ·02-12 | Distinguir entrega en febrero y defensa en marzo2027. | Calendario administrativo; no cambia método ni296 horas. |
| DEC-047 ·03-12 | ECR-12 como base de apego, junto con TIPI10 y RAS7. | Copia/referente/adaptación/omisiones siguen pendientes. |
| Planificación F2 ·03-12 | Desglosar trabajo de cuestionario en las tareas existentes y nuevas ya registradas. | Organización de fase; no aprobación de formulario, piloto o captación. |
| DEC-048 ·03-12 | Desarrollar un prototipo SEM con el dataset propuesto. | Modelo ordinal simétrico y cinco T0 fueron propuestas experimentales; quedan como historial, sin validación real. |
| DEC-049 ·05-12 | Una fila por relación y miembros distinguibles H=hombre/M=mujer, con claves estables. |232 columnas; controles JSON bilaterales, importación y limitación de otras composiciones deben evaluarse. |
| DEC-050 ·05-12 | Separar AFC/SEM; clasificar medida; APIM por rol; errores homólogos y DRSA selectiva. | Arquitectura candidata y código ficticio. Igualdad de efectos/invarianza no demostradas; no se usan diferencias simples como núcleo. |
| DEC-051 ·06-12 | Documento de selección desde Variables_dtype y constructos candidatos PLS-SEM; satisfacción como objetivo. | No diseñar aún el modelo PLS, rutas, modos, algoritmo o agregación. Mapa sin conexiones. |
| Petición ·07-12 | Extender F1.10 y sincronizar decisiones/bibliografía en local y Notion. | Entrega documental; no es una nueva decisión científica de estimador o arquitectura. |

Como antecedentes ya registrados en aquel corte se mantenían T0 anterior al inicio y bilateralidad; códigos personales; vía SEM para estudiar el resultado; TIPI 10/persona; línea RAS; estudio de selección empírica; filtros 3 meses de duración / 12 desde ruptura; participantes 18+ y España; cauce institucional; opción provisional T1 de 30 días *(sustituida después por `DEC-067`: valoración global de la relación completa)*. Las fichas de acta y F1.18–20 conservan su procedencia y condiciones. No se dan por resueltas copia RAS, agregación, adaptación, cuenta, autorización o validación por reunirlas aquí.

Las correcciones visuales de los diagramas no crean acuerdos científicos nuevos. En particular, no se afirma que se haya verificado un APIM final a partir de sus imágenes ni que el usuario haya ratificado una parametrización PLS.

## 24. Qué deja resuelto esta ampliación y qué no

| Aspecto | Entrega documental | Pendiente científico/operativo |
| --- | --- | --- |
| Objetivo | Satisfacción de la pareja como concepto, con dos autorrespuestas conservadas. | Definición estadística bilateral, copia y puntuación aplicable fuera de muestra. |
| Medida | Distinción entre ítems, scores, bloques, factores y compuestos. | Comprensión, validez de contenido, invarianza y adaptación en la población. |
| Estructura diádica | Antecedentes APIM, dependencia y DRSA selectiva sintetizados. | Hipótesis finales, potencia e inferencia compatibles con personas repetidas. |
| PLS-SEM | Familia candidata contextualizada junto a CB-SEM, PLSc y ordinalidad. | Diseño concreto expresamente aplazado por DEC-051. |
| Selección | Criterios de contenido, medida y predicción separados. | Aplicación con datos autorizados y evaluación reservada. |
| Bibliografía | Fichas por DOI, lectura efectiva, notas, límites y correspondencia local/Notion. | Lecturas íntegras pendientes y revisión académica; no revisión sistemática exhaustiva. |

Se amplía F1.10 como síntesis documental y el capítulo permanece **Borrador**. No se atribuye aprobación al tutor, se completa trabajo empírico o se altera el anteproyecto: siete objetivos, cuatro entregables, diez fases y296 horas. La restricción de no diseñar todavía PLS-SEM sigue vigente.

## Referencias y documentos asociados a esta ampliación

Las nueve adiciones F110SEM-01…09 tienen metadatos, fuente primaria, alcance de consulta, aplicación y límites en `SEM_PLS_SOURCES_2026-12-07.json`, el catálogo vigente y sus fichas de Notion. Se reutilizan N12, N28, PTB-01/02/06 y F118-01/02/03 sin duplicarlas. Los estados de lectura de las fichas anteriores se conservan.

Recursos del proyecto: `DECISIONS.md`, `PROJECT_SCOPE.md`, `DATASET_MVP_DESIGN.md`, `DATASET_HM_DESIGN.md`, `SEM_MODEL.md`, `SEM_DYADIC_HM.md`, `ITEM_SELECTION_PLS_THEORY.md`, F1.18–20, notas de instrumentos y evidencias de ejecución. La biblioteca local está actualmente en `MANUAL/Bibliografía`; las rutas raíz antiguas del catálogo se conservan como historial y se documenta su resolución, sin mover o borrar originales.


## Referencias del corpus histórico utilizadas

- **LOCAL-01.** Luojun Lin; Lingyu Liang; Lianwen Jin; Weijie Chen (2019). *Attribute-Aware Convolutional Neural Networks for Facial Beauty Prediction*. [Fuente primaria](https://doi.org/10.24963/ijcai.2019/119) · [Ficha del proyecto](https://app.notion.com/p/3ea512f7b5128144b055c4df9d282b9c).
- **LOCAL-02.** Linhao Luo; Xiaofeng Zhang; Xiaoyun Chen; Kai Liu; Dan Peng; Xiaofei Yang (2022). *DCRS: a deep contrast reciprocal recommender system*. [Fuente primaria](https://doi.org/10.1007/s00521-021-06749-2) · [Ficha del proyecto](https://app.notion.com/p/3ea512f7b512812d852dd6a090bd1e19).
- **LOCAL-03.** Hubert Ramsauer; Bernhard Schäfl; Johannes Lehner; Philipp Seidl; Michael Widrich; Thomas Adler; Lukas Gruber; Markus Holzleitner; Milena Pavlović; Geir Kjetil Sandve; Victor Greiff; David Kreil; Michael Kopp; Günter Klambauer; Johannes Brandstetter; Sepp Hochreiter (2021). *Hopfield Networks is All You Need*. [Fuente primaria](https://arxiv.org/abs/2008.02217) · [Ficha del proyecto](https://app.notion.com/p/3ea512f7b51281bcaf5ffff40497309f).
- **LOCAL-04.** James Neve; Ryan McConville (2020). *ImRec: Learning Reciprocal Preferences Using Images*. [Fuente primaria](https://doi.org/10.1145/3383313.3411476) · [Ficha del proyecto](https://app.notion.com/p/3ea512f7b51281399b8efebddf429fbf).
- **LOCAL-05.** Mónica Guzmán-González; Diana Rivera-Ottenberger; Audrey Brassard; Rosario Spencer; Marie-France Lafontaine (2020). *Measuring adult romantic attachment: psychometric properties of the brief Spanish version of the Experiences in Close Relationships*. [Fuente primaria](https://doi.org/10.1186/s41155-020-00145-w) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281d28efadc57e6698405).
- **LOCAL-06.** Samantha Joel y colaboradores (2020). *Machine learning uncovers the most robust self-report predictors of relationship quality across 43 longitudinal couples studies*. [Fuente primaria](https://doi.org/10.1073/pnas.1917036117) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281ffa93bc4b71b46ff97).
- **LOCAL-07.** Inga Großmann; André Hottung; Artus Krohn-Grimberghe (2019). *Machine learning meets partner matching: Predicting the future relationship quality based on personality traits*. [Fuente primaria](https://doi.org/10.1371/journal.pone.0213569) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b5128107a4cac310a1c787d8).
- **LOCAL-08.** Joshua Akehurst; Irena Koprinska; Kalina Yacef; Luiz Pizzato; Judy Kay; Tomasz Rej (2011). *CCR – A Content-Collaborative Reciprocal Recommender for Online Dating*. [Fuente primaria](https://www.ijcai.org/Proceedings/11/Papers/367.pdf) · [Ficha del proyecto](https://app.notion.com/p/3ea512f7b51281a1a8c0f7eb252ccd2a).
- **LOCAL-09.** Iván Palomares; James Neve; Carlos Porcel; Luiz Pizzato; Ido Guy; Enrique Herrera-Viedma (2021). *Reciprocal Recommender Systems: Analysis of state-of-art literature, challenges and opportunities towards social recommendation*. [Fuente primaria](https://doi.org/10.1016/j.inffus.2020.12.001) · [Ficha del proyecto](https://app.notion.com/p/3ea512f7b51281678082e28aafbf8cc8).
- **LOCAL-10.** Luiz Pizzato; Tomasz Rej; Joshua Akehurst; Irena Koprinska; Kalina Yacef; Judy Kay (2013). *Recommending people to people: the nature of reciprocal recommenders with a case study in online dating*. [Fuente primaria](https://doi.org/10.1007/s11257-012-9125-0) · [Ficha del proyecto](https://app.notion.com/p/3ea512f7b51281cd9b3aea132d632e6a).
- **LOCAL-11.** Luiz Pizzato; Tomek Rej; Thomas Chung; Irena Koprinska; Judy Kay (2010). *RECON: A Reciprocal Recommender for Online Dating*. [Fuente primaria](https://doi.org/10.1145/1864708.1864747) · [Ficha del proyecto](https://app.notion.com/p/3ea512f7b5128166b24febf6ceed42a6).
- **LOCAL-12.** Octav-Sorin Candel; Maria Nicoleta Turliuc (2019). *Insecure attachment and relationship satisfaction: A meta-analysis of actor and partner associations*. [Fuente primaria](https://doi.org/10.1016/j.paid.2019.04.037) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b512817a87b0d962ebfd4de1).
- **LOCAL-13.** Janette L. Funk; Ronald D. Rogge (2007). *Testing the ruler with item response theory: Increasing precision of measurement for relationship satisfaction with the Couples Satisfaction Index*. [Fuente primaria](https://doi.org/10.1037/0893-3200.21.4.572) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281cf8e10dc1a4ca485ab).
- **LOCAL-14.** Tianyuan Li; Darius K-S. Chan (2012). *How anxious and avoidant attachment affect romantic relationship quality differently: A meta-analytic review*. [Fuente primaria](https://doi.org/10.1002/ejsp.1842) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281d1979efab6f9835fb9).
- **LOCAL-15.** Benjamin Le; Christopher R. Agnew (2003). *Commitment and its theorized determinants: A meta-analysis of the Investment Model*. [Fuente primaria](https://doi.org/10.1111/1475-6811.00035) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281d0b6e3c8d244426e96).
- **N01.** Alexander Baxter; Jessica A. Maxwell; Karen L. Bales; Eli J. Finkel; Emily A. Impett; Paul W. Eastwick (2022). *Initial impressions of compatibility and mate value predict later dating and romantic interest*. [Fuente primaria](https://doi.org/10.1073/pnas.2206925119) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b5128167b518ca19278057e3).
- **N02.** Samantha Joel; Paul W. Eastwick; Eli J. Finkel (2017). *Is Romantic Desire Predictable? Machine Learning Applied to Initial Romantic Attraction*. [Fuente primaria](https://doi.org/10.1177/0956797617714580) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b5128167bc05c3e88f877c7c).
- **N03.** Eli J. Finkel; Paul W. Eastwick; Benjamin R. Karney; Harry T. Reis; Susan Sprecher (2012). *Online Dating: A Critical Analysis From the Perspective of Psychological Science*. [Fuente primaria](https://doi.org/10.1177/1529100612436522) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b5128132ab99e838747aaa88).
- **N06.** Christopher J. Soto; Oliver P. John (2017). *Short and extra-short forms of the Big Five Inventory–2: The BFI-2-S and BFI-2-XS*. [Fuente primaria](https://doi.org/10.1016/j.jrp.2017.02.004) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b512815e84d1ddb0d88a53fb).
- **N07.** R. Chris Fraley; Marie E. Heffernan; Amanda M. Vicary; Claudia Chloe Brumbaugh (2011). *The experiences in close relationships—Relationship Structures Questionnaire: A method for assessing attachment orientations across relationships*. [Fuente primaria](https://doi.org/10.1037/a0022898) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281ff87bbe443ed5b94af).
- **N10.** Alexander Todorov; Jenny M. Porter (2014). *Misleading First Impressions: Different for Different Facial Images of the Same Person*. [Fuente primaria](https://doi.org/10.1177/0956797614532474) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281128c0dc5b713d0c58f).
- **N11.** Li Yu-Hui; Huang Fei (2010). *Actor-Partner Interdependence Model (APIM): A Model for Dyadic Data Analysis*. [Fuente primaria](https://journal.psych.ac.cn/xlkxjz/EN/abstract/abstract2121.shtml) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b512811d938cc746ebfeb729).
- **N12.** David A. Kenny; Thomas Ledermann (2010). *Detecting, measuring, and testing dyadic patterns in the actor–partner interdependence model*. [Fuente primaria](https://doi.org/10.1037/a0019651) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b512816f9b36f3ea46ee7ff3).
- **N13.** Mitja D. Back; David A. Kenny (2010). *The Social Relations Model: How to Understand Dyadic Processes*. [Fuente primaria](https://doi.org/10.1111/j.1751-9004.2010.00303.x) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b5128101beb1dc53a23da04f).
- **N16.** Kaiming He; Xiangyu Zhang; Shaoqing Ren; Jian Sun (2016). *Deep Residual Learning for Image Recognition*. [Fuente primaria](https://doi.org/10.1109/cvpr.2016.90) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b512816bbd50c386456582f0).
- **N17.** Jason Yosinski; Jeff Clune; Yoshua Bengio; Hod Lipson (2014). *How transferable are features in deep neural networks?*. [Fuente primaria](https://papers.neurips.cc/paper_files/paper/2014/hash/532a2f85b6977104bc93f8580abbb330-Abstract.html) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281b594e0d2681a142706).
- **N18.** Léo Grinsztajn; Edouard Oyallon; Gaël Varoquaux (2022). *Why do tree-based models still outperform deep learning on typical tabular data?*. [Fuente primaria](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0378c7692da36807bdec87ab043cdadc-Abstract-Datasets_and_Benchmarks.html) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281799df8d90585459a53).
- **N19.** Tadas Baltrusaitis; Chaitanya Ahuja; Louis-Philippe Morency (2019). *Multimodal Machine Learning: A Survey and Taxonomy*. [Fuente primaria](https://doi.org/10.1109/tpami.2018.2798607) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281a9bd0de691777aeaea).
- **N21.** H. W. Kuhn (1955). *The Hungarian method for the assignment problem*. [Fuente primaria](https://doi.org/10.1002/nav.3800020109) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281ef88a6f613eaaf8af5).
- **N23.** D. Gale; L. S. Shapley (1962). *College Admissions and the Stability of Marriage*. [Fuente primaria](https://doi.org/10.1080/00029890.1962.11989827) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b5128145a0c5d65cb69b0914).
- **N24.** J. J. Hopfield; D. W. Tank (1985). *“Neural” computation of decisions in optimization problems*. [Fuente primaria](https://doi.org/10.1007/bf00339943) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b5128123837bcc10a9aaf63b).
- **N25.** R. Jonker; A. Volgenant (1987). *A shortest augmenting path algorithm for dense and sparse linear assignment problems*. [Fuente primaria](https://doi.org/10.1007/bf02278710) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281b98e1ef6a8e5a59adf).
- **N26.** David R. Roberts; Volker Bahn; Simone Ciuti; Mark S. Boyce; Jane Elith; Gurutzeta Guillera‐Arroita; Severin Hauenstein; José J. Lahoz‐Monfort; Boris Schröder; Wilfried Thuiller; David I. Warton; Brendan A. Wintle; Florian Hartig; Carsten F. Dormann (2017). *Cross‐validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure*. [Fuente primaria](https://doi.org/10.1111/ecog.02881) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281b29468caa134382f7d).
- **N27.** Gaël Varoquaux (2018). *Cross-validation failure: Small sample sizes lead to large error bars*. [Fuente primaria](https://doi.org/10.1016/j.neuroimage.2017.06.061) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281edbfa1c86eb104e6de).
- **N28.** Gavin C. Cawley; Nicola L. C. Talbot (2010). *On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation*. [Fuente primaria](https://www.jmlr.org/papers/v11/cawley10a.html) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281269ee9e6c7a278df07).
- **N29.** Sayash Kapoor; Arvind Narayanan (2023). *Leakage and the reproducibility crisis in machine-learning-based science*. [Fuente primaria](https://doi.org/10.1016/j.patter.2023.100804) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b512813285e9e8c3c63b770a).
- **N30.** Walid Krichene; Steffen Rendle (2020). *On Sampled Metrics for Item Recommendation*. [Fuente primaria](https://doi.org/10.1145/3394486.3403226) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b512812f913bda4fe33432a5).
- **N31.** Joy Buolamwini; Timnit Gebru (2018). *Gender Shades: Intersectional Accuracy Disparities in Commercial Gender Classification*. [Fuente primaria](https://proceedings.mlr.press/v81/buolamwini18a.html) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b512819282beff3deee64c38).
- **N32.** Margaret Mitchell; Simone Wu; Andrew Zaldivar; Parker Barnes; Lucy Vasserman; Ben Hutchinson; Elena Spitzer; Inioluwa Deborah Raji; Timnit Gebru (2019). *Model Cards for Model Reporting*. [Fuente primaria](https://doi.org/10.1145/3287560.3287596) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281b3b424e3e88091e3db).
- **N33.** Timnit Gebru; Jamie Morgenstern; Briana Vecchione; Jennifer Wortman Vaughan; Hanna Wallach; Hal Daumé III; Kate Crawford (2021). *Datasheets for datasets*. [Fuente primaria](https://doi.org/10.1145/3458723) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281989bfbfb2a66c816b6).
- **N34.** Ninareh Mehrabi; Fred Morstatter; Nripsuta Saxena; Kristina Lerman; Aram Galstyan (2021). *A Survey on Bias and Fairness in Machine Learning*. [Fuente primaria](https://doi.org/10.1145/3457607) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b512817fbc36e53e58c17afd).
- **N35.** Di Jin; Luzhi Wang; He Zhang; Yizhen Zheng; Weiping Ding; Feng Xia; Shirui Pan (2023). *A survey on fairness-aware recommender systems*. [Fuente primaria](https://doi.org/10.1016/j.inffus.2023.101906) · [Ficha del proyecto](https://app.notion.com/p/3fa512f7b51281be9e54db4d08a3bc0a).


[Registro de cobertura y trazabilidad](STATE_OF_THE_ART_COVERAGE.md). El borrador está vinculado a F1.10 y al capítulo Estado del arte de Notion.

## Precisión documental del CSI — 26-10-2026

La nota 2 de p. 573 del original no permite afirmar un único miembro por díada: no se comprobó directamente esa posible participación bilateral. Se rectifica la formulación anterior; la conclusión sobre falta de validación del Q del TFG se mantiene. [Fuente y registro de la corrección](CORRIGENDUM_CSI_2026-10-26.md). La entrega original conserva su fecha; los registros de evidencia anteriores son históricos y no se reescriben.


## Ampliación posterior al acta — 23-11-2026

[Consolidación y dirección](../08_archivo_historico/cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). La biblioteca pasa42→63con21altas. Nuevos conceptos: componente compartido diádico vsAPIM; identificación/escala/calibración de factores; selección psicométrica vs predictiva con pool previo y evaluación reservada; límites de medidas ultrabreves; satisfacción momentánea/retrospectiva/global; banderas de calidad; estratificación vs dependencia; instrumento/envío/identidad; optimización vs utilidad humana.

[Psicometría](investigaciones_post_tutor/PSYCHOMETRICS_POST_TUTOR_2026-11-23.md), [recogida e integridad](investigaciones_post_tutor/COLLECTION_INTEGRITY_POST_TUTOR_2026-11-23.md) y [evaluación/optimización](investigaciones_post_tutor/EVALUATION_OPTIMIZATION_POST_TUTOR_2026-11-23.md) desarrollan evidencias, contraargumentos y límites, con fuentes primarias y nivel real de lectura. Altas verificadas (`POST_TUTOR_NOTION_ADDITIONS_2026-11-23.json`, *histórico en Git `4753e25`*). El capítulo sigueBorrador; el catálogo extendido no reescribe la fecha de la revisión histórica ni afirma revisión sistemática exhaustiva.

