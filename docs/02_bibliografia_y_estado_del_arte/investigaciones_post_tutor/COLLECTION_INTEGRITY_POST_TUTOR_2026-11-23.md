# Autorrespuesta bilateral, integridad de recogida y cauce UMA

**Preparado el 23-11-2026. Investigación dirigida posterior al acta; propuestas técnicas para revisión, sin recogida ni implementación.**

Un mismo cuestionario de Google Forms puede ser el instrumento común que cumplimentan A y B en **dos envíos independientes**. Eso permite enlazar después una observación bilateral sin pedir a una persona que responda por la otra. Los códigos, la cuenta Google y las comprobaciones de calidad cumplen funciones diferentes: ninguno acredita por sí solo identidad personal, independencia o veracidad. La propuesta es verificar esas funciones por separado con casos ficticios antes de publicar o reclutar.

El marco sigue siendo [PROJECT_SCOPE](../../01_gestion_y_alcance/PROJECT_SCOPE.md). Se consultaron [actualización posterior al acta](../../08_archivo_historico/cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md), [F1.08](../../03_diseno_metodologico_y_datos/IDENTITY_AND_SPLIT_PROTOCOL.md), [F1.06](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md), [F1.15](../../05_etica_y_privacidad/DATA_MANAGEMENT_PROTOCOL_DRAFT.md), [FORM_DESIGN](../../08_archivo_historico/custodia_y_piloto_previos/FORM_DESIGN.md), [REFERENCES](../REFERENCES.md) y el catálogo bibliográfico. El [acta](https://app.notion.com/p/405512f7b5128167891acd7db4a12746) y las aclaraciones del investigador se incorporan por su registro local; este informe no edita Notion ni certifica la reunión.

## 1. Lo acordado y lo que esta investigación propone

La autorrespuesta de ambos miembros ya está ratificada. R12 pide buscar una solución en un único instrumento; no exige una única sesión con dos perfiles privados visibles. R08 fija una observación por par no ordenado; R10 conserva identidad personal aleatoria estable. R11/R22 requieren gestionar consulta institucional y condiciones de entrega. Estas acciones siguen pendientes de ejecución.

Las aclaraciones del usuario fijan **TIPI de 10 ítems por persona**, selección estadística de ítems con los datos del TFG, **duración mínima de tres meses** y, en relaciones finalizadas, **máximo de doce meses desde la ruptura**. Son decisiones comunicadas, no umbrales óptimos demostrados por esta revisión. La selección de ítems, el modelo de medida de Q y las condiciones técnicas del formulario necesitan desarrollo propio. El contrato sintético histórico no se convierte automáticamente en contrato para datos reales.

La alternativa recomendada para prototipo es un formulario común versionado, con una respuesta individual por persona y relación seleccionada. Las dos respuestas se enlazan en un entorno privado. Es una propuesta de administración compatible con el acuerdo bilateral; todavía no se ha probado en la cuenta ni se ha adoptado configuración definitiva.

## 2. Separar instrumento, envío, persona y relación

| Elemento | Función propuesta | Qué no demuestra |
| --- | --- | --- |
| Instrumento y versión | Mismas preguntas, instrucciones, anclajes y clave para ambos miembros | Equivalencia psicométrica de instrucciones retrospectivas o de una futura reducción |
| Identificador de envío | Localizar una entrega y sus revisiones | Identidad de una persona |
| Token personal estable | Reconocer a una misma persona entre relaciones, retirada y componentes person-disjoint | Que quien posee el token sea su titular |
| Token de relación | Enlazar las dos autorrespuestas del par seleccionado | Consentimiento de la otra persona ni elegibilidad del episodio |
| Etiqueta A/B | Orden administrativo de miembros | Género, papel afectivo, dirección causal o preferencia |

**Flujo propuesto:** información y aceptación individual → autorrespuesta propia → envío privado → control de código/versión/temporalidad → enlace de ambos miembros → elegibilidad bilateral → dataset analítico. Los identificadores y controles quedan fuera de los predictores T0. Un perfil recordado para una relación no se reutiliza automáticamente en otra: su referencia anterior al inicio puede ser distinta.

Para una relación finalizada, no sustituir la respuesta ausente de la expareja por la percepción de quien sí responde. Una observación con un único informante no contiene la satisfacción del otro. No se calcula Q principal si falta cualquiera de las satisfacciones necesarias, aceptación o autorrespuesta válida. No se infiere rechazo o baja calidad de la ausencia.

El enlace privado debe detectar códigos inexistentes, errores tipográficos, reenvíos y pares duplicados. En coherencia con R08, una nueva entrega del mismo par no crea otra observación independiente. La regla para revisiones y episodio seleccionado se documentará antes; nunca se escogerá el envío por mayor Q o menor error predictivo. No se ha decidido aquí cómo resolver cada caso.

## 3. Funciones verificadas de Google Forms y límites

Las páginas oficiales muestran capacidades de producto, no la configuración efectiva de una cuenta del proyecto. Las inferencias de la tercera columna son aplicaciones propias al diseño.

| Función y evidencia oficial | Qué se verificó directamente | Implicación y límite para el TFG |
| --- | --- | --- |
| Acceso y límite de una respuesta [G1] | El límite exige iniciar sesión Google; recoger correo es una opción adicional | Restringe por cuenta. No prueba persona física ni autorrespuesta. Puede impedir usar la misma cuenta para otra relación en ese formulario; resolver esa compatibilidad antes de activarlo |
| Precarga [G1, G6] | Se pueden generar enlaces con respuestas precargadas | Facilita códigos; la documentación no los presenta como firma, campo inmutable o prueba de identidad. Tratar el enlace como información de enlace sensible y comprobar si el código puede cambiarse |
| Ramificación [G5] | Dirige a secciones según respuestas de opción múltiple/desplegable | Sirve para consentimiento o vigente/finalizada. No constituye autorización individual para ver una sección privada de B |
| Validación [G7] | Reglas de número, texto, longitud y expresiones regulares | Controla formato/rango. No acredita que el código exista, no esté reutilizado o pertenezca a quien responde; verificarlo en el registro privado |
| Edición [G6] | La documentación de `getEditResponseUrl()` advierte de edición por quien visite el enlace, sujeta al acceso exigido; recoge el correo del editor si está activado | No compartir enlace de edición entre miembros. Probar su comportamiento real y versionar cambios; el correo posterior puede no ser el del envío original |
| IDs y marcas temporales [G8] | `responseId` identifica respuesta; `createTime` es primer envío y `lastSubmittedTime` último envío | No son ID personal ni inicio/fin de cumplimentación. Su diferencia no permite calcular duración o segundos por ítem |
| Correos, copias y colaboración [G2] | Existen modos de recogida de correo y recibos; colaboradores pueden acceder a la hoja enlazada | Decidir necesidad y permisos. No prometer anonimato ni asumir que no recoger correo elimina tratamiento por el proveedor |
| Resumen visible [G1] | Puede mostrar respuestas completas o gráficos a quienes puedan responder | Excluirlo del flujo propuesto de datos sensibles y comprobar el resultado con un respondiente ficticio |
| Borradores [G4] | Con sesión iniciada pueden guardarse durante treinta días; existe opción del creador para desactivar autoguardado | Revisar dispositivo/cuenta compartida y reanudación. Esos treinta días no son el plazo de conservación del estudio |
| Formulario y hoja [G3] | Son archivos separados; desvincular o borrar uno no elimina automáticamente el otro | Inventariar permisos, exportaciones y copias para acceso, retirada y cierre |

Una única respuesta conjunta con secciones consecutivas añade riesgos de navegación hacia atrás, borradores, recibos y acuerdos sobre satisfacción. No se declara imposible en abstracto; se propone ensayar primero dos envíos independientes porque evita esa exposición directa en el propio registro. No basta ocultar una sección o escribir que la pareja no mire.

No se ha implementado API, Apps Script, autenticación adicional o temporizador. Consultar sus referencias no añade esos componentes al stack. Si se necesitara una verificación adicional, habría que justificar proporcionalidad, carga y tratamiento; no recoger documentos de identidad, IP, biometría o contactos adicionales por defecto. Sin resolverlo, hablar de **autorrespuesta declarada bajo protocolo**, no de identidad verificada o ausencia garantizada de fraude.

## 4. Temporalidad y elegibilidad con los límites tres/doce

La duración mínima, tiempo desde ruptura y referencia de satisfacción T1 son variables diferentes. La ruptura reciente no fija qué periodo debe recordar cada persona al evaluar satisfacción. T0 sigue significando antes del inicio y se obtiene retrospectivamente; un control de calidad no elimina hindsight ni contaminación por el estado actual.

Propuesta de metadatos mínimos para el prototipo, sin fechas exactas innecesarias:

- Estado vigente/finalizada y confirmación de que ambos se refieren al mismo par/episodio seleccionado.
- Duración suficiente para verificar el mínimo de tres meses; en finalizadas, tiempo desde ruptura suficiente para verificar el máximo de doce.
- Referencia T0/T1 usada, precisión del recuerdo, no recuerdo y fecha técnica de envío bajo custodia.
- Señal de discrepancia entre miembros y revisión administrativa; sin mostrar a A los valores privados de B.

Hace falta concretar el cómputo: meses naturales frente a otra convención, inclusión de la frontera, relación entre autodeclaración y aproximación, y tratamiento de incertidumbre cerca de tres/doce. No transformar por iniciativa propia tres meses en noventa días ni doce en 365. Si la precisión declarada no permite clasificar, conservar la incertidumbre para resolverla según regla previa; no inventar fechas o promediar recuerdos para forzar elegibilidad.

Las relaciones vigentes pueden haber comenzado hace mucho tiempo, aunque no exista una ruptura antigua. Comparar retrospectividad requiere considerar ese desfase, no etiquetar automáticamente a todas las vigentes como recientes. No se añaden estos controles como features T0. La investigación de memoria ya documentada en F1.06 y el plan de sesgos conserva sus límites; aquí no se propone una corrección cuantitativa del recuerdo.

## 5. Calidad de datos: evidencia y propuesta prudente

**Meade y Craig (2012)** comparan indicadores de respuestas descuidadas y simulaciones. Distintos indicadores detectan patrones distintos; velocidad y autodeclaración aisladas no bastan, y la eficacia depende de los datos. Se revisaron resumen, métodos focales y discusión/recomendaciones del PDF, especialmente pp. PDF 15–17. No se trasladan sus tasas ni se adopta su recomendación de identificación nominal para este estudio sensible. [P1](https://doi.org/10.1037/a0028085).

**Maniaci y Rogge (2014)** examinan efectos de inatención sobre datos y análisis. Su discusión distingue inatención de deseabilidad social y advierte que algunas combinaciones de índices pueden empeorar los resultados. Lectura focal del texto accesible, especialmente discusión y recomendaciones pp. 80–82, PDF 20–22. Justifica evaluar un procedimiento proporcionado, sin asumir que acumular controles mejora siempre ni importar sus porcentajes. [P2](https://doi.org/10.1016/j.jrp.2013.09.008).

**Wood et al. (2017)** relacionan velocidad y consistencia en inventarios online y advierten de distorsión de asociaciones. Solo se leyó el resumen editorial; no hay nueva auditoría del texto completo. Su resultado sobre un segundo por ítem no se convierte en umbral universal ni en regla aplicable a timestamps de envío de Forms. [P3](https://doi.org/10.1177/1948550617703168).

**Ramsey et al. (2024)** encuentran limitaciones de validez de los instructional manipulation checks en dos muestras y no recomiendan utilizarlos para cribar descuido. Solo se leyó el resumen editorial. Matiza la confianza en una pregunta trampa: no demuestra que toda instrucción breve de atención sea inútil, ni evalúa este formulario. [P4](https://doi.org/10.1177/01466216241284293).

La consecuencia de diseño propuesta es separar **fallo administrativo**, **omisión**, **incertidumbre de recuerdo**, **bandera de calidad** y **exclusión acordada**. Una bandera inicia revisión; no diagnostica mala fe o deshonestidad. La revisión no adopta puntos de corte.

| Caso a registrar | Tratamiento propuesto para definir antes de recoger |
| --- | --- |
| Falta aceptación, autorrespuesta o satisfacción de un miembro | No formar Q principal; resolver conservación/retirada según protocolo |
| Código inexistente, miembro duplicado, reenvío o par repetido | Reconciliación privada y regla de precedencia; no sumar observaciones |
| Duraciones, estado o episodio incompatibles | Registrar discrepancia e incertidumbre; aclarar sin revelar respuesta ajena, si existe cauce autorizado |
| Muchas opciones iguales o perfil extremo | Posible bandera, nunca exclusión automática: respuestas legítimas pueden ser homogéneas |
| Miembros muy distintos o satisfacciones divergentes | Resultado posible del fenómeno; no etiquetarlo como fallo de atención |
| Tiempo aparentemente corto | Solo analizar si existe medida de duración válida; no derivarla del momento de envío |
| Bajo rendimiento de un modelo o Q extremo | No sirve como motivo para borrar el caso |

Con TIPI de diez ítems y dos por dimensión, no extrapolar índices diseñados para escalas extensas o unidimensionales sin comprobar su adecuación. No insertar o eliminar ítems de un instrumento para “limpiar” datos sin versionar y revisar el efecto. Las preguntas de atención, si se considerasen, serían auxiliares con función y carga justificadas; este informe no reproduce ni añade ninguna.

La **selección estadística de ítems acordada** busca construir/reducir medida o mejorar predicción; no equivale a detectar descuido. No usar el resultado Q, residuos o mejora de métricas para elegir a quién excluir. La selección informada por datos debe respetar el plan de evaluación interna y los grupos personales, como desarrolla el informe paralelo de [evaluación y optimización](EVALUATION_OPTIMIZATION_POST_TUTOR_2026-11-23.md). Una versión reducida no hereda automáticamente la validación de la escala original.

Antes del análisis final se propone congelar reglas y registrar razones y denominadores: envíos, personas, pares enlazados, pares elegibles, relaciones analizadas y componentes. Comparar análisis de sensibilidad a banderas solo si es defendible y está especificado. No atribuir a esta revisión una tasa esperada de pérdida ni potencia garantizada. Si se elimina la autorrespuesta de un miembro, no imputar su satisfacción para conservar el par.

## 6. Cauces UMA verificados: evidencia nueva frente al borrador F1.15

La consulta institucional sigue **sin enviar**. Las páginas siguientes son oficiales y se leyeron directamente el 23-11-2026; ofrecen información más específica que el antiguo enlace genérico que devolvía 404.

- **U1, Funcionamiento:** indica solicitud por Gestor de Peticiones, “Evaluación de proyectos” y Subcomité de Investigación Humana, identificando TFG/TFM y tutor con correo; documentación firmada digitalmente, evaluación y posibles subsanaciones antes de informe favorable. No hay solicitud o resolución de este TFG verificada. [Página oficial](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/funcionamiento/).
- **U2, Instrucciones:** exige comprobar competencia y excluye, entre otros, proyectos cuyo reclutamiento haya comenzado, determinados estudios clínicos y recogidas total o parcialmente fuera de España. Debe confirmarse la ruta aplicable al contenido y captación reales antes de reclutar; no se presume que toda medida psicológica sea clínica ni se resuelve aquí la competencia. [Página oficial](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/instrucciones-y-documentacion/instrucciones/).
- **U3, Documentación:** enumera cuestionario de evaluación, consentimiento, hoja informativa y compromiso de confidencialidad/buenas prácticas. Para TFG, el último requiere firma de responsable y estudiante; solicita instrumentos ad hoc y autorizaciones adicionales cuando procedan. Se leyó la lista, **no se revisaron íntegramente sus modelos descargables** ni se cumplimentaron. [Página oficial](https://www.uma.es/subcomite-de-investigacion-humana/info/164366/documentacion/).
- **U4, FAQ:** exige datos justificados, proporcionados y alineados con objetivos; puede requerir mayor explicación para preguntas íntimas. La aplicación a este TFG exige justificar necesidad y medidas, sin añadir raza/origen por el ejemplo de R07 o por una publicación visual. [Página oficial](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/preguntas-frecuentes/).

La página padre “Instrucciones y documentación” devolvió 404; sus subpáginas U2/U3 sí resolvieron. El enlace al Reglamento 2/2026 no pudo recuperarse en esta consulta; no se declara lectura de su articulado. No se fija plazo de resolución a partir del calendario web. El contacto general DPD documentado en F1.15 no se equipara al del comité ni asigna automáticamente responsable, base jurídica, proveedor autorizado o conservación del estudio.

Propuesta para preparar R11/R22: acompañar el borrador de consulta con finalidad, flujo bilateral, instrumentos/versiones e instrucciones retrospectivas, criterios tres/doce, minimización de datos, custodia/retirada, cuenta y destinos propuestos, protocolo visual separado y condiciones de futura entrega anonimizada. Confirmar requisitos con tutor y cauce institucional, sin presentar la autorización científica o el consentimiento individual como aprobación ética. El anteproyecto presentado no es resolución administrativa. No se enviaron mensajes, se abrió expediente ni se inició reclutamiento.

## 7. Ensayos ficticios propuestos para F2 — todos pendientes

| Ensayo | Resultado que debe observarse y documentarse |
| --- | --- |
| Dos miembros, navegadores/cuentas independientes | Cada uno envía solo sus respuestas; el enlace privado forma un par |
| Misma cuenta para una segunda relación permitida por el protocolo | Detectar incompatibilidad con límite de una respuesta sin improvisar otra identidad |
| Cuenta/dispositivo compartido y reanudación | Identificar exposición por borrador, historial o navegación; no certificar independencia si ocurre |
| Código precargado modificado, mal escrito o reenviado | Registrar cómo se detecta y cómo queda pendiente de reconciliar |
| Acceso al enlace de edición ajeno | Comprobar acceso efectivo y evitar divulgación; registrar versión revisada |
| Resumen, recibo y confirmación | Ningún resultado privado del otro miembro visible por esos canales |
| Vigente/finalizada y omisión/negativa | Rutas comprensibles sin forzar respuesta por la expareja |
| Fronteras tres/doce con recuerdo aproximado | Clasificación solo cuando la regla y precisión permitan; incertidumbre explícita |
| Duplicado del mismo par y versión de instrumento distinta | Una observación analítica y estado de revisión según regla previa |
| Falta una satisfacción, autorrespuesta o aceptación | Sin Q bilateral ni imputación T1 |
| Persona repetida entre dos pares | Mismo token y componente para split, sin token como feature |
| Retirada y destinos separados | Localizar Form, Sheet, exportaciones y derivados ficticios; verificar límites del procedimiento |

No se han ejecutado estos ensayos ni creado un formulario real con esta investigación. Un prototipo técnico con datos ficticios no completa piloto con participantes, revisión psicométrica, autorización institucional o recogida.

## 8. Recursos, alcance de lectura y deduplicación

El [JSON asociado](COLLECTION_INTEGRITY_POST_TUTOR_2026-11-23.json) conserva metadatos, aporte, límites, prioridad, tema y alcance real de lectura. Las cuatro referencias empíricas nuevas son candidatas de método/calidad; las fuentes oficiales son recursos de implementación y tramitación, no evidencia psicométrica.

Se comprobó DOI/URL contra el catálogo y REFERENCES y mediante búsqueda literal en documentos existentes, excluyendo los dos archivos de esta entrega. P1–P4 y G5–G8/U1–U4 no aparecían en esas búsquedas al preparar la entrega; se proponen como nuevos recursos, sin insertarlos en Notion o el catálogo. No es deduplicación semántica exhaustiva ni actualización de todos los estados de lectura.

**Recursos Google reutilizados de F1.15:** [G1 publicación/acceso](https://support.google.com/docs/answer/2839588), [G2 respuestas/correos](https://support.google.com/docs/answer/139706), [G3 destino de respuestas](https://support.google.com/docs/answer/2917686), [G4 borradores](https://support.google.com/docs/answer/10952360). **Recursos Google nuevos:** [G5 ramificación](https://support.google.com/docs/answer/141062), [G6 FormResponse](https://developers.google.com/apps-script/reference/forms/form-response), [G7 validación](https://support.google.com/docs/answer/3378864/), [G8 recurso REST](https://developers.google.com/workspace/forms/api/reference/rest/v1/forms.responses). Se revisaron las secciones técnicas pertinentes; no cuenta/formulario del proyecto.

**PDF originales accesibles para lectura focal:** [P1, Meade/Craig](https://ubc-emotionlab.ca/wp-content/uploads/2012/06/Meade-Craig-2012-Careless-Responding-in-Survey-Data.pdf) y [P2, Maniaci/Rogge](https://couples-research.com/wp-content/uploads/2017/06/ManiaciRogge2014.pdf). P3/P4 quedan en lectura de resumen editorial, pendientes de profundización antes de elegir indicadores concretos. No se copiaron ítems ni reprodujeron sus experimentos.
