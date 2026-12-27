# F1.20 — Ventana T1, fechas y filtros de 3/12 meses

**17-12-2026. DEC-065.** [Entrega 6](../../04_formulario_y_custodia/PILOT_S15_S16_20261217.md). La pantalla 22 pregunta si se identifica y recuerda el periodo. Para una relación vigente remite a la tarjeta del equipo y para una finalizada, a la ruptura declarada. Generar y distribuir fechas comunes de forma privada y verificar la concordancia en la importación siguen pendientes.

**14-12-2026. [DEC-058 y S04](../entregas_piloto_anteriores/PILOT_ENTRY_20261214.md).** Por decisión del investigador, se recogen las fechas por separado y se contrastan después. No se exige una ficha temporal previa en la entrada. Antes de administrar T1 habrá que resolver la referencia común de ambos y confirmar la elegibilidad en ella. Se mantiene la propuesta temporal y su historial.

**1 de diciembre de 2026 · Especificación documental y verificación con casos ficticios.** Marco: [anteproyecto presentado](../../01_gestion_y_alcance/PROJECT_SCOPE.md), [F1.06](TEMPORAL_PROTOCOL_PROPOSAL.md), [F1.18](../../06_modelos_y_variable_objetivo/F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md) y [F1.19](../../03_diseno_metodologico_y_datos/F1_19_ITEM_SELECTION_PROTOCOL.md). Se concretan reglas y textos para revisión/implementación, sin publicar Forms ni recoger personas.

## 1. Qué queda seleccionado y qué se propone

El investigador ha elegido explícitamente esta opción en la conversación: **«Últimos 30 días de relación: hasta una fecha común si sigue vigente, o hasta la ruptura si terminó (recomendado como propuesta)»**. [Registro de procedencia](USER_WINDOW_SELECTION_2026-12-01.json).

Se registra como **opción de trabajo seleccionada**, precisión de PROV-005. La respuesta no es una resolución del tutor ni congela por sí sola copia RAS, adaptación temporal, extremos del intervalo, tratamiento de episodios, viabilidad psicométrica o autorización. No se vuelve a preguntar qué ventana se prefiere.

| Elemento | Procedencia/estado |
| --- | --- |
| Ambos responden por sí mismos; una observación por par | Dirección confirmada; DEC-006/033 |
| T0 anterior al inicio recordado | DEC-032; sigue siendo retrospectivo |
| Duración mínima3 meses y ruptura como máximo12 meses | Confirmados por el investigador; DEC-039 |
| T1: últimos30 días con anclaje por estado | Opción de trabajo elegida por el investigador,1-12 |
| Meses naturales, extremos, preregistroR0 y reglas de incertidumbre | Desarrollo operativo propuesto en esta entrega |
| Copia/clave RAS, adaptación y comparabilidad; Q y privacidad | Pendientes de ratificación/implementación/validación |

**Resultado medido:** satisfacción de cada miembro durante un periodo reciente o final de la relación. No es satisfacción a una edad fija de la relación, promedio de toda su historia o satisfacción actual con una expareja. La variable final Q seguirá el modelo de medida que se ratifique en F1.18.

## 2. Fechas y ventana común

![Esquema de referencias temporales](TEMPORAL_REFERENCE_DIAGRAM_2026-12-01.png)

- **I:** inicio del mismo episodio de relación identificado por ambos.
- **E:** fecha/evento de ruptura de ese episodio, cuando terminó.
- **R0:** fecha de referencia común para una relación vigente; se registra antes de que cualquiera conteste T1 y se muestra a ambos.
- **r_A,r_B:** fechas reales de respuesta individual; no se sustituyen por R0.
- **W=[a,b):** ventana de30 días completos, incluye a y excluye b.

Para vigentes, **W=[R0−30 días,R0)**; para finalizadas, **W=[E−30 días,E)**. La tarjeta mostrará la primera fecha incluida y la última incluida, b−1 día. Se excluye el día ancla para no presentar un día en curso o una ruptura ocurrida durante ese día como30 días completos. Es una convención de recogida propuesta, no una propiedad de RAS.

R0 no será la fecha final de envío que A todavía desconoce al contestar. Se propone una **ficha temporal previa** que emita una referencia estable, con identificador de versión y confirmación de comprensión individual. F2.01 debe demostrar cómo proporcionar esa misma tarjeta en Google Forms sin revelar respuestas. No se afirma que Forms lo automatice ya.

Si la relación termina después de R0 y antes de responder B, no se mueve la ventana a la ruptura ni se mezclan respuestas referidas a periodos distintos. Se conserva el ancla original y se marca cambio de estado para revisión; la regla de recontacto, repetición o disposición analítica se fijará antes de recoger. No se inventa una tolerancia de7/14/30 días entre respuestas: el desfase se registra y su límite, si se adopta, se justificará en el piloto/protocolo.

