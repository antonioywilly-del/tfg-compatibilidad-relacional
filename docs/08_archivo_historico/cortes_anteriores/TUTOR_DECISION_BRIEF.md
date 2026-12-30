# Decisiones metodológicas para el tutor

**18-12-2026 · DEC-067.** [S15 y S16](../custodia_y_piloto_previos/PILOT_S15_S16_20261217.md). Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. Las propuestas temporales anteriores quedan como historial. [Reglas de elegibilidad](../../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md).

## Preparación actualizada — 26-10-2026

Para la próxima reunión, usar la [guía breve y recursos visuales](../reuniones_anteriores/TUTOR_MEETING_GUIDE_2026-10-26.md), también en [Notion](https://app.notion.com/p/405512f7b5128106bba2ea2193ed5dca). Reúne 23 temas pendientes, con mapa general, ocho fichas, guía interactiva, PDF de diez láminas, registro de cobertura Q/PROV y acta vacía. La fecha y duración reales siguen por acordar. El documento del 21 de octubre, su PDF y las adendas siguientes se conservan como antecedentes; preparar la reunión no cierra ninguna decisión.

**Autor:** Antonio Vera. **Tutor:** Francisco de Asís Fernández Navarro.  
**Fecha del documento:** 21 de octubre de 2026. **Reunión:** por concretar.  
**Estado:** propuestas pendientes de acuerdo.

**TFG:** Predicción de Compatibilidad Relacional y Recomendación de Emparejamientos mediante Aprendizaje Automático Multimodal.

Solicito revisar las decisiones que permiten cerrar el formulario y preparar el piloto. Propongo resolver primero la medida de calidad relacional, su referencia temporal y los instrumentos; después, la inclusión de registros, la identidad de participantes y el protocolo de recogida. La definición concreta de los experimentos visuales y de Modern Hopfield puede completarse en sus fases previstas.

## Marco ya confirmado

El anteproyecto presentado es la referencia de alcance. El objetivo principal es estimar calidad relacional posterior con información anterior al inicio, usando aproximadamente 250–400 relaciones históricas. La atracción visual es un experimento complementario. El presupuesto es de 296 horas previstas en diez fases; no son horas realizadas.

Se mantienen la separación T0/T1, las particiones sin personas compartidas entre entrenamiento y prueba, el formulario por pareja con autorrespuesta de cada miembro y la admisión de relaciones actuales y finalizadas de al menos un mes. Google Forms, XGBoost, PyTorch/Torchvision, Modern Hopfield y la demo Streamlit pertenecen al marco vigente. No se solicita volver a elegir estas decisiones.

La revisión bibliográfica del 15 de octubre reúne 42 referencias. La infraestructura existente está verificada con datos sintéticos; todavía no aporta resultados científicos con participantes reales. La medición retrospectiva de T0 y el traslado desde parejas formadas a desconocidos siguen siendo límites del diseño.

## Decisiones que conviene resolver

| ID del documento | Tema | Preguntas del proyecto | Resultado solicitado |
|---|---|---|---|
| DT01 | Calidad relacional y etiqueta | Q03, Q04, Q05 | Escala individual y regla de agregación |
| DT02 | Referencias temporales | Q09, Q15 | Instrucciones T0 y ventana T1 |
| DT03 | Personalidad y apego | Q01, Q02 | Instrumentos españoles y puntuación |
| DT04 | Población y registros válidos | Q10, Q13, Q14 | Elegibilidad, faltantes y episodios |
| DT05 | Identidad y validación | Q11 | Enlace entre relaciones y particiones |
| DT06 | Procedimiento y privacidad | Q07 | Responsabilidades y condiciones de recogida |
| DT07 | Formulario y piloto | Q06 | Carga aceptable y criterio para avanzar |
| DT08 | Visual, recomendación y Hopfield | Q08, Q12 | Tareas, etiquetas y comparaciones |

DT01–DT08 solo identifican temas de este documento; no sustituyen DEC ni convierten una propuesta en decisión confirmada. Se recomienda cerrar DT01–DT07 antes del piloto con participantes y resolver las condiciones institucionales aplicables antes de reclutar.

## DT01 Calidad relacional y etiqueta

**Decisión solicitada.** ¿Qué dimensión de calidad se medirá, con qué escala española y cómo se combinarán las respuestas de ambos miembros?

**Alternativas y consecuencias.** Medir satisfacción mediante CSI-4 o RAS reduce carga y ofrece un constructo identificable. Añadir compromiso o confianza amplía el constructo y exige instrumentos y justificación propios. No hay evidencia revisada que valide los pesos .70/.20/.10 para este proyecto. [R1, R2]

**Recomendación provisional.** Empezar por satisfacción individual, con CSI-4 como candidato frente a RAS. Confirmar versión española, condiciones de uso, ítems, puntuación y faltantes. Conservar S_A y S_B antes de cualquier combinación. La salida de trabajo 0–100 no es una probabilidad de éxito.

**Adenda del 23-10-2026, posterior al documento/PDF de preparación del 21-10-2026.** [F1.04](../../02_bibliografia_y_estado_del_arte/SATISFACTION_INSTRUMENT_COMPARISON.md) compara la evidencia y recomienda priorizar la línea española de RAS de siete ítems para discusión/piloto por proximidad de población, manteniendo CSI-4 como alternativa. No demuestra superioridad ni cierra la elección: las versiones RAS difieren en extensión/anclajes, y la evidencia CSI-4 española reciente exige distinguir resumen de congreso y uso publicado. Identificar el formulario exacto y resolver temporalidad/faltantes sigue pendiente; no se modifica aquí el PDF histórico ni se registra un acuerdo del tutor.

**Punto a resolver expresamente.** La media armónica bilateral sigue siendo provisional. Compararla con media aritmética, geométrica y mínimo como sensibilidad; la armónica depende del cero de la escala. Ninguna agregación queda validada por usar una escala individual validada. Si se elige una etiqueta principal, fijarla antes de evaluar modelos y no escoger la que produzca menor error por su propia escala.

**Acuerdo que debe quedar escrito.** Constructo, instrumento y versión; puntuación y normalización; regla bilateral principal y análisis de sensibilidad. Vinculación: PROV-001 y PROV-004. Bloquea la etiqueta real y su transformación.

**Adenda de F1.05 — 26-10-2026.** [Comparación completa](../../06_modelos_y_variable_objetivo/TARGET_AGGREGATION_COMPARISON.md), [informe Notion](https://app.notion.com/p/405512f7b51281b0a67dcf0870346a66) y [anexo con 64 cálculos ficticios](https://app.notion.com/p/405512f7b51281159972d8770d8f5f90). Se propone priorizar A si el resultado debe representar satisfacción media de ambos; H/G/mínimo como sensibilidad, con mínimo si se prioriza la menor satisfacción individual. La candidatura H conserva su historia y sigue operativa en v0.1. Normalizar individualmente con límites fijados se distingue de agregar nativamente primero; no se elige fórmula por el error del modelo ni se imputan T1. [PROV-001](https://app.notion.com/p/405512f7b51281e7b49dca345f305814) continúa abierta; faltan acuerdo de estimando, copia, omisiones, ventana, normalización y sensibilidad. Se conserva el PDF del 21-10-2026 y sus acuerdos sin rellenar.

## DT02 Referencias temporales

**Decisión solicitada.** ¿Cómo se reconstruye T0 y qué periodo representa T1 en relaciones actuales y finalizadas?

**Alternativas y consecuencias.** Valorar el momento actual en relaciones vigentes y el último mes antes de la ruptura en finalizadas es viable como propuesta, pero representa momentos distintos. Una ventana común exige comprobar si todos pueden responderla; analizar ambos grupos por separado reduce comparabilidad de resultados y tamaño por grupo.

**Recomendación provisional.** Mantener las dos poblaciones admitidas y acordar instrucciones explícitas para cada una; registrar la ventana utilizada y analizar sensibilidad por estado y duración. Si no existe una comparación defendible, describir los resultados separadamente. Permitir «No lo recuerdo» en T0 y no reconstruir respuestas a partir del desenlace.

**Límite para la memoria.** Las características se recuerdan ahora: no se midieron prospectivamente antes de la relación. Großmann y Joel estudian relaciones ya existentes; sus resultados no validan automáticamente la predicción entre desconocidos. [R3, R4]

**Acuerdo que debe quedar escrito.** Anclaje T0, ventana T1 por grupo y conclusiones permitidas. Vinculación: PROV-005 y Q15. Bloquea las instrucciones definitivas y la comparabilidad de la etiqueta.

## DT03 Instrumentos de personalidad y apego

**Decisión solicitada.** ¿Qué versiones españolas de Big Five y apego se incorporarán al formulario y con qué instrucciones temporales?

**Alternativas y consecuencias.** BFI-2-S tiene 30 ítems; BFI-2-XS, 15. La reducción de carga implica menor precisión; no conviene interpretar las facetas de XS. Para apego, contrastar ECR-RS global con una versión breve como ECR-12. La evidencia en español de ECR-12 procede de muestras chilenas y no resuelve por sí sola su aplicación retrospectiva en España. [R5–R7]

**Recomendación provisional.** Priorizar BFI-2-S y estudiar ECR-RS global; decidir tras comprobar versión, permisos, carga y adecuación temporal. El apego desarrollado hacia esta pareja en T1 no debe introducirse como característica anterior a la relación. Mantener el núcleo ya acordado de autonomía y gestión de conflicto, distinguiendo preguntas propias de escalas validadas.

**Adenda del 24-10-2026, personalidad.** [F1.02](../../02_bibliografia_y_estado_del_arte/PERSONALITY_INSTRUMENT_COMPARISON.md) mantiene BFI-2-S español de 30 ítems para cinco dominios como candidato, con XS/TIPI como alternativas si la carga lo exige y el completo como referencia. La adaptación española, formularios y claves están documentados; se señalan posibles inconsistencias de la clave de facetas, sintaxis OSF no recuperada y límites del recuerdo T0. Continúan pendientes selección, copia exacta, omisiones, carga e instrucciones. La revisión no cierra PROV-002 ni estudia por inferencia apego. El PDF del 21-10-2026 conserva su fecha y condición histórica.

**Acuerdo que debe quedar escrito.** Nombre y versión exactos, procedencia, ítems, inversiones, cálculo de puntuaciones y tratamiento de respuestas ausentes; encuadre T0 y límites de interpretación. Vinculación: PROV-002 y PROV-003. Bloquea ítems definitivos y puntuación real.

**Adenda del 24-10-2026, apego.** [F1.03](../../02_bibliografia_y_estado_del_arte/ATTACHMENT_INSTRUMENT_COMPARISON.md) matiza la candidatura inicial de ECR-RS global: propone priorizar documentalmente Spanish ECR-12 (2020, forma/puntuación contrastada con 2023) si se busca una tendencia romántica previa. ECR-RS general directo de nueve ítems sigue como alternativa de alcance amplio, distinta del agregado de varios vínculos. Se documentan diferencias de población/edad y discrepancias de versión, sin declarar validado el recuerdo T0. Continúan pendientes constructo, copia, condiciones, instrucciones, omisiones y carga; no hay acuerdo nuevo del tutor ni modificación del PDF histórico.

## DT04 Población y registros válidos

**Decisión solicitada.** Concretar población y captación, edad exigida, registros incompletos y episodios repetidos de un mismo par.

**Recomendación provisional.** Participantes adultos al inicio de la relación y al responder; acordar canales de captación y criterios sin heredar la restricción heterosexual del diseño antiguo. Mantener una observación por par en la primera versión; si se admiten episodios distintos, definirlos y adaptar el contrato antes de recogerlos. El objetivo de 250–400 se refiere a relaciones, no a personas independientes.

**Registros incompletos.** Si falta la satisfacción de un miembro, proponer su exclusión del análisis bilateral principal y no imputar T1. Registrar en el informe de captación cuántos casos se pierden, conforme al protocolo. Cada persona debe responder por sí misma; no completar respuestas de B por parte de A ni presionar a exparejas para participar.

**Acuerdo que debe quedar escrito.** Elegibilidad, unidad de registro, reglas de inclusión y faltantes; procedimiento para duplicados o episodios. Vinculación: PROV-006, Q13 y Q14. Bloquea captación e importación.

## DT05 Identidad y validación

**Decisión solicitada.** ¿Se admitirán varias relaciones de la misma persona y cómo se enlazarán sin incorporar nombres al modelo?

**Alternativas y consecuencias.** Admitirlas amplía la captación, pero exige un identificador estable y agrupación de registros relacionados. Limitar a una relación por persona simplifica la evaluación, aunque restringe la muestra y requiere igualmente detectar repeticiones.

**Recomendación provisional.** Si se permiten repeticiones, usar códigos aleatorios personales estables y una custodia separada del registro de contacto o retirada. No derivarlos de datos de contacto sin un protocolo revisado. Acordar qué hacer si se pierde el código o la identidad no puede resolverse.

**Validación propuesta.** Agrupar las componentes del grafo persona–relación para evitar personas compartidas entre train y test. Auditar sus tamaños antes de fijar el número de particiones; una componente muy grande puede impedir cinco grupos viables. Aprender imputación, transformaciones y selección solo dentro del entrenamiento. [R3, R8]

**Acuerdo que debe quedar escrito.** Repetición permitida, custodia, recuperación o exclusión por identidad incierta y escenario de generalización. Vinculación: PROV-008 y DEC-027. Bloquea una evaluación real verificable.

## DT06 Procedimiento institucional y privacidad

**Decisión solicitada.** Confirmar con el tutor el cauce institucional aplicable y quién debe resolver responsable del tratamiento, condiciones de participación, almacenamiento, acceso, conservación y retirada.

**Recomendación provisional.** Preparar información y consentimientos separados para A y B; acordar por separado el experimento fotográfico. No incluir participantes ni fotografías en Git o Notion. Distinguir datos de trabajo seudonimizados de la versión anonimizada prevista como entregable y acordar cómo se preparará y entregará esta última.

**Comprobación de Google Forms.** Mantener una observación por pareja y autorrespuesta privada. Probar si la navegación, las copias de respuestas o el guardado permiten a un miembro leer lo del otro. Si la implementación no satisface el protocolo, acordar secciones privadas enlazadas u otro ajuste compatible antes de recoger datos. No prometer confidencialidad interpersonal que la herramienta no garantice.

**Acuerdo que debe quedar escrito.** Interlocutor institucional y trámite, lugar de almacenamiento y accesos, criterio de conservación, retirada y prueba de privacidad. El anteproyecto presentado y este documento no acreditan autorización institucional. Referencias de consulta: CEUMA y RGPD. [I1, I2]

## DT07 Carga del formulario y piloto

**Decisión solicitada.** Acordar carga aceptable y evidencia necesaria para pasar del piloto a la recogida principal.

**Recomendación provisional.** Mantener como objetivo de diseño 20–30 minutos por pareja y proponer un piloto de 5–10 parejas, una vez resueltas las condiciones institucionales. Ambas cifras son propuestas; el tiempo aún no está medido. Contar los ítems de la versión real y observar comprensión de T0/T1, recuerdo, faltantes, abandono y privacidad entre miembros.

**Criterio de salida propuesto.** Instrucciones comprensibles, problemas de privacidad resueltos, carga compatible con el límite acordado y puntuación contrastada manualmente. Corregir ambigüedades y documentar cambios de versión. No usar el piloto para elegir variables porque mejoren una métrica del modelo.

**Acuerdo que debe quedar escrito.** Límite de carga, participantes del piloto, indicadores a revisar y quién revisará su resultado. Vinculación: PROV-007. Bloquea la publicación del formulario definitivo.

## DT08 Experimentos visuales y recomendación

**Decisión solicitada.** Definir la tarea concreta de cada experimento, sus datos de evaluación y sus comparaciones, sin cambiar el objetivo principal.

**Recomendación provisional.** Mantener el acuerdo operativo de 20–40 participantes visuales y valoraciones direccionales 1–5. Concretar quién valora a quién y qué identidades se reservan para prueba. Empezar por una CNN preentrenada congelada y un modelo pequeño; muchas valoraciones de las mismas personas no equivalen a muchas identidades independientes. La atracción observada es una señal complementaria, no una etiqueta de calidad futura. [R9]

**Recomendación y Hopfield.** Definir relevancia bilateral independiente para evaluar ranking y combinación. Si no hay etiquetas comparables para combinar calidad y atracción, acordar qué afirmaciones serán evaluables. Modern Hopfield puede estudiarse como recuperación o reordenación con memoria del entrenamiento, frente a puntuación directa y similitud. Comparar el máximo peso con un solver exacto solo si el grafo es bipartito y corresponde al objetivo; estabilidad y máximo peso son criterios distintos. [R10, R11]

**Acuerdo que debe quedar escrito.** Escenario visual, etiqueta externa de ranking, papel de Modern Hopfield, baselines y métricas. Puede detallarse en las fases previstas; no es necesario fijar ahora una arquitectura definitiva. Q08 y Q12 permanecen abiertos hasta entonces.

## Referencias para las decisiones

- **R1.** Funk y Rogge (2007), Couples Satisfaction Index. https://doi.org/10.1037/0893-3200.21.4.572
- **R2.** Hendrick (1988), Relationship Assessment Scale. https://doi.org/10.2307/352430
- **R3.** Großmann et al. (2019), Machine learning meets partner matching. https://doi.org/10.1371/journal.pone.0213569
- **R4.** Joel et al. (2020), predictores de calidad en 43 estudios longitudinales. https://doi.org/10.1073/pnas.1917036117
- **R5.** Soto y John (2017), BFI-2-S y BFI-2-XS. https://doi.org/10.1016/j.jrp.2017.02.004
- **R6.** Fraley et al. (2011), ECR-RS. https://doi.org/10.1037/a0022898
- **R7.** Guzmán-González et al. (2020), versión breve española de ECR. https://doi.org/10.1186/s41155-020-00145-w
- **R8.** Roberts et al. (2017), validación de datos con dependencia. https://doi.org/10.1111/ecog.02881
- **R9.** Neve y McConville (2020), ImRec. https://doi.org/10.1145/3383313.3411476
- **R10.** Palomares et al. (2021), revisión de recomendación recíproca, con autoría corregida. https://doi.org/10.1016/j.inffus.2020.12.001
- **R11.** Ramsauer et al. (2021), Hopfield Networks is All You Need. https://arxiv.org/abs/2008.02217
- **I1.** Universidad de Málaga, funciones y ámbito del CEUMA. https://www.uma.es/ceuma/info/11907/funciones-y-ambito-de-actuacion-del-ceuma/
- **I2.** RGPD, texto oficial en español. https://www.boe.es/doue/2016/119/L00001-00088.pdf

Fuentes internas de alcance y trazabilidad: anteproyecto presentado V2.1; registros PROJECT_SCOPE, DECISIONS y QUESTIONS_TUTOR; FORM_DESIGN, ETHICS y EXPERIMENTS; revisión bibliográfica del 15 de octubre. Las referencias orientan la discusión, sin dar por validada una traducción o adaptación temporal concreta.

## Registro de acuerdos de la reunión

**Fecha de reunión:** ____________________

**Asistentes:** __________________________________________________________

Anotar el acuerdo o la condición pendiente para cada tema; no completar retrospectivamente como aprobado lo que no se haya resuelto.

| Tema | Acuerdo o condición pendiente | Responsable | Fecha objetivo |
|---|---|---|---|
| DT01 | | | |
| DT02 | | | |
| DT03 | | | |
| DT04 | | | |
| DT05 | | | |
| DT06 | | | |
| DT07 | | | |
| DT08 | | | |

**Acciones inmediatas acordadas:**

1. ____________________________________________________________________
2. ____________________________________________________________________
3. ____________________________________________________________________

Tras la reunión, registrar fecha, fuente y alcance de cada respuesta; actualizar las preguntas Q y las DEC/PROV afectadas, los documentos, el formulario y los experimentos correspondientes. Mantener abiertas las cuestiones no resueltas. La preparación de este documento no cierra F1/F2 ni autoriza la recogida de datos.

## Ampliación temporal posterior — F1.06, 02-11-2026

Para DT02 y R05/R06 usar la [ficha breve](../reuniones_anteriores/F1_06_TUTOR_BRIEF_2026-11-02.md), también en [Notion](https://app.notion.com/p/40c512f7b512817fadace39fcfbf9e4a). La tarea F1.06 completa su propuesta: [informe F1.06](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md), [Notion](https://app.notion.com/p/40c512f7b512814085f2fde17bf2219e). No aprueba ventanas ni instrumentos. Discutir T0 anterior al inicio/recordado, referencia T1 por estado o etapa común, alcance de agrupación, anclajes A/B, precisión y casos dudosos del piloto. Treinta días pre-final solo candidato. Q09/Q15 y PROV-005 abiertas. El documento y PDF del 21-10 y las láminas del 26-10 conservan su fecha/condición histórica.
