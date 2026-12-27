# Fichas críticas por referencia

El alcance, criterios y límites generales constan en [AUDIT.md](AUDIT.md). Cada ficha distingue hallazgos del artículo y aplicación propuesta al TFG. Las cifras solo se incluyen cuando se identificó su fuente. Los artículos metodológicos o revisiones no requieren inventar una métrica de rendimiento.


## LOCAL-01 — Attribute-Aware Convolutional Neural Networks for Facial Beauty Prediction


**Referencia:** Luojun Lin; Lingyu Liang; Lianwen Jin; Weijie Chen (2019). *Attribute-Aware Convolutional Neural Networks for Facial Beauty Prediction*. IJCAI, 847–853.

**Fuente:** [10.24963/ijcai.2019/119](https://doi.org/10.24963/ijcai.2019/119).

**Objetivo y método:** AaNet modifica filtros con atributos; P-AaNet aprende pseudoatributos. Experimentos de belleza facial agregada en SCUT-FBP5500/500, con validación cruzada.

**Resultados verificados:** Tabla 4: ResNet-18 Pearson .8900, MAE .2419; AaNet+ResNet-18 .9055 y .2236. Son puntuaciones medias de belleza, no probabilidades de interés recíproco.

**Aplicación propuesta:** Justificar transferencia y una comparación visual sencilla en OBJ-05; separar atractivo agregado y preferencia personal.

**Limitaciones:** No valida satisfacción ni entrenamiento con 20–40 personas. Usar sexo/raza como atributos exige justificación propia; no copiar estos predictores automáticamente.

**Importancia y clasificación:** 8/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA`.

**Otros apartados:** Dataset; evaluación; sesgos.

**Recomendación:** referencia metodológica. **Prioridad:** Media.

**Evidencia y estado:** PDF pp. 1, 3–7; tabla 4 p. 5. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/LOCAL-01_2019_Luojun_Lin_Attribute_Aware_Convolutional_Neural_Networks_for_Facial_Beauty_Prediction.pdf`.



## LOCAL-02 — DCRS: a deep contrast reciprocal recommender system


**Referencia:** Linhao Luo; Xiaofeng Zhang; Xiaoyun Chen; Kai Liu; Dan Peng; Xiaofei Yang (2022). *DCRS: a deep contrast reciprocal recommender system*. Neural Computing and Applications, 34, 6413–6425.

**Fuente:** [10.1007/s00521-021-06749-2](https://doi.org/10.1007/s00521-021-06749-2).

**Objetivo y método:** DCRS aprende representaciones mediante grafos y aprendizaje contrastivo orientado a reciprocidad; compara recomendadores en dos grandes datasets de interacciones.

**Resultados verificados:** Primer dataset: 228.470 usuarios y 25.168.824 mensajes. Tabla 3: Success@10 .4311 frente a .2956 de RECON; en el segundo .0513 frente a .0309. No gana en todas las configuraciones.

**Aplicación propuesta:** Referencia de personalización y ablación de vecinos recíprocos; explicar por qué conviene empezar con modelos mucho menores.

**Limitaciones:** Escala y densidad muy superiores al TFG. Success@N se condiciona a interacciones conocidas; no es automáticamente Precision@N ni calidad de pareja.

**Importancia y clasificación:** 7/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA`.

**Otros apartados:** Reciprocidad; evaluación.

**Recomendación:** citar como fundamento. **Prioridad:** Baja.

**Evidencia y estado:** PDF secciones 3–5, tablas 1, 3 y 4; discusión/conclusión. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/LOCAL-02_2022_Linhao_Luo_DCRS_a_deep_contrast_reciprocal_recommender_system.pdf`.



## LOCAL-03 — Hopfield Networks is All You Need


**Referencia:** Hubert Ramsauer; Bernhard Schäfl; Johannes Lehner; Philipp Seidl; Michael Widrich; Thomas Adler; Lukas Gruber; Markus Holzleitner; Milena Pavlović; Geir Kjetil Sandve; Victor Greiff; David Kreil; Michael Kopp; Günter Klambauer; Johannes Brandstetter; Sepp Hochreiter (2021). *Hopfield Networks is All You Need*. ICLR 2021; copia arXiv:2008.02217v3.

**Fuente:** [Página oficial](https://arxiv.org/abs/2008.02217).

**Objetivo y método:** Memoria asociativa continua con energía log-sum-exp; la actualización se relaciona con atención. Teoría y experimentos de multiple instance learning y otras tareas.

**Resultados verificados:** Ofrece recuperación rápida bajo condiciones de separación/capacidad y una regla equivalente a atención. Los experimentos estudian clasificación y memoria; no demuestran asignación óptima de parejas.

**Aplicación propuesta:** Definir Modern Hopfield como recuperación o reordenación, con memoria exclusiva del train y ablación frente a producto escalar/ranking directo.

**Limitaciones:** Convergencia a puntos estacionarios no garantiza matching global óptimo. Revisión del artículo principal; no se han reproducido todas las pruebas del apéndice de la copia de 94 páginas.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA`.

**Otros apartados:** Matching; evaluación.

**Recomendación:** implementar y comparar en la fase prevista. **Prioridad:** Media.

**Evidencia y estado:** PDF pp. 1–9, secciones 2–5; arXiv v3 2021, publicación ICLR 2021. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/LOCAL-03_2021_Hubert_Ramsauer_Hopfield_Networks_is_All_You_Need.pdf`.



## LOCAL-04 — ImRec: Learning Reciprocal Preferences Using Images


**Referencia:** James Neve; Ryan McConville (2020). *ImRec: Learning Reciprocal Preferences Using Images*. RecSys, 170–179.

**Fuente:** [10.1145/3383313.3411476](https://doi.org/10.1145/3383313.3411476).

**Objetivo y método:** CNN siamesa que compara imágenes de preferencias positivas/negativas, embeddings de 128 dimensiones y agregación mediante regresor; media armónica para fusionar ambas direcciones.

**Resultados verificados:** Tabla 2: ImRec precision .59, recall .91, F1 .71, AUC .65; RECON .59/.64/.61/.51. Tabla 3: con un like y un nope, AUC .613 frente a .530 de LFRR; LFRR supera ImRec desde K=5 en esa tabla.

**Aplicación propuesta:** Guardar evaluador, evaluado y valoración explícita; estudiar baseline de preferencias con embeddings congelados y número de observaciones por usuario.

**Limitaciones:** No es ResNet-18 preentrenada ni cold start sin historial. Usa gran dataset; no justifica entrenar una siamesa desde cero en el TFG. Preferencias de imagen no miden calidad futura.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA`.

**Otros apartados:** Marco; diseño visual; evaluación.

**Recomendación:** referencia metodológica. **Prioridad:** Media.

**Evidencia y estado:** PDF pp. 3–9, secciones 3.2–4.5, tablas 1–3; media armónica p. 5. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/LOCAL-04_2020_James_Neve_ImRec_Learning_Reciprocal_Preferences_Using_Images.pdf`.



## LOCAL-05 — Measuring adult romantic attachment: psychometric properties of the brief Spanish version of the Experiences in Close Relationships


**Referencia:** Mónica Guzmán-González; Diana Rivera-Ottenberger; Audrey Brassard; Rosario Spencer; Marie-France Lafontaine (2020). *Measuring adult romantic attachment: psychometric properties of the brief Spanish version of the Experiences in Close Relationships*. Psicologia: Reflexão e Crítica, 33, 9.

**Fuente:** [10.1186/s41155-020-00145-w](https://doi.org/10.1186/s41155-020-00145-w).

**Objetivo y método:** Validación psicométrica de ECR-12 en seis muestras chilenas de habla española; análisis factorial confirmatorio, invariancia y validez concurrente.

**Resultados verificados:** Muestra agregada de 3.703 adultos; respalda dos dimensiones, ansiedad y evitación, y examina invariancia por género y distintas poblaciones.

**Aplicación propuesta:** Comparar ECR-12 con ECR-RS global al elegir el bloque de apego, documentando población, instrucciones, puntuación y carga.

**Limitaciones:** Español de Chile no demuestra invariancia en España ni validez de reconstruir T0. Medir apego actual a la pareja y usarlo como T0 produciría contaminación temporal.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/02. Diseño del dataset`.

**Otros apartados:** Variables; sesgos retrospectivos.

**Recomendación:** referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** PDF resumen, método, tablas factoriales y discusión, 14 páginas. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/01. Principal/02. Diseño del dataset/LOCAL-05_2020_Monica_Guzman_Gonzalez_Measuring_adult_romantic_attachment_psychometric_properties_of_the_brief_Spanish_version_of_the_Experiences_in_Clos.pdf`.



## LOCAL-06 — Machine learning uncovers the most robust self-report predictors of relationship quality across 43 longitudinal couples studies


**Referencia:** Samantha Joel; Paul W. Eastwick; Colleen J. Allison et al. (lista completa en el PDF original) (2020). *Machine learning uncovers the most robust self-report predictors of relationship quality across 43 longitudinal couples studies*. PNAS, 117(32), 19061–19071.

**Fuente:** [10.1073/pnas.1917036117](https://doi.org/10.1073/pnas.1917036117).

**Objetivo y método:** Random Forest sobre 43 datasets longitudinales diádicos, 29 laboratorios y 11.196 parejas; comparación de predictores individuales y propios de la relación.

**Resultados verificados:** Predictores específicos de la relación explican hasta 45% al inicio y 18% al final; los individuales 21% y 12%. El cambio longitudinal resulta mucho menos predecible.

**Aplicación propuesta:** Fundamentar el objetivo de calidad y sus límites, separar explicación contemporánea de predicción anterior al inicio; comparar aportación incremental de bloques T0.

**Limitaciones:** Las parejas ya existían. Percepción de compromiso, satisfacción sexual y conflicto actual son información de la relación; no trasladar el 45% al TFG ni convertir estos datos en inputs T0.

**Importancia y clasificación:** 10/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/01. Marco teórico`.

**Otros apartados:** Dataset; target; validación; discusión.

**Recomendación:** citar como fundamento. **Prioridad:** Alta.

**Evidencia y estado:** PDF pp. 1–8, resultados y discusión; 43 estudios no son 43 ensayos de matchmaking. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/01. Principal/01. Marco teórico/LOCAL-06_2020_Samantha_Joel_Machine_learning_uncovers_the_most_robust_self_report_predictors_of_relationship_quality_across_43_longitudinal_cou.pdf`.



## LOCAL-07 — Machine learning meets partner matching: Predicting the future relationship quality based on personality traits


**Referencia:** Inga Großmann; André Hottung; Artus Krohn-Grimberghe (2019). *Machine learning meets partner matching: Predicting the future relationship quality based on personality traits*. PLOS ONE, 14(3), e0213569.

**Fuente:** [10.1371/journal.pone.0213569](https://doi.org/10.1371/journal.pone.0213569).

**Objetivo y método:** Elastic Net, 229 facetas y variables derivadas; seguimiento a cuatro años y CV repetida 10×10 con ajuste anidado. Cada pareja permanece en el mismo fold e imputación ajustada en train.

**Resultados verificados:** 192 personas: 110 de 55 parejas con ambos resultados y 82 de otras 82 parejas con un resultado. R² global aproximado .37; partner/similitud no añaden mejora a actor en sus comparaciones.

**Aplicación propuesta:** Añadir Elastic Net como comparación futura y contrastar actor/pareja/similitud mediante ablación. Es un antecedente directo del proyecto principal.

**Limitaciones:** Relaciones ya existentes en T1; 27 casos incorporan personalidad de un miembro medida en T2. Dataset combinado, pérdida de seguimiento y miles de variables impiden extrapolar .37 a desconocidos o a una escala breve.

**Importancia y clasificación:** 10/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/03. Modelo de datos y variables`.

**Otros apartados:** Marco; cuestionario; evaluación; limitaciones.

**Recomendación:** implementar baseline y usar referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** PDF pp. 4–10, especialmente 2.2.1–2.2.2 pp. 5–6, 2.3.4 p. 8 y tabla 4. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/01. Principal/03. Modelo de datos y variables/LOCAL-07_2019_Inga_Gromann_Machine_learning_meets_partner_matching_Predicting_the_future_relationship_quality_based_on_personality_traits.pdf`.



## LOCAL-08 — CCR – A Content-Collaborative Reciprocal Recommender for Online Dating


**Referencia:** Joshua Akehurst; Irena Koprinska; Kalina Yacef; Luiz Pizzato; Judy Kay; Tomasz Rej (2011). *CCR – A Content-Collaborative Reciprocal Recommender for Online Dating*. IJCAI, 2199–2204.

**Fuente:** [Página oficial](https://www.ijcai.org/Proceedings/11/Papers/367.pdf).

**Objetivo y método:** Combina contenido y vecinos colaborativos para generar recomendaciones recíprocas; positivos y negativos contribuyen al soporte. Separación de usuarios y repetición del experimento.

**Resultados verificados:** Resumen: Success@10 69,26% frente a 35,19% del baseline con vecinos aleatorios. Tabla 1 presenta cantidades con denominadores que deben leerse junto al protocolo.

**Aplicación propuesta:** Baseline de recomendación con atributos y tratamiento de señales negativas explícitas.

**Limitaciones:** Ordenar candidatos no resuelve asignación exclusiva global. No usar el 25,59% de tabla 1 como 24.079/167.810: esa división no coincide y el denominador requiere aclaración.

**Importancia y clasificación:** 8/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/05. Optimización de emparejamientos`.

**Otros apartados:** Representación; evaluación de rankings.

**Recomendación:** referencia metodológica. **Prioridad:** Media.

**Evidencia y estado:** PDF pp. 1–6, método, evaluación y conclusión. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/01. Principal/05. Optimización de emparejamientos/LOCAL-08_2011_Joshua_Akehurst_CCR_A_Content_Collaborative_Reciprocal_Recommender_for_Online_Dating.pdf`.



## LOCAL-09 — Reciprocal Recommender Systems: Analysis of state-of-art literature, challenges and opportunities towards social recommendation


**Referencia:** Iván Palomares; James Neve; Carlos Porcel; Luiz Pizzato; Ido Guy; Enrique Herrera-Viedma (2021). *Reciprocal Recommender Systems: Analysis of state-of-art literature, challenges and opportunities towards social recommendation*. Information Fusion, 69, 103–127; corrigendum 75, 101.

**Fuente:** [10.1016/j.inffus.2020.12.001](https://doi.org/10.1016/j.inffus.2020.12.001).

**Objetivo y método:** Revisión y taxonomía de recomendadores recíprocos, aplicaciones, operadores de fusión, evaluación y problemas abiertos.

**Resultados verificados:** Distingue preferencias de ambos lados, interacciones observadas y retos de cold start. No contiene una única mejora experimental atribuible a todos los sistemas.

**Aplicación propuesta:** Marco de reciprocidad; seleccionar baselines y describir operadores sin atribuir validez psicológica universal a la media armónica.

**Limitaciones:** Complementar con literatura de asignación y evaluación reciente. El corrigendum incorporado añade a James Neve como segundo autor; citar la autoría corregida.

**Importancia y clasificación:** 10/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/05. Optimización de emparejamientos`.

**Otros apartados:** Marco; arquitectura; evaluación.

**Recomendación:** citar como fundamento. **Prioridad:** Alta.

**Evidencia y estado:** PDF pp. 1–26, secciones 3–5 y discusión; p. 27 corrigendum DOI 10.1016/j.inffus.2021.04.013. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/01. Principal/05. Optimización de emparejamientos/LOCAL-09_2021_Ivan_Palomares_Reciprocal_Recommender_Systems_Analysis_of_state_of_art_literature_challenges_and_opportunities_towards_social_reco.pdf`.



## LOCAL-10 — Recommending people to people: the nature of reciprocal recommenders with a case study in online dating


**Referencia:** Luiz Pizzato; Tomasz Rej; Joshua Akehurst; Irena Koprinska; Kalina Yacef; Judy Kay (2013). *Recommending people to people: the nature of reciprocal recommenders with a case study in online dating*. User Modeling and User-Adapted Interaction, 23, 447–488.

**Fuente:** [10.1007/s11257-012-9125-0](https://doi.org/10.1007/s11257-012-9125-0).

**Objetivo y método:** Formaliza propiedades de people-to-people y estudia recomendación en un sitio de citas: perfiles explícitos/implícitos, actividad, popularidad y reciprocidad.

**Resultados verificados:** Caso analizado: los comportamientos y preferencias declaradas difieren; sección 5.3 informa que en 62% de interacciones exitosas las preferencias explícitas no coincidían con el perfil del destinatario, en una muestra auxiliar de 8.000 usuarios.

**Aplicación propuesta:** Justificar métricas en ambas direcciones, baselines explícitos e implícitos y evaluación por disponibilidad de historial.

**Limitaciones:** Son contactos y respuestas, no satisfacción ni evidencia de éxito relacional duradero. Las asociaciones de actividad/género dependen de esa plataforma y época.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/05. Optimización de emparejamientos`.

**Otros apartados:** Marco; evaluación; sesgos de selección.

**Recomendación:** citar como fundamento. **Prioridad:** Media.

**Evidencia y estado:** PDF secciones 2–6, especialmente pp. 22–25 y discusión final. Año de revista 2013, publicación online 2012. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/01. Principal/05. Optimización de emparejamientos/LOCAL-10_2013_Luiz_Pizzato_Recommending_people_to_people_the_nature_of_reciprocal_recommenders_with_a_case_study_in_online_dating.pdf`.



## LOCAL-11 — RECON: A Reciprocal Recommender for Online Dating


**Referencia:** Luiz Pizzato; Tomek Rej; Thomas Chung; Irena Koprinska; Judy Kay (2010). *RECON: A Reciprocal Recommender for Online Dating*. RecSys, 207–214.

**Fuente:** [10.1145/1864708.1864747](https://doi.org/10.1145/1864708.1864747).

**Objetivo y método:** RECON aprende preferencias implícitas del historial de expresiones de interés y combina puntuaciones direccionales con media armónica; evaluación offline en citas.

**Resultados verificados:** Resumen: éxito en top 10 de 23% a 42% respecto al baseline estudiado; para nuevos usuarios informa 26%. Son resultados bajo su definición de éxito.

**Aplicación propuesta:** Comparación sencilla de scoring bidireccional y contraste entre preferencias declaradas e inferidas, cuando haya historial train.

**Limitaciones:** No promete 42% en el TFG ni predice calidad de una relación; ausencia de contacto no equivale a rechazo. Ranking no garantiza emparejamiento uno a uno.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/05. Optimización de emparejamientos`.

**Otros apartados:** Arquitectura; evaluación.

**Recomendación:** implementar baseline simplificado. **Prioridad:** Media.

**Evidencia y estado:** PDF pp. 1, 3–7; método y evaluación. DOI y paginación RecSys 207–214. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/01. Principal/05. Optimización de emparejamientos/LOCAL-11_2010_Luiz_Pizzato_RECON_A_Reciprocal_Recommender_for_Online_Dating.pdf`.



## LOCAL-12 — Insecure attachment and relationship satisfaction: A meta-analysis of actor and partner associations


**Referencia:** Octav-Sorin Candel; Maria Nicoleta Turliuc (2019). *Insecure attachment and relationship satisfaction: A meta-analysis of actor and partner associations*. Personality and Individual Differences, 147, 190–199.

**Fuente:** [10.1016/j.paid.2019.04.037](https://doi.org/10.1016/j.paid.2019.04.037).

**Objetivo y método:** Revisión sistemática y metaanálisis de 132 estudios sobre apego inseguro y satisfacción, con asociaciones actor y pareja y análisis de moderadores.

**Resultados verificados:** Ansiedad y evitación se asocian negativamente con satisfacción propia y de la pareja; las asociaciones actor son mayores. Hay heterogeneidad metodológica y cultural.

**Aplicación propuesta:** Justificar interés del apego y contrastar interpretaciones de efectos actor/pareja, conservándolo como apoyo psicológico secundario.

**Limitaciones:** Asociaciones no causales y mayoritariamente observacionales; no fijan pesos de un score ni identifican compatibilidad entre desconocidos.

**Importancia y clasificación:** 8/10; Secundario. **Carpeta única:** `Bibliografía/02. Secundario`.

**Otros apartados:** Marco; variables; discusión.

**Recomendación:** conservar como contexto. **Prioridad:** Media.

**Evidencia y estado:** PDF resumen, método, resultados, discusión y conclusión, pp. 1–9. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/02. Secundario/LOCAL-12_2019_Octav_Sorin_Candel_Insecure_attachment_and_relationship_satisfaction_A_meta_analysis_of_actor_and_partner_associations.pdf`.



## LOCAL-13 — Testing the ruler with item response theory: Increasing precision of measurement for relationship satisfaction with the Couples Satisfaction Index


**Referencia:** Janette L. Funk; Ronald D. Rogge (2007). *Testing the ruler with item response theory: Increasing precision of measurement for relationship satisfaction with the Couples Satisfaction Index*. Journal of Family Psychology, 21(4), 572–583.

**Fuente:** [10.1037/0893-3200.21.4.572](https://doi.org/10.1037/0893-3200.21.4.572).

**Objetivo y método:** Desarrolla CSI con teoría de respuesta al ítem; compara precisión frente a ocho medidas de satisfacción usando 5.315 participantes online y un conjunto amplio de ítems.

**Resultados verificados:** Versiones CSI-32, CSI-16 y CSI-4. Tabla 1: CSI-4 rango 0–21 y alfa .94 en su muestra. Apéndice: ítems 1, 12, 19 y 22; las opciones de respuesta no tienen todas el mismo máximo.

**Aplicación propuesta:** Promover de Secundario a Principal: candidato directo para satisfacción individual S_A/S_B; conservar respuestas individuales antes de estudiar cualquier agregación.

**Limitaciones:** No valida compatibilidad de desconocidos ni la media armónica de dos CSI. Adaptación española, licencia e instrucciones retrospectivas deben confirmarse; el punto de corte no es diagnóstico para esta muestra.

**Importancia y clasificación:** 10/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/02. Diseño del dataset`.

**Otros apartados:** Target; evaluación psicométrica.

**Recomendación:** referencia metodológica para seleccionar target. **Prioridad:** Alta.

**Evidencia y estado:** PDF pp. 1–10 y apéndice pp. 11–12; tabla 1 p. 8. Revisión crítica focalizada: método, resultados y discusión.

**Errata corregida el 2026-10-21:** la referencia a «tabla 3» del registro inicial era incorrecta. El PDF original sitúa rango y alfa de CSI-4 en la tabla 1. Se conserva esta procedencia; las cifras y la interpretación no cambian. Revisión conjunta posterior en GUIDED_REVIEW.

**Archivo:** `Bibliografía/01. Principal/02. Diseño del dataset/LOCAL-13_2007_Janette_L_Funk_Testing_the_ruler_with_item_response_theory_Increasing_precision_of_measurement_for_relationship_satisfaction_with_.pdf`.



## LOCAL-14 — How anxious and avoidant attachment affect romantic relationship quality differently: A meta-analytic review


**Referencia:** Tianyuan Li; Darius K-S. Chan (2012). *How anxious and avoidant attachment affect romantic relationship quality differently: A meta-analytic review*. European Journal of Social Psychology, 42, 406–419.

**Fuente:** [10.1002/ejsp.1842](https://doi.org/10.1002/ejsp.1842).

**Objetivo y método:** Metaanálisis de dimensiones de apego y resultados cognitivos, afectivos y conductuales, con 73 estudios, 118 muestras independientes y 21.602 personas.

**Resultados verificados:** Evitación se asocia más con menor satisfacción/apoyo; ansiedad con mayor conflicto. Moderación por género débil; los pocos contrastes dejan de ser significativos tras corrección Bonferroni.

**Aplicación propuesta:** Contexto dimensional del apego; justificar medir ansiedad y evitación de forma separada.

**Limitaciones:** No es el artículo APIM de Li Yu-Hui y Huang Fei. No convertir asociaciones en reglas deterministas ni inferir diferencias universales de género.

**Importancia y clasificación:** 8/10; Secundario. **Carpeta única:** `Bibliografía/02. Secundario`.

**Otros apartados:** Variables; limitaciones.

**Recomendación:** conservar como contexto. **Prioridad:** Baja.

**Evidencia y estado:** PDF resumen, metodología metaanalítica, tablas y discusión/conclusión pp. 8–11. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/02. Secundario/LOCAL-14_2012_Tianyuan_Li_How_anxious_and_avoidant_attachment_affect_romantic_relationship_quality_differently_A_meta_analytic_review.pdf`.



## LOCAL-15 — Commitment and its theorized determinants: A meta-analysis of the Investment Model


**Referencia:** Benjamin Le; Christopher R. Agnew (2003). *Commitment and its theorized determinants: A meta-analysis of the Investment Model*. Personal Relationships, 10, 37–57.

**Fuente:** [10.1111/1475-6811.00035](https://doi.org/10.1111/1475-6811.00035).

**Objetivo y método:** Metaanálisis del Investment Model: 52 estudios, 60 muestras independientes y 11.582 participantes; satisfacción, alternativas e inversión como correlatos del compromiso.

**Resultados verificados:** Las tres dimensiones explican conjuntamente alrededor de dos tercios de la varianza del compromiso; compromiso se asocia con continuidad/ruptura.

**Aplicación propuesta:** Distinguir satisfacción, compromiso y estabilidad al redactar el marco conceptual y discutir la etiqueta.

**Limitaciones:** No valida sumarlas con pesos .70/.20/.10 ni usar compromiso o duración posterior como inputs T0. Incluye ámbitos relacionales y no relacionales.

**Importancia y clasificación:** 6/10; Secundario. **Carpeta única:** `Bibliografía/02. Secundario`.

**Otros apartados:** Target; discusión.

**Recomendación:** conservar como contexto. **Prioridad:** Baja.

**Evidencia y estado:** PDF resumen, método, resultados y discusión pp. 14–18. Revisión crítica focalizada: método, resultados y discusión.

**Archivo:** `Bibliografía/02. Secundario/LOCAL-15_2003_Benjamin_Le_Commitment_and_its_theorized_determinants_A_meta_analysis_of_the_Investment_Model.pdf`.



## N01 — Initial impressions of compatibility and mate value predict later dating and romantic interest


**Referencia:** Alexander Baxter; Jessica A. Maxwell; Karen L. Bales; Eli J. Finkel; Emily A. Impett; Paul W. Eastwick (2022). *Initial impressions of compatibility and mate value predict later dating and romantic interest*. Proceedings of the National Academy of Sciences, 119(45), artículo e2206925119.

**Fuente:** [10.1073/pnas.2206925119](https://doi.org/10.1073/pnas.2206925119).

**Objetivo y método:** Tres estudios de speed dating y seguimiento; SRM y modelos multinivel separan selectividad, deseabilidad y deseo específico.

**Resultados verificados:** 559 participantes, más de 6.600 citas y 6.100 informes de seguimiento. Las primeras impresiones específicas y la deseabilidad predicen interés/contactos posteriores.

**Aplicación propuesta:** Fundamentar el experimento complementario y diferenciar interés observado tras una cita de calidad de una relación futura.

**Limitaciones:** No demuestra predecir química antes de conocerse ni satisfacción a largo plazo; valoraciones repetidas no son participantes independientes.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/01. Marco teórico`.

**Otros apartados:** Dataset; modelo diádico; evaluación.

**Recomendación:** citar como fundamento. **Prioridad:** Media.

**Evidencia y estado:** PDF eScholarship pp. 2–10, resultados, tablas 1–2 y métodos. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/01. Marco teórico/N01_2022_Alexander_Baxter_Initial_impressions_of_compatibility_and_mate_value_predict_later_dating_and_romantic_interest.pdf`.

**Versión conservada:** Copia editorial o de autor; https://escholarship.org/content/qt1mv7f02n/qt1mv7f02n.pdf.



## N02 — Is Romantic Desire Predictable? Machine Learning Applied to Initial Romantic Attraction


**Referencia:** Samantha Joel; Paul W. Eastwick; Eli J. Finkel (2017). *Is Romantic Desire Predictable? Machine Learning Applied to Initial Romantic Attraction*. Psychological Science, 28(10), 1478-1489.

**Fuente:** [10.1177/0956797617714580](https://doi.org/10.1177/0956797617714580).

**Objetivo y método:** Random Forest sobre más de 100 rasgos y preferencias previos a dos estudios de speed dating; descompone deseo en actor, pareja y relación.

**Resultados verificados:** Resumen editorial: predice 4–18% de varianza actor y 7–27% de pareja; no logra predecir el componente específico de relación con esos inputs.

**Aplicación propuesta:** Introducir un baseline de deseabilidad general y expresar como hipótesis, no promesa, la personalización entre desconocidos.

**Limitaciones:** Resultado de ese diseño de atracción; no prueba imposibilidad universal ni evalúa el target histórico del TFG. Texto completo pendiente de acceso.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/01. Marco teórico`.

**Otros apartados:** Arquitectura visual; discusión.

**Recomendación:** citar como fundamento. **Prioridad:** Alta.

**Evidencia y estado:** DOI/Crossref y resumen editorial; publicación Psychological Science 2017. Resumen/fuente editorial revisados; lectura íntegra pendiente.

**Archivo:** `Bibliografía/01. Principal/01. Marco teórico/N02_2017_Samantha_Joel_Is_Romantic_Desire_Predictable_Machine_Learning_Applied_to_Initial_Romantic_Attraction.url`.

**Versión conservada:** Copia editorial o de autor; sin PDF local.



## N03 — Online Dating: A Critical Analysis From the Perspective of Psychological Science


**Referencia:** Eli J. Finkel; Paul W. Eastwick; Benjamin R. Karney; Harry T. Reis; Susan Sprecher (2012). *Online Dating: A Critical Analysis From the Perspective of Psychological Science*. Psychological Science in the Public Interest, 13(1), 3-66.

**Fuente:** [10.1177/1529100612436522](https://doi.org/10.1177/1529100612436522).

**Objetivo y método:** Revisión crítica de evidencia psicológica sobre acceso, comunicación y matching en citas online.

**Resultados verificados:** Distingue ventajas de acceso de las afirmaciones sobre algoritmos de compatibilidad; identifica falta de evidencia de muchas promesas comerciales de aquella época.

**Aplicación propuesta:** Justificar un planteamiento de investigación evaluable y límites de la demo, sin presentar el score como garantía de una relación.

**Limitaciones:** Revisión de 2012; no describe el estado completo de plataformas en 2026 ni constituye ensayo experimental propio. Lectura íntegra pendiente.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/01. Marco teórico`.

**Otros apartados:** Discusión; ética.

**Recomendación:** citar como fundamento. **Prioridad:** Media.

**Evidencia y estado:** Resumen oficial APS y ficha de revista; título completo incluye subtítulo. Resumen/fuente editorial revisados; lectura íntegra pendiente.

**Archivo:** `Bibliografía/01. Principal/01. Marco teórico/N03_2012_Eli_J_Finkel_Online_Dating_A_Critical_Analysis_From_the_Perspective_of_Psychological_Science.url`.

**Versión conservada:** Copia editorial o de autor; sin PDF local.



## N06 — Short and extra-short forms of the Big Five Inventory–2: The BFI-2-S and BFI-2-XS


**Referencia:** Christopher J. Soto; Oliver P. John (2017). *Short and extra-short forms of the Big Five Inventory–2: The BFI-2-S and BFI-2-XS*. Journal of Research in Personality, 68, 69-81.

**Fuente:** [10.1016/j.jrp.2017.02.004](https://doi.org/10.1016/j.jrp.2017.02.004).

**Objetivo y método:** Desarrollo racional y empírico de BFI-2-S y BFI-2-XS; compara fiabilidad, validez y acuerdo entre autoinforme y otros informantes.

**Resultados verificados:** 30 ítems en BFI-2-S y 15 en BFI-2-XS, frente a 60 originales. Discusión: retienen aproximadamente 90% y 80% de indicadores de calidad de los dominios; XS no se recomienda para facetas.

**Aplicación propuesta:** Elegir dominios Big Five con carga razonable; comparar S/XS antes del piloto sin inventar ítems o usar etiquetas tipológicas.

**Limitaciones:** No es validación española ni retrospectiva. Sus recomendaciones de facetas en muestras grandes no se trasladan a relaciones dependientes ni equivalen a tamaño efectivo suficiente.

**Importancia y clasificación:** 10/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/02. Diseño del dataset`.

**Otros apartados:** Variables; cuestionario; fiabilidad.

**Recomendación:** referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** PDF pp. 1–11, metodología, tablas 1 y 5, discusión sección 4. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/02. Diseño del dataset/N06_2017_Christopher_J_Soto_Short_and_extra_short_forms_of_the_Big_Five_Inventory2_The_BFI_2_S_and_BFI_2_XS.pdf`.

**Versión conservada:** Copia editorial o de autor; https://www.colby.edu/wp-content/uploads/2013/08/Soto_John_2017b.pdf.



## N07 — The experiences in close relationships—Relationship Structures Questionnaire: A method for assessing attachment orientations across relationships


**Referencia:** R. Chris Fraley; Marie E. Heffernan; Amanda M. Vicary; Claudia Chloe Brumbaugh (2011). *The experiences in close relationships—Relationship Structures Questionnaire: A method for assessing attachment orientations across relationships*. Psychological Assessment, 23(3), 615-625.

**Fuente:** [10.1037/a0022898](https://doi.org/10.1037/a0022898).

**Objetivo y método:** ECR-RS mide ansiedad y evitación en distintos vínculos; estructura psicométrica y validez con muestras online y un segundo estudio.

**Resultados verificados:** Primer estudio con más de 21.000 personas; segundo N=388. Las medidas específicas del vínculo pueden predecir mejor resultados de ese vínculo que las generales.

**Aplicación propuesta:** Comparar encuadre global con apego a la pareja; documentar por qué el último puede contaminar T0. Nueve ítems por vínculo no implica nueve para cuatro vínculos juntos.

**Limitaciones:** No escoger la versión específica por su mejor asociación si recoge estado posterior. Español/retrospección requieren evidencia independiente.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/02. Diseño del dataset`.

**Otros apartados:** Variables; temporalidad.

**Recomendación:** referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** PDF de autor pp. 1–9, estudios 1–2 y discusión; página de scoring del autor. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/02. Diseño del dataset/N07_2011_R_Chris_Fraley_The_experiences_in_close_relationshipsRelationship_Structures_Questionnaire_A_method_for_assessing_attachment_orien.pdf`.

**Versión conservada:** Copia editorial o de autor; https://www.web-research-design.net/PDF/FHV%26B2011.pdf.



## N10 — Misleading First Impressions: Different for Different Facial Images of the Same Person


**Referencia:** Alexander Todorov; Jenny M. Porter (2014). *Misleading First Impressions: Different for Different Facial Images of the Same Person*. Psychological Science, 25(7), 1404-1417.

**Fuente:** [10.1177/0956797614532474](https://doi.org/10.1177/0956797614532474).

**Objetivo y método:** Cuatro experimentos sobre juicios sociales usando distintas fotografías de las mismas personas y diferentes contextos de selección.

**Resultados verificados:** Variar la imagen altera impresiones de una misma persona; selección contextual de fotos sesga decisiones. No se transcribe una métrica global única de atractivo.

**Aplicación propuesta:** Estandarizar iluminación, recorte, fondo y orden; registrar foto/persona y, si hay varias fotos, mantener todas en el mismo fold.

**Limitaciones:** No mide satisfacción relacional ni demuestra que una foto capte rasgos verdaderos. La estandarización reduce algunas variaciones, no elimina todos los sesgos.

**Importancia y clasificación:** 8/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/02. Diseño del dataset`.

**Otros apartados:** Visual; sesgos; evaluación.

**Recomendación:** referencia metodológica. **Prioridad:** Media.

**Evidencia y estado:** PDF pp. 2–13, experimentos 1–4 y discusión. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/02. Diseño del dataset/N10_2014_Alexander_Todorov_Misleading_First_Impressions_Different_for_Different_Facial_Images_of_the_Same_Person.pdf`.

**Versión conservada:** Copia editorial o de autor; https://bpb-us-w2.wpmucdn.com/voices.uchicago.edu/dist/f/3051/files/2021/02/TodorovPorter_PS2014.pdf.



## N11 — Actor-Partner Interdependence Model (APIM): A Model for Dyadic Data Analysis


**Referencia:** Li Yu-Hui; Huang Fei (2010). *Actor-Partner Interdependence Model (APIM): A Model for Dyadic Data Analysis*. Advances in Psychological Science, 18(8), 1321–1328.

**Fuente:** [Página oficial](https://journal.psych.ac.cn/xlkxjz/EN/abstract/abstract2121.shtml).

**Objetivo y método:** Revisión introductoria del APIM: no independencia, díadas distinguibles/indistinguibles, regresión conjunta, multinivel y ecuaciones estructurales.

**Resultados verificados:** Presenta estimación simultánea de efectos actor y pareja; no propone un porcentaje de mejora predictiva aplicable al TFG.

**Aplicación propuesta:** Fundamentar separar datos y respuestas de A/B; complementar con Kenny–Ledermann y SRM para valoraciones cruzadas.

**Limitaciones:** PDF principalmente en chino: resumen inglés y estructura inspeccionados; revisión lingüística del cuerpo pendiente. APIM de una pareja no resuelve automáticamente un round robin.

**Importancia y clasificación:** 8/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/03. Modelo de datos y variables`.

**Otros apartados:** Dataset; análisis estadístico.

**Recomendación:** referencia metodológica. **Prioridad:** Media.

**Evidencia y estado:** Revista oficial, 18(8), 1321–1328; resumen inglés final. Sin DOI confirmado. Resumen inglés y estructura revisados; cuerpo chino pendiente de revisión lingüística.

**Archivo:** `Bibliografía/01. Principal/03. Modelo de datos y variables/N11_2010_Li_Yu_Hui_Actor_Partner_Interdependence_Model_APIM_A_Model_for_Dyadic_Data_Analysis.pdf`.

**Versión conservada:** Copia editorial o de autor; https://journal.psych.ac.cn/xlkxjz/CN/article/downloadArticleFile.do?attachType=PDF&id=2121.



## N12 — Detecting, measuring, and testing dyadic patterns in the actor–partner interdependence model


**Referencia:** David A. Kenny; Thomas Ledermann (2010). *Detecting, measuring, and testing dyadic patterns in the actor–partner interdependence model*. Journal of Family Psychology, 24(3), 359-366.

**Fuente:** [10.1037/a0019651](https://doi.org/10.1037/a0019651).

**Objetivo y método:** Desarrolla patrones diádicos en APIM y el cociente entre efecto pareja y actor, con restricciones para contrastar patrones.

**Resultados verificados:** Distingue patrones actor, pareja, pareja conjunta y contraste. Es metodología de estimación; no informa una ganancia de accuracy para recomendación.

**Aplicación propuesta:** Evaluar modelos actor/pareja con interpretaciones cuidadosas y reconocer dependencia entre respuestas individuales.

**Limitaciones:** El cociente es inestable con efecto actor próximo a cero; APIM explicativo no sustituye CV predictiva. Texto completo pendiente; no se afirma haber reproducido sus análisis.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/03. Modelo de datos y variables`.

**Otros apartados:** Evaluación; variables.

**Recomendación:** referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** Metadatos DOI, resumen y suplemento oficial APA; JFP 24(3), 359–366. Resumen/fuente editorial revisados; lectura íntegra pendiente.

**Archivo:** `Bibliografía/01. Principal/03. Modelo de datos y variables/N12_2010_David_A_Kenny_Detecting_measuring_and_testing_dyadic_patterns_in_the_actorpartner_interdependence_model.url`.

**Versión conservada:** Copia editorial o de autor; sin PDF local.



## N13 — The Social Relations Model: How to Understand Dyadic Processes


**Referencia:** Mitja D. Back; David A. Kenny (2010). *The Social Relations Model: How to Understand Dyadic Processes*. Social and Personality Psychology Compass, 4(10), 855-870.

**Fuente:** [10.1111/j.1751-9004.2010.00303.x](https://doi.org/10.1111/j.1751-9004.2010.00303.x).

**Objetivo y método:** Introducción al SRM y diseños necesarios para descomponer percepciones interpersonales en actor, pareja y relación.

**Resultados verificados:** Aporta una descomposición de tres componentes y el marco de reciprocidad; no ofrece una única cifra predictiva transportable.

**Aplicación propuesta:** En el experimento visual, distinguir gusto del evaluador, atractivo general del evaluado y preferencia específica. Diseñar varias valoraciones por persona.

**Limitaciones:** Los diseños incompletos requieren conectividad y replicación suficientes; las componentes no se estiman de modo fiable por tener muchas filas. PDF pendiente.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/03. Modelo de datos y variables`.

**Otros apartados:** Marco; diseño visual; evaluación.

**Recomendación:** referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** Resumen oficial Wiley y documentación SRM del autor; 4(10), 855–870. Resumen/fuente editorial revisados; lectura íntegra pendiente.

**Archivo:** `Bibliografía/01. Principal/03. Modelo de datos y variables/N13_2010_Mitja_D_Back_The_Social_Relations_Model_How_to_Understand_Dyadic_Processes.url`.

**Versión conservada:** Copia editorial o de autor; sin PDF local.



## N16 — Deep Residual Learning for Image Recognition


**Referencia:** Kaiming He; Xiangyu Zhang; Shaoqing Ren; Jian Sun (2016). *Deep Residual Learning for Image Recognition*. 2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 770-778.

**Fuente:** [10.1109/cvpr.2016.90](https://doi.org/10.1109/cvpr.2016.90).

**Objetivo y método:** Aprendizaje residual con conexiones de atajo; experimentos en ImageNet/CIFAR y transferencia a detección.

**Resultados verificados:** El artículo evalúa redes de hasta 152 capas en ImageNet. Su contribución respalda la arquitectura residual, no una exactitud específica para atracción.

**Aplicación propuesta:** Usar ResNet-18 preentrenada como extractor congelado, seguido de un modelo pequeño; documentar pesos, preprocesado y licencia.

**Limitaciones:** Clasificación de objetos no equivale a preferencia facial; el artículo no demuestra viabilidad de afinar toda la red con 20–40 identidades.

**Importancia y clasificación:** 8/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA`.

**Otros apartados:** Visual; reproducibilidad.

**Recomendación:** implementar backbone preentrenado. **Prioridad:** Media.

**Evidencia y estado:** PDF oficial CVF pp. 1–8, método, tablas y experimentos. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/N16_2016_Kaiming_He_Deep_Residual_Learning_for_Image_Recognition.pdf`.

**Versión conservada:** Copia editorial o de autor; https://openaccess.thecvf.com/content_cvpr_2016/papers/He_Deep_Residual_Learning_CVPR_2016_paper.pdf.



## N17 — How transferable are features in deep neural networks?


**Referencia:** Jason Yosinski; Jeff Clune; Yoshua Bengio; Hod Lipson (2014). *How transferable are features in deep neural networks?*. Advances in Neural Information Processing Systems, 27.

**Fuente:** [Página oficial](https://papers.neurips.cc/paper_files/paper/2014/hash/532a2f85b6977104bc93f8580abbb330-Abstract.html).

**Objetivo y método:** Divide tareas de ImageNet y transfiere capas para medir generalidad, especificidad y coadaptación de características.

**Resultados verificados:** Las capas iniciales son más generales; las superiores más específicas y la transferencia depende de distancia entre tareas y ajuste. No existe un rendimiento único de transferencia.

**Aplicación propuesta:** Comparar embeddings congelados antes de afinar capas; elegir complejidad mediante validación interna y registrar dominio de preentrenamiento.

**Limitaciones:** No estudia una muestra facial tan pequeña ni garantiza transferencia de objetos a gustos románticos. Copia arXiv identificada como preprint del trabajo NeurIPS 2014.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA`.

**Otros apartados:** Evaluación; limitaciones visuales.

**Recomendación:** referencia metodológica. **Prioridad:** Media.

**Evidencia y estado:** PDF pp. 1–8, diseño de transferencia, resultados y discusión. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/N17_2014_Jason_Yosinski_How_transferable_are_features_in_deep_neural_networks.pdf`.

**Versión conservada:** Copia arXiv/preprint vinculada a publicación revisada por pares; https://arxiv.org/pdf/1411.1792.



## N18 — Why do tree-based models still outperform deep learning on typical tabular data?


**Referencia:** Léo Grinsztajn; Edouard Oyallon; Gaël Varoquaux (2022). *Why do tree-based models still outperform deep learning on typical tabular data?*. NeurIPS Datasets and Benchmarks, 35, 507–520.

**Fuente:** [Página oficial](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0378c7692da36807bdec87ab043cdadc-Abstract-Datasets_and_Benchmarks.html).

**Objetivo y método:** Benchmark de modelos tabulares, árboles y redes con búsqueda de hiperparámetros y análisis de sesgos inductivos.

**Resultados verificados:** 45 datasets; árboles siguen siendo competitivos en datos tabulares de tamaño medio, alrededor de 10.000 ejemplos, con menor coste en este benchmark.

**Aplicación propuesta:** Respaldar comparación de regresión regularizada, RF, GB y XGBoost antes de arquitecturas profundas para el dataset principal.

**Limitaciones:** Los propios autores dejan abiertas las muestras muy pequeñas; no demuestra superioridad automática en 250–400 relaciones. El título de la copia arXiv omite typical respecto al registro NeurIPS.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA`.

**Otros apartados:** Evaluación; viabilidad.

**Recomendación:** referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** PDF pp. 1–9, benchmark y sección 6; NeurIPS 2022 Datasets and Benchmarks. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/N18_2022_Leo_Grinsztajn_Why_do_tree_based_models_still_outperform_deep_learning_on_typical_tabular_data.pdf`.

**Versión conservada:** Copia arXiv/preprint vinculada a publicación revisada por pares; https://arxiv.org/pdf/2207.08815.



## N19 — Multimodal Machine Learning: A Survey and Taxonomy


**Referencia:** Tadas Baltrusaitis; Chaitanya Ahuja; Louis-Philippe Morency (2019). *Multimodal Machine Learning: A Survey and Taxonomy*. IEEE Transactions on Pattern Analysis and Machine Intelligence, 41(2), 423-443.

**Fuente:** [10.1109/tpami.2018.2798607](https://doi.org/10.1109/tpami.2018.2798607).

**Objetivo y método:** Revisión/taxonomía de aprendizaje multimodal: representación, traducción, alineación, fusión y coaprendizaje.

**Resultados verificados:** Organiza cinco retos y estrategias; es una revisión, sin una cifra única que demuestre ventaja de combinar modalidades.

**Aplicación propuesta:** Comparar tabular, imagen y fusión tardía solo cuando personas, objetivos y protocolo permiten evaluar la combinación.

**Limitaciones:** Sumar atracción y calidad produce un criterio de decisión definido por el proyecto, no una etiqueta psicológica validada. Imagen ausente y distinto conjunto de participantes pueden impedir evaluar fusión.

**Importancia y clasificación:** 8/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA`.

**Otros apartados:** Arquitectura; evaluación multimodal.

**Recomendación:** citar como fundamento. **Prioridad:** Media.

**Evidencia y estado:** PDF arXiv pp. 1–17, secciones de fusión y conclusiones; versión de revista TPAMI 2019. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/04. Arquitectura y modelos de IA/N19_2019_Tadas_Baltrusaitis_Multimodal_Machine_Learning_A_Survey_and_Taxonomy.pdf`.

**Versión conservada:** Copia arXiv/preprint vinculada a publicación revisada por pares; https://arxiv.org/pdf/1705.09406.



## N21 — The Hungarian method for the assignment problem


**Referencia:** H. W. Kuhn (1955). *The Hungarian method for the assignment problem*. Naval Research Logistics Quarterly, 2(1-2), 83-97.

**Fuente:** [10.1002/nav.3800020109](https://doi.org/10.1002/nav.3800020109).

**Objetivo y método:** Método húngaro para asignación: seleccionar una correspondencia uno a uno que maximice la suma de puntuaciones en un problema bipartito.

**Resultados verificados:** Resuelve el problema formal de asignación bajo sus supuestos. No estudia atracción humana ni ofrece evidencia de satisfacción posterior.

**Aplicación propuesta:** Definir una referencia exacta de máxima puntuación total; comparar objetivo, restricciones, coste y soluciones factibles.

**Limitaciones:** Solo aplica si el problema es realmente bipartito; permitir no asignar requiere nodos ficticios/coste y umbral explícitos. Maximizar suma no asegura estabilidad.

**Importancia y clasificación:** 10/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/05. Optimización de emparejamientos`.

**Otros apartados:** Formulación; evaluación.

**Recomendación:** implementar comparación exacta. **Prioridad:** Alta.

**Evidencia y estado:** PDF universitario, introducción, formulación y algoritmo; Naval Research Logistics Quarterly 1955. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/05. Optimización de emparejamientos/N21_1955_H_W_Kuhn_The_Hungarian_method_for_the_assignment_problem.pdf`.

**Versión conservada:** Copia editorial o de autor; https://www.math.utoronto.ca/mccann/1855/KuhnNRL55.pdf.



## N23 — College Admissions and the Stability of Marriage


**Referencia:** D. Gale; L. S. Shapley (1962). *College Admissions and the Stability of Marriage*. The American Mathematical Monthly, 69(1), 9-15.

**Fuente:** [10.1080/00029890.1962.11989827](https://doi.org/10.1080/00029890.1962.11989827).

**Objetivo y método:** Preferencias ordinales y aceptación diferida para asignación estable; discusión de admisión universitaria y marriage problem.

**Resultados verificados:** Prueba existencia de matching estable en el caso bipartito estricto considerado; ilustra que el problema de compañeros de habitación puede no tener solución estable.

**Aplicación propuesta:** Contrastar estabilidad con máximo peso y explicar qué objetivo responde a la pregunta experimental.

**Limitaciones:** Estable no significa máxima suma; resultado favorece el lado proponente bajo los supuestos clásicos. Empates, listas incompletas y restricciones necesitan especificación.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/05. Optimización de emparejamientos`.

**Otros apartados:** Ética de asignación; evaluación.

**Recomendación:** implementar si se estudia estabilidad. **Prioridad:** Media.

**Evidencia y estado:** PDF escaneado verificado visualmente pp. 9 y 12 de la revista; artículo pp. 9–15. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/05. Optimización de emparejamientos/N23_1962_D_Gale_College_Admissions_and_the_Stability_of_Marriage.pdf`.

**Versión conservada:** Copia editorial o de autor; https://iqua.ece.toronto.edu/baochun/ece1771f/papers/Gale-Shapley-1962.pdf.



## N24 — “Neural” computation of decisions in optimization problems


**Referencia:** J. J. Hopfield; D. W. Tank (1985). *“Neural” computation of decisions in optimization problems*. Biological Cybernetics, 52(3), 141-152.

**Fuente:** [10.1007/bf00339943](https://doi.org/10.1007/bf00339943).

**Objetivo y método:** Red neuronal analógica con función de energía y penalizaciones, ilustrada mediante simulaciones del viajante de comercio.

**Resultados verificados:** Muestra soluciones heurísticas mediante dinámica colectiva; no demuestra encontrar siempre el óptimo combinatorio.

**Aplicación propuesta:** Explicar la tradición Hopfield de optimización y cómo difiere de Modern Hopfield; solo formular un experimento extra si cabe en tiempo.

**Limitaciones:** No es un algoritmo de matching bipartito exacto. La factibilidad depende de penalizaciones/dinámica; no sustituir el compromiso Modern Hopfield de la propuesta por este enfoque.

**Importancia y clasificación:** 8/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/05. Optimización de emparejamientos`.

**Otros apartados:** Hopfield; limitaciones.

**Recomendación:** citar como fundamento. **Prioridad:** Baja.

**Evidencia y estado:** Resumen editorial y DOI; Biological Cybernetics 52, 141–152. PDF pendiente. Resumen/fuente editorial revisados; lectura íntegra pendiente.

**Archivo:** `Bibliografía/01. Principal/05. Optimización de emparejamientos/N24_1985_J_J_Hopfield_Neural_computation_of_decisions_in_optimization_problems.url`.

**Versión conservada:** Copia editorial o de autor; sin PDF local.



## N25 — A shortest augmenting path algorithm for dense and sparse linear assignment problems


**Referencia:** R. Jonker; A. Volgenant (1987). *A shortest augmenting path algorithm for dense and sparse linear assignment problems*. Computing, 38(4), 325-340.

**Fuente:** [10.1007/bf02278710](https://doi.org/10.1007/bf02278710).

**Objetivo y método:** Algoritmo de caminos aumentantes mínimos para problemas de asignación lineal densos y dispersos.

**Resultados verificados:** Proporciona un método de asignación y comparaciones computacionales; no se transcriben cifras de tablas sin acceso al texto completo.

**Aplicación propuesta:** Identificar correctamente la familia del solver usado y comparar asignación exacta con ranking/heurísticas.

**Limitaciones:** SciPy documenta una variante modificada de Jonker–Volgenant, no una implementación literal de Kuhn. PDF del artículo pendiente.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/05. Optimización de emparejamientos`.

**Otros apartados:** Implementación; reproducibilidad.

**Recomendación:** implementar a través de biblioteca contrastada. **Prioridad:** Media.

**Evidencia y estado:** DOI/Crossref y documentación oficial SciPy; Computing 38, 325–340. Resumen/fuente editorial revisados; lectura íntegra pendiente.

**Archivo:** `Bibliografía/01. Principal/05. Optimización de emparejamientos/N25_1987_R_Jonker_A_shortest_augmenting_path_algorithm_for_dense_and_sparse_linear_assignment_problems.url`.

**Versión conservada:** Copia editorial o de autor; sin PDF local.



## N26 — Cross‐validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure


**Referencia:** David R. Roberts; Volker Bahn; Simone Ciuti; Mark S. Boyce; Jane Elith; Gurutzeta Guillera‐Arroita; Severin Hauenstein; José J. Lahoz‐Monfort; Boris Schröder; Wilfried Thuiller; David I. Warton; Brendan A. Wintle; Florian Hartig; Carsten F. Dormann (2017). *Cross‐validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure*. Ecography, 40(8), 913-929.

**Fuente:** [10.1111/ecog.02881](https://doi.org/10.1111/ecog.02881).

**Objetivo y método:** Revisión, simulaciones y casos sobre CV bloqueada en datos con estructura temporal, espacial, jerárquica o filogenética.

**Resultados verificados:** Ignorar dependencia puede subestimar error; bloquear debe responder a la generalización deseada y puede inducir extrapolación.

**Aplicación propuesta:** Justificar personas disjuntas y componentes conexas cuando una persona aparece en varias relaciones; describir con precisión población de test.

**Limitaciones:** Literatura ecológica: agrupar componentes es adaptación del TFG, no receta literal del artículo. Muestra pequeña o componente gigante puede impedir cinco folds viables.

**Importancia y clasificación:** 10/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/06. Evaluación y validación`.

**Otros apartados:** Dataset; análisis de incertidumbre.

**Recomendación:** referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** Resumen del artículo en repositorio de autor y DOI; Ecography 40, 913–929; descarga con error de certificado. Resumen/fuente editorial revisados; lectura íntegra pendiente.

**Archivo:** `Bibliografía/01. Principal/06. Evaluación y validación/N26_2017_David_R_Roberts_Crossvalidation_strategies_for_data_with_temporal_spatial_hierarchical_or_phylogenetic_structure.url`.

**Versión conservada:** Copia editorial o de autor; sin PDF local.



## N27 — Cross-validation failure: Small sample sizes lead to large error bars


**Referencia:** Gaël Varoquaux (2018). *Cross-validation failure: Small sample sizes lead to large error bars*. NeuroImage, 180, 68-77.

**Fuente:** [10.1016/j.neuroimage.2017.06.061](https://doi.org/10.1016/j.neuroimage.2017.06.061).

**Objetivo y método:** Experimentos y discusión sobre incertidumbre de CV en neuroimagen con muestras pequeñas.

**Resultados verificados:** Ilustra barras de error grandes, por ejemplo aproximadamente ±10 puntos porcentuales con 100 ejemplos en sus experimentos; el error estándar entre folds las subestima.

**Aplicación propuesta:** Informar incertidumbre y sensibilidad a particiones; no presentar 25 folds repetidos como 25 experimentos independientes.

**Limitaciones:** Ese ±10 no es intervalo para MAE del TFG ni cálculo de potencia para este dataset. Remuestrear por unidades independientes apropiadas y reconocer límites de cobertura.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/06. Evaluación y validación`.

**Otros apartados:** Resultados; limitaciones.

**Recomendación:** referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** PDF resumen, experimentos y discusión; arXiv 2017, revista NeuroImage 2018. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/06. Evaluación y validación/N27_2018_Gael_Varoquaux_Cross_validation_failure_Small_sample_sizes_lead_to_large_error_bars.pdf`.

**Versión conservada:** Copia arXiv/preprint vinculada a publicación revisada por pares; https://arxiv.org/pdf/1706.07581.



## N28 — On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation


**Referencia:** Gavin C. Cawley; Nicola L. C. Talbot (2010). *On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation*. Journal of Machine Learning Research, 11(70), 2079–2107.

**Fuente:** [Página oficial](https://www.jmlr.org/papers/v11/cawley10a.html).

**Objetivo y método:** Analiza sobreajuste del criterio de selección de modelo y sesgo al reutilizar estimaciones de generalización; experimentos con diversos procedimientos.

**Resultados verificados:** El sesgo de selección puede ser comparable a diferencias entre algoritmos. La evaluación exterior debe separarse de la selección interior.

**Aplicación propuesta:** Elegir hiperparámetros, escalas de agregación y umbrales en train/validación interna; reservar el test exterior para comparación final.

**Limitaciones:** CV anidada reduce una fuente de sesgo, no corrige retrospectividad, selección o población no representativa. Evitar búsqueda enorme para tan pocos datos.

**Importancia y clasificación:** 10/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/06. Evaluación y validación`.

**Otros apartados:** Arquitectura; análisis.

**Recomendación:** referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** PDF JMLR pp. 2079–2107, método, experimentos y conclusión; sin DOI confirmado. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/06. Evaluación y validación/N28_2010_Gavin_C_Cawley_On_Over_fitting_in_Model_Selection_and_Subsequent_Selection_Bias_in_Performance_Evaluation.pdf`.

**Versión conservada:** Copia editorial o de autor; https://www.jmlr.org/papers/volume11/cawley10a/cawley10a.pdf.



## N29 — Leakage and the reproducibility crisis in machine-learning-based science


**Referencia:** Sayash Kapoor; Arvind Narayanan (2023). *Leakage and the reproducibility crisis in machine-learning-based science*. Patterns, 4(9), 100804.

**Fuente:** [10.1016/j.patter.2023.100804](https://doi.org/10.1016/j.patter.2023.100804).

**Objetivo y método:** Revisión de fallos de reproducibilidad por leakage y estudio de reproducción de predicción de guerra civil; taxonomía y model info sheets.

**Resultados verificados:** La versión publicada informa 294 artículos en 17 campos y ocho tipos de fuga. La copia arXiv descargada dice 329: son versiones diferentes, no intercambiables.

**Aplicación propuesta:** Auditar temporalidad, identidades, preprocesamiento, selección y target antes de interpretar resultados reales; documentar cada límite.

**Limitaciones:** No todo mal resultado es leakage ni la auditoría garantiza causalidad. Para las cifras se cita Patterns/PMC 2023; el PDF local se etiqueta como preprint con discrepancia.

**Importancia y clasificación:** 10/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/06. Evaluación y validación`.

**Otros apartados:** Dataset; reproducibilidad; discusión.

**Recomendación:** referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** Resumen/texto publicado PMC10499856 y PDF arXiv p. 1 y taxonomía; DOI Patterns 2023. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/06. Evaluación y validación/N29_2023_Sayash_Kapoor_Leakage_and_the_reproducibility_crisis_in_machine_learning_based_science.pdf`.

**Versión conservada:** Copia arXiv/preprint vinculada a publicación revisada por pares; https://arxiv.org/pdf/2207.07048.



## N30 — On Sampled Metrics for Item Recommendation


**Referencia:** Walid Krichene; Steffen Rendle (2020). *On Sampled Metrics for Item Recommendation*. Proceedings of the 26th ACM SIGKDD International Conference on Knowledge Discovery &amp; Data Mining, 1748-1757.

**Fuente:** [10.1145/3394486.3403226](https://doi.org/10.1145/3394486.3403226).

**Objetivo y método:** Análisis teórico y empírico de métricas de ranking calculadas con negativos muestreados en lugar del catálogo entero.

**Resultados verificados:** Las métricas muestreadas pueden invertir comparaciones entre recomendadores incluso en esperanza; propone correcciones para reducir sesgo.

**Aplicación propuesta:** Evaluar todos los candidatos elegibles y observados cuando el conjunto es pequeño, informar cobertura y protocolo de negativos.

**Limitaciones:** No convierte no observados en negativos reales; Precision@K requiere relevancia definida externamente. PDF de KDD pendiente; hay versiones/abstracts posteriores del mismo trabajo.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/06. Evaluación y validación`.

**Otros apartados:** Reciprocidad; matching.

**Recomendación:** referencia metodológica. **Prioridad:** Media.

**Evidencia y estado:** Resumen original en Google Research; DOI KDD 2020, 1748–1757. Resumen/fuente editorial revisados; lectura íntegra pendiente.

**Archivo:** `Bibliografía/01. Principal/06. Evaluación y validación/N30_2020_Walid_Krichene_On_Sampled_Metrics_for_Item_Recommendation.url`.

**Versión conservada:** Copia editorial o de autor; sin PDF local.



## N31 — Gender Shades: Intersectional Accuracy Disparities in Commercial Gender Classification


**Referencia:** Joy Buolamwini; Timnit Gebru (2018). *Gender Shades: Intersectional Accuracy Disparities in Commercial Gender Classification*. Proceedings of Machine Learning Research, 81, 77–91.

**Fuente:** [Página oficial](https://proceedings.mlr.press/v81/buolamwini18a.html).

**Objetivo y método:** Evalúa tres clasificadores comerciales de género mediante un benchmark con grupos interseccionales de tono de piel y género.

**Resultados verificados:** Encuentra disparidades entre grupos; el problema evaluado es clasificación comercial de género. No se trasladan sus tasas a atractivo o compatibilidad.

**Aplicación propuesta:** Auditar errores y cobertura por subgrupos que tengan tamaño suficiente; explicar incertidumbre y límites del modelo visual.

**Limitaciones:** Ni el benchmark ni sus categorías obligan a inferir atributos sensibles de las fotos. Una muestra pequeña no permite certificar equidad ni anonimizar rostros.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/07. Ética, privacidad y sesgos`.

**Otros apartados:** Visual; evaluación; discusión.

**Recomendación:** referencia metodológica. **Prioridad:** Alta.

**Evidencia y estado:** PDF PMLR pp. 1–13 y ficha oficial volumen 81, 77–91. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/07. Ética, privacidad y sesgos/N31_2018_Joy_Buolamwini_Gender_Shades_Intersectional_Accuracy_Disparities_in_Commercial_Gender_Classification.pdf`.

**Versión conservada:** Copia editorial o de autor; https://proceedings.mlr.press/v81/buolamwini18a/buolamwini18a.pdf.



## N32 — Model Cards for Model Reporting


**Referencia:** Margaret Mitchell; Simone Wu; Andrew Zaldivar; Parker Barnes; Lucy Vasserman; Ben Hutchinson; Elena Spitzer; Inioluwa Deborah Raji; Timnit Gebru (2019). *Model Cards for Model Reporting*. Proceedings of the Conference on Fairness, Accountability, and Transparency, 220-229.

**Fuente:** [10.1145/3287560.3287596](https://doi.org/10.1145/3287560.3287596).

**Objetivo y método:** Propone Model Cards: propósito, población, métricas, consideraciones éticas, rendimiento por grupos y usos excluidos, con ejemplos.

**Resultados verificados:** Es una propuesta de documentación, no un ensayo que cuantifique una reducción universal del sesgo.

**Aplicación propuesta:** Crear ficha de cada modelo final con procedencia de datos, límites, unidades de validación y prohibición de interpretar el score como certeza personal.

**Limitaciones:** Documentar no elimina discriminación; una tarjeta necesita evidencia y actualización, no casillas sin resultados.

**Importancia y clasificación:** 9/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/07. Ética, privacidad y sesgos`.

**Otros apartados:** Reproducibilidad; demo.

**Recomendación:** implementar documentación. **Prioridad:** Alta.

**Evidencia y estado:** PDF arXiv, secciones de tarjeta y ejemplos; publicación FAT* 2019. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/07. Ética, privacidad y sesgos/N32_2019_Margaret_Mitchell_Model_Cards_for_Model_Reporting.pdf`.

**Versión conservada:** Copia arXiv/preprint vinculada a publicación revisada por pares; https://arxiv.org/pdf/1810.03993.



## N33 — Datasheets for datasets


**Referencia:** Timnit Gebru; Jamie Morgenstern; Briana Vecchione; Jennifer Wortman Vaughan; Hanna Wallach; Hal Daumé III; Kate Crawford (2021). *Datasheets for datasets*. Communications of the ACM, 64(12), 86-92.

**Fuente:** [10.1145/3458723](https://doi.org/10.1145/3458723).

**Objetivo y método:** Propone datasheets con preguntas sobre motivación, composición, recogida, preprocesamiento, usos, distribución y mantenimiento de datasets.

**Resultados verificados:** Ofrece un marco de trazabilidad y ejemplos; no implica que cualquier dataset con ficha esté validado o anonimizado.

**Aplicación propuesta:** Completar ficha del dataset histórico y otra del visual: unidad, temporalidad, consentimiento, faltantes, sesgos, accesos y retirada.

**Limitaciones:** La ficha no sustituye base jurídica, permisos ni gestión de borrado. No publicar preguntas respondidas con información identificable de participantes.

**Importancia y clasificación:** 10/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/07. Ética, privacidad y sesgos`.

**Otros apartados:** Dataset; protocolo; entregables.

**Recomendación:** implementar documentación. **Prioridad:** Alta.

**Evidencia y estado:** PDF arXiv, secciones 1–3; artículo CACM 64(12), 86–92, 2021. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/07. Ética, privacidad y sesgos/N33_2021_Timnit_Gebru_Datasheets_for_datasets.pdf`.

**Versión conservada:** Copia arXiv/preprint vinculada a publicación revisada por pares; https://arxiv.org/pdf/1803.09010.



## N34 — A Survey on Bias and Fairness in Machine Learning


**Referencia:** Ninareh Mehrabi; Fred Morstatter; Nripsuta Saxena; Kristina Lerman; Aram Galstyan (2021). *A Survey on Bias and Fairness in Machine Learning*. ACM Computing Surveys, 54(6), 1-35.

**Fuente:** [10.1145/3457607](https://doi.org/10.1145/3457607).

**Objetivo y método:** Revisión de tipos de sesgo y definiciones/mitigaciones de equidad en aprendizaje automático.

**Resultados verificados:** Expone fuentes de sesgo en distintas etapas y criterios que pueden entrar en conflicto; sin una métrica universal de justicia.

**Aplicación propuesta:** Separar sesgo de muestra, retrospectividad, cobertura y error; elegir análisis limitado y pertinente para cada outcome.

**Limitaciones:** No seleccionar una definición por comodidad ni inferir grupos protegidos sin necesidad. En muestras pequeñas describir, sin conclusiones de igualdad garantizada.

**Importancia y clasificación:** 8/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/07. Ética, privacidad y sesgos`.

**Otros apartados:** Evaluación; discusión.

**Recomendación:** citar como fundamento. **Prioridad:** Media.

**Evidencia y estado:** PDF arXiv, taxonomía y conclusiones; ACM Computing Surveys 54(6), artículo 115, 2021. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/07. Ética, privacidad y sesgos/N34_2021_Ninareh_Mehrabi_A_Survey_on_Bias_and_Fairness_in_Machine_Learning.pdf`.

**Versión conservada:** Copia arXiv/preprint vinculada a publicación revisada por pares; https://arxiv.org/pdf/1908.09635.



## N35 — A survey on fairness-aware recommender systems


**Referencia:** Di Jin; Luzhi Wang; He Zhang; Yizhen Zheng; Weiping Ding; Feng Xia; Shirui Pan (2023). *A survey on fairness-aware recommender systems*. Information Fusion, 100, 101906.

**Fuente:** [10.1016/j.inffus.2023.101906](https://doi.org/10.1016/j.inffus.2023.101906).

**Objetivo y método:** Revisión/taxonomía de equidad en recomendación, stakeholders, etapas de mitigación, datasets y métricas.

**Resultados verificados:** Distingue conceptos y compromisos entre precisión y equidad en escenarios de recomendación; no demuestra una política óptima para citas.

**Aplicación propuesta:** Considerar exposición, carga y oportunidad para ambos lados, junto a calidad de predicción y posibilidad de no asignar.

**Limitaciones:** Elegir una política de asignación requiere explicitar objetivo y contexto. El preprint arXiv se vincula al artículo Information Fusion, no a una supuesta revista SSRN.

**Importancia y clasificación:** 8/10; Principal. **Carpeta única:** `Bibliografía/01. Principal/07. Ética, privacidad y sesgos`.

**Otros apartados:** Matching; demo; discusión.

**Recomendación:** citar como fundamento. **Prioridad:** Media.

**Evidencia y estado:** PDF arXiv 2306.00403; registro editorial Information Fusion 100, 101906, 2023. Secciones pertinentes del texto completo revisadas.

**Archivo:** `Bibliografía/01. Principal/07. Ética, privacidad y sesgos/N35_2023_Di_Jin_A_survey_on_fairness_aware_recommender_systems.pdf`.

**Versión conservada:** Copia arXiv/preprint vinculada a publicación revisada por pares; https://arxiv.org/pdf/2306.00403.