## 3. Cómo contar los3 meses y los12 meses

Se propone **sumar meses naturales directamente desde la fecha original**, preservando el día si existe y usando el último día del mes de destino si no existe. No convertir3 meses en90 días o12 en365, ni sumar un mes repetidamente.

### Duración mínima, límite incluido

Para vigentes: `R0 ≥ add_months(I,3)`.
Para finalizadas: `E ≥ add_months(I,3)`.

La relación debe cubrir toda la ventana T1 dentro del episodio. La comprobación de30 días es independiente, aunque el mínimo de3 meses la hará normalmente posible. No extender el periodo antes de I.

### Máximo desde la ruptura, límite incluido

Para una relación finalizada, **cada miembro** debe cumplir:
`E ≤ r_s ≤ add_months(E,12)`, para `s=A,B`.

Que A responda dentro del plazo no habilita a B a responder después. R0/preregistro no congela el reloj de elegibilidad. Se requiere también cronología coherente y ambos adultos18+ al inicio y al responder, según la declaración ya acordada; no se incorpora fecha de nacimiento para aplicar estos filtros.

| Ejemplo ficticio | Resultado de la convención propuesta |
| --- | --- |
| I=31-01-2026 | add_months(I,3)=30-04-2026;29-04 no alcanza mínimo,30-04 sí |
| E=29-02-2024 | Límite12 meses=28-02-2025;01-03 queda fuera |
| E=01-12-2025; r_A=30-11-2026,r_B=01-12-2026 | Ambos dentro, incluido el aniversario |
| Mismo E; B responde02-12-2026 | B fuera; sin observación bilateral principal válida |
| Vigente,R0=01-12-2026 | Ventana01-11 a30-11, ambos incluidos;01-12 excluido |

No aplicar por inversión `E ≥ add_months(r,−12)` como sustituto universal: los ajustes de fin de mes no son invertibles. El [verificador](../../tools/verify_f1_20_temporal_rules.py) prueba límites, bisiestos y fechas de cada miembro; no valida recuerdos o el cuestionario.

## 4. Fechas aproximadas sin precisión inventada

Se conserva la precisión declarada: día exacto, mes/año, intervalo razonable o no recuerdo. Un mes se representa como rango desde su primer hasta último día; **no se transforma en día15**, y un rango no se reduce a su punto medio. Las respuestas A/B se conservan separadas.

Para cada informe con `I∈[I_l,I_u]`, `E∈[E_l,E_u]`:

- Duración finalizada seguramente suficiente si `E_l ≥ add_months(I_u,3)`; seguramente insuficiente si `E_u < add_months(I_l,3)`; en otro caso, revisión.
- Para vigente, usar R0 exacto frente a los límites de I.
- Recencia seguramente dentro para una respuesta r si r ya es posterior a toda E plausible y `r ≤ add_months(E_l,12)`. Si r supera incluso `add_months(E_u,12)`, seguramente fuera. Si cruza el límite o hay cronología incierta, revisión.
- Los filtros se comprueban para ambos informes y fechas individuales; un rango favorable de A no sustituye al de B.

Un día de ruptura desconocido **no impide necesariamente reconocer la misma ruptura**. Si ambos identifican el mismo episodio/evento y los30 días anteriores, y los filtros se cumplen para todas las fechas plausibles, se propone admitir una **referencia relativa al evento** `W(e)=[e−30,e)`, manteniendo e como evento con fecha incierta. Los rangos posibles de inicio/final se guardan, no se elige una ventana numérica falsa. La compatibilidad aquí es administrativa/de referencia confirmada por ambos; no prueba que sus recuerdos sean correctos.

Si ambos aportan fechas exactas contradictorias, no se declara una fecha verdadera mediante media, unión o intersección. Se pregunta por la definición factual del evento sin pedir igualar satisfacciones. Si no puede aclararse, queda revisión y sin Q principal. Tampoco basta que dos intervalos se solapen: falta comprobar que refieren a la misma ruptura y periodo.

Esta política evita exigir un día ficticio para participar, pero no garantiza ausencia de sesgo. Describir exactitud, dudas y selección de casos; una sensibilidad con fechas exactas tiene otra composición muestral y no se presenta como validación del resto.

## 5. Disposición de incidencias y reconciliaciones

Separar tres resultados: **elegibilidad temporal**, **compatibilidad de referencia A/B** y **disponibilidad de satisfacción/Q**. Cumplir3/12 no crea automáticamente un target.

