# F1.20 — Revisión de reglas de calendario y referencias temporales

**1-12-2026. Especificación y comprobación de ingeniería aisladas; sin activar filtros de recogida.** Se mantiene el [anteproyecto](../../01_gestion_y_alcance/PROJECT_SCOPE.md). El investigador confirmó duración mínima de **tres meses** y, para finalizadas, hasta **doce meses desde ruptura**. Durante esta tarea eligió como dirección de trabajo los **últimos30días de relación**, hasta una fecha común en vigentes o hasta la ruptura en finalizadas. Esa elección no equivale a ratificación del tutor, copia RAS adaptada validada, piloto realizado o equivalencia demostrada entre estados.

La aritmética de meses, extremos diarios, R0 preemitido y tratamiento de incertidumbre siguientes son **propuestas operativas versionadas**. El [JSON de reglas](CALENDAR_RULE_REVIEW_2026-12-01.json), [verificador](../../../tools/verify_f1_20_temporal_rules.py) y evidencia (`TEMPORAL_ENGINEERING_CHECK_2026-12-01.json`, *histórico en Git `4753e25`*) distinguen lo confirmado de lo propuesto. No se modifican esquema, generador, importador, formulario o modelos activos.

## 1. Cinco referencias distintas

| Símbolo | Significado y uso propuesto |
|---|---|
| I | Inicio del episodio elegido, no automáticamente primera cita, convivencia o matrimonio |
| E | Final/ruptura de ese episodio; no último contacto ni fecha de envío |
| R0 | Fecha común controlada de referencia para una relación vigente; ambos la conocen antes de responder T1 |
| rA / rB | Fechas civiles efectivas de administración de cada miembro, obtenidas de marcas temporales bajo una zona documentada |
| T0 / T1 | T0 anterior a I, reconstruido; T1 periodo de resultado acordado. Ninguno se vuelve prospectivo por cumplir un filtro |

**R0 no es la fecha del último envío**, aún desconocida para quien responde primero. Tampoco se mueve a la fecha más favorable después de observar respuestas. La tarjeta de referencia y su versión deberán emitirse antes de T1 y mostrarse a ambos; el flujo de F2 todavía no existe. No exigir respuestas simultáneas ni suponer que un único formulario ya proporciona esta garantía.

Propuesta para elegibilidad: duración de vigentes evaluada en R0; duración de finalizadas en E. El máximo desde ruptura se comprueba por separado en rA y rB. La suficiencia temporal para el periodo objetivo y el tiempo de administración son criterios diferentes.

## 2. Meses por aniversario: suma directa y extremo inclusivo

Se propone `A_n(d)`: añadir n meses al año/mes de la fecha de origen, conservando el número de día cuando existe y usando el último día del mes de destino cuando no existe. **Calcular directamente desde la fecha de origen**, no iterando sumas de un mes.

Ejemplos: 31-01-2025+3=30-04-2025; 30-11-2023+3=29-02-2024; 29-02-2024+12=28-02-2025. En cambio, tres sumas sucesivas desde31enero darían28abril tras el recorte de febrero. No usar90días/365días: esas duraciones no representan siempre tres/doce meses de calendario.

Para fechas exactas, las reglas propuestas son:

- **Vigente:** `R0 ≥ A_3(I)`, con R0 válido y no posterior a rA/rB.
- **Finalizada:** `E ≥ A_3(I)` y `E ≤ rA ≤ A_12(E)` y `E ≤ rB ≤ A_12(E)`.
- Los límites de tres y doce son **inclusivos por día civil**. El día anterior al mínimo no cumple; el posterior al máximo no cumple. No convertir estas reglas en una afirmación de precisión de horas del recuerdo.

La comparación se ancla en I o E. **No invertirla mediante resta de meses de la fecha de respuesta:** 28-02-2023+12=28-02-2024; responder29-02-2024 rebasa el límite. Restar12meses a29-02-2024 devuelve28-02-2023 y aceptaría erróneamente ese caso. La suma con ajuste de día no es una operación invertible.

