"""Construye informes bibliográficos desde notas críticas curadas y evidencia local.

Sin --organize no mueve originales. Cada movimiento comprueba raíz, destino y hash.
Las referencias y sus interpretaciones son datos editoriales de esta revisión.
"""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import json
import re
import shutil
import sys
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
TMP=ROOT/'tmp'/'bibliography_review'
DEST=ROOT/'docs'/'bibliography'
BIB=ROOT/'Bibliografía'
AREAS={1:'01. Marco teórico',2:'02. Diseño del dataset',3:'03. Modelo de datos y variables',4:'04. Arquitectura y modelos de IA',5:'05. Optimización de emparejamientos',6:'06. Evaluación y validación',7:'07. Ética, privacidad y sesgos'}
NOTES=[]

def add(key,area,score,priority,recommendation,method,results,use,limitations,evidence,extra):
    NOTES.append(dict(id=key,area=area,importance=score,priority=priority,recommendation=recommendation,method=method,results=results,application=use,limitations=limitations,evidence=evidence,additional_sections=extra))

# PDF originales: métodos, resultados y discusión revisados de forma focalizada.
LOCAL={
'LOCAL-01':('Attribute-Aware Convolutional Neural Networks for Facial Beauty Prediction','Luojun Lin; Lingyu Liang; Lianwen Jin; Weijie Chen',2019,'IJCAI, 847–853','10.24963/ijcai.2019/119'),
'LOCAL-02':('DCRS: a deep contrast reciprocal recommender system','Linhao Luo; Xiaofeng Zhang; Xiaoyun Chen; Kai Liu; Dan Peng; Xiaofei Yang',2022,'Neural Computing and Applications, 34, 6413–6425','10.1007/s00521-021-06749-2'),
'LOCAL-03':('Hopfield Networks is All You Need','Hubert Ramsauer; Bernhard Schäfl; Johannes Lehner; Philipp Seidl; Michael Widrich; Thomas Adler; Lukas Gruber; Markus Holzleitner; Milena Pavlović; Geir Kjetil Sandve; Victor Greiff; David Kreil; Michael Kopp; Günter Klambauer; Johannes Brandstetter; Sepp Hochreiter',2021,'ICLR 2021; copia arXiv:2008.02217v3',''),
'LOCAL-04':('ImRec: Learning Reciprocal Preferences Using Images','James Neve; Ryan McConville',2020,'RecSys, 170–179','10.1145/3383313.3411476'),
'LOCAL-05':('Measuring adult romantic attachment: psychometric properties of the brief Spanish version of the Experiences in Close Relationships','Mónica Guzmán-González; Diana Rivera-Ottenberger; Audrey Brassard; Rosario Spencer; Marie-France Lafontaine',2020,'Psicologia: Reflexão e Crítica, 33, 9','10.1186/s41155-020-00145-w'),
'LOCAL-06':('Machine learning uncovers the most robust self-report predictors of relationship quality across 43 longitudinal couples studies','Samantha Joel; Paul W. Eastwick; Colleen J. Allison et al. (lista completa en el PDF original)',2020,'PNAS, 117(32), 19061–19071','10.1073/pnas.1917036117'),
'LOCAL-07':('Machine learning meets partner matching: Predicting the future relationship quality based on personality traits','Inga Großmann; André Hottung; Artus Krohn-Grimberghe',2019,'PLOS ONE, 14(3), e0213569','10.1371/journal.pone.0213569'),
'LOCAL-08':('CCR – A Content-Collaborative Reciprocal Recommender for Online Dating','Joshua Akehurst; Irena Koprinska; Kalina Yacef; Luiz Pizzato; Judy Kay; Tomasz Rej',2011,'IJCAI, 2199–2204',''),
'LOCAL-09':('Reciprocal Recommender Systems: Analysis of state-of-art literature, challenges and opportunities towards social recommendation','Iván Palomares; James Neve; Carlos Porcel; Luiz Pizzato; Ido Guy; Enrique Herrera-Viedma',2021,'Information Fusion, 69, 103–127; corrigendum 75, 101','10.1016/j.inffus.2020.12.001'),
'LOCAL-10':('Recommending people to people: the nature of reciprocal recommenders with a case study in online dating','Luiz Pizzato; Tomasz Rej; Joshua Akehurst; Irena Koprinska; Kalina Yacef; Judy Kay',2013,'User Modeling and User-Adapted Interaction, 23, 447–488','10.1007/s11257-012-9125-0'),
'LOCAL-11':('RECON: A Reciprocal Recommender for Online Dating','Luiz Pizzato; Tomek Rej; Thomas Chung; Irena Koprinska; Judy Kay',2010,'RecSys, 207–214','10.1145/1864708.1864747'),
'LOCAL-12':('Insecure attachment and relationship satisfaction: A meta-analysis of actor and partner associations','Octav-Sorin Candel; Maria Nicoleta Turliuc',2019,'Personality and Individual Differences, 147, 190–199','10.1016/j.paid.2019.04.037'),
'LOCAL-13':('Testing the ruler with item response theory: Increasing precision of measurement for relationship satisfaction with the Couples Satisfaction Index','Janette L. Funk; Ronald D. Rogge',2007,'Journal of Family Psychology, 21(4), 572–583','10.1037/0893-3200.21.4.572'),
'LOCAL-14':('How anxious and avoidant attachment affect romantic relationship quality differently: A meta-analytic review','Tianyuan Li; Darius K-S. Chan',2012,'European Journal of Social Psychology, 42, 406–419','10.1002/ejsp.1842'),
'LOCAL-15':('Commitment and its theorized determinants: A meta-analysis of the Investment Model','Benjamin Le; Christopher R. Agnew',2003,'Personal Relationships, 10, 37–57','10.1111/1475-6811.00035'),
}
add('LOCAL-01',4,8,'Media','referencia metodológica',
'AaNet modifica filtros con atributos; P-AaNet aprende pseudoatributos. Experimentos de belleza facial agregada en SCUT-FBP5500/500, con validación cruzada.',
'Tabla 4: ResNet-18 Pearson .8900, MAE .2419; AaNet+ResNet-18 .9055 y .2236. Son puntuaciones medias de belleza, no probabilidades de interés recíproco.',
'Justificar transferencia y una comparación visual sencilla en OBJ-05; separar atractivo agregado y preferencia personal.',
'No valida satisfacción ni entrenamiento con 20–40 personas. Usar sexo/raza como atributos exige justificación propia; no copiar estos predictores automáticamente.',
'PDF pp. 1, 3–7; tabla 4 p. 5.','Dataset; evaluación; sesgos')
add('LOCAL-02',4,7,'Baja','citar como fundamento',
'DCRS aprende representaciones mediante grafos y aprendizaje contrastivo orientado a reciprocidad; compara recomendadores en dos grandes datasets de interacciones.',
'Primer dataset: 228.470 usuarios y 25.168.824 mensajes. Tabla 3: Success@10 .4311 frente a .2956 de RECON; en el segundo .0513 frente a .0309. No gana en todas las configuraciones.',
'Referencia de personalización y ablación de vecinos recíprocos; explicar por qué conviene empezar con modelos mucho menores.',
'Escala y densidad muy superiores al TFG. Success@N se condiciona a interacciones conocidas; no es automáticamente Precision@N ni calidad de pareja.',
'PDF secciones 3–5, tablas 1, 3 y 4; discusión/conclusión.','Reciprocidad; evaluación')
add('LOCAL-03',4,9,'Media','implementar y comparar en la fase prevista',
'Memoria asociativa continua con energía log-sum-exp; la actualización se relaciona con atención. Teoría y experimentos de multiple instance learning y otras tareas.',
'Ofrece recuperación rápida bajo condiciones de separación/capacidad y una regla equivalente a atención. Los experimentos estudian clasificación y memoria; no demuestran asignación óptima de parejas.',
'Definir Modern Hopfield como recuperación o reordenación, con memoria exclusiva del train y ablación frente a producto escalar/ranking directo.',
'Convergencia a puntos estacionarios no garantiza matching global óptimo. Revisión del artículo principal; no se han reproducido todas las pruebas del apéndice de la copia de 94 páginas.',
'PDF pp. 1–9, secciones 2–5; arXiv v3 2021, publicación ICLR 2021.','Matching; evaluación')
add('LOCAL-04',4,9,'Media','referencia metodológica',
'CNN siamesa que compara imágenes de preferencias positivas/negativas, embeddings de 128 dimensiones y agregación mediante regresor; media armónica para fusionar ambas direcciones.',
'Tabla 2: ImRec precision .59, recall .91, F1 .71, AUC .65; RECON .59/.64/.61/.51. Tabla 3: con un like y un nope, AUC .613 frente a .530 de LFRR; LFRR supera ImRec desde K=5 en esa tabla.',
'Guardar evaluador, evaluado y valoración explícita; estudiar baseline de preferencias con embeddings congelados y número de observaciones por usuario.',
'No es ResNet-18 preentrenada ni cold start sin historial. Usa gran dataset; no justifica entrenar una siamesa desde cero en el TFG. Preferencias de imagen no miden calidad futura.',
'PDF pp. 3–9, secciones 3.2–4.5, tablas 1–3; media armónica p. 5.','Marco; diseño visual; evaluación')
add('LOCAL-05',2,9,'Alta','referencia metodológica',
'Validación psicométrica de ECR-12 en seis muestras chilenas de habla española; análisis factorial confirmatorio, invariancia y validez concurrente.',
'Muestra agregada de 3.703 adultos; respalda dos dimensiones, ansiedad y evitación, y examina invariancia por género y distintas poblaciones.',
'Comparar ECR-12 con ECR-RS global al elegir el bloque de apego, documentando población, instrucciones, puntuación y carga.',
'Español de Chile no demuestra invariancia en España ni validez de reconstruir T0. Medir apego actual a la pareja y usarlo como T0 produciría contaminación temporal.',
'PDF resumen, método, tablas factoriales y discusión, 14 páginas.','Variables; sesgos retrospectivos')
add('LOCAL-06',1,10,'Alta','citar como fundamento',
'Random Forest sobre 43 datasets longitudinales diádicos, 29 laboratorios y 11.196 parejas; comparación de predictores individuales y propios de la relación.',
'Predictores específicos de la relación explican hasta 45% al inicio y 18% al final; los individuales 21% y 12%. El cambio longitudinal resulta mucho menos predecible.',
'Fundamentar el objetivo de calidad y sus límites, separar explicación contemporánea de predicción anterior al inicio; comparar aportación incremental de bloques T0.',
'Las parejas ya existían. Percepción de compromiso, satisfacción sexual y conflicto actual son información de la relación; no trasladar el 45% al TFG ni convertir estos datos en inputs T0.',
'PDF pp. 1–8, resultados y discusión; 43 estudios no son 43 ensayos de matchmaking.','Dataset; target; validación; discusión')
add('LOCAL-07',3,10,'Alta','implementar baseline y usar referencia metodológica',
'Elastic Net, 229 facetas y variables derivadas; seguimiento a cuatro años y CV repetida 10×10 con ajuste anidado. Cada pareja permanece en el mismo fold e imputación ajustada en train.',
'192 personas: 110 de 55 parejas con ambos resultados y 82 de otras 82 parejas con un resultado. R² global aproximado .37; partner/similitud no añaden mejora a actor en sus comparaciones.',
'Añadir Elastic Net como comparación futura y contrastar actor/pareja/similitud mediante ablación. Es un antecedente directo del proyecto principal.',
'Relaciones ya existentes en T1; 27 casos incorporan personalidad de un miembro medida en T2. Dataset combinado, pérdida de seguimiento y miles de variables impiden extrapolar .37 a desconocidos o a una escala breve.',
'PDF pp. 4–10, especialmente 2.2.1–2.2.2 pp. 5–6, 2.3.4 p. 8 y tabla 4.','Marco; cuestionario; evaluación; limitaciones')
add('LOCAL-08',5,8,'Media','referencia metodológica',
'Combina contenido y vecinos colaborativos para generar recomendaciones recíprocas; positivos y negativos contribuyen al soporte. Separación de usuarios y repetición del experimento.',
'Resumen: Success@10 69,26% frente a 35,19% del baseline con vecinos aleatorios. Tabla 1 presenta cantidades con denominadores que deben leerse junto al protocolo.',
'Baseline de recomendación con atributos y tratamiento de señales negativas explícitas.',
'Ordenar candidatos no resuelve asignación exclusiva global. No usar el 25,59% de tabla 1 como 24.079/167.810: esa división no coincide y el denominador requiere aclaración.',
'PDF pp. 1–6, método, evaluación y conclusión.','Representación; evaluación de rankings')
add('LOCAL-09',5,10,'Alta','citar como fundamento',
'Revisión y taxonomía de recomendadores recíprocos, aplicaciones, operadores de fusión, evaluación y problemas abiertos.',
'Distingue preferencias de ambos lados, interacciones observadas y retos de cold start. No contiene una única mejora experimental atribuible a todos los sistemas.',
'Marco de reciprocidad; seleccionar baselines y describir operadores sin atribuir validez psicológica universal a la media armónica.',
'Complementar con literatura de asignación y evaluación reciente. El corrigendum incorporado añade a James Neve como segundo autor; citar la autoría corregida.',
'PDF pp. 1–26, secciones 3–5 y discusión; p. 27 corrigendum DOI 10.1016/j.inffus.2021.04.013.','Marco; arquitectura; evaluación')
add('LOCAL-10',5,9,'Media','citar como fundamento',
'Formaliza propiedades de people-to-people y estudia recomendación en un sitio de citas: perfiles explícitos/implícitos, actividad, popularidad y reciprocidad.',
'Caso analizado: los comportamientos y preferencias declaradas difieren; sección 5.3 informa que en 62% de interacciones exitosas las preferencias explícitas no coincidían con el perfil del destinatario, en una muestra auxiliar de 8.000 usuarios.',
'Justificar métricas en ambas direcciones, baselines explícitos e implícitos y evaluación por disponibilidad de historial.',
'Son contactos y respuestas, no satisfacción ni evidencia de éxito relacional duradero. Las asociaciones de actividad/género dependen de esa plataforma y época.',
'PDF secciones 2–6, especialmente pp. 22–25 y discusión final. Año de revista 2013, publicación online 2012.','Marco; evaluación; sesgos de selección')
add('LOCAL-11',5,9,'Media','implementar baseline simplificado',
'RECON aprende preferencias implícitas del historial de expresiones de interés y combina puntuaciones direccionales con media armónica; evaluación offline en citas.',
'Resumen: éxito en top 10 de 23% a 42% respecto al baseline estudiado; para nuevos usuarios informa 26%. Son resultados bajo su definición de éxito.',
'Comparación sencilla de scoring bidireccional y contraste entre preferencias declaradas e inferidas, cuando haya historial train.',
'No promete 42% en el TFG ni predice calidad de una relación; ausencia de contacto no equivale a rechazo. Ranking no garantiza emparejamiento uno a uno.',
'PDF pp. 1, 3–7; método y evaluación. DOI y paginación RecSys 207–214.','Arquitectura; evaluación')
add('LOCAL-12',0,8,'Media','conservar como contexto',
'Revisión sistemática y metaanálisis de 132 estudios sobre apego inseguro y satisfacción, con asociaciones actor y pareja y análisis de moderadores.',
'Ansiedad y evitación se asocian negativamente con satisfacción propia y de la pareja; las asociaciones actor son mayores. Hay heterogeneidad metodológica y cultural.',
'Justificar interés del apego y contrastar interpretaciones de efectos actor/pareja, conservándolo como apoyo psicológico secundario.',
'Asociaciones no causales y mayoritariamente observacionales; no fijan pesos de un score ni identifican compatibilidad entre desconocidos.',
'PDF resumen, método, resultados, discusión y conclusión, pp. 1–9.','Marco; variables; discusión')
add('LOCAL-13',2,10,'Alta','referencia metodológica para seleccionar target',
'Desarrolla CSI con teoría de respuesta al ítem; compara precisión frente a ocho medidas de satisfacción usando 5.315 participantes online y un conjunto amplio de ítems.',
'Versiones CSI-32, CSI-16 y CSI-4. Tabla 3: CSI-4 rango 0–21 y alfa .94 en su muestra. Apéndice: ítems 1, 12, 19 y 22; las opciones de respuesta no tienen todas el mismo máximo.',
'Promover de Secundario a Principal: candidato directo para satisfacción individual S_A/S_B; conservar respuestas individuales antes de estudiar cualquier agregación.',
'No valida compatibilidad de desconocidos ni la media armónica de dos CSI. Adaptación española, licencia e instrucciones retrospectivas deben confirmarse; el punto de corte no es diagnóstico para esta muestra.',
'PDF pp. 1–10 y apéndice pp. 11–12; tabla 3 p. 8.','Target; evaluación psicométrica')
add('LOCAL-14',0,8,'Baja','conservar como contexto',
'Metaanálisis de dimensiones de apego y resultados cognitivos, afectivos y conductuales, con 73 estudios, 118 muestras independientes y 21.602 personas.',
'Evitación se asocia más con menor satisfacción/apoyo; ansiedad con mayor conflicto. Moderación por género débil; los pocos contrastes dejan de ser significativos tras corrección Bonferroni.',
'Contexto dimensional del apego; justificar medir ansiedad y evitación de forma separada.',
'No es el artículo APIM de Li Yu-Hui y Huang Fei. No convertir asociaciones en reglas deterministas ni inferir diferencias universales de género.',
'PDF resumen, metodología metaanalítica, tablas y discusión/conclusión pp. 8–11.','Variables; limitaciones')
add('LOCAL-15',0,6,'Baja','conservar como contexto',
'Metaanálisis del Investment Model: 52 estudios, 60 muestras independientes y 11.582 participantes; satisfacción, alternativas e inversión como correlatos del compromiso.',
'Las tres dimensiones explican conjuntamente alrededor de dos tercios de la varianza del compromiso; compromiso se asocia con continuidad/ruptura.',
'Distinguir satisfacción, compromiso y estabilidad al redactar el marco conceptual y discutir la etiqueta.',
'No valida sumarlas con pesos .70/.20/.10 ni usar compromiso o duración posterior como inputs T0. Incluye ámbitos relacionales y no relacionales.',
'PDF resumen, método, resultados y discusión pp. 14–18.','Target; discusión')