| Caso | Disposición propuesta |
| --- | --- |
| Ambos filtros y ventana común confirmados; satisfacción válida | Temporalmente evaluable; Q solo con instrumento/modelo/omisiones aprobados |
| Un filtro incumplido con certeza, misma referencia no controvertida | No elegible para el análisis principal; conservar motivo/denominador según consentimiento |
| Fecha aproximada cruza un límite | Revisar; no recortar rango para entrar |
| Un miembro no recuerda el periodo o no responde T1 | Sin Q bilateral; no proxy, cero o media disponible |
| SatisfacciónA muy alta y B baja sobre el mismo periodo | Desacuerdo válido; conservar ambas, no corregir o excluir por discrepancia |
| A/B identifican episodios, estado o rupturas diferentes | Revisar referencia; sin combinación automática |
| Relación termina entre preregistro y segunda respuesta | Conservar ancla/versiones y marcar cambio; no mover una respuesta a otro periodo |
| Pausa sin ruptura según ambos | Verificar continuidad conforme a la definición antes de aplicar filtros |
| Ruptura y reconciliación, o varios episodios | Retener para revisión hasta fijar episodio elegible; no sumar duraciones ni crear otra fila por el mismo par |
| Duplicados o nuevas respuestas del mismo par | Versionar/historial y regla de precedencia; no escoger la respuesta con Q mayor |

La revisión tiene un resultado operativo: documentar referencia compatible, no elegible con motivo, o **no evaluable pendiente de resolución**, sin calcular Q mientras exista conflicto. No es permiso para que un investigador adjudique qué miembro tiene razón.

La propuesta conservadora para reconciliaciones evita adoptar sin evidencia el primer episodio, último o suma de todos. Elegir uno cambia T0, duración y referenciaT1; requiere una regla acordada antes de importación. La restricción de un par/una observación se mantiene. F1.20 especifica cómo detener una inclusión ambigua, sin declarar científicamente cerrada la definición de episodio.

## 6. Metadatos mínimos y separación de T0

| Grupo | Datos necesarios | Uso |
| --- | --- | --- |
| Identificación técnica privada | Tokens de persona/par/episodio y referencia/versiones | Vincular autorrespuestas sin nombres en datasetML |
| Anclajes factuales | I/E por informante con precisión/rangos; R0; evento compartido confirmado | Filtros, referencia y conflictos |
| Recogida | r_A/r_B y zona del reloj del estudio documentada | Plazos, cronología y desfase |
| Ventana | Tipo, duración30, ancla, [inicio,fin), o expresión/rangos relativos a evento | Impedir mezcla de periodos |
| Control individual | Confirmación de mismo episodio/ventana y recuerdo/no recuerdo | Compatibilidad y denominadores, sin consenso de satisfacción |
| Disposición | Elegibilidad, compatibilidad, motivo/revisión, versión de resolución | Trazabilidad de inclusión; no borrar silenciosamente |

Fechas completas y códigos permanecen privados; **no se guardan en Git o Notion**. El [diccionario](TEMPORAL_METADATA_SPEC_2026-12-01.json) contiene solo definiciones y ejemplos ficticios. Edad mínima se autodeclara en los dos momentos; no pedir DNI, dirección o nacimiento para esta tarea.

La respuesta técnica puede registrar un instanteUTC y derivar una fecha de estudio coherente en Europe/Madrid; la convención y su presentación se probarán en F2. No interpretar un día de muestra local como prueba de zona horaria o cronología real.

Estado, fechas, duración observada, ruptura, desfases, ventana y disposición son **metadatos T1/de selección**, excluidos de X. Sirven para evaluar temporalidad y sesgos; no se cuelan como predictores porque ya existan en el formulario. La edadT0 y otros atributos previos tienen su linaje propio, distinto de estos controles.

## 7. Textos preparados para Google Forms

El [anexo listo para revisión](FORM_TEXT_AND_CASES_2026-12-01.md) incluye preguntas y bifurcaciones. La secuencia propuesta es:

1. Consentimiento individual e identificación técnica privada.
2. Ficha temporal previa: estado/episodio y precisión de fechas, comprobación3/12 y emisión de referencia.
3. Mostrar a ambos la misma tarjeta antes de T1; cada uno confirma de forma privada que reconoce episodio y periodo.
4. Respuestas T0 y T1 personales, sin acceso a respuestas de la pareja.
5. Conservar fechas reales de cada envío y validar elegibilidad/compatibilidad antes del cálculo de Q.

**Tarjeta para vigente, ejemplo ficticio:** «Responde sobre cómo te sentiste en esta relación entre el1 y el30 de noviembre de2026, ambos incluidos. La referencia se fijó el1 de diciembre. Aunque respondas otro día, utiliza este periodo. No describas cómo se sintió la otra persona».

