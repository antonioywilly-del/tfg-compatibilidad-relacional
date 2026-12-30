# Revisión de los 17 artículos restantes

Fecha: **22-10-2026**. Encargo: completar los artículos pendientes del repaso guiado, conservar el estilo de las notas anteriores y extraer recursos importantes.

[Bibliografía TFG en Notion](https://app.notion.com/p/d3fff309490a497cb82f08474694c67f). Las 17 fichas se actualizaron y recuperaron para verificar las escrituras. Se conservaron los estados de lectura, el contenido anterior y todas las propiedades distintas de NOTAS. Las prioridades se revisaron y se mantienen: 13 Media y 4 Baja.

Esta es una revisión crítica de métodos, resultados y secciones pertinentes de los textos completos disponibles, no una réplica ni una comprobación exhaustiva de todas las referencias o pruebas matemáticas. Cada artículo especifica su cobertura. El anteproyecto sigue rigiendo: calidad relacional desde T0 como objetivo principal; visual complementario y Modern Hopfield experimental. Escalas, fórmula de Q, ventana T1 y arquitectura concreta permanecen abiertas.

## Recursos de mayor utilidad práctica

| Recurso | Qué aprovechar | Condición de uso en el TFG |
|---|---|---|
| [hopfield-layers](https://github.com/ml-jku/hopfield-layers) y [explicación de los autores](https://ml-jku.github.io/hopfield-layers/) | Capas y ejemplos oficiales de memoria asociativa en PyTorch | Candidatos para EXP-009; definir consultas, patrones, salida y evaluación; no confundir con asignación global |
| [Torchvision ResNet-18](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet18.html) | Pesos y preprocesamiento documentados | Backbone candidato; registrar versión/pesos; no selección definitiva ni garantía sobre atracción |
| [Yosinski: materiales](https://yosinski.com/transfer) y [código original](https://github.com/yosinski/convnet_transfer) | Diseño de comparación entre congelación y ajuste fino | Código histórico, no ejecutado; aprovechar el diseño experimental más que copiar dependencias |
| [SCUT-FBP5500](https://github.com/HCIILAB/SCUT-FBP5500-Database-Release) | Benchmark de atractivo facial agregado y protocolo visual | Investigación no comercial según los autores; no etiquetas de preferencia bilateral ni calidad relacional |
| [OSF de Baxter](https://osf.io/3zyn6/) | El artículo lo indica para datos, materiales y software | Acceso automatizado 403: contenido y disponibilidad actual no verificados; no datos personales descargados |

Los enlaces anteriores a GitHub, documentación y páginas de autores fueron contrastados en esta revisión, salvo la limitación OSF indicada. Consultar un repositorio no significa que se haya ejecutado, auditado o incorporado al proyecto. No se descargaron datasets ni se copiaron fotografías a Notion o Git.

## Qué aporta el conjunto a la propuesta

- **Medición:** apego, satisfacción, compromiso y continuidad son constructos diferentes. Las asociaciones observacionales no fijan el target ni los pesos del modelo.
- **Temporalidad:** una impresión después de una cita o una percepción durante la relación no es información disponible antes del inicio. El instante predictivo define qué comparación es válida.
- **Visual:** separar atractivo promedio, gusto individual e interés bilateral. Las valoraciones repetidas necesitan trazabilidad de evaluador, persona e imagen; evitar compartir personas entre particiones.
- **Reciprocidad:** comparar direcciones y formas de combinación cuando existan datos bilaterales; desconocido no es rechazo. Las métricas sobre interacciones conocidas tienen cobertura limitada.
- **Hopfield y asignación:** recuperación asociativa, ranking, matching estable y máximo peso responden a objetivos diferentes. Mantener baselines y relevancia independiente; no evaluar una recomendación como buena solo porque reproduce sus propios scores.

## Revisión por artículo

### N23 — College Admissions and the Stability of Marriage

[Ficha de Notion](https://app.notion.com/p/3fa512f7b5128145a0c5d65cb69b0914) · [Referencia original](https://doi.org/10.1080/00029890.1962.11989827) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** un emparejamiento estable evita que dos personas prefieran abandonarlo para elegirse entre sí; no garantiza relaciones felices ni duraderas.

Gale y Shapley presentan la aceptación diferida y prueban la existencia de una asignación estable bajo sus supuestos. El resultado favorece al lado que propone entre las soluciones estables; no maximiza necesariamente la suma de compatibilidades.

**Aplicación al TFG:** usarlo como referencia si se estudia estabilidad de la asignación, separándola del ranking y del máximo peso. Definir quién puede emparejarse con quién, preferencias, empates y personas sin asignación. La partición bipartita no debe imponerse automáticamente por género. La estabilidad matemática depende de las preferencias suministradas y no demuestra calidad relacional futura.

**Revisión y recursos metodológicos extraídos**

Artículo teórico: definición de pares bloqueantes, algoritmo y prueba de estabilidad y optimalidad para proponentes; incluye el contraste con roommates, donde puede no existir solución estable. Recurso metodológico: construir un ejemplo pequeño con varios resultados estables y medir por separado pares bloqueantes, cobertura y suma de scores. Son propuestas de evaluación, no decisiones cerradas del TFG.

**Prioridad razonada:** Se mantiene Media: fundamento importante para una comparación de asignación, posterior a concretar datos, target y predictor. No es obligatorio implementar estabilidad si la pregunta experimental busca otro objetivo.

**Recursos importantes**

- [Original con texto consultable](https://rohitvaish.in/data/Papers/%5BGale%2C%20Shapley%5D%20College%20Admissions%20and%20the%20Stability%20of%20Marriage.pdf): Algoritmo, supuestos y pruebas; no código oficial identificado.

**Cobertura y límites de la revisión:** Texto completo consultado online; PDF local escaneado, 7 páginas editoriales (pp. 9–15). La copia online incluye una portada adicional.

Copia local de consulta: `Bibliografía/01. Principal/05. Optimización de emparejamientos/N23_1962_D_Gale_College_Admissions_and_the_Stability_of_Marriage.pdf`.

### N16 — Deep Residual Learning for Image Recognition

[Ficha de Notion](https://app.notion.com/p/3fa512f7b512816bbd50c386456582f0) · [Referencia original](https://doi.org/10.1109/cvpr.2016.90) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** aprender una corrección sobre la entrada facilita entrenar redes profundas; no convierte una CNN en predictor de compatibilidad.

ResNet utiliza conexiones residuales, F(x) + x, para abordar la degradación de la optimización al aumentar la profundidad. El artículo compara redes simples y residuales y obtiene buenos resultados en reconocimiento de imágenes, no en preferencias románticas.

**Aplicación al TFG:** fundamentar un posible extractor visual preentrenado y compararlo con alternativas sencillas. Con pocos datos, valorar primero un extractor congelado y una cabeza pequeña; el ajuste fino requiere validación. ResNet-18 es una candidata, no una arquitectura ya aprobada. Registrar pesos, transformaciones y versión; separar personas entre particiones. Reconocer objetos, estimar atractivo medio y predecir atracción personalizada son tareas distintas.

**Revisión y recursos metodológicos extraídos**

Comparaciones en ImageNet y CIFAR, además de transferencia a detección. El resultado de 152 capas no justifica esa profundidad con la muestra prevista. Recurso extraído: bloques residuales y una comparación controlada de representación congelada frente a ajuste fino, manteniendo etiquetas y particiones. La propuesta de transfer learning se apoya además en Yosinski; el entrenamiento original de ResNet se realizó a gran escala y desde cero.

**Prioridad razonada:** Se mantiene Media: sustento técnico del experimento visual complementario; no precede al diseño del estudio principal ni decide por sí sola el backbone.

**Recursos importantes**

- [Texto del artículo](https://arxiv.org/html/1512.03385): Fundamento original; versión de prepublicación.
- [Torchvision: ResNet-18](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet18.html): Implementación, pesos y preprocesamiento documentados; recurso candidato, sin selección de arquitectura.

**Cobertura y límites de la revisión:** PDF local, 9 páginas; revisión de planteamiento, arquitectura, implementación y experimentos. Preprint de 2015 correspondiente al trabajo publicado en CVPR 2016.

Copia local de consulta: `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/N16_2016_Kaiming_He_Deep_Residual_Learning_for_Image_Recognition.pdf`.

### N19 — Multimodal Machine Learning: A Survey and Taxonomy

[Ficha de Notion](https://app.notion.com/p/3fa512f7b51281a9bd0de691777aeaea) · [Referencia original](https://doi.org/10.1109/tpami.2018.2798607) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** juntar modalidades solo aporta valor si están bien alineadas y añaden información útil para el mismo resultado.

Esta revisión organiza el aprendizaje multimodal en representación, traducción, alineación, fusión y coaprendizaje. Describe métodos y dificultades; no demuestra que una fusión concreta mejore este TFG.

**Aplicación al TFG:** distinguir la representación visual, el modelo tabular y la regla que combina sus salidas. Comparar tabular, imagen y fusión sobre casos y etiquetas compatibles, cuando esos datos existan. Controlar identidades, disponibilidad de cada modalidad y separación T0/T1. Una fotografía actual no representa automáticamente el inicio de una relación pasada. Combinar calidad predicha y atracción define un criterio de recomendación, pero no valida un nuevo target de calidad. Mantener abiertas la fórmula y la estrategia de fusión.

**Revisión y recursos metodológicos extraídos**

Taxonomía, no un único experimento. La sección de fusión distingue métodos independientes del modelo y métodos específicos; discute desalineación temporal, ruido y tamaño de muestra. El coaprendizaje puede usar una modalidad solo al entrenar: no equivale siempre a concatenar entradas en inferencia. Recurso metodológico: matriz de disponibilidad por modalidad y ablaciones con presupuesto comparable. Un dataset visual externo y otro relacional sin correspondencia no permiten atribuir directamente una mejora multimodal de calidad.

**Prioridad razonada:** Se mantiene Media: marco central para explicar la arquitectura multimodal, cuya implementación depende de modalidades y etiquetas compatibles.

**Recursos importantes**

- [Survey y taxonomía](https://arxiv.org/html/1705.09406): Mapa conceptual y tablas de métodos; no receta ni pesos de fusión para el TFG.

**Cobertura y límites de la revisión:** PDF local, 20 páginas; revisión focal de taxonomía, alineación, fusión, coaprendizaje y discusión. No réplica de todos los estudios incluidos.

Copia local de consulta: `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/N19_2019_Tadas_Baltrusaitis_Multimodal_Machine_Learning_A_Survey_and_Taxonomy.pdf`.

### N17 — How transferable are features in deep neural networks?

[Ficha de Notion](https://app.notion.com/p/3fa512f7b51281b594e0d2681a142706) · [Referencia original](https://papers.neurips.cc/paper_files/paper/2014/hash/532a2f85b6977104bc93f8580abbb330-Abstract.html) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** que una red esté preentrenada ayuda, pero sus características no se transfieren igual a cualquier tarea.

El estudio transfiere distintas capas entre grupos de clases de ImageNet y compara congelación y ajuste fino. Las capas altas se especializan más; también se pierde rendimiento al separar capas coadaptadas. La distancia entre tareas importa.

**Aplicación al TFG:** justificar la transferencia de aprendizaje y comparar un extractor congelado con un ajuste limitado cuando haya datos suficientes. Elegir la estrategia con validación por personas, no con el test. Los resultados en clasificación de objetos no garantizan predecir gusto individual ni indican cuántas capas deben descongelarse con nuestra muestra. Guardar el punto de partida, capas entrenables y preprocesamiento para poder reproducir la comparación.

**Revisión y recursos metodológicos extraídos**

Experimento controlado con particiones de clases A/B, redes de referencia Caffe, transferencia por profundidad y variantes con ajuste fino. Distingue especificidad de representación y dificultad de optimización por coadaptación. Recurso extraído: diseño de ablación por profundidad y condición de ajuste, aplicable como inspiración con modelos actuales; el código original es histórico y no se ha ejecutado ni validado en el entorno del TFG.

**Prioridad razonada:** Se mantiene Media: referencia metodológica para limitar y justificar el entrenamiento visual; utilidad posterior al diseño de valoraciones.

**Recursos importantes**

- [Página de los autores](https://yosinski.com/transfer): Enlaza artículo, código y charla.
- [Código original](https://github.com/yosinski/convnet_transfer): Repositorio enlazado por el autor, basado en herramientas históricas; referencia de reproducción, no dependencia adoptada.

**Cobertura y límites de la revisión:** PDF local de 14 páginas, con material suplementario; método, resultados y conclusiones contrastados con publicación oficial.

Copia local de consulta: `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/N17_2014_Jason_Yosinski_How_transferable_are_features_in_deep_neural_networks.pdf`.

### N03 — Online Dating: A Critical Analysis From the Perspective of Psychological Science

[Ficha de Notion](https://app.notion.com/p/3fa512f7b5128132ab99e838747aaa88) · [Referencia original](https://doi.org/10.1177/1529100612436522) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** facilitar conocer personas no demuestra que un algoritmo sepa elegir mejores parejas.

Finkel y colaboradores separan acceso, comunicación y matching. Revisan críticamente la evidencia disponible en 2012 y cuestionan las afirmaciones de superioridad de los algoritmos comerciales, atendiendo a falta de transparencia, selección de usuarios y expectativas.

**Aplicación al TFG:** justificar baselines, evaluación independiente y afirmaciones prudentes. Predecir satisfacción en relaciones históricas no demuestra que recomendar nuevas parejas mejore su vida relacional. La revisión tampoco prueba que cualquier predicción sea imposible ni describe el estado de todas las plataformas actuales. Las preferencias declaradas, la atracción al conocer a alguien y la calidad posterior deben evaluarse como resultados distintos.

**Revisión y recursos metodológicos extraídos**

Revisión extensa, no ensayo único. Recurso principal: criterios para juzgar evidencia de matching (transparencia, confusión, selección y expectativas). Una comparación observacional entre usuarios de servicios no identifica por sí sola el efecto causal del algoritmo. Conviene distinguir lo que valida el predictor y lo que requeriría evaluar una intervención de recomendación.

**Prioridad razonada:** Se mantiene Media: contexto crítico útil para motivación y discusión; no sustituye las referencias específicas de medición y validación.

**Recursos importantes**

- [PDF de autor](https://faculty.wcas.northwestern.edu/eli-finkel/documents/2012_FinkelEastwickKarneyReisSprecher_PSPI.pdf): Fuente original para el marco crítico; evidencia histórica de 2012.

**Cobertura y límites de la revisión:** Texto completo accesible online, 64 páginas; revisión focal de distinciones iniciales, evidencia de matching, sesgos y conclusiones. No descarga local lograda.

### N01 — Initial impressions of compatibility and mate value predict later dating and romantic interest

[Ficha de Notion](https://app.notion.com/p/3fa512f7b5128167b518ca19278057e3) · [Referencia original](https://doi.org/10.1073/pnas.2206925119) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** una primera impresión después de conocerse contiene información que un perfil previo todavía no tiene.

En tres estudios de citas rápidas, las primeras impresiones de deseabilidad y compatibilidad específica se relacionan con interés, contacto y citas posteriores. El análisis distingue tendencias del evaluador, deseabilidad del evaluado y componente particular de la díada.

**Aplicación al TFG:** fundamentar esa separación y distinguir el momento de cada medida. Las impresiones se recogen después de una interacción breve: no son predictores disponibles antes de conocerse ni equivalen a calidad relacional a largo plazo. No contradice sin más a Joel et al. (2017), que pregunta por predicción antes del encuentro. Las observaciones repetidas tampoco son personas independientes: cuidar los splits y la incertidumbre.

**Revisión y recursos metodológicos extraídos**

559 participantes, más de 6.600 citas y seguimientos posteriores; modelos con componentes actor, pareja y relación y efectos por observaciones repetidas. Las muestras y los seguimientos no convierten el estudio en validación de un recomendador de parejas duraderas. Recurso extraído: distinguir atractivo consensuado de impresión específica y fijar con claridad el instante predictivo. Los estudios 2 y 3 incluyen prerregistro, con elementos exploratorios que deben distinguirse.

**Prioridad razonada:** Se mantiene Media: evidencia específica para atracción y diseño diádico; el objetivo principal sigue siendo calidad relacional desde T0.

**Recursos importantes**

- [Artículo original](https://www.pnas.org/doi/full/10.1073/pnas.2206925119): Diseño y resultados de las primeras impresiones.
- [OSF indicado por los autores](https://osf.io/3zyn6/): El artículo remite aquí a datos, materiales y software. El acceso automatizado devolvió 403; contenido y disponibilidad actual no verificados.

**Cobertura y límites de la revisión:** PDF local de 11 páginas, con cubierta; método, resultados, discusión y disponibilidad de materiales revisados. No se han descargado datos personales ni replicado análisis.

Copia local de consulta: `Bibliografía/01. Principal/01. Marco teórico/N01_2022_Alexander_Baxter_Initial_impressions_of_compatibility_and_mate_value_predict_later_dating_and_romantic_interest.pdf`.

### LOCAL-12 — Insecure attachment and relationship satisfaction: A meta-analysis of actor and partner associations

[Ficha de Notion](https://app.notion.com/p/3fa512f7b512817a87b0d962ebfd4de1) · [Referencia original](https://doi.org/10.1016/j.paid.2019.04.037) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** el apego de cada persona se asocia con su propia satisfacción y también con la de su pareja, pero esas asociaciones no fijan el destino de una relación.

El metaanálisis reúne 132 trabajos y 148 muestras. Ansiedad y evitación se asocian negativamente con satisfacción; las asociaciones del actor son mayores que las de la pareja. Existe heterogeneidad entre estudios.

**Aplicación al TFG:** fundamentar el apego como posible variable individual y conservar quién responde y a qué relación se refiere. Medir apego durante o después de la relación no lo convierte automáticamente en información previa T0. La evidencia es principalmente observacional y de autoinforme: no establece causalidad, pesos del modelo ni un cuestionario obligatorio. Las dimensiones continuas aportan más precisión que etiquetar personas como tipos deterministas.

**Revisión y recursos metodológicos extraídos**

Metaanálisis de asociaciones actor y pareja: 71.011 participantes en el conjunto de muestras, no en cada estimación. Incluye ansiedad y evitación continuas, medidas de satisfacción y análisis de moderadores; la magnitud varía según medida y contexto. Los efectos bivariados no son efectos predictivos incrementales sobre personalidad u otras variables. Recurso metodológico: mapa actor/pareja, constructos medidos e instante de medida; justificar la variable no equivale a garantizar su utilidad fuera de muestra.

**Prioridad razonada:** Se mantiene Media: evidencia agregada sólida para fundamentar apego, pero la elección del instrumento y su referencia temporal siguen abiertas.

**Recursos importantes**

- [Artículo y referencia editorial](https://doi.org/10.1016/j.paid.2019.04.037): Síntesis para justificar dimensiones de apego y separar asociaciones actor/pareja.

**Cobertura y límites de la revisión:** PDF local, 10 páginas; criterios de inclusión, resultados, moderadores y limitaciones revisados. Fuente editorial contrastada; sin recálculo del metaanálisis.

Copia local de consulta: `Bibliografía/02. Secundario/LOCAL-12_2019_Octav_Sorin_Candel_Insecure_attachment_and_relationship_satisfaction_A_meta_analysis_of_actor_and_partner_associations.pdf`.

### LOCAL-04 — ImRec: Learning Reciprocal Preferences Using Images

[Ficha de Notion](https://app.notion.com/p/3ea512f7b51281399b8efebddf429fbf) · [Referencia original](https://doi.org/10.1145/3383313.3411476) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** aprender qué fotos le gustan a una persona requiere conocer algunas de sus preferencias; una imagen no revela por sí sola la reciprocidad.

ImRec aprende representaciones con ejemplos positivos y negativos del historial y combina predicciones en ambas direcciones. En datos de Pairs mejora frente a RECON; con muy poco historial supera a LFRR, pero este lo supera cuando dispone de más ejemplos.

**Aplicación al TFG:** referencia directa para atracción visual personalizada y recíproca, distinta del atractivo medio. Su arranque con pocos datos todavía necesita likes y rechazos observados; no demuestra funcionamiento sin historial. El resultado es un match de plataforma, no satisfacción futura. Los datos originales son privados y la escala de entrenamiento es muy superior a la prevista: aprovechar el diseño, sin trasladar sus cifras ni arquitectura automáticamente.

**Revisión y recursos metodológicos extraídos**

Red siamesa entrenada con 500.000 tripletas de 250.000 usuarios; evaluación con 20.000 pares equilibrados entre matches y nopes. AUC: ImRec 0,65 frente a RECON 0,51 en esa muestra; con un like y un nope, ImRec 0,613 frente a LFRR 0,530; desde cinco de cada uno LFRR obtiene mayor AUC. Las interacciones observadas también contienen información de perfil, no solo foto: no aislar causalmente el efecto de la imagen. Revisar además la definición de recall antes de reutilizarla: la notación del artículo resulta ambigua. No se liberan datos por privacidad.

**Prioridad razonada:** Se mantiene Media: antecedente muy pertinente del experimento visual, condicionado a disponer de valoraciones individuales en ambas direcciones.

**Recursos importantes**

- [Ficha institucional con enlace al original](https://research-information.bris.ac.uk/en/publications/imrec-learning-reciprocal-preferences-using-images/): Diseño de tripletas, historial positivo/negativo y evaluación de pocos ejemplos; datos privados no disponibles para reproducir exactamente.

**Cobertura y límites de la revisión:** PDF local, 10 páginas; metodología, restricciones de muestra, métricas, tablas 2–3 y discusión revisadas. No réplica ni repositorio oficial de implementación verificado.

Copia local de consulta: `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/LOCAL-04_2020_James_Neve_ImRec_Learning_Reciprocal_Preferences_Using_Images.pdf`.

### LOCAL-01 — Attribute-Aware Convolutional Neural Networks for Facial Beauty Prediction

[Ficha de Notion](https://app.notion.com/p/3ea512f7b5128144b055c4df9d282b9c) · [Referencia original](https://doi.org/10.24963/ijcai.2019/119) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** estimar el atractivo promedio de una cara no es predecir quién sentirá atracción por ella.

AaNet adapta filtros convolucionales con atributos; P-AaNet obtiene información similar desde la imagen cuando faltan etiquetas de atributos. El trabajo compara variantes en SCUT-FBP5500 y SCUT-FBP mediante correlación y errores de regresión sobre puntuaciones de belleza agregadas.

**Aplicación al TFG:** antecedente técnico para representación facial y ejemplo de ablaciones. No valida preferencias personales, interés bilateral ni calidad relacional. Su mejora sobre ResNet en esos benchmarks no garantiza ventaja con nuestra muestra. No incorporar automáticamente atributos sensibles ni su interpretación psicológica; las categorías y valoraciones del dataset reflejan su contexto. La arquitectura visual y las etiquetas del experimento siguen abiertas.

**Revisión y recursos metodológicos extraídos**

Experimentos con validación de cinco particiones, comparación de backbones, atributos y formas de adaptar filtros. En SCUT-FBP5500 la comparación incluye AaNet con ResNet-18 (PC 0,9055; MAE 0,2236), cifras del benchmark que no son rendimiento esperado del TFG. El dataset tiene 5.500 caras y valoraciones agregadas; no proporciona preferencias recíprocas de las personas de las fotografías. Recurso extraído: benchmark, protocolo de regresión y ablaciones, conservando sus límites poblacionales. La asociación con atributos no autoriza conclusiones causales sobre personas.

**Prioridad razonada:** Se mantiene Media: antecedente visual útil y próximo a posibles backbones; menor utilidad para el target relacional principal.

**Recursos importantes**

- [Original IJCAI](https://www.ijcai.org/proceedings/2019/0119.pdf): Arquitectura y comparación de variantes.
- [SCUT-FBP5500: repositorio de los autores](https://github.com/HCIILAB/SCUT-FBP5500-Database-Release): Benchmark de atractivo promedio; uso limitado a investigación no comercial según el repositorio. No incorporado al dataset del TFG ni descargado.

**Cobertura y límites de la revisión:** PDF local y publicación IJCAI, 7 páginas; método, benchmarks, protocolo, tablas y conclusión revisados. Repositorio del benchmark consultado; no entrenamiento realizado.

Copia local de consulta: `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/LOCAL-01_2019_Luojun_Lin_Attribute_Aware_Convolutional_Neural_Networks_for_Facial_Beauty_Prediction.pdf`.

### LOCAL-11 — RECON: A Reciprocal Recommender for Online Dating

[Ficha de Notion](https://app.notion.com/p/3ea512f7b5128166b24febf6ceed42a6) · [Referencia original](https://doi.org/10.1145/1864708.1864747) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** recomendar a alguien que te gusta tiene más sentido si también hay motivos para pensar que tú le gustarás.

RECON aprende preferencias a partir de perfiles e interacciones y combina las puntuaciones direccionales mediante media armónica, penalizando desequilibrios. Evalúa respuestas a contactos y también contempla usuarios nuevos.

**Aplicación al TFG:** base interpretable para comparar recomendación unilateral y recíproca con los mismos candidatos y señales. La media armónica es una opción estudiable, no una fórmula ya validada para CSI o para el target Q. Los contactos positivos no equivalen a relaciones satisfactorias y los pares sin interacción no son rechazos. En personas sin historial, las aproximaciones de RECON no representan dos preferencias observadas. El ranking generado tampoco es una asignación exclusiva de parejas.

**Revisión y recursos metodológicos extraídos**

Recomendador basado en contenido que infiere preferencias a partir de los perfiles contactados y respuestas. Compara reciprocidad y recomendación unilateral en registros históricos; las tasas de éxito dependen del subconjunto con interacción evaluable, la lista y la respuesta definida por la plataforma. Recurso metodológico: calcular dos direcciones y documentar explícitamente cómo se agregan y qué ocurre sin historial. La reducción de candidatos y los supuestos sobre grupos de usuarios pertenecen al contexto original y requieren revisión antes de adaptarlos.

**Prioridad razonada:** Se mantiene Media: baseline conceptual de reciprocidad, útil antes de experimentar con modelos más complejos; no resuelve la medición del objetivo principal.

**Recursos importantes**

- [Referencia original RECON](https://doi.org/10.1145/1864708.1864747): Formulación del baseline recíproco y definiciones de evaluación.

**Cobertura y límites de la revisión:** PDF local original, 8 páginas; definición, tratamiento del arranque, evaluación y conclusiones revisados. No código ni dataset oficial público verificados.

Copia local de consulta: `Bibliografía/01. Principal/05. Optimización de emparejamientos/LOCAL-11_2010_Luiz_Pizzato_RECON_A_Reciprocal_Recommender_for_Online_Dating.pdf`.

### LOCAL-08 — CCR – A Content-Collaborative Reciprocal Recommender for Online Dating

[Ficha de Notion](https://app.notion.com/p/3ea512f7b51281a1a8c0f7eb252ccd2a) · [Referencia original](https://www.ijcai.org/Proceedings/11/Papers/367.pdf) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** encontrar personas parecidas puede ayudar a proponer candidatos, pero su historial no es la preferencia observada de una persona nueva.

CCR combina similitud de perfiles con interacciones de usuarios vecinos para ordenar candidatos con potencial interés recíproco. Supera a un baseline de vecinos aleatorios en los datos de una plataforma.

**Aplicación al TFG:** ejemplo de separar recuperación de candidatos y ordenación, con un baseline sencillo de vecinos cuando haya datos adecuados. Su tasa de éxito solo considera recomendaciones con interacciones conocidas; no significa que ese porcentaje forme buenas parejas. Las relaciones históricas del TFG no proporcionan automáticamente el grafo de mensajes que necesita CCR. Una pareja no observada sigue siendo desconocida. La reciprocidad y la calidad relacional requieren etiquetas y evaluaciones diferentes.

**Revisión y recursos metodológicos extraídos**

Los perfiles permiten buscar vecinos y sus interacciones positivas y negativas ayudan a formar y ordenar candidatos. Evalúa particiones de usuarios con diez repeticiones; para top-10 y mínimo dos contactos reporta 69,26% frente a 35,19% con vecinos aleatorios. El denominador excluye candidatos sin interacción conocida, por lo que no es precisión sobre todos los recomendados. El baseline mide el valor de vecinos informativos y no demuestra superioridad frente a todo recomendador moderno. Recurso extraído: evaluar por separado cobertura de candidatos y relevancia conocida.

**Prioridad razonada:** Se mantiene Media: referencia híbrida y contraste interpretable, menos prioritaria que definir las señales y etiquetas que realmente se recogerán.

**Recursos importantes**

- [Original IJCAI](https://www.ijcai.org/Proceedings/11/Papers/367.pdf): Algoritmo de vecinos, construcción de candidatos y métrica con denominador restringido.

**Cobertura y límites de la revisión:** Texto completo local y fuente IJCAI, 6 páginas; algoritmo, partición de usuarios, definición de éxito y resultados revisados.

Copia local de consulta: `Bibliografía/01. Principal/05. Optimización de emparejamientos/LOCAL-08_2011_Joshua_Akehurst_CCR_A_Content_Collaborative_Reciprocal_Recommender_for_Online_Dating.pdf`.

### LOCAL-03 — Hopfield Networks is All You Need

[Ficha de Notion](https://app.notion.com/p/3ea512f7b51281bcaf5ffff40497309f) · [Referencia original](https://arxiv.org/abs/2008.02217) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** un atractor matemático recupera patrones; no representa automáticamente atracción humana ni forma parejas óptimas.

Ramsauer y colaboradores introducen Modern Hopfield con estados continuos y una actualización relacionada con la atención. Permite memoria asociativa, recuperación y pooling; las garantías de capacidad y recuperación tienen supuestos específicos.

**Aplicación al TFG:** fundamento técnico del experimento Hopfield. Definir qué se guarda, cuál es la consulta y cómo se puntúan candidatos; compararlo con ranking directo usando las mismas señales y etiquetas independientes. La convergencia a puntos estacionarios no garantiza máximo global, interés mutuo ni calidad futura. El aprendizaje de representaciones y memorias no debe utilizar etiquetas del test. La reciprocidad debe formularse y medirse expresamente; no aparece solo por utilizar esta red.

**Revisión y recursos metodológicos extraídos**

La actualización X·softmax(βXᵀξ) relaciona memoria asociativa y atención. Presenta capas Hopfield, HopfieldPooling y HopfieldLayer y evalúa tareas de clasificación y aprendizaje con conjuntos, no emparejamiento romántico. En los benchmarks pequeños, diferencias frente a los primeros competidores no son todas significativas: evitar afirmar superioridad universal. La capacidad exponencial depende de separación y condiciones sobre patrones, no significa poder aprender relaciones con pocos ejemplos garantizadamente. Recurso extraído: implementación oficial PyTorch y ejemplos para un prototipo posterior; distinguir del enfoque de energía para optimización de Hopfield–Tank.

**Prioridad razonada:** Se mantiene Media por secuencia de trabajo: imprescindible al concretar el experimento Hopfield, pero antes deben resolverse datos, target y evaluación. Prioridad de lectura no equivale a importancia científica ni elimina este componente comprometido.

**Recursos importantes**

- [Texto completo](https://arxiv.org/html/2008.02217v3): Regla de actualización, supuestos y resultados.
- [Código oficial: hopfield-layers](https://github.com/ml-jku/hopfield-layers): Capas PyTorch y ejemplos; revisar versión y licencia al incorporarlo.
- [Explicación de los autores](https://ml-jku.github.io/hopfield-layers/): Transición entre redes clásicas, modernas y atención; apoyo para entender la implementación.

**Cobertura y límites de la revisión:** PDF local de 94 páginas: cuerpo principal y secciones técnicas pertinentes contrastados con texto online. No auditoría completa de todas las pruebas del apéndice, réplica ni validación del código.

Copia local de consulta: `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/LOCAL-03_2021_Hubert_Ramsauer_Hopfield_Networks_is_All_You_Need.pdf`.

### LOCAL-10 — Recommending people to people: the nature of reciprocal recommenders with a case study in online dating

[Ficha de Notion](https://app.notion.com/p/3ea512f7b51281cd9b3aea132d632e6a) · [Referencia original](https://doi.org/10.1007/s11257-012-9125-0) · Prioridad **Media**.

**Nota para recordar**

**Idea clave:** lo que alguien dice buscar, a quién contacta y quién le responde son señales distintas.

El artículo amplía el marco de recomendación recíproca con un caso de citas online. Analiza preferencias explícitas e implícitas, actividad, popularidad y respuestas, además de cómo evaluar la aceptación bilateral.

**Aplicación al TFG:** distinguir señales disponibles, conducta observada y criterio de éxito. Las preferencias declaradas pueden discrepar del historial, pero no hay que presuponer historial para personas nuevas. Sus mejoras de contacto no prueban satisfacción posterior. Considerar exposición desigual y usuarios que reciben muchas recomendaciones; una explicación tampoco debe revelar preferencias privadas de terceros. Separar el predictor de calidad, el ranking y la asignación global, con evidencia independiente para cada objetivo.

**Revisión y recursos metodológicos extraídos**

Evalúa mensajes durante seis semanas: cuatro de entrenamiento y dos de test, con usuarios ya activos en entrenamiento. Por ello ese experimento temporal no demuestra generalización a personas completamente nuevas. El caso abarca preferencias, actividad, popularidad y transparencia; evitar convertir diferencias de una plataforma en reglas generales de género. Recurso extraído: esquema de señales explícitas/implícitas y auditoría de qué información puede explicarse sin revelar a terceros. La armonización direccional debe evaluarse sobre datos bilaterales comparables.

**Prioridad razonada:** Se mantiene Media: desarrollo conceptual y evaluación más completos de RECON; útil para especificar recomendación y discusión, complementario al estudio supervisado.

**Recursos importantes**

- [Artículo de revista](https://link.springer.com/article/10.1007/s11257-012-9125-0): Extensión conceptual y empírica; protocolo temporal distinto de un split por personas nuevas.

**Cobertura y límites de la revisión:** PDF local, 42 páginas; marco, protocolo temporal, reciprocidad, actividad, transparencia y discusión revisados. Publicación de revista de 2013, disponible online en 2012.

Copia local de consulta: `Bibliografía/01. Principal/05. Optimización de emparejamientos/LOCAL-10_2013_Luiz_Pizzato_Recommending_people_to_people_the_nature_of_reciprocal_recommenders_with_a_case_study_in_online_dating.pdf`.

### N24 — “Neural” computation of decisions in optimization problems

[Ficha de Notion](https://app.notion.com/p/3fa512f7b5128123837bcc10a9aaf63b) · [Referencia original](https://doi.org/10.1007/bf00339943) · Prioridad **Baja**.

**Nota para recordar**

**Idea clave:** bajar la energía de una red no garantiza encontrar la mejor solución válida de un problema combinatorio.

Hopfield y Tank codifican decisiones mediante neuronas continuas, penalizaciones de restricciones y un objetivo. Ilustran el enfoque con el viajante y simulaciones que encuentran recorridos buenos; la dinámica puede quedar atrapada en mínimos locales y depende de parámetros e inicialización.

**Aplicación al TFG:** antecedente histórico para explicar optimización mediante energía y sus límites. No es la formulación Modern Hopfield de Ramsauer ni demuestra ventajas para recomendar parejas. Si se plantea asignación global, definir restricciones y comparar con una referencia apropiada. La energía matemática no mide calidad de pareja por sí sola. No sustituir el experimento comprometido ni añadir una arquitectura por esta lectura.

**Revisión y recursos metodológicos extraídos**

Recurso extraído: separar penalización de restricciones y valor del objetivo, comprobar factibilidad y comparar resultados entre inicializaciones. Las simulaciones TSP no justifican superioridad universal ni tiempos de software derivados de predicciones sobre circuitos físicos. La función de energía tendría que diseñarse para cada problema y contrastarse con su objetivo real.

**Prioridad razonada:** Se mantiene Baja: referencia histórica; no necesaria para implementar la memoria asociativa moderna del experimento previsto.

**Recursos importantes**

- [Original consultado](https://komazawa-deep-learning.github.io/2024cogpsy/1985Hopfield_Tank_Neural_computation_of_decisions_in_optimization_problems.pdf): Copia del artículo original para contexto histórico; no implementación adoptada.

**Cobertura y límites de la revisión:** Texto completo online, 12 páginas; fundamentos, codificación TSP, simulaciones y discusión de mínimos locales revisados. Sin descarga local lograda ni réplica.

### LOCAL-15 — Commitment and its theorized determinants: A meta-analysis of the Investment Model

[Ficha de Notion](https://app.notion.com/p/3fa512f7b51281d0b6e3c8d244426e96) · [Referencia original](https://doi.org/10.1111/1475-6811.00035) · Prioridad **Baja**.

**Nota para recordar**

**Idea clave:** permanecer en una relación no demuestra estar satisfecho con ella.

El metaanálisis del modelo de inversión reúne 52 estudios. Satisfacción, calidad de las alternativas e inversiones se asocian con compromiso, y este con permanecer o romper. El compromiso es un constructo distinto de la calidad relacional.

**Aplicación al TFG:** evitar que duración, continuidad o ausencia de ruptura se conviertan automáticamente en etiquetas de buena relación. Las inversiones y alternativas de una relación ya iniciada pueden ser variables posteriores; no introducirlas como predictores T0 sin una referencia temporal válida. Las asociaciones agregadas no establecen causalidad ni pesos para Q. Sirve para delimitar y discutir el target, sin añadir otro modelo o cuestionario obligatorio al protocolo.

**Revisión y recursos metodológicos extraídos**

60 muestras y 11.582 participantes; satisfacción, alternativas e inversiones explican conjuntamente alrededor de dos tercios de la varianza del compromiso en el conjunto analizado. Ese resultado no es capacidad de predecir calidad futura fuera de muestra. Incluye contextos no románticos y heterogeneidad de medidas y diseños. Recurso metodológico: mapa de constructos y tiempos de medida; la continuidad puede depender de inversiones o alternativas y no solo de bienestar, por lo que duración no basta para validar Q.

**Prioridad razonada:** Se mantiene Baja: útil para distinguir satisfacción, compromiso y continuidad; secundaria respecto a las escalas y variables del objetivo principal.

**Recursos importantes**

- [Metaanálisis original](https://doi.org/10.1111/1475-6811.00035): Definiciones y asociaciones del modelo de inversión; no fórmula de calidad relacional.

**Cobertura y límites de la revisión:** PDF local, 21 páginas; método, síntesis, discusión y limitaciones revisados. Referencia editorial contrastada; sin recálculo de efectos.

Copia local de consulta: `Bibliografía/02. Secundario/LOCAL-15_2003_Benjamin_Le_Commitment_and_its_theorized_determinants_A_meta_analysis_of_the_Investment_Model.pdf`.

### LOCAL-14 — How anxious and avoidant attachment affect romantic relationship quality differently: A meta-analytic review

[Ficha de Notion](https://app.notion.com/p/3fa512f7b51281d1979efab6f9835fb9) · [Referencia original](https://doi.org/10.1002/ejsp.1842) · Prioridad **Baja**.

**Nota para recordar**

**Idea clave:** ansiedad y evitación no se relacionan de la misma forma con todas las facetas de una relación.

Esta revisión de 73 estudios diferencia satisfacción, conexión y apoyo, y conflicto. La evitación se asocia más con resultados negativos en las primeras facetas y la ansiedad más con conflicto. Son asociaciones, no diagnósticos ni destinos inevitables.

**Aplicación al TFG:** justificar que el apego se represente dimensionalmente y que calidad relacional no se reduzca sin más a una única faceta. Las muestras incluidas son de relaciones heterosexuales vigentes y predominan medidas concurrentes de autoinforme: generalizar a otras poblaciones, relaciones terminadas o predicción desde T0 requiere evidencia adicional. Complementa el metaanálisis de Candel; no fija escala, target ni pesos.

**Revisión y recursos metodológicos extraídos**

118 muestras de 73 estudios. El patrón difiere por faceta de calidad y no justifica clasificar parejas como compatibles/incompatibles a partir de una etiqueta de apego. La restricción a relaciones actuales limita estudiar las que ya terminaron; el diseño concurrente dificulta separar direcciones causales. Algunos contrastes de moderación dejan de sostenerse con ajustes por comparaciones múltiples. Recurso extraído: tabla de dimensiones de apego frente a facetas del resultado. El PDF presenta discrepancia del total de participantes entre resumen y discusión; se omite una cifra única hasta aclararla.

**Prioridad razonada:** Se mantiene Baja: aporta matices por resultado, pero se solapa con Candel y Turliuc, más reciente y explícito sobre actor y pareja.

**Recursos importantes**

- [Artículo original](https://onlinelibrary.wiley.com/doi/abs/10.1002/ejsp.1842): Diferencias por dimensión y faceta; complementar con Candel y Turliuc, no duplicar evidencia como estudios independientes.

**Cobertura y límites de la revisión:** PDF local, 14 páginas; medidas, síntesis, contrastes, discusión y limitaciones revisados; resumen editorial contrastado.

Copia local de consulta: `Bibliografía/02. Secundario/LOCAL-14_2012_Tianyuan_Li_How_anxious_and_avoidant_attachment_affect_romantic_relationship_quality_differently_A_meta_analytic_review.pdf`.

### LOCAL-02 — DCRS: a deep contrast reciprocal recommender system

[Ficha de Notion](https://app.notion.com/p/3ea512f7b512812d852dd6a090bd1e19) · [Referencia original](https://doi.org/10.1007/s00521-021-06749-2) · Prioridad **Baja**.

**Nota para recordar**

**Idea clave:** un grafo de mensajes puede aprender interés recíproco, pero no existe si solo tenemos parejas históricas y cuestionarios.

DCRS aprende representaciones de usuarios, utiliza vecinos recíprocos y contrasta relaciones recíprocas y no recíprocas. Se evalúa sobre dos grandes conjuntos de interacciones y mejora frente a los métodos comparados según sus métricas.

**Aplicación al TFG:** antecedente avanzado para explicar interés y atractivo dentro de una red social de interacciones. Aquí atractivo no significa necesariamente belleza facial: las fotos se proponen como trabajo futuro. La complejidad y los datos necesarios exceden el diseño previsto; no adoptarlo por sus resultados. Su éxito mide interacciones conocidas, no calidad futura. Un par no observado no es un rechazo, y separar visualmente embeddings por género no demuestra buenas recomendaciones.

**Revisión y recursos metodológicos extraídos**

El primer dataset exige usuarios con más de 40 mensajes y contiene 228.470 usuarios y 25.168.824 mensajes; el segundo combina clics y mensajes como señales. Evalúa listas de 100 usuarios seleccionados por dataset y Success@N sobre éxitos y fallos conocidos, no necesariamente todos los recomendados. Antes de reproducirlo sería imprescindible aclarar construcción del grafo, particiones y ausencia de fuga; el protocolo descrito no permite dar por demostrada generalización a personas nuevas. Recurso extraído: distinguir estructura, atributos y señal bilateral; no se ha verificado código oficial ni acceso actual al dataset histórico de competición.

**Prioridad razonada:** Se mantiene Baja: contexto avanzado de grafos con datos y complejidad poco ajustados a las 250–400 relaciones previstas; no requisito del anteproyecto.

**Recursos importantes**

- [Artículo original](https://link.springer.com/article/10.1007/s00521-021-06749-2): Método contrastivo y evaluación; señales de interacción distintas del target del TFG.

**Cobertura y límites de la revisión:** PDF local, 13 páginas; arquitectura, datasets, métricas, baselines, parámetros, resultados y conclusión revisados; referencia editorial contrastada. No réplica.

Copia local de consulta: `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/LOCAL-02_2022_Linhao_Luo_DCRS_a_deep_contrast_reciprocal_recommender_system.pdf`.

## Registro y continuidad

Los registros anteriores del catálogo y de la revisión del 15-10-2026 se conservan como historial. El registro guiado contiene ahora 34 referencias distintas. No se alteran DECISIONS, ROADMAP ni el protocolo por una lectura bibliográfica.

[Registro de repaso guiado](GUIDED_REVIEW.md) · Verificación detallada de este lote (`review_2026-10-22.json`, *histórico en Git `4753e25`*).

Próximo paso sugerido, pendiente de acuerdo científico: convertir la bibliografía prioritaria en una matriz de instrumentos, constructos y tiempos T0/T1 para discutir con el tutor. No se da por seleccionado un cuestionario ni por fijada la fórmula de Q.