# Nuevas referencias: cinco candidatos por área; se seleccionan 3–5 por pertinencia.
add('N01',1,9,'Media','citar como fundamento',
'Tres estudios de speed dating y seguimiento; SRM y modelos multinivel separan selectividad, deseabilidad y deseo específico.',
'559 participantes, más de 6.600 citas y 6.100 informes de seguimiento. Las primeras impresiones específicas y la deseabilidad predicen interés/contactos posteriores.',
'Fundamentar el experimento complementario y diferenciar interés observado tras una cita de calidad de una relación futura.',
'No demuestra predecir química antes de conocerse ni satisfacción a largo plazo; valoraciones repetidas no son participantes independientes.',
'PDF eScholarship pp. 2–10, resultados, tablas 1–2 y métodos.','Dataset; modelo diádico; evaluación')
add('N02',1,9,'Alta','citar como fundamento',
'Random Forest sobre más de 100 rasgos y preferencias previos a dos estudios de speed dating; descompone deseo en actor, pareja y relación.',
'Resumen editorial: predice 4–18% de varianza actor y 7–27% de pareja; no logra predecir el componente específico de relación con esos inputs.',
'Introducir un baseline de deseabilidad general y expresar como hipótesis, no promesa, la personalización entre desconocidos.',
'Resultado de ese diseño de atracción; no prueba imposibilidad universal ni evalúa el target histórico del TFG. Texto completo pendiente de acceso.',
'DOI/Crossref y resumen editorial; publicación Psychological Science 2017.','Arquitectura visual; discusión')
add('N03',1,9,'Media','citar como fundamento',
'Revisión crítica de evidencia psicológica sobre acceso, comunicación y matching en citas online.',
'Distingue ventajas de acceso de las afirmaciones sobre algoritmos de compatibilidad; identifica falta de evidencia de muchas promesas comerciales de aquella época.',
'Justificar un planteamiento de investigación evaluable y límites de la demo, sin presentar el score como garantía de una relación.',
'Revisión de 2012; no describe el estado completo de plataformas en 2026 ni constituye ensayo experimental propio. Lectura íntegra pendiente.',
'Resumen oficial APS y ficha de revista; título completo incluye subtítulo.','Discusión; ética')
add('N06',2,10,'Alta','referencia metodológica',
'Desarrollo racional y empírico de BFI-2-S y BFI-2-XS; compara fiabilidad, validez y acuerdo entre autoinforme y otros informantes.',
'30 ítems en BFI-2-S y 15 en BFI-2-XS, frente a 60 originales. Discusión: retienen aproximadamente 90% y 80% de indicadores de calidad de los dominios; XS no se recomienda para facetas.',
'Elegir dominios Big Five con carga razonable; comparar S/XS antes del piloto sin inventar ítems o usar etiquetas tipológicas.',
'No es validación española ni retrospectiva. Sus recomendaciones de facetas en muestras grandes no se trasladan a relaciones dependientes ni equivalen a tamaño efectivo suficiente.',
'PDF pp. 1–11, metodología, tablas 1 y 5, discusión sección 4.','Variables; cuestionario; fiabilidad')
add('N07',2,9,'Alta','referencia metodológica',
'ECR-RS mide ansiedad y evitación en distintos vínculos; estructura psicométrica y validez con muestras online y un segundo estudio.',
'Primer estudio con más de 21.000 personas; segundo N=388. Las medidas específicas del vínculo pueden predecir mejor resultados de ese vínculo que las generales.',
'Comparar encuadre global con apego a la pareja; documentar por qué el último puede contaminar T0. Nueve ítems por vínculo no implica nueve para cuatro vínculos juntos.',
'No escoger la versión específica por su mejor asociación si recoge estado posterior. Español/retrospección requieren evidencia independiente.',
'PDF de autor pp. 1–9, estudios 1–2 y discusión; página de scoring del autor.','Variables; temporalidad')
add('N10',2,8,'Media','referencia metodológica',
'Cuatro experimentos sobre juicios sociales usando distintas fotografías de las mismas personas y diferentes contextos de selección.',
'Variar la imagen altera impresiones de una misma persona; selección contextual de fotos sesga decisiones. No se transcribe una métrica global única de atractivo.',
'Estandarizar iluminación, recorte, fondo y orden; registrar foto/persona y, si hay varias fotos, mantener todas en el mismo fold.',
'No mide satisfacción relacional ni demuestra que una foto capte rasgos verdaderos. La estandarización reduce algunas variaciones, no elimina todos los sesgos.',
'PDF pp. 2–13, experimentos 1–4 y discusión.','Visual; sesgos; evaluación')
add('N11',3,8,'Media','referencia metodológica',
'Revisión introductoria del APIM: no independencia, díadas distinguibles/indistinguibles, regresión conjunta, multinivel y ecuaciones estructurales.',
'Presenta estimación simultánea de efectos actor y pareja; no propone un porcentaje de mejora predictiva aplicable al TFG.',
'Fundamentar separar datos y respuestas de A/B; complementar con Kenny–Ledermann y SRM para valoraciones cruzadas.',
'PDF principalmente en chino: resumen inglés y estructura inspeccionados; revisión lingüística del cuerpo pendiente. APIM de una pareja no resuelve automáticamente un round robin.',
'Revista oficial, 18(8), 1321–1328; resumen inglés final. Sin DOI confirmado.','Dataset; análisis estadístico')
add('N12',3,9,'Alta','referencia metodológica',
'Desarrolla patrones diádicos en APIM y el cociente entre efecto pareja y actor, con restricciones para contrastar patrones.',
'Distingue patrones actor, pareja, pareja conjunta y contraste. Es metodología de estimación; no informa una ganancia de accuracy para recomendación.',
'Evaluar modelos actor/pareja con interpretaciones cuidadosas y reconocer dependencia entre respuestas individuales.',
'El cociente es inestable con efecto actor próximo a cero; APIM explicativo no sustituye CV predictiva. Texto completo pendiente; no se afirma haber reproducido sus análisis.',
'Metadatos DOI, resumen y suplemento oficial APA; JFP 24(3), 359–366.','Evaluación; variables')
add('N13',3,9,'Alta','referencia metodológica',
'Introducción al SRM y diseños necesarios para descomponer percepciones interpersonales en actor, pareja y relación.',
'Aporta una descomposición de tres componentes y el marco de reciprocidad; no ofrece una única cifra predictiva transportable.',
'En el experimento visual, distinguir gusto del evaluador, atractivo general del evaluado y preferencia específica. Diseñar varias valoraciones por persona.',
'Los diseños incompletos requieren conectividad y replicación suficientes; las componentes no se estiman de modo fiable por tener muchas filas. PDF pendiente.',
'Resumen oficial Wiley y documentación SRM del autor; 4(10), 855–870.','Marco; diseño visual; evaluación')
add('N16',4,8,'Media','implementar backbone preentrenado',
'Aprendizaje residual con conexiones de atajo; experimentos en ImageNet/CIFAR y transferencia a detección.',
'El artículo evalúa redes de hasta 152 capas en ImageNet. Su contribución respalda la arquitectura residual, no una exactitud específica para atracción.',
'Usar ResNet-18 preentrenada como extractor congelado, seguido de un modelo pequeño; documentar pesos, preprocesado y licencia.',
'Clasificación de objetos no equivale a preferencia facial; el artículo no demuestra viabilidad de afinar toda la red con 20–40 identidades.',
'PDF oficial CVF pp. 1–8, método, tablas y experimentos.','Visual; reproducibilidad')
add('N17',4,9,'Media','referencia metodológica',
'Divide tareas de ImageNet y transfiere capas para medir generalidad, especificidad y coadaptación de características.',
'Las capas iniciales son más generales; las superiores más específicas y la transferencia depende de distancia entre tareas y ajuste. No existe un rendimiento único de transferencia.',
'Comparar embeddings congelados antes de afinar capas; elegir complejidad mediante validación interna y registrar dominio de preentrenamiento.',
'No estudia una muestra facial tan pequeña ni garantiza transferencia de objetos a gustos románticos. Copia arXiv identificada como preprint del trabajo NeurIPS 2014.',
'PDF pp. 1–8, diseño de transferencia, resultados y discusión.','Evaluación; limitaciones visuales')
add('N18',4,9,'Alta','referencia metodológica',
'Benchmark de modelos tabulares, árboles y redes con búsqueda de hiperparámetros y análisis de sesgos inductivos.',
'45 datasets; árboles siguen siendo competitivos en datos tabulares de tamaño medio, alrededor de 10.000 ejemplos, con menor coste en este benchmark.',
'Respaldar comparación de regresión regularizada, RF, GB y XGBoost antes de arquitecturas profundas para el dataset principal.',
'Los propios autores dejan abiertas las muestras muy pequeñas; no demuestra superioridad automática en 250–400 relaciones. El título de la copia arXiv omite typical respecto al registro NeurIPS.',
'PDF pp. 1–9, benchmark y sección 6; NeurIPS 2022 Datasets and Benchmarks.','Evaluación; viabilidad')
add('N19',4,8,'Media','citar como fundamento',
'Revisión/taxonomía de aprendizaje multimodal: representación, traducción, alineación, fusión y coaprendizaje.',
'Organiza cinco retos y estrategias; es una revisión, sin una cifra única que demuestre ventaja de combinar modalidades.',
'Comparar tabular, imagen y fusión tardía solo cuando personas, objetivos y protocolo permiten evaluar la combinación.',
'Sumar atracción y calidad produce un criterio de decisión definido por el proyecto, no una etiqueta psicológica validada. Imagen ausente y distinto conjunto de participantes pueden impedir evaluar fusión.',
'PDF arXiv pp. 1–17, secciones de fusión y conclusiones; versión de revista TPAMI 2019.','Arquitectura; evaluación multimodal')
add('N21',5,10,'Alta','implementar comparación exacta',
'Método húngaro para asignación: seleccionar una correspondencia uno a uno que maximice la suma de puntuaciones en un problema bipartito.',
'Resuelve el problema formal de asignación bajo sus supuestos. No estudia atracción humana ni ofrece evidencia de satisfacción posterior.',
'Definir una referencia exacta de máxima puntuación total; comparar objetivo, restricciones, coste y soluciones factibles.',
'Solo aplica si el problema es realmente bipartito; permitir no asignar requiere nodos ficticios/coste y umbral explícitos. Maximizar suma no asegura estabilidad.',
'PDF universitario, introducción, formulación y algoritmo; Naval Research Logistics Quarterly 1955.','Formulación; evaluación')
add('N23',5,9,'Media','implementar si se estudia estabilidad',
'Preferencias ordinales y aceptación diferida para asignación estable; discusión de admisión universitaria y marriage problem.',
'Prueba existencia de matching estable en el caso bipartito estricto considerado; ilustra que el problema de compañeros de habitación puede no tener solución estable.',
'Contrastar estabilidad con máximo peso y explicar qué objetivo responde a la pregunta experimental.',
'Estable no significa máxima suma; resultado favorece el lado proponente bajo los supuestos clásicos. Empates, listas incompletas y restricciones necesitan especificación.',
'PDF escaneado verificado visualmente pp. 9 y 12 de la revista; artículo pp. 9–15.','Ética de asignación; evaluación')
add('N24',5,8,'Baja','citar como fundamento',
'Red neuronal analógica con función de energía y penalizaciones, ilustrada mediante simulaciones del viajante de comercio.',
'Muestra soluciones heurísticas mediante dinámica colectiva; no demuestra encontrar siempre el óptimo combinatorio.',
'Explicar la tradición Hopfield de optimización y cómo difiere de Modern Hopfield; solo formular un experimento extra si cabe en tiempo.',
'No es un algoritmo de matching bipartito exacto. La factibilidad depende de penalizaciones/dinámica; no sustituir el compromiso Modern Hopfield de la propuesta por este enfoque.',
'Resumen editorial y DOI; Biological Cybernetics 52, 141–152. PDF pendiente.','Hopfield; limitaciones')
add('N25',5,9,'Media','implementar a través de biblioteca contrastada',
'Algoritmo de caminos aumentantes mínimos para problemas de asignación lineal densos y dispersos.',
'Proporciona un método de asignación y comparaciones computacionales; no se transcriben cifras de tablas sin acceso al texto completo.',
'Identificar correctamente la familia del solver usado y comparar asignación exacta con ranking/heurísticas.',
'SciPy documenta una variante modificada de Jonker–Volgenant, no una implementación literal de Kuhn. PDF del artículo pendiente.',
'DOI/Crossref y documentación oficial SciPy; Computing 38, 325–340.','Implementación; reproducibilidad')
add('N26',6,10,'Alta','referencia metodológica',
'Revisión, simulaciones y casos sobre CV bloqueada en datos con estructura temporal, espacial, jerárquica o filogenética.',
'Ignorar dependencia puede subestimar error; bloquear debe responder a la generalización deseada y puede inducir extrapolación.',
'Justificar personas disjuntas y componentes conexas cuando una persona aparece en varias relaciones; describir con precisión población de test.',
'Literatura ecológica: agrupar componentes es adaptación del TFG, no receta literal del artículo. Muestra pequeña o componente gigante puede impedir cinco folds viables.',
'Resumen del artículo en repositorio de autor y DOI; Ecography 40, 913–929; descarga con error de certificado.','Dataset; análisis de incertidumbre')
add('N27',6,9,'Alta','referencia metodológica',
'Experimentos y discusión sobre incertidumbre de CV en neuroimagen con muestras pequeñas.',
'Ilustra barras de error grandes, por ejemplo aproximadamente ±10 puntos porcentuales con 100 ejemplos en sus experimentos; el error estándar entre folds las subestima.',
'Informar incertidumbre y sensibilidad a particiones; no presentar 25 folds repetidos como 25 experimentos independientes.',
'Ese ±10 no es intervalo para MAE del TFG ni cálculo de potencia para este dataset. Remuestrear por unidades independientes apropiadas y reconocer límites de cobertura.',
'PDF resumen, experimentos y discusión; arXiv 2017, revista NeuroImage 2018.','Resultados; limitaciones')
add('N28',6,10,'Alta','referencia metodológica',
'Analiza sobreajuste del criterio de selección de modelo y sesgo al reutilizar estimaciones de generalización; experimentos con diversos procedimientos.',
'El sesgo de selección puede ser comparable a diferencias entre algoritmos. La evaluación exterior debe separarse de la selección interior.',
'Elegir hiperparámetros, escalas de agregación y umbrales en train/validación interna; reservar el test exterior para comparación final.',
'CV anidada reduce una fuente de sesgo, no corrige retrospectividad, selección o población no representativa. Evitar búsqueda enorme para tan pocos datos.',
'PDF JMLR pp. 2079–2107, método, experimentos y conclusión; sin DOI confirmado.','Arquitectura; análisis')
add('N29',6,10,'Alta','referencia metodológica',
'Revisión de fallos de reproducibilidad por leakage y estudio de reproducción de predicción de guerra civil; taxonomía y model info sheets.',
'La versión publicada informa 294 artículos en 17 campos y ocho tipos de fuga. La copia arXiv descargada dice 329: son versiones diferentes, no intercambiables.',
'Auditar temporalidad, identidades, preprocesamiento, selección y target antes de interpretar resultados reales; documentar cada límite.',
'No todo mal resultado es leakage ni la auditoría garantiza causalidad. Para las cifras se cita Patterns/PMC 2023; el PDF local se etiqueta como preprint con discrepancia.',
'Resumen/texto publicado PMC10499856 y PDF arXiv p. 1 y taxonomía; DOI Patterns 2023.','Dataset; reproducibilidad; discusión')
add('N30',6,9,'Media','referencia metodológica',
'Análisis teórico y empírico de métricas de ranking calculadas con negativos muestreados en lugar del catálogo entero.',
'Las métricas muestreadas pueden invertir comparaciones entre recomendadores incluso en esperanza; propone correcciones para reducir sesgo.',
'Evaluar todos los candidatos elegibles y observados cuando el conjunto es pequeño, informar cobertura y protocolo de negativos.',
'No convierte no observados en negativos reales; Precision@K requiere relevancia definida externamente. PDF de KDD pendiente; hay versiones/abstracts posteriores del mismo trabajo.',
'Resumen original en Google Research; DOI KDD 2020, 1748–1757.','Reciprocidad; matching')
add('N31',7,9,'Alta','referencia metodológica',
'Evalúa tres clasificadores comerciales de género mediante un benchmark con grupos interseccionales de tono de piel y género.',
'Encuentra disparidades entre grupos; el problema evaluado es clasificación comercial de género. No se trasladan sus tasas a atractivo o compatibilidad.',
'Auditar errores y cobertura por subgrupos que tengan tamaño suficiente; explicar incertidumbre y límites del modelo visual.',
'Ni el benchmark ni sus categorías obligan a inferir atributos sensibles de las fotos. Una muestra pequeña no permite certificar equidad ni anonimizar rostros.',
'PDF PMLR pp. 1–13 y ficha oficial volumen 81, 77–91.','Visual; evaluación; discusión')
add('N32',7,9,'Alta','implementar documentación',
'Propone Model Cards: propósito, población, métricas, consideraciones éticas, rendimiento por grupos y usos excluidos, con ejemplos.',
'Es una propuesta de documentación, no un ensayo que cuantifique una reducción universal del sesgo.',
'Crear ficha de cada modelo final con procedencia de datos, límites, unidades de validación y prohibición de interpretar el score como certeza personal.',
'Documentar no elimina discriminación; una tarjeta necesita evidencia y actualización, no casillas sin resultados.',
'PDF arXiv, secciones de tarjeta y ejemplos; publicación FAT* 2019.','Reproducibilidad; demo')
add('N33',7,10,'Alta','implementar documentación',
'Propone datasheets con preguntas sobre motivación, composición, recogida, preprocesamiento, usos, distribución y mantenimiento de datasets.',
'Ofrece un marco de trazabilidad y ejemplos; no implica que cualquier dataset con ficha esté validado o anonimizado.',
'Completar ficha del dataset histórico y otra del visual: unidad, temporalidad, consentimiento, faltantes, sesgos, accesos y retirada.',
'La ficha no sustituye base jurídica, permisos ni gestión de borrado. No publicar preguntas respondidas con información identificable de participantes.',
'PDF arXiv, secciones 1–3; artículo CACM 64(12), 86–92, 2021.','Dataset; protocolo; entregables')
add('N34',7,8,'Media','citar como fundamento',
'Revisión de tipos de sesgo y definiciones/mitigaciones de equidad en aprendizaje automático.',
'Expone fuentes de sesgo en distintas etapas y criterios que pueden entrar en conflicto; sin una métrica universal de justicia.',
'Separar sesgo de muestra, retrospectividad, cobertura y error; elegir análisis limitado y pertinente para cada outcome.',
'No seleccionar una definición por comodidad ni inferir grupos protegidos sin necesidad. En muestras pequeñas describir, sin conclusiones de igualdad garantizada.',
'PDF arXiv, taxonomía y conclusiones; ACM Computing Surveys 54(6), artículo 115, 2021.','Evaluación; discusión')
add('N35',7,8,'Media','citar como fundamento',
'Revisión/taxonomía de equidad en recomendación, stakeholders, etapas de mitigación, datasets y métricas.',
'Distingue conceptos y compromisos entre precisión y equidad en escenarios de recomendación; no demuestra una política óptima para citas.',
'Considerar exposición, carga y oportunidad para ambos lados, junto a calidad de predicción y posibilidad de no asignar.',
'Elegir una política de asignación requiere explicitar objetivo y contexto. El preprint arXiv se vincula al artículo Information Fusion, no a una supuesta revista SSRN.',
'PDF arXiv 2306.00403; registro editorial Information Fusion 100, 101906, 2023.','Matching; demo; discusión')

