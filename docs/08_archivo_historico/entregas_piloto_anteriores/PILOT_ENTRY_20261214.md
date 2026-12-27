# Entrega 1. Entrada y circuito

**Actualización del 15 de diciembre de 2026.** La [entrega 2](PILOT_CONTEXT_20261214.md) sustituye el final provisional en las dos ramas válidas de S04 por S05. El recuento y las pruebas de esta página corresponden a la primera entrega. El seguimiento actual está en [F2](https://app.notion.com/p/3ea512f7b51281b796eded2b2b747f59).

14 de diciembre de 2026. Revisión manual de S00–S04. [Editor institucional](https://docs.google.com/forms/d/1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0/edit) y [seguimiento en Notion](https://app.notion.com/p/434512f7b51281cca06edc650f47faab). DEC-058 actualiza el diseño del 12 y la situación observada el 13 de diciembre. El 14 se encontró publicado con acceso mediante enlace. Se pausó la recepción con autorización del investigador. Conservarla desactivada durante la revisión.

## Qué revisar en la vista previa

> Responde a solas y por separado de tu pareja o expareja. No comentéis las preguntas ni acordéis las respuestas. Si recordáis algo de forma distinta, escribe lo que tú recuerdas.

La instrucción orienta la conducta. No demuestra que dos personas hayan contestado de forma independiente. La declaración de autorrespuesta de S17 queda para su entrega. La vista previa se revisa sin enviar datos y únicamente con ejemplos ficticios.

| Paso | Decisión individual | Si puede continuar | Si no puede continuar |
| --- | --- | --- | --- |
| S00 | Participación voluntaria | Ver la casilla de S01 | Salida sin pedir código |
| S01 | Consentimiento de tratamiento | Casilla obligatoria y versión original | Volver o cerrar |
| S02 | 18 años o más hoy | Edad al inicio | Salida |
| S02 | 18 años o más al inicio | Territorio | Salida |
| S02 | Responde desde España | Referencia | Salida |
| S03 | Identifica la etapa, tiene su código y es la primera vez que contesta sobre ella | Introducir el código individual | Consulta por dudas, reenvíos o correcciones |
| S03–S04 | Código e inicio declarados por la persona. Duración mínima de tres meses | Estado de la relación | Salida si no cumple. Consulta si duda |
| S04 | Vigente o finalizada | Si sigue vigente, fin de la entrega. Si terminó, preguntar la ruptura | Consulta si el episodio es incierto |
| S04-F | Fecha final y máximo de doce meses desde la ruptura hasta hoy | Fin de la entrega | Salida si supera el límite. Consulta si duda |

La salida pide cerrar la pestaña sin pulsar Enviar. Un botón de envío de Forms puede guardar incluso una negativa. Evitar cualquier promesa de borrado automático. No abrir la recogida con este borrador.

## Participaciones sucesivas sin correo

[Esquema de custodia y generación de códigos](../../04_formulario_y_custodia/CUSTODIA_CODIGOS.md). DEC-060 concreta una propuesta para probar la opción B con datos ficticios. Solo la invitación de tres grupos corresponde a S03.

DEC-059 recoge la opción B elegida el 14 de diciembre. El registro de participación no pide un correo electrónico. La persona conserva su código personal durante el estudio y lo presenta únicamente al servicio de custodia por el canal privado que se acuerde. No lo facilita a su pareja ni lo introduce en Google Forms.

| Momento | Persona participante | Custodia separada |
| --- | --- | --- |
| Primera participación | Guarda su código personal y usa en S03 la invitación para esa relación | Asigna un person_id estable y vincula la invitación con la persona y la relación |
| Otra relación | Presenta su código personal en privado y recibe otra invitación | Recupera el mismo person_id y vincula la nueva invitación con el otro relationship_id |
| Pérdida o posible duplicado | Solicita revisión por el canal acordado | Deja el caso pendiente sin deducir la identidad por fechas, perfil o declaraciones de la pareja |

El código personal permanente y el identificador interno cumplen funciones distintas. Como medida de diseño se propone que el formato del código personal sea incompatible con el de S03 para evitar introducirlo por error. Mantener fuera del dataset la correspondencia y el código personal. La posesión de un código no prueba por sí sola la identidad. Quedan por concretar emisión, recuperación, verificación de solicitudes y retirada. No se garantiza detectar un segundo registro si se pierde u omite el código.

## De cada envío a una relación

La [plantilla vacía](../../archive/outputs/recogida_20261214/Dataset_recogida.xlsx) conserva las 134 entradas de la hoja Variables de `MANUAL/Dataset/Variables_dtype.xlsx` con SHA-256 `0a69ee89a5e397be88d1354735f49939cf915cbb4437d8d427da0bd289370fbb`. Se cotejaron las parejas de tabla y nombre, los dominios y las cabeceras. No cambia el original, la plantilla H/M anterior ni el importador histórico.

| Tabla | Campos | Granularidad y función |
| --- | ---: | --- |
| control_respuesta | 8 | Un envío identificado. Separar la aceptación original de su vigencia posterior |
| t0_persona | 78 | Persona y relación, 69 respuestas previas y siete puntuaciones reservadas |
| t1_persona | 11 | Misma clave, siete indicadores, satisfacción y validez |
| relaciones | 9 | Una fila por relación, después de revisar los dos informes |
| derivados_par | 28 | Una clave y 27 derivados posteriores de T0 |

La hoja Entrada enlaza controles auxiliares por `response_id`. La hoja Controles explica cómo usarlos. Las pestañas para datos tienen una sola cabecera. Los desplegables de dominios cerrados cubren las filas 2–1001 cuando la lista cabe en Excel. Los vacíos representan ausencias, no ceros. Se conserva el inventario completo sin ejecutar las fórmulas científicas. El catálogo del día 12 es histórico. En particular las dos distancias son ahora tramos 0–5, falta fijar sus etiquetas. La unidad de zona, los tipos de inicio_precision y fin_precision y el límite 12 del dominio de Jaccard frente a los 13 intereses requieren revisión.

1. El equipo conserva por separado un registro restringido con código de invitación, person_id estable, relationship_id, estado de emisión y vigencia. Si una persona participa en otra relación, recibe otro código y conserva su person_id. Nunca reutilizar un código retirado. No inferir H/M por orden de llegada ni por el código.
2. La propuesta de formato usa doce símbolos aleatorios en tres grupos de cuatro. El [prototipo](../../archive/tools/check_pilot_entry.py) usa secrets, excluye 0, 1, I y O y comprueba la unicidad en el registro suministrado. La emisión y reserva deben ser atómicas en custodia. Ningún código deriva de nombres, cumpleaños o teléfonos. El formato solo comprueba sintaxis. Resolver exclusivamente mediante el registro autorizado y vigente, sin enviar a la otra persona información sobre su participación.
3. Verificar evidencia de consentimiento con el [adaptador existente](../../archive/src/tfg/data/forms_consent.py). Si falta, no resolver identidades. Separar retiradas. El identificador de Forms distingue envíos, una marca de tiempo por sí sola no. Eliminar el código de la copia de trabajo al resolverlo. No trasladar participantes, códigos reales, fotografías ni ficheros rellenados a Git o Notion.
4. Mantener el día, mes o año que se recuerde como texto. Comparar rangos sin inventar días. Una incompatibilidad, una fecha imposible, un límite ambiguo o dos episodios posibles requieren revisión. Revisar también el par repetido aunque cambien el código de relación o el orden de los miembros. No promediar fechas ni elegir automáticamente el último envío.
5. Según [DEC-067](../../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md), las fechas se declaran por separado. El mínimo de tres meses se comprueba hasta la respuesta de cada persona en relaciones vigentes y hasta la ruptura en las finalizadas. En estas últimas rige también un máximo de doce meses desde la ruptura hasta cada respuesta. Una discrepancia de episodio requiere revisión.
6. Dos entradas concordantes permiten revisar el par. No acreditan respuesta propia, validez de RAS, Q ni inclusión analítica. Los roles deben confirmarse por separado. Conservar el identificador estable para particiones sin personas compartidas. Excluir identificadores, fechas, controles y T1 de los predictores T0.

## Comprobaciones reproducibles

El editor guardó 12 pantallas y 12 preguntas en S00–S04. Se comprobaron casilla y obligatoriedad, saltos y formatos. En la [vista previa](https://docs.google.com/forms/d/1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0/preview) se ensayaron la negativa, los tres filtros, el reenvío, formatos incorrectos, fechas parciales, NR, la duración mínima, las ramas vigente y finalizada, la recencia y las dudas. La regla de texto comprueba formato, no calendario ni coherencia entre campos. NR debe acompañarse de la opción de duda. La revisión local detecta la fecha desconocida aunque se elija otra opción.

El panel indicó cero respuestas tras las pruebas. Mostró «Vincular con Hojas de cálculo» y «Desvincular formulario» desactivado. No se alteró el destino. La conexión histórica del 13 de diciembre requiere verificación antes de cualquier envío.

Desde la raíz, ejecutar `python -m unittest discover -s tests -p test_pilot_entry.py`. Los [casos ficticios](../../archive/tests/test_pilot_entry.py) comprueban códigos desconocidos, reenvíos, persona repetida en otra relación, par repetido, retirada, límites y discrepancias. El prototipo recibe datos normalizados, booleanos reales y día civil verificado. No lee respuestas, almacena identidades ni se conecta a Forms. Falta integrar los identificadores de preguntas y envíos, ensayar la hoja vinculada y acordar el tratamiento de incidencias antes de recoger datos.

