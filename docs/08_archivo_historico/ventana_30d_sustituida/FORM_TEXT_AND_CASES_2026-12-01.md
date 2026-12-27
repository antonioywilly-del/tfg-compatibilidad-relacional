# F1.20 — Textos de formulario y casos temporales

01-12-2026. **Borrador para revisar; no publicado ni aplicado a personas.** Desarrolla textos propios y rutas documentales. No cambia Google Forms, contrato v0.1, decisiones o Notion.

## Acuerdos y propuesta que deben distinguirse

Ya ratificado: ambos miembros autorresponden; T0 se refiere a antes del inicio, reconstruido por recuerdo; duración mínima tres meses; en finalizadas, ruptura hace un máximo de doce meses al responder; 18+ al inicio y al responder; recogida exclusivamente en España. Fuentes: [DECISIONS](../../01_gestion_y_alcance/DECISIONS.md), DEC-006/032/039/044/045.

**Propuesta de trabajo seleccionada por el usuario el01-12-2026:** treinta días completos para ambos estados, con ancla R0 común previa en vigentes y E común en finalizadas. Esa selección orienta este borrador; no implica congelación formal del protocolo ni acuerdo atribuido al tutor. Las ventanas son [R0−30 días, R0) y [E−30 días, E): excluyen el día del ancla e incluyen los treinta anteriores. No equivalen a mes natural ni a valoración global de la relación. Tener igual longitud no prueba comparabilidad entre estados, igualdad de sesgo de recuerdo o validación RAS.

Es una alternativa a la familia histórica actual/pre-ruptura de [F1.06](TEMPORAL_PROTOCOL_PROPOSAL.md); no se presenta como acuerdo del tutor. La [copia RAS de F1.19](../../03_diseno_metodologico_y_datos/seleccion_items/ATTACHMENT_SATISFACTION_POOL_2026-11-25.md) sigue pendiente de texto íntegro, anclajes y clave. Cambiar su referente temporal sería adaptación propia: ninguna frase de este documento certifica equivalencia psicométrica.

## Ficha previa y tarjeta común

R0 significa **fecha de preregistro temporal común fijada antes de que cualquiera responda T1**. No es la fecha final de envío de A o B. La ficha debe generar o permitir verificar la tarjeta de referencia y mostrarla a ambos antes del bloque T1; el flujo de F2 y las capacidades efectivas de Forms están por comprobar. No se presupone que Forms cree esa tarjeta o sincronice participantes sin implementación.

Para relaciones finalizadas, E es la fecha de final de la relación de referencia, cuya concordancia debe revisar el flujo. Para vigentes, comprobar duración en R0; para finalizadas, en E. El máximo de doce meses desde E se comprueba **en cada respuesta real C_A y C_B**, aunque T1 permanezca anclado a E.

La cuenta por meses de calendario, con borde inclusivo y ajuste al último día cuando no exista el mismo día del mes de destino, es una **operacionalización propuesta** de tres y doce meses, no otro acuerdo científico. No convertir automáticamente tres meses en90días o doce meses en365días. La zona de calendario del estudio queda por fijar: España incluye varias zonas horarias; guardar la evidencia temporal privada con su zona y mostrar fechas inequívocas en la tarjeta.

Si la relación termina entre R0 y la respuesta de B, no mover la ventana de A al periodo pre-ruptura: clasificar revisar/cambio de estado, conservar tarjeta y versiones. No se inventa exclusión automática ni máximo de días entre respuestas. El retraso A/B se registra para analizar límites de recuerdo y viabilidad.

## Textos propios, listos para revisión