MANUAL={
 'N11':dict(authors='Li Yu-Hui; Huang Fei',year=2010,venue='Advances in Psychological Science, 18(8), 1321–1328',url='https://journal.psych.ac.cn/xlkxjz/EN/abstract/abstract2121.shtml'),
 'N17':dict(authors='Jason Yosinski; Jeff Clune; Yoshua Bengio; Hod Lipson',year=2014,venue='Advances in Neural Information Processing Systems, 27',url='https://papers.neurips.cc/paper_files/paper/2014/hash/532a2f85b6977104bc93f8580abbb330-Abstract.html'),
 'N18':dict(authors='Léo Grinsztajn; Edouard Oyallon; Gaël Varoquaux',year=2022,venue='NeurIPS Datasets and Benchmarks, 35, 507–520',url='https://proceedings.neurips.cc/paper_files/paper/2022/hash/0378c7692da36807bdec87ab043cdadc-Abstract-Datasets_and_Benchmarks.html'),
 'N20':dict(authors='Yury Gorishniy; Ivan Rubachev; Valentin Khrulkov; Artem Babenko',year=2021,venue='Advances in Neural Information Processing Systems, 34, 18932–18943',url='https://papers.nips.cc/paper/2021/hash/9d86d83f925f2149e9edb0ac3b49229c-Abstract.html'),
 'N28':dict(authors='Gavin C. Cawley; Nicola L. C. Talbot',year=2010,venue='Journal of Machine Learning Research, 11(70), 2079–2107',url='https://www.jmlr.org/papers/v11/cawley10a.html'),
 'N31':dict(authors='Joy Buolamwini; Timnit Gebru',year=2018,venue='Proceedings of Machine Learning Research, 81, 77–91',url='https://proceedings.mlr.press/v81/buolamwini18a.html'),
}
PUBLICATION_YEAR={'N01':2022,'N02':2017,'N03':2012,'N04':2014,'N05':2011,'N06':2017,'N07':2011,'N08':2003,'N09':1988,'N10':2014,'N12':2010,'N13':2010,'N14':2005,'N15':1996,'N16':2016,'N19':2019,'N21':1955,'N22':1957,'N23':1962,'N24':1985,'N25':1987,'N26':2017,'N27':2018,'N29':2023,'N30':2020,'N32':2019,'N33':2021,'N34':2021,'N35':2023}
SCREEN_REASONS={
 'N04':'Metaanálisis pertinente sobre preferencias ideales, pero se priorizan objetivo, límites predictivos y seguimiento; conservar como candidato de consulta.',
 'N05':'Diseño longitudinal de speed dating valioso; Baxter cubre el componente complementario con tres estudios y SRM. No descargar para engrosar la colección.',
 'N08':'TIPI permite reducir carga, pero BFI-2-S/XS tiene prioridad; recurrir a TIPI solo si el piloto exige una reducción justificada.',
 'N09':'RAS es alternativa legítima al CSI; conservar para la decisión de escala, sin elegir dos targets rivales ni inventar equivalencia.',
 'N14':'Introducción APIM parcialmente redundante con Li–Huang y Kenny–Ledermann seleccionados.',
 'N15':'Fundamento de dependencia diádica cubierto por APIM/SRM y CV bloqueada; candidato adicional si hace falta profundizar.',
 'N20':'Referencia neuronal tabular sólida, pero de menor prioridad que baselines y benchmark de árboles con la muestra prevista.',
 'N22':'Ampliación del algoritmo húngaro; Kuhn y Jonker–Volgenant cubren fundamento y solver previsto. Consultar si se estudia historia/complejidad.'}