**Para finalizada:** «Piensa en los30 días completos inmediatamente anteriores a la ruptura de esta relación que acabas de identificar. No respondas sobre cómo te sientes hoy hacia tu expareja. Si no recuerdas ese periodo, indícalo; no deduzcas la respuesta a partir del final».

**Para precisión:** «Si no recuerdas el día exacto, no lo inventes. Puedes indicar mes/año o un intervalo. No recordar una fecha exacta y no recordar tu satisfacción son cuestiones distintas».

Estos son textos propios de contexto, **no una copia/traducción de ítems RAS**. Insertar una ventana puede alterar su tarea global; conservar versión de instrucciones y comprobar comprensión/compatibilidad con la copia autorizada. El anexo no publica un formulario ni acredita privacidad de una sesión compartida: el prototipo F2.01 deberá verificar navegación, guardado, enlaces y visibilidad.

## 8. Razón científica, límites y evaluación

La ventana elegida facilita especificar un tramo de igual longitud por estado y mantiene el estudio histórico. Un horizonte fijo al tercer mes acercaría la etapa nominal, pero obligaría a reconstruir meses posiblemente remotos en vigentes largas; valorar toda la relación mezcla duraciones y episodios. El [anexo de alternativas](T1_WINDOW_OPTIONS_2026-12-01.md) conserva esas consecuencias sin reabrir la elección del investigador.

**Mismos30 días no significa mismo estimando:** vigentes aportan etapa reciente condicionada a seguir juntos; finalizadas aportan etapa terminal condicionada a ruptura. Longitud, etapa, desenlace y desfase son variables distintas. No se agrupan como equivalentes por compartir instrucción o por buen ajuste SEM. Describir por estado, precisión y desfase; estudiar invariancia/comparabilidad solo con soporte y procedimiento F1.18, ajustado en train. Si no puede sostenerse un Q común, revisar el estimando/población con el tutor; no decidir por menor MAE.

Zygar-Hoffmann y Schönbrodt comparan medición momentánea, retrospectiva y global en estudios de2/4 semanas. Aporta cautelas sobre qué se recuerda y el papel de la evaluación concurrente; **no valida RAS de30 días, exparejas, recuerdo anual o la cifra12 meses**. [Artículo primario2020](https://doi.org/10.1525/collabra.278), [copia institucional](https://epub.ub.uni-muenchen.de/88578/). Los límites12/3 proceden del usuario, no de esa investigación.

El máximo12 meses se refiere a ruptura→respuesta. El inicio de T1 puede quedar30 días antes, y T0 mucho más atrás. Un filtro temporal no elimina recall bias, sesgo de participación bilateral o supervivencia. Tampoco un piloto de comprensión valida equivalencia psicométrica.

No elegir ventana, precisión admitida o tolerancias tras ver los errores predictivos. Una sensibilidad con otra ventana exige respuestas realmente recogidas para ella, no renombrar columnas. Mantener person-disjoint, selección/calibración dentro de train y originales/versiones privados.

## 9. Verificación, criterios y siguiente paso

Se ejecuta el [verificador temporal](../../tools/verify_f1_20_temporal_rules.py) con casos ficticios: meses naturales/bisiestos, límites incluidos, respuestas A/B separadas, fechas inciertas, ventana por evento, estados discordantes y reconciliaciones. [Resultado y casos](../../archive/temporal_30d_replaced/TEMPORAL_ENGINEERING_CHECK_2026-12-01.json). Comprueba la lógica propuesta; no entrevistas, recuerdos, instrumentos o aceptación institucional.

| CriterioF1.20 | Evidencia |
| --- | --- |
|3/12 separados deT1, cómputo/metadatos | Secciones1–4 y6; especificación estructurada y registro de elección |
| Casos actuales/finalizadas/límites/reconciliación/desacuerdo | Secciones3–5; tabla/anexo y verificador |
| Textos/coherencia/versionado; filtro no valida recuerdo | Secciones7–8; anexoForms, protocolo y límites explícitos |

La entrega completa los tres criterios **documentales**. El [protocolo estructurado](TEMPORAL_PROTOCOL_SPEC_2026-12-01.json) conserva `execution_ready=false`. Se requiere ratificar las reglas operativas y su encaje en RAS/Q/episodio; no se cierra el target o el cauceUMA por redactar este informe.

Siguiente trabajo que puede prepararse con casos ficticios: **F2.01, autorrespuesta bilateral privada y tarjeta temporal**. En paralelo, revisar con el tutor copia/ancla RAS, adaptación de instrucciones, episodios y comparabilidad de estados. F2.03 migrará el contrato real y validará el flujo tras esos cierres; el código/sintéticosv0.1 y los PDF éticos24-11 permanecen históricos. Se conservan las diez fases y296 horas, sin imputar horas realizadas.

