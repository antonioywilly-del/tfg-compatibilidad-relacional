# Auditoría de metodología, decisiones y ética — 2 de diciembre de 2026

**Resultado:** la dirección metodológica es coherente con el anteproyecto y los acuerdos posteriores. El avance reciente es principalmente documental: aún no acredita instrumento administrable, SEM ordinal implementado, recogida autorizada o datos reales evaluables. Llegar a febrero de 2027 con todo el alcance es un objetivo de planificación condicionado, no una viabilidad demostrada ni una fecha de defensa confirmada.

Esta revisión no adopta decisiones, modifica contratos, incorpora participantes ni cambia tareas de Notion. El horizonte hasta febrero procede de la petición de revisión del 2 de diciembre; las fechas siguientes son propuestas de control del trabajo. No se asignan horas realizadas o remanentes desconocidas.

## 1. Qué rige y qué está realmente cerrado

| Elemento | Evidencia y condición vigente |
| --- | --- |
| Alcance | [PROJECT_SCOPE](../../01_gestion_y_alcance/PROJECT_SCOPE.md): siete objetivos, cuatro entregables, diez fases y 296 horas previstas, fuera de preparación de presentación/defensa. Aproximadamente 250–400 relaciones históricas; no 500–800 casos independientes |
| Unidad e informantes | DEC-006/032–034: ambos autorresponden; una observación por par no ordenado; T0 anterior al inicio recordado; IDs personales estables para reconocer relaciones conectadas |
| Medida y reducción | DEC-035–038: desarrollar SEM para Q, TIPI-SPA10/persona, mantener línea española RAS7 y estudiar reducción empírica. No se ratifican automáticamente estimador, restricciones, copia RAS o subconjunto final |
| Elegibilidad | DEC-039/044/045: duración mínima 3 meses, máximo 12 desde ruptura al responder, 18+ al inicio y al responder, recogida solo España |
| Otras fases | DEC-040/042/043: preservar T0/T1, person-disjoint y plan analítico; diferir concreción visual/ranking/Hopfield/demo; genético como comparador por especificar. Diferir no suprime objetivos |
| Ventana elegida el 1-12 | [Respuesta literal](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/USER_WINDOW_SELECTION_2026-12-01.json): últimos 30 días hasta referencia común en vigentes o ruptura en finalizadas, **seleccionada como propuesta de trabajo**. PROV-005 sigue provisional para el protocolo global |
| F1.18/19/20 | Entregas documentales y comprobaciones ficticias; no congelación formal, validación psicológica o ejecución con participantes |
| Situación institucional | El expediente del 24-11 quedó preparado sin firma/presentación y no apto para enviar. Esa es una instantánea histórica. **El estado real a 2-12 es desconocido sin justificante o actualización del investigador/IP** |