Estas convenciones deben ratificarse y figurar en instrucciones/importación antes de datos reales; no se atribuyen al anteproyecto o al usuario por haber confirmado los números3/12.

## 3. Periodo T1 de30días y ancla común

Operacionalización propuesta de la dirección elegida:

- Vigentes: `[R0−30días, R0)`.
- Finalizadas: `[E−30días, E)`.

Son intervalos semiabiertos de **30días completos**: incluyen el primer día y excluyen R0/E. Es una convención propuesta, no una lectura de «hasta» que ya haya ratificado el tutor. Treinta días no es «mes natural» ni «últimos tres meses». Debe comprobarse que el periodo cabe en el episodio; no extenderlo antes de I ni rellenar un periodo ausente con satisfacción cero.

Si E se recuerda aproximadamente, puede mantenerse **la expresión relativa al mismo evento** `[E−30,E)`, sin inventar un día. Registrar por miembro los rangos posibles de inicio y final. Esos rangos describen incertidumbre de los extremos de una ventana que siempre dura30días; **no constituyen una ventana más larga desde el primer extremo al último**.

No se excluye por no recordar un día exacto cuando: cada estimación supera robustamente3/12, se confirma el mismo episodio/ruptura y cada miembro reconoce los30días anteriores a ese evento. Si no se identifica ese periodo, falta evento común o las referencias son incompatibles, se revisa. La confirmación del evento y la comprensión son declaraciones a contrastar, no una validación de la memoria.

Un cambio de estado entre R0 y la respuesta posterior se conserva como incidencia: **REVIEW**, sin mover R0 a E ni recalcular silenciosamente el target. Vigentes y finalizadas pueden tener diferente selección y desfase; compartir30días no demuestra comparabilidad psicométrica ni permite agrupar sus Q sin análisis.

## 4. Fechas aproximadas: intervalos, sin puntos medios

Representar una fecha como `[d_lo,d_hi]`: día exacto tiene extremos iguales; mes declarado abarca primero/último día reales; año, su intervalo; también pueden declararse extremos explícitos. Preservar precisión y origen. Si no recuerda o el formato es inválido, revisión, sin inventar fecha media.

Con cronología coherente para todo el intervalo, las pruebas conservadoras son:

| Corte | PASS: todas las fechas posibles cumplen | FAIL: todas incumplen | En otro caso |
|---|---|---|---|
| Mínimo3meses, extremo H=R0 o E | `H_lo ≥ A_3(I_hi)` | `H_hi < A_3(I_lo)` | REVIEW |
| Máximo12desde E en r_m | `r_m_hi ≤ A_12(E_lo)` | `r_m_lo > A_12(E_hi)` | REVIEW |

Antes se comprueba orden de inicio/extremo/respuesta. Una cronología imposible o no garantizada por los intervalos se revisa como incidencia; no se interpreta como mala fe, baja satisfacción o prueba de recuerdo falso. El verificador compara además estas reglas de extremos con enumeración explícita de pequeños intervalos ficticios.

**Por miembro y sin fusionar recuerdos:** conservar I_A/I_B y E_A/E_B. Si los intervalos son compatibles, ambos confirman el mismo evento y sus cortes pasan en peor caso, una diferencia de precisión no obliga a excluir. No sustituirlos por una intersección como «fecha verdadera», un promedio o una unión que provoque exclusión. Estimaciones incompatibles, días exactos distintos, episodios diferentes o discrepancia de estado generan REVIEW aunque uno de los cortes individuales parezca fallar. La revisión deberá conservar fuente y resolución, sin modificar respuestas de satisfacción.

Cuando las anclas compartidas son coherentes y un miembro responde después del máximo, la díada no supera el corte temporal bajo esta propuesta. No reutilizar la fecha temprana de A como fecha de B. El verificador distingue **corte de elegibilidad**, **compatibilidad de referencia T1** y **estado temporal conjunto**; ninguno es autorización de recogida o resultado de calidad.

## 5. Relojes, huso y episodios