def slug(text):
    text=unicodedata.normalize('NFKD',text).encode('ascii','ignore').decode()
    return re.sub(r'[^a-zA-Z0-9]+','_',text).strip('_')[:115]

def metadata(candidates,cross):
    out={}
    for c in candidates:
        key=c['key']; r=cross.get(key,{}).get('record',{})
        if key in MANUAL:
            m={'title':c['title'],'doi':'',**MANUAL[key]}
        else:
            if not r or (c.get('doi') and r.get('DOI','').lower()!=c['doi'].lower()):
                raise ValueError(f'Metadatos no confirmados: {key}')
            title=r['title'][0]
            if r.get('subtitle'):title+=': '+r['subtitle'][0]
            venue='; '.join(r.get('container-title',[]))
            if r.get('volume'):venue+=', '+r['volume']
            if r.get('issue'):venue+='('+r['issue']+')'
            if r.get('page'):venue+=', '+r['page']
            elif r.get('article-number'):venue+=', artículo '+r['article-number']
            m={'title':title.rstrip('.'),'authors':'; '.join((a.get('given','')+' '+a.get('family','')).strip() for a in r.get('author',[])),
               'year':PUBLICATION_YEAR[key],'doi':r.get('DOI',''),'venue':venue,
               'url':'https://doi.org/'+r['DOI'],'metadata_source':cross[key]['metadata_url']}
        out[key]=m
    return out