Fuentes de acuerdos: [DECISIONS](../../01_gestion_y_alcance/DECISIONS.md), [consolidación posterior al acta](../cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md) y acta [R01–R23](https://app.notion.com/p/405512f7b5128167891acd7db4a12746), citada a través de su transcripción/consolidación local. No se leyó de nuevo el acta autenticada en esta auditoría ni se infirió fecha real de reunión.

## 2. Dirección metodológica: correcta con límites decisivos

### T0 recordado y transferencia a personas desconocidas

La separación de columnas T0/T1 y el preprocesamiento dentro de train son necesarios. No recuperan el T0 verdadero: ambas respuestas se administrarán después de conocer la evolución de la relación. La satisfacción actual, el desenlace y la historia compartida pueden influir en cómo se recuerda personalidad, apego o preferencias iniciales. Un buen rendimiento seguirá siendo evidencia sobre **perfiles iniciales reconstruidos y satisfacción recordada**, sin demostrar predicción prospectiva de la calidad futura.

Las relaciones observadas también están condicionadas por haberse formado, durar al menos tres meses y contar con dos voluntades de participar. Las parejas potenciales que nunca se formaron carecen de resultado comparable: no son negativos ni relaciones de calidad cero. Person-disjoint evita compartir identidades entre particiones; no corrige esta selección ni prueba traslado a desconocidos. La aplicación puede demostrar un procedimiento experimental, con estos límites expresos.

La bilateralidad evita fabricar la satisfacción de B desde la percepción de A. También selecciona relaciones en las que ambos pueden y quieren colaborar, especialmente restrictivo para exparejas. Incluir finalizadas no elimina supervivencia o selección bilateral. Conservar denominadores de personas/relaciones invitadas cuando sean legítimamente observables, respuestas parciales, pares enlazados, elegibles, compatibles y puntuables; no inventar tasas de captación. El [plan de sesgos](../../07_arquitectura_y_experimentos/BIAS_AND_GENERALIZATION_PLAN.md) ya contiene esta cautela y las revisiones primarias Park, Smyth, Peetz y Luo, con alcance de lectura declarado. No se ha repetido hoy su lectura completa.

### Q compartido y SEM: propuesta defendible, todavía no solución empírica

[F1.18](../exploracion_sem_pls/F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md) distingue correctamente satisfacción individual, componente común y score estimado. El componente común con cargas superiores fijas en 1 y específicos no correlacionados es una reparametrización bajo supuestos; no añade por sí solo evidencia de una esencia compartida. Tampoco equivale necesariamente a satisfacción media, mínimo bilateral, atracción recíproca o calidad relacional exhaustiva.

La propuesta ordinal conserva un marcador y una frontera semántica comunes, media libre y unidades probit para evitar estandarizar cada fold. Es una convención de coordenadas, no garantía de invariancia o identificación global de cualquier extensión. El marcador y su frontera continúan sin fijar hasta verificar RAS. El modelo no obtiene un Q verdadero observado: produce un proxy con incertidumbre y contracción.

WLSMV/probit es una ruta candidata documentada. Faltan backend compatible con restricciones, recuperación ordinal, EAP de casos nuevos, categorías escasas y dependencia por componentes. Las pruebas algebraicas continuas no acreditan esas capacidades. El score modal EBM no es EAP; el FIML continuo no se convierte en FIML ordinal. No se propone cambiar el stack por haber citado lavaan como referencia técnica. Véase [revisión primaria de calibración](../exploracion_sem_pls/estudio_sem_q/MEASUREMENT_CALIBRATION_REVIEW_2026-12-01.md), lectura focal realizada el 1-12.

Si la covarianza común es nula/inadmisible, el score inestable o no hay comparabilidad, no procede forzar parámetros o activar A/H por conveniencia. El encargo SEM puede producir un resultado de inviabilidad. Cualquier alternativa sustantiva necesita decisión explícita del tutor/investigador y trazabilidad.

### Banco e ítems: el bloqueo más concreto está identificado

[F1.19](../../03_diseno_metodologico_y_datos/F1_19_ITEM_SELECTION_PROTOCOL.md) verifica TIPI-SPA v2, clave de dominios y orientación estabilidad/neuroticismo. Quedan etiquetas españolas completas de respuesta e instrucciones retrospectivas por cerrar. El ECR-12 de 2020/orden 2023 es una candidatura identificada, no elección cerrada; ECR-RS general cambia el referente. No debe mezclarse el apego previo con la valoración aprendida de esta pareja durante la relación.

La línea RAS7 española **aún no es una copia administrable/puntuable**. Hay siete slots, no siete ítems con texto/orden/clave/anclajes verificados para la versión elegida. Las diferencias 1–5/1–7 y la inconsistencia de Bretaña2019 no se resuelven copiando inversos 4/7 de otra versión. La acción útil es recuperar y cotejar una copia primaria legítima con su versión, permisos y clave; no seguir ampliando indefinidamente una revisión ya suficiente para detectar el problema. No se contactó a autores en esta auditoría.

La carga candidata 29/persona y 58/díada incluye solo TIPI10+ECR12+RAS7. Faltan preguntas propias, metadatos y consentimiento; no permite afirmar una duración en minutos. La selección empírica no aligera la primera administración: debe conservarse el pool completo para compararla. Reducir TIPI a un ítem por dominio o ECR a menos indicadores produce proxies experimentales, sin heredar propiedades de la escala completa.

### Validación y tamaño: un total objetivo no garantiza calibraciones viables

Es correcto calibrar Q en cada innertrain, mantener el mismo Q_ref para máscaras T0 full/reduced y aplicar parámetros fijos a las respuestas T1 de validación/test. Esas respuestas son necesarias para medir el resultado; no deben reajustar el calibrador ni introducir T0 en Q. La rama reducida no puede recibir derivados calculados desde preguntas que supuestamente se han retirado.

El tamaño relevante incluye relaciones completas, componentes, tamaño de cada innertrain, soporte por estado y frecuencias ordinales. No basta alcanzar 250–400 registros brutos. Una componente grande puede impedir una CV informativa aunque el número de filas sea alto. La inferencia tampoco queda resuelta por construir una fila ancha A/B. Es correcto mantener K, repeticiones, tolerancias y reglas de incertidumbre pendientes de viabilidad; no fijar mínimos universales por parámetro.

La eliminación propuesta de hasta 226 máscaras por desarrollo externo, multiplicada por folds y refits, exige medir coste antes de expandirla. Compartir un calibrador Q por fold evita repetirlo por máscara. La reducción T1 debe evaluarse como desarrollo de medida, no buscando el target con menor MAE propio. Un test reservado no puede convertirse en una nueva fuente de decisiones al fallar el modelo previsto.

## 3. Ventana T1 y elegibilidad: coherencia y trabajo restante

[F1.20](../../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md) respeta la selección del usuario sin convertirla en aprobación institucional o acuerdo científico final. Los 30 días no están validados como óptimos por Zygar-Hoffmann y Schönbrodt ni validan una adaptación retrospectiva RAS. El estudio primario compara experiencias momentáneas, retrospectivas y globales; no justifica automáticamente exparejas o recuerdo anual. La [revisión de alternativas](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/T1_WINDOW_OPTIONS_2026-12-01.md) conserva el alcance real de las fuentes.

Son coherentes las propuestas R0 común **antes de cualquier T1**, ventanas de días completos, separación entre ancla y fecha de cada respuesta, filtros 3/12 independientes y fechas aproximadas sin día ficticio. Debe probarse en F2 que R0 no quede en el futuro respecto de quien responde y que ambos reciban exactamente la misma tarjeta antes de valorar. Los rangos que cruzan el límite quedan en revisión; el evento compartido puede servir de referencia sin falsa precisión de calendario, pero no demuestra memoria exacta.

Vigentes describen una etapa reciente condicionada a continuar; finalizadas, una etapa terminal condicionada a ruptura. **Igual longitud no implica mismo estimando**. Hay que distinguir estado al anclar y al responder; si la relación termina entre respuestas, no desplazar retrospectivamente una ventana. Las reglas de reconciliación, episodios, repetición y discrepancias administrativas siguen por formalizar antes de casos reales. No exigir concordancia en satisfacción.

Las categorías de revisión/no recuerdo deben tener destino operativo y privacidad definidos. La regla analítica candidata de 14/14 respuestas T1 válidas puede convivir con omisión voluntaria: no autoriza a forzar respuestas para conseguir inclusión. Las pérdidas se describen con sus motivos y posibles sesgos.

## 4. Ética y privacidad: verificación oficial del 2-12

Se consultaron directamente hoy estas páginas públicas; no se accedió a expediente, cuenta institucional o resolución:

- [Normas generales UMA](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/normas-generales/), cuerpo operativo: tutor como IP de TFG y firmas digitales; expediente completo; para estudios sujetos a evaluación, aprobación previa y ausencia de autorización retrospectiva; cambios posteriores deben comunicarse antes de aplicarse. Esto no confirma competencia o aprobación de este caso.
- [Instrucciones UMA](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/instrucciones-y-documentacion/instrucciones/), apartados de competencia: excluyen reclutamiento iniciado y recogida fuera de España, además de supuestos clínicos. La etiqueta «no clínico» no reemplaza revisar el contenido real del cuestionario.
- [Funcionamiento UMA](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/funcionamiento/), procedimiento y agenda: Gestor, documentos completos y firmados, posibles subsanaciones. Evaluación del 15 al final de mes e informes del 1 al 15, con ajustes festivos/Navidad. No es un plazo de resolución individual garantizado; urgencia justificada tampoco lo garantiza.

No se ha vuelto a revisar íntegramente el Reglamento ni sus modelos PDF hoy. Los roles del controlador, la cláusula, las páginas y los hashes proceden de la [auditoría oficial 24-11](../expediente_uma_2026_11/UMA_OFFICIAL_REQUIREMENTS_2026-11-24.md) y de sus originales conservados. No se emite asesoramiento jurídico ni se confirma el estado de un trámite autenticado.

La [preparación ética](../expediente_uma_2026_11/UMA_APPLICATION_PREPARATION_2026-11-24.md) conserva PDF/ZIP del 24-11 como instantánea y añade suplementos F1.18/19/20. Antes de presentar o aplicar una versión debe cotejarse qué instrucciones, banco, faltantes, finalidad y riesgos figuran realmente en los documentos revisados. Si ya hubo presentación o dictamen, corresponde contrastar la versión exacta y el cauce de actualización; no asumir aprobación de los suplementos por estar enlazados.

Pendientes materiales del protocolo: cuenta/plan y proveedor, accesos operativos, custodia y copias, conservación por conjunto, acreditación individual del consentimiento, retirada/supresión y efecto sobre la díada, canales de captación, carga real y gestión de malestar/incidencias. Seudonimizar no anonimiza ni elimina riesgo de reidentificación por grafo/fechas/perfiles. Firmas/identificadores de consentimiento se separan de ML. Nada de participantes o fotografías en Git/Notion; no trasladarlos a asistencia documental no prevista.

Un código enlaza registros y una cuenta controla acceso, sin garantizar identidad o independencia de respuesta. El prototipo debe comprobar sesiones compartidas, navegación, borradores, resumen/recibos y enlaces de edición; no prometer privacidad por configuración nominal. El piloto con personas también pertenece al procedimiento por aclarar/autorizar; los ensayos ficticios sí pueden avanzar como ingeniería.

El consentimiento tabular no cubre automáticamente fotos, valoraciones visuales, recomendaciones reales ni uso futuro. Preparar su protocolo después mantiene OBJ-05/06/07; no autoriza eliminarlos o realizarlos bajo otro consentimiento por urgencia de calendario.

## 5. Camino crítico y prioridades, sin nuevas decisiones adoptadas

| Prioridad / salida | Acción concreta | Evidencia suficiente para pasar |
| --- | --- | --- |
| P0, estado institucional actual | Obtener del investigador/IP justificante o estado real, versión enviada si existe y condiciones/requerimientos | Registro fechado verificable; no deducirlo de la preparación histórica |
| P0, banco administrable | Resolver copia RAS y anclajes; decidir candidatura de apego; cerrar etiquetas, omisiones, permisos y adaptación temporal | Banco versionado completo, sin placeholders de administración, revisado por IP |
| P0, método estimable | Probar backend ordinal y scorer fijo fuera de muestra; recuperación en tamaños train plausibles y dependencia | Evidencia reproducible de capacidad, fallos/coste e incertidumbre; decisión sobre viabilidad y contingencias |
| P0, flujo privado y expediente coherente | Prototipo ficticio bilateral con tarjeta previa, fechas individuales y revisión; integrar banco/protocolo en documentación y cuenta/custodia | QA de visibilidad/enlace/importación y documentos exactos listos para revisión/firma/trámite aplicable |
| P1, piloto y captación | Comprobar comprensión/carga, plan y reglas de parada dentro del cauce autorizado | Versión revisada, condiciones cumplidas y registro de cambios; sin pronóstico ficticio de captación |
| P1, viabilidad real | Contar díadas completas, personas/componentes, categorías y estados antes de congelar evaluación | Población evaluable, splits y presupuesto defendibles; si falla, decisión explícita con tutor |
| P2, comparaciones acotadas | Baselines/RAW-PAIR/reducción con Q común; complementarios según protocolos y etiquetas pertinentes | Misma población/objetivo entre brazos, controles de fuga y resultados negativos conservados |

No es necesario resolver todas las arquitecturas finales para pedir orientación institucional. Sí hay que describir con precisión lo que se pretende administrar, los riesgos y los datos. Mantener esta distinción evita que investigación adicional de redes bloquee el cierre del formulario.

## 6. Calendario prudente hacia febrero de 2027

**Conflicto administrativo detectado:** el [calendario oficial ETSII 2026–27](https://www.uma.es/etsi-informatica/info/162386/calendario-tfg-2026-27/), consultado directamente el 2-12, sitúa solicitud y memoria del segundo llamamiento el **8–19 de febrero**, informe del tutor hasta el **23 de febrero** y defensa el **8–18 de marzo**. Exige anteproyecto autorizado, intervalo mínimo de tres meses y jornadas obligatorias; la siguiente jornada publicada es el 2 de marzo y solo debe realizarse una vez. No consta aquí el cumplimiento individual ni una excepción. «Presentación en febrero» necesita aclarar entrega/defensa/convocatoria. No se asigna al usuario una defensa en marzo por inferencia.

Es una propuesta de hitos, no compromiso de recogida/defensa ni reserva de convocatorias. La memoria y el registro de métodos se redactan desde diciembre en paralelo. La ventana pública de depósito/defensa se ha identificado; faltan confirmar convocatoria/situación individual, disponibilidad semanal, horas consumidas, estado institucional y vías de acceso a participantes.

| Tramo propuesto | Trabajo que puede avanzar | Puerta y consecuencia |
| --- | --- | --- |
| 2–8 diciembre | Revisar con IP los pendientes P0; copia/versión y adaptación; situación institucional; decisión acotada sobre método/viabilidad; ingeniería ficticia | Si la copia o el método siguen sin ruta verificable, tratarlo como bloqueo y elevar alternativa explícita; no ampliar lectura sin salida concreta |
| 9–15 diciembre | Cotejar expediente completo/versiones, privacidad/consentimiento, prototipo ficticio e importador; comprobar capacidad ordinal y plan de simulación | Presentar/actualizar solo cuando proceda y con versiones/firma; no asumir respuesta antes de Navidad |
| 16 diciembre–10 enero | Trabajo técnico y memoria; atender requerimientos. Piloto/reclutamiento únicamente si procede y se cumplen las condiciones institucionales y del protocolo | La disponibilidad de parejas y la colaboración de exparejas son desconocidas. Si no se puede empezar, febrero acumula riesgo; no inventar tasas o suplir con respuestas por terceros |
| 11–24 enero | Si ya existen datos lícitos/evaluables, cerrar depuración predefinida, viabilidad por componentes y receta; ejecutar comparaciones tabulares y complementarios acotados con protocolos/etiquetas disponibles | Si N/componentes/categorías no sostienen el plan, registrar límites y solicitar decisión de alcance/calendario; no romper person-disjoint o redefinir Q mirando test |
| 25–31 enero | Cerrar resultados, demo experimental, memoria, anexos y reproducibilidad para revisión del tutor | **31 de enero es un objetivo interno propuesto**, no fecha administrativa; solo viable si las puertas anteriores se cumplen. No llamar evaluación de recomendación a ordenar por los propios scores |
| 1–7 febrero | Margen propuesto para correcciones, revisión de anonimización/destinatarios y comprobación de requisitos de entrega | Mantener margen antes de la ventana publicada; no consumirlo por defecto como una semana extra de captación |
| Febrero, según convocatoria individual confirmada | Solicitud/entrega e informe conforme al calendario aplicable; preparar exposición y comprobar requisitos pendientes | La programación pública diferencia entrega y defensa; no se ha confirmado fecha individual, excepción o cumplimiento de jornadas/anteproyecto |

**Tres escenarios de gestión:** (1) banco/método/cauce resueltos pronto y captación viable: febrero puede ser un horizonte de trabajo, todavía sin garantía; (2) resolución o recogida retrasadas hasta avanzado enero: riesgo alto para todo el alcance, requiere revisión temprana del plan con el tutor; (3) muestra o SEM insuficientes: documentar el resultado y acordar qué evaluación es defendible. Ninguno autoriza por sí solo reducir la muestra, sustituir datos reales por sintéticos, omitir objetivos o cambiar el target.

Las 296 horas pertenecen al presupuesto original, no a las horas restantes desde hoy. La dirección SEM, selección, nuevas pruebas y trámite aumentan exigencias respecto de la infraestructura legado; sin registro real no puede cuantificarse el desvío. Medir coste de la ruta crítica, limitar variantes y acordar prioridades es más útil que repartir de nuevo 296 horas como si no se hubiera trabajado. Preparación y defensa necesitan su propio tiempo fuera de esa suma.

## 7. Dictamen y alcance de esta revisión

**Sin error material detectado en la compatibilidad conceptual F1.18/F1.19/F1.20.** Sí hay bloqueos operativos y riesgos de viabilidad que impiden declarar F1/F2 congeladas o prometer el resultado completo para febrero. Los contadores de tareas completadas son gestión documental, no porcentaje científico.

Se leyeron los documentos locales señalados, DEC-032–045, elección literal del 1-12, plan de viabilidad SEM, roadmap y borradores/requisitos éticos. El PDF firmado no se modificó ni se releyó visualmente en esta auditoría; sus compromisos se contrastaron mediante PROJECT_SCOPE. Las pruebas y sus PASS se citan como evidencia registrada, sin volver a ejecutar código de ingeniería. Solo se producen este informe y su JSON, con hipótesis, incertidumbres y fuentes diferenciadas; no se modifica Notion, catálogo, protocolo activo o expediente.