Las marcas de respuesta deben conservar su offset/UTC y la zona de conversión acordada. El ejemplo usa explícitamente `Europe/Madrid`, **sin adoptarla por defecto para todo protocolo español**. Una marca sin offset o sin zona de estudio documentada se revisa. En invierno, 1-12-2025 22:59Z corresponde al1diciembre en Madrid;23:00Z ya al2diciembre y puede cambiar un corte inclusivo. No usar la fecha UTC sin esa conversión ni asignar zona a una hora local ambigua por suposición.

Reconciliaciones/reanudaciones requieren un episodio seleccionado y documentado para el único registro del par. No sumar automáticamente periodos separados ni medir desde la primera relación histórica. El verificador marca revisión mientras no exista resolución explícita; un caso ficticio de reanudación ya resuelto empieza1noviembre y no alcanza tres meses al1diciembre, aunque hubiera una relación anterior larga.

La fecha de respuesta, el recuerdo del evento y el estado son metadatos de protocolo/validación, **fuera de X T0**. El filtro no sustituye edad18+, España, consentimiento, autorrespuesta, copia/omisiones, validez de Q ni reglas de par/identidad, que quedan en sus procedimientos responsables.

## 6. Metadatos y trazabilidad para F2

Propuesta mínima, custodiada fuera de Git/Notion si contiene datos reales:

- ID estable de persona, par y episodio seleccionado; estado en referencia y al responder.
- Intervalos I/E de cada miembro, precisión/origen y declaración de evento/episodio común; incidencias de reconciliación y resolución administrativa documentada.
- R0 controlado para vigentes; ID/versión de tarjeta, prueba de que cada miembro la recibió antes de T1 y reconocimiento del periodo.
- Marca técnica individual de administración, offset/zona y día civil usado; versión de reglas de calendario y de instrucciones.
- Referencia T1 exacta o relativa a E, posibles extremos sin punto inventado; no recuerdo/no identifica periodo; resultado PASS/FAIL/REVIEW por corte y motivo.
- Regla aplicada, persona responsable de revisar, fuente y fecha de resolución; correcciones versionadas, sin sobrescribir el historial o negociar satisfacción.

No pedir fechas exactas por defecto si el rango declarado basta para el objetivo. Un flag de «evento confirmado» del prototipo no demuestra por sí solo esa verificación; F2 deberá implementar y auditar el flujo. La negativa o el no recuerdo no equivalen a una puntuación baja. Los textos de Forms deberán enlazar `F120-calendar-proposal-0.1.0`, copia instrumental e instrucciones finalmente revisadas. No se publican o cambian ahora preguntas.

## 7. Casos y resultado del verificador

El [script aislado](../../../tools/verify_f1_20_temporal_rules.py) ejecuta **32casos con resultado esperado y18comprobaciones**. Hay casos cuyo resultado correcto es FAIL o REVIEW: «32casos comprobados» no significa32díadas elegibles.

Se verifican: aniversarios31/leap; máximo inclusivo y respuesta tardía de B; vigentes ancladas en R0 aunque contesten más tarde; fechas desconocidas/inválidas; incertidumbre que pasa, falla o cruza corte; evento relativo aproximado sin midpoint; desacuerdos de anclas; reanudación; cambio de estado; tarjeta posterior a T1; diferencia de días UTC/locales; periodo exacto30días sobre febrero bisiesto y ausencia de uso de satisfacción.

Ejemplos relevantes: una finalizada1-12-2024 pasa si ambos responden1-12-2025, pero no si B responde2-12; ruptura en marzo2025 aproximado puede pasar con diciembre2025 si ambas referencias/evento son coherentes y robustas; un intervalo de ruptura28–30abril2024 frente a respuesta29abril2025 cruza el corte y se revisa. A/B no tienen que acordar cuánto satisfechos estaban.

Son pruebas de lógica y calendario con nombres/fechas ficticios, **no validación empírica de recuerdo, equivalencia entre estados o calidad de instrumentos**. No se importó código científico ni se leyeron registros reales. Las decisiones operativas y la implantación en Forms/importador requieren la versión aprobada del protocolo; el contrato v0.1 permanece legado y no ejecuta estas reglas nuevas.