def safe(path):
    resolved=path.resolve()
    if not resolved.is_relative_to(BIB.resolve()):raise ValueError(f'Fuera de Bibliografía: {resolved}')
    return resolved

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--organize',action='store_true'); args=parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8',errors='replace');DEST.mkdir(parents=True,exist_ok=True)
    inventory=json.loads((TMP/'local_inventory.json').read_text(encoding='utf-8'))
    originals={r['id']:r for r in inventory['files']}
    candidates=json.loads((TMP/'search_candidates.json').read_text(encoding='utf-8-sig'))
    cross=json.loads((TMP/'crossref_metadata.json').read_text(encoding='utf-8'))
    downloads=json.loads((TMP/'downloads.json').read_text(encoding='utf-8'))
    meta=metadata(candidates,cross); records=[]; moves=[]
    for note in NOTES:
        key=note['id']; record=note.copy()
        if key in LOCAL:
            title,authors,year,venue,doi=LOCAL[key]
            record.update(title=title,authors=authors,year=year,venue=venue,doi=doi,url='https://doi.org/'+doi if doi else {'LOCAL-03':'https://arxiv.org/abs/2008.02217','LOCAL-08':'https://www.ijcai.org/Proceedings/11/Papers/367.pdf'}[key])
            record.update(origin='Aportado',review_status='Revisión crítica focalizada: método, resultados y discusión',sha256=originals[key]['sha256'],pages=originals[key]['pages'],original_path=originals[key]['path'])
            source=ROOT/originals[key]['path']; ext='.pdf'
        else:
            record.update(meta[key]); d=downloads.get(key,{})
            record['origin']='Ampliación seleccionada'
            available=d.get('status')=='downloaded_unreviewed'
            record['review_status']='Secciones pertinentes del texto completo revisadas' if available else 'Resumen/fuente editorial revisados; lectura íntegra pendiente'
            if key=='N11':record['review_status']='Resumen inglés y estructura revisados; cuerpo chino pendiente de revisión lingüística'
            record['download_status']='PDF incorporado' if available else 'Pendiente de descarga; enlace oficial incorporado'
            record.update(sha256=d.get('sha256'),pages=d.get('pages'),pdf_source=d.get('source_url'),download_errors=d.get('errors',[]))
            source=TMP/f'{key}.pdf'; ext='.pdf' if available else '.url'
            record['version']='Copia arXiv/preprint vinculada a publicación revisada por pares' if key in ['N17','N18','N19','N27','N29','N32','N33','N34','N35'] else 'Copia editorial o de autor'
        record['classification']='Principal' if record['area'] else 'Secundario'
        folder=Path('Bibliografía')/('01. Principal' if record['area'] else '02. Secundario')
        if record['area']:folder/=AREAS[record['area']]
        record['folder']=folder.as_posix()
        surname=record['authors'].split(';')[0].split(',')[0]
        filename=f"{key}_{record['year']}_{slug(surname)}_{slug(record['title'])}{ext}"
        target=safe(ROOT/folder/filename)
        record['path']=target.relative_to(ROOT).as_posix()
        record['file_status']='Disponible original reorganizado' if key in LOCAL else record['download_status']
        if args.organize:
            target.parent.mkdir(parents=True,exist_ok=True)
            if ext=='.url':
                target.write_text('[InternetShortcut]\nURL='+record['url']+'\n',encoding='utf-8')
            else:
                if target.exists():
                    if sha(target)!=record['sha256']:raise ValueError(f'Destino diferente existente: {target}')
                elif key in LOCAL:
                    source=safe(source)
                    if sha(source)!=record['sha256']:raise ValueError(f'Original modificado: {source}')
                    shutil.move(str(source),str(target))
                else:
                    if sha(source)!=record['sha256']:raise ValueError(f'Descarga modificada: {source}')
                    shutil.move(str(source),str(target))
                if sha(target)!=record['sha256']:raise ValueError('Hash cambiado tras organización')
            moves.append(dict(id=key,original=record.get('original_path') or record.get('pdf_source') or record['url'],destination=record['path'],sha256=record.get('sha256')))
        records.append(record)
    if args.organize:
        for folder in list(AREAS.values()):safe(BIB/'01. Principal'/folder).mkdir(parents=True,exist_ok=True)
        safe(BIB/'02. Secundario').mkdir(exist_ok=True);safe(BIB/'03. Pendiente de revisar').mkdir(exist_ok=True)
        # Solo elimina carpetas heredadas vacías, nunca documentos ni recursivamente.
        protected={safe(BIB/'01. Principal'),safe(BIB/'02. Secundario'),safe(BIB/'03. Pendiente de revisar')}|{safe(BIB/'01. Principal'/f) for f in AREAS.values()}
        for directory in sorted(BIB.rglob('*'),key=lambda p:len(p.parts),reverse=True):
            if directory.is_dir() and safe(directory) not in protected and not any(directory.iterdir()):directory.rmdir()
        (DEST/'movements.json').write_text(json.dumps(moves,ensure_ascii=False,indent=2),encoding='utf-8')
    catalog={'review_date':'2026-10-15','scope':'Anteproyecto presentado: calidad relacional, 250–400 relaciones; visual complementario. Confirmado de nuevo por el usuario.', 'review_type':'Revisión dirigida y crítica; no revisión sistemática exhaustiva ni reproducción de experimentos de los artículos.', 'records':records}
    (DEST/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8')
    screened=[]
    for c in candidates:
        screened.append({**meta[c['key']],'id':c['key'],'area':c['area'],'selected':c['selected'],'reason':SCREEN_REASONS.get(c['key'],'Seleccionada: cubre la carencia descrita en la ficha crítica.')})
    (DEST/'search_screening.json').write_text(json.dumps(screened,ensure_ascii=False,indent=2),encoding='utf-8')
    write_reports(records,screened,inventory,args.organize)
    print(json.dumps({'references':len(records),'originals':len(originals),'new_selected':sum(r['origin']=='Ampliación seleccionada' for r in records),'pdfs':sum(r['path'].endswith('.pdf') for r in records),'pending_download':sum(r['path'].endswith('.url') for r in records),'organized':args.organize},ensure_ascii=False))

def write_reports(records,screened,inventory,organized):
    intro='# Auditoría y ampliación bibliográfica del TFG\n\nFecha: 15 de octubre de 2026. Marco: anteproyecto presentado, ratificado expresamente por el usuario. Objetivo principal: calidad relacional con aproximadamente 250–400 relaciones históricas. El experimento de atracción visual es complementario; el escenario de 50–100 personas del adjunto no sustituye el alcance.\n\n'
    intro+='Revisión dirigida de 15 PDF aportados y búsqueda de 35 candidatos (cinco por área), con 27 incorporaciones seleccionadas. No es una revisión sistemática exhaustiva. Las puntuaciones 1–10 son valoración de pertinencia para este TFG, no calidad universal de la publicación. Se distinguen revisión focalizada, consulta de resumen, preprint y publicación. No se han replicado los experimentos originales.\n\n'
    lines=[intro,'## Inventario completo\n','| ID / artículo | Año | Clase | Carpeta | Relevancia | Estado |','|---|---:|---|---|---:|---|']
    for r in records:
        lines.append(f"| [{r['id']} — {r['title']}]({r['url']}) | {r['year']} | {r['classification']} | {r['folder'].replace('Bibliografía/','')} | {r['importance']}/10 | {r['file_status']}; {r['review_status']} |")
    lines+=['\nLos nombres identificables y las rutas exactas están en [catalog.json](catalog.json). El historial con hash antes/después está en [movements.json](movements.json). No se duplican PDF entre apartados; los usos secundarios figuran en las fichas. Los PDF permanecen excluidos de Git y no se suben a Notion.','\n## Cobertura antes y después\n','Antes = clasificación crítica de los 15 originales bajo el alcance vigente, incluida la promoción de CSI; después cuenta referencias seleccionadas y separa PDF físicos de enlaces pendientes.','\n| Área | Originales relevantes | Nuevas seleccionadas | Referencias finales | PDF finales | Cobertura y límite |','|---|---:|---:|---:|---:|---|']
    gaps={1:'Media: refuerza distinción entre calidad, atractivo e interés; sigue faltando validación prospectiva para desconocidos.',2:'Media: escalas y control de fotos cubiertos; falta decidir y validar versión española/retrospectiva y target.',3:'Media: añade APIM y SRM; diseño real y estructura de dependencia todavía por fijar; dos lecturas íntegras sin acceso.',4:'Alta conceptual: había abundancia profunda pero faltaban transferencia y baselines tabulares; no demuestra viabilidad con la muestra propia.',5:'Media-alta: antes había cuatro trabajos de ranking/reciprocidad y ninguno de asignación exacta. Ahora se distinguen máximo peso, estabilidad y energía; dos PDF pendientes.',6:'Media-alta: antes vacía. CV, selección, fuga, incertidumbre y métricas respaldados; falta concretar plan de análisis y relevancia independiente.',7:'Alta conceptual: antes vacía. Sesgos/documentación/equidad cubiertos; normativa se registra aparte y protocolo institucional pendiente.'}
    for a in AREAS:
        rr=[r for r in records if r['area']==a]; old=sum(r['origin']=='Aportado' for r in rr); new=len(rr)-old;pdf=sum(r['path'].endswith('.pdf') for r in rr)
        lines.append(f'| {AREAS[a]} | {old} | {new} | {len(rr)} | {pdf} | {gaps[a]} |')
    lines+=['\nSecundario: tres PDF (Candel–Turliuc, Li–Chan y Le–Agnew). La carpeta Pendiente de revisar se reserva para documentos aún sin clasificar; una referencia seleccionada sin PDF mantiene su enlace en su única carpeta temática. Pendiente de acceso no significa descartada.','\n## Correcciones que afectan a la memoria\n',
'1. **Funk–Rogge es principal** con el alcance vigente: mide satisfacción, candidata a etiqueta. No hay evidencia en ese artículo para la media armónica de dos CSI ni para una traducción retrospectiva española.',
'2. **Großmann: 192 personas**, de 137 parejas representadas (55 con ambos resultados y 82 con uno). Relaciones ya existentes y 27 casos con personalidad de un miembro recogida en T2. Se respetan parejas en los folds; no acusar al trabajo de ignorar dependencia.',
'3. **Joel 2020:** el 45% no es rendimiento esperado del TFG. Incluye percepciones de relaciones existentes que no estarían disponibles al emparejar desconocidos.',
'4. **Li–Chan 2012 y Li–Huang 2010 son referencias distintas.** Los autores del metaanálisis son Tianyuan Li y Darius K-S. Chan. La revisión APIM de Li Yu-Hui y Huang Fei no estaba localmente; ahora sí.',
'5. **ImRec** usa una CNN siamesa propia y sí fusiona las direcciones con media armónica. Su cold start requiere un like y un nope; no es ausencia total de historial. La ventaja frente a LFRR depende de K.',
'6. **DCRS:** año de volumen 2022, no el copyright 2021. No domina todas las configuraciones; métricas condicionadas a interacciones conocidas.',
'7. **Palomares et al.:** año de revista 2021; corrigendum incluido en el PDF añade a James Neve como segundo autor. Pizzato et al. tiene año de revista 2013 aunque apareciera online en 2012.',
'8. **Kuhn, Jonker–Volgenant y Gale–Shapley:** máximo peso y estabilidad son objetivos distintos. SciPy documenta una variante modificada de Jonker–Volgenant; llamarla literalmente implementación de Kuhn sería impreciso.',
'9. **Hopfield moderno y Hopfield–Tank:** memoria/atención y optimización por energía son usos diferentes. Ninguno demuestra por sí mismo superioridad en matching romántico.',
'10. **Kapoor–Narayanan:** publicación Patterns 2023 con 294 artículos; la copia arXiv descargada dice 329. Registrar versión al citar. **Jin et al.** se cita por Information Fusion 2023, no por el registro SSRN encontrado inicialmente.',
'11. Crossref devolvió candidatos incorrectos para Li–Huang y Cawley–Talbot: se rechazaron. Un DOI ausente se mantiene ausente; no se inventa. Subtítulos separados y títulos bilingües se cotejaron manualmente.',
'\n## Acceso y conservación\n']
    for r in records:
        if r['path'].endswith('.url'):lines.append(f"- **{r['id']}** — [{r['title']}]({r['url']}): descarga pendiente; "+'; '.join(e['error'] for e in r.get('download_errors',[])))
    lines+=['\nLos enlaces se consultaron el 15-10-2026. Se usaron copias editoriales, de autor, repositorios institucionales y arXiv; no se eludieron bloqueos ni contraseñas. Las copias arXiv se identifican en las fichas. No se infiere permiso de redistribución pública de un PDF porque pueda leerse. Ningún archivo original fue eliminado o alterado.']
    (DEST/'AUDIT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    fiches=['# Fichas críticas por referencia\n\nEl alcance, criterios y límites generales constan en [AUDIT.md](AUDIT.md). Cada ficha distingue hallazgos del artículo y aplicación propuesta al TFG. Las cifras solo se incluyen cuando se identificó su fuente. Los artículos metodológicos o revisiones no requieren inventar una métrica de rendimiento.\n']
    for r in records:
        fiches += [f"## {r['id']} — {r['title']}\n",f"**Referencia:** {r['authors']} ({r['year']}). *{r['title']}*. {r['venue']}.",f"**Fuente:** [{r['doi'] or 'Página oficial'}]({r['url']}).",f"**Objetivo y método:** {r['method']}",f"**Resultados verificados:** {r['results']}",f"**Aplicación propuesta:** {r['application']}",f"**Limitaciones:** {r['limitations']}",f"**Importancia y clasificación:** {r['importance']}/10; {r['classification']}. **Carpeta única:** `{r['folder']}`.",f"**Otros apartados:** {r['additional_sections']}.",f"**Recomendación:** {r['recommendation']}. **Prioridad:** {r['priority']}.",f"**Evidencia y estado:** {r['evidence']} {r['review_status']}.",f"**Archivo:** `{r['path']}`."]
        if r.get('version'):fiches.append(f"**Versión conservada:** {r['version']}; {r.get('pdf_source') or 'sin PDF local'}.")
        fiches.append('')
    (DEST/'CRITICAL_REVIEWS.md').write_text('\n\n'.join(fiches)+'\n',encoding='utf-8')
    search=['# Búsqueda y selección\n\nBúsqueda dirigida del 15-10-2026. Google Scholar se probó mediante Sider Scholar (primeras llamadas exigieron reautenticación y el reintento dio resultados con ruido). La selección se contrastó con páginas editoriales/originales, repositorios de autores y Crossref. Google Scholar no se usa como autoridad de cifras. Sin restricción de fecha para artículos fundacionales; no se afirma exhaustividad ni cobertura de todas las publicaciones recientes.\n\nCriterios: conexión con OBJ-01–07; metodología verificable; complementariedad respecto a los originales; coste de aplicación razonable; población y outcome claramente distinguidos. Una versión preprint no cuenta como una referencia independiente de su publicación.\n']
    queries={1:'romantic attraction prediction; initial impressions compatibility; online dating critical analysis; ideal partner preferences; speed dating longitudinal',2:'brief personality BFI-2-S; attachment ECR-RS; TIPI; relationship assessment scale; facial images first impressions',3:'actor partner interdependence; APIM dyadic patterns; social relations model; nonindependence dyadic data',4:'ResNet transfer learning; transferable neural features; tabular trees deep learning; multimodal survey',5:'Hungarian assignment; Munkres; Gale Shapley; Hopfield Tank optimization; Jonker Volgenant',6:'blocked cross validation; small sample uncertainty; model selection overfitting; leakage reproducibility; sampled ranking metrics',7:'Gender Shades; model cards; datasheets datasets; bias fairness survey; fairness recommender systems'}
    for area in AREAS:
        search += [f'## {AREAS[area]}\n',f'Consultas temáticas: {queries[area]}.\n','| Candidato | Autores / año / publicación | DOI o fuente primaria | Selección y motivo |','|---|---|---|---|']
        for c in screened:
            if c['area']!=area:continue
            search.append(f"| {c['id']} — {c['title']} | {c['authors']}; {c['year']}; {c['venue']} | [{c['doi'] or 'Oficial'}]({c['url']}) | {'Seleccionado' if c['selected'] else 'Reserva, no incorporado'}: {c['reason']} |")
        search.append('')
    search+=['## Trazabilidad de búsqueda\n','Los metadatos completos de consulta y los resultados brutos están en `tmp/bibliography_review/` (material local excluido de Git); los registros depurados y decisiones se conservan en `search_screening.json`, `catalog.json` y estas fichas. No se atribuye una lectura íntegra a documentos obtenidos solo como resumen.']
    (DEST/'SEARCH_AND_SELECTION.md').write_text('\n'.join(search)+'\n',encoding='utf-8')

if __name__=='__main__':main()