Los corchetes son campos que deben resolverse antes de publicación. Para una ruptura de fecha incierta, usar la tarjeta relativa al evento si se cumplen sus condiciones; no mostrar fechas inventadas. Ningún texto sustituye la hoja UMA ni una autorización específica de tratamiento. La información, la participación y la autorización de datos se distinguen, conforme a la [orientación de AEPD](https://www.aepd.es/preguntas-frecuentes/2-tus-obligaciones-como-responsable-del-tratamiento/6-el-deber-de-informacion/FAQ-0248-sobre-si-el-usuario-tiene-que-dar-consentimiento-a-clausula-de-privacidad). No se promete anonimato de origen, ausencia de transferencias o borrado instantáneo.

### INFO_STUDY — Entrada

> Este cuestionario estudia características anteriores al inicio de una relación y la satisfacción posterior. Cada miembro responde por sí mismo y por separado. Participar no ofrece un diagnóstico ni una predicción personal sobre vuestra relación. Antes de continuar, lee la hoja de información del estudio y las condiciones de participación y tratamiento de datos que se muestran aquí.

Implementación/ruta: Mostrar hoja/versiones/contacto aprobados antes de cualquier respuesta sustantiva.

### INFO_ELIGIBILITY — Entrada

> El estudio se limita a participantes que respondan desde España, que tuvieran 18 años o más al inicio de la relación y que tengan 18 años o más al responder. La relación debe haber durado al menos tres meses. Si terminó, no deben haber pasado más de doce meses desde la ruptura cuando responda cada miembro.

Implementación/ruta: Confirmaciones separadas por persona; no pedir fecha de nacimiento por defecto.

### CONS_INFO — Información y participación

> Confirmo que he podido leer la hoja de información de esta versión del estudio y que conozco el canal indicado para plantear dudas.

Implementación/ruta: No es autorización genérica de tratamiento; hoja/contacto/versionado deben estar disponibles.

### CONS_PARTICIPATION — Información y participación

> Acepto participar voluntariamente y responder por mí, sin rellenar las respuestas de la otra persona ni acordar con ella mis valoraciones. Comprendo que puedo dejar de responder y utilizar el canal indicado para solicitar la retirada de mi participación, según las condiciones explicadas en la hoja de información.

Implementación/ruta: Opciones: Acepto participar / No acepto participar. Negativa→salida sin bloque sustantivo.

### CONS_DATA — Protección de datos

**Texto jurídico pendiente:** copiar e integrar la autorización específica del modelo UMA revisado; no inventarla aquí.

Implementación/ruta: Incorporar autorización concreta de tratamiento del modelo UMA revisado por responsables institucionales, diferenciada de información y participación. No sustituir por 'acepto privacidad'. Este documento no fija nueva base jurídica.

### META_PAIR — Ficha temporal previa

> Utiliza únicamente el código de relación que te haya facilitado el estudio. No escribas el nombre, correo, teléfono o fecha de nacimiento de la otra persona en este campo. Indica si ya has respondido sobre esta misma relación o si se trata de una corrección.

Implementación/ruta: Códigos personales distintos y código de par; emisión/enlace privados por verificar. No invitación automática.

### META_HISTORY — Ficha temporal previa

> ¿Habéis tenido una separación y una reconciliación, o hay más de un periodo que podrías considerar parte de esta relación? Puedes indicar que no lo recuerdas o que prefieres no responder. No describas motivos íntimos ni experiencias de la otra persona.

Implementación/ruta: Si sí o incierto→revisar definición de referencia; no crear nuevo episodio por defecto.

### META_DATES — Ficha temporal previa

> Indica el inicio de la relación que vas a valorar y, si terminó, cuándo finalizó. Señala si recuerdas la fecha exacta, solo el mes y año, un intervalo aproximado o si no la recuerdas. No adivines un día para completar el campo.

Implementación/ruta: Campos privados con precisión explícita; no exigir día exacto cuando no se recuerda.

### CARD_CURRENT — Tarjeta común antes de T1

> Para esta respuesta, la relación se considera vigente en la fecha de referencia [R0]. Valora el periodo desde [INICIO_30] hasta [FIN_30], ambos incluidos: son los treinta días completos anteriores a [R0]. La fecha [R0] no forma parte del periodo. Esta misma tarjeta se utiliza para ambos miembros.

Implementación/ruta: Propuesta: [INICIO_30]=R0−30d; [FIN_30]=R0−1d. R0 se fija en ficha previa, antes de TODO T1.

### CARD_ENDED — Tarjeta común antes de T1

> Para esta respuesta, la relación finalizó en la fecha de referencia [E]. Valora el periodo desde [INICIO_30] hasta [FIN_30], ambos incluidos: son los treinta días completos anteriores a [E]. El día [E] no forma parte del periodo. Esta misma tarjeta se utiliza para ambos miembros.

Implementación/ruta: Propuesta: [INICIO_30]=E−30d; [FIN_30]=E−1d. E debe ser referencia común revisada.

### CARD_VERIFY — Tarjeta común antes de T1

> ¿Esta tarjeta corresponde a la relación y al periodo que puedes valorar? Si hay un error en la referencia o no puedes recordar ese periodo, indícalo antes de continuar. No cambies las fechas por tu cuenta ni consultes las valoraciones de la otra persona. No recordar el día exacto de una ruptura es distinto de no recordar los treinta días anteriores.

Implementación/ruta: Sí / Hay un error o discrepancia / No puedo valorar este periodo / Prefiero no continuar. Rutas de revisión/salida.

### T0_INSTRUCTION — T0 recordado

> Piensa en cómo eras, cómo vivías y qué buscabas antes de comenzar la relación identificada en tu ficha. No respondas sobre los primeros meses juntos ni sobre cambios que ocurrieron durante la relación. Responde por ti, sin deducir tus respuestas a partir de cómo fue o terminó. Si no recuerdas algo, indícalo; no elijas una respuesta neutra para sustituir el recuerdo.

Implementación/ruta: Instrucción propia propuesta; acompañar cada instrumento de copia/encuadre autorizados.

### T1_INSTRUCTION — Satisfacción T1

> Responde sobre tu propia satisfacción en el periodo mostrado en la tarjeta. No respondas por la otra persona ni intentéis llegar a una valoración común. Si una pregunta no puede responderse según ese periodo, indícalo con la opción prevista; no traslades la respuesta a otro momento de la relación.

Implementación/ruta: Adaptación temporal propuesta, no copia validada RAS. Texto/ítems/anclajes definitivos pendientes.

### STATUS_CHANGE — Incidencia

> Si la relación terminó o cambió de estado desde que recibiste la tarjeta, indícalo. Conserva la tarjeta recibida y no sustituyas automáticamente su periodo por el anterior a la ruptura. El equipo revisará si las dos respuestas pueden referirse a una misma observación.

Implementación/ruta: Cambio→revisar; no nueva ventana ni exclusión automática.

### OUTSIDE_SCOPE — Salida

> Con la información indicada, esta respuesta no puede incorporarse al análisis principal tal como está planteado. No necesitas completar las preguntas restantes. El tratamiento de la información ya facilitada se realizará conforme a la hoja de información.

Implementación/ruta: No revela respuestas o elegibilidad del otro miembro ni promete borrado instantáneo.

### REVIEW_EXIT — Revisión

> Hay un dato de referencia que necesita revisión antes de continuar. No es necesario que cambies tus valoraciones ni que pidas a la otra persona que las cambie. Utiliza el canal del estudio indicado en la hoja de información si deseas aclararlo.

Implementación/ruta: Sin contactos automáticos con pareja/expareja; no continuar T1 con tarjeta incompatible.

### CARD_ENDED_EVENT — Tarjeta común antes de T1: ruptura sin día exacto

> La referencia es la ruptura de esta relación que has identificado, aunque no recuerdes su día exacto. Valora tu satisfacción durante los treinta días completos anteriores a esa ruptura; no incluyas el día en que terminó. No necesitas inventar una fecha. Confirma por separado si recuerdas esa misma ruptura y puedes valorar ese periodo, o si no recuerdas el periodo.

Implementación/ruta: Propuesta de ancla relativa al evento: solo si ambos confirman misma referencia y30díasprevios y los intervalos cumplen robustamente3/12meses. Conservar rangos; no crear fecha ficticia.

## Precisión de fechas, minimización y revisión

No se pide nombre de la pareja, documentación de identidad, cumpleaños completo, dirección o motivos de ruptura para enlazar respuestas. La confirmación de España se refiere al territorio de recogida, no a nacionalidad; no justifica capturar IP/geolocalización por defecto. Los códigos personales y de relación son opacos y se gestionan separadamente. A/B solo son posiciones administrativas.

La [minimización y transparencia del RGPD](https://www.boe.es/buscar/doc.php?id=DOUE-L-2016-80807) se concretan aquí como propuesta: pedir la precisión temporal mínima que permita comprobar criterios y mostrar una referencia común, sin obligar a inventar días. Una fecha aproximada se conserva como intervalo y precisión, sin rellenarla con día1, día15 o punto medio. Si todas las fechas posibles cumplen elegibilidad, todavía debe verificarse el referente de medida. Cuando ambos confirman la misma ruptura y pueden valorar sus treinta días previos, puede usarse, como propuesta, un ancla relativa al evento [E−30,E) con E desconocida dentro del intervalo: no exige convertir el recuerdo en un día exacto. Conservar privadamente precisión, confirmación de evento común y rangos de inicio/fin de ventana. «No recuerdo el día exacto, pero sí la ruptura y los treinta días anteriores» no equivale a «no recuerdo ese periodo». Si se cruza un límite de elegibilidad o no hay evento/periodo compartido interpretable, revisar sin Q.

Para revisar, comparar los datos de referencia de cada miembro sin publicar una respuesta al otro. Una discrepancia puede indicar fechas aproximadas, distinta idea de inicio, relación/episodio diferente o error. No resolverla escogiendo automáticamente la más antigua, reciente o favorable; tampoco con la satisfacción o el error de predicción. Si no se logra una referencia interpretable, queda sin evaluar para el análisis principal según resolución registrada.

La futura respuesta privada puede contener límites de intervalo, precisión, anclas, fechas de administración, versión de tarjeta, estado/cambio, resultado de revisión y evidencia mínima de consentimiento. **No se guardan valores reales de fechas exactas, códigos, intervalos o incidencias individuales en Git o Notion.** Los ejemplos de esta entrega son ficticios y simbólicos. La exportación analítica utilizará solo variables derivadas autorizadas y minimizadas; la correspondencia permanece separada. No se inventan retención o destrucción de registros: lo determina el protocolo institucional.

## Reconciliación, duplicados y una observación por par

Una reconciliación no crea automáticamente un episodio nuevo. Si hubo separaciones/reconciliaciones, revisar qué relación se recuerda y qué continuidad se pretende medir; no sumar duraciones ni reiniciar el reloj por comodidad. La regla de episodio y su relación con el límite de doce meses requieren cierre.

El conjunto analítico mantiene **una observación por par**. Detectar códigos repetidos, reenvíos y correcciones sin decidir por satisfacción. Una corrección versionada no es una segunda relación. Si la misma persona aporta otra relación con otra persona, conservar su identidad privada para componentes/splits; no confundir par único con persona única.

## Clasificación y tabla de casos

- **Incluir:** cumple las comprobaciones temporales/bilaterales de este caso bajo la propuesta; no acredita aprobación ética, Q lista ni inclusión científica definitiva.
- **No evaluable:** incumplimiento confirmado del ámbito o falta de bilateralidad/resultado autorizado; no construir Q. No determina automáticamente borrado o conservación.
- **Revisar:** falta información, conflicto o regla pendiente. No incluir provisionalmente en el análisis ni exportar al legado mientras se resuelve.

| Caso | Situación sintética | Clasificación | Motivo/ruta |
|---|---|---|---|
| C01 | Vigente; referencia común, duración ≥3 meses en R0, ambos adultos y España, dos consentimientos y dos T1 válidos | Incluir | Solo elegibilidad temporal/bilateral; requiere restantes puertas institucionales y de medida. |
| C02 | Finalizada; duración ≥3 meses en E, ruptura ≤12 meses al responder A y B, referencia común | Incluir | Conservar E y ventanas; no afirmar equivalencia psicológica con vigentes. |
| C03 | Duración exactamente tres meses de calendario en el ancla | Incluir | Borde inclusivo, condicionado a ratificar la regla de meses de calendario. |
| C04 | Duración un día inferior a tres meses según fechas ciertas | No evaluable | No redondear a tres ni sustituir por90días. |
| C05 | Finalizada; A y B responden exactamente en su límite de doce meses | Incluir | Borde inclusivo por persona; no fija ventana T1 por sí solo. |
| C06 | Finalizada; A está dentro de doce meses y B responde después del límite | No evaluable | Se exige el límite al responder cada miembro; R0 o fecha de A no lo prorrogan. |
| C07 | Ambos están fuera de doce meses desde E | No evaluable | No reducir artificialmente el desfase ni cambiar E. |
| C08 | Un miembro tenía menos de18al inicio aunque hoy sea adulto | No evaluable | DEC-044 exige mayoría de edad en ambos momentos. |
| C09 | Un miembro no cumple territorio de recogida España | No evaluable | No inferir ciudadanía; no registrar dirección/IP para demostrarlo por defecto. |
| C10 | Falta consentimiento o autorrespuesta de uno de los miembros | No evaluable | No construir Q bilateral ni pedir al otro que responda por él. |
| C11 | Un miembro solicita retirada tras completar la díada | Revisar | Suspender elegibilidad de derivados para revisión institucional; no decidir automáticamente destino jurídico de la respuesta del otro. |
| C12 | Misma relación: A y B comunican fechas de inicio diferentes que cambian el cumplimiento de3meses | Revisar | Aclarar referencia por separado, sin elegir la fecha que permita incluir. |
| C13 | A y B comunican dos rupturas diferentes o el estado no coincide | Revisar | No elegir por satisfacción ni imponer fecha común; no puntuar hasta resolver referencia. |
| C14 | E aproximada por intervalo; todas sus fechas cumplen3/12meses; ambos confirman misma ruptura y pueden valorar sus30díasprevios | Incluir | Propuesta de ancla relativa al evento, sin fecha exacta inventada; conservar precisión y rangos de ventana. |
| C15 | Intervalo posible cruza el límite de3meses o12meses | Revisar | No imputar punto medio ni clasificar como cumple por el valor más favorable. |
| C16 | Todas las fechas posibles incumplen uno de los límites | No evaluable | La incertidumbre no convierte un incumplimiento seguro en elegible. |
| C17 | No recuerda inicio o ruptura y no puede acotar intervalo pertinente | Revisar | No convertir ausencia en fecha estimada; puede terminar no evaluable sin presionar. |
| C18 | Ventana30días empieza antes de S o no cabe completamente en la relación | Revisar | Comprobar fechas/episodio e implementación; no acortar ventana automáticamente. |
| C19 | Separación y reconciliación declaradas; mismo par | Revisar | No tratar reconciliación como episodio nuevo ni añadir segunda observación por defecto. |
| C20 | Par ya registrado con otra respuesta o supuesto episodio | Revisar | Una observación analítica por par; resolver duplicado/corrección/episodio antes de cualquier exportación. |
| C21 | Mismo código personal en A y B, o enlace de par no verificable | Revisar | No son dos autorrespuestas independientes; revisar identidad con minimización. |
| C22 | A y B contestan satisfacción muy distinta dentro del mismo periodo confirmado | Incluir | La discrepancia es un resultado, no un error de fechas ni motivo para forzar consenso. |
| C23 | Un miembro usa hoy y otro últimos30días por error de tarjeta | Revisar | No fusionar como T1común; preservar versiones y resolver sin corregir score retroactivamente. |
| C24 | Ruptura entre R0 y respuesta de B | Revisar | No mover T1retroactivamente ni excluir automáticamente; conservar tarjeta/estado/fechas originales. |
| C25 | Diferente día de respuesta A/B, misma tarjeta comprendida y ambos cumplen elegibilidad | Incluir | No se inventa máximo de latencia; registrar desfase y mantener ventana común. |
| C26 | Al responder más tarde, una persona declara que no puede recordar con claridad el periodo común | Revisar | Revisar capacidad de valorar el periodo; el desfase por sí solo no activa un umbral de días inventado. |
| C27 | Falta recuerdo en un ítem T0, pero referencia y T1son válidos | Incluir | Elegibilidad temporal no obliga a completar X; aplicar después reglas de omisión del instrumento y método. |
| C28 | Falta satisfacción válida de uno de los miembros tras reglas de omisión | No evaluable | No fabricar Q por imputación de satisfacción del otro ni un neutral. |
| C29 | Ventana común de30días parece clara, pero RAScopia/anclajes/adaptación no congelados | Revisar | Documento no equivale a formulario listo ni importación real. |
| C30 | Cambio de R0propuesto después de que A haya visto o contestado T1 | Revisar | No mover ancla para acomodar a B; nueva versión requiere decisión y gestión explícita. |
| C31 | Datos ciertos imposibles: inicio posterior a ruptura, ruptura futura o marca de fecha incompatible | Revisar | Corregir evidencia o declarar no evaluable; no arreglar silenciosamente. |
| C32 | Solo cambia la posición administrativa A↔B | Incluir | Elegibilidad/ventana no deben depender de posición, género ni orden de satisfacción. |
| C33 | Falta consentimiento de tratamiento exigible en el flujo institucional aunque acepte participar | No evaluable | Información y participación no sustituyen autorización concreta cuando corresponda. |
| C34 | Expareja no quiere participar y la otra persona propone rellenar sus respuestas | No evaluable | No coacción ni contacto automático; no vía principal de informante único. |
| C35 | E aproximada y criterios robustos, pero un miembro no recuerda los30díasprevios o no confirma la misma ruptura | Revisar | Recordar el evento no implica poder valorar el periodo; no completar por el otro ni fabricar día exacto. |

No se elige una ventana por menor MAE ni se fuerza consenso sobre satisfacción. Fechas compatibles permiten medir el mismo referente; una diferencia real entre valoraciones individuales es evidencia que debe preservarse.

## Antes de publicar o importar

Congelar formalmente la propuesta T1 elegida por el usuario y sus detalles de meses/zona/ancla relativa y episodios; resolver copia RAS/instrucciones/omisiones y Q; completar hoja/consentimiento y circuito institucional; probar preregistro, tarjeta y ramificación con casos ficticios; resolver revisión, duplicados y cambios de estado; versionar formulario e importador. Esta tabla **no exporta registros al contrato v0.1** ni declara la recogida lista.

Los textos no son instrucciones para contactar parejas o exparejas. No se ha invitado, reclutado, pilotado ni enviado ningún formulario. El [JSON](FORM_TEXT_AND_CASES_2026-12-01.json) conserva IDs, rutas, pendientes y los35casos.

