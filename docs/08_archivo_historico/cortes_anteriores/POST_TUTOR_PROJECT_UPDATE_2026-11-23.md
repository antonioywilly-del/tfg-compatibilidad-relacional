# Actualización del proyecto tras el acta — 23-11-2026

La dirección sigue siendo el anteproyecto presentado: predecir calidad relacional a partir de información anterior al inicio, con unas 250–400 relaciones históricas bilaterales y experimentos multimodales complementarios. El acta añade desarrollo psicométrico y condiciones de recogida; **no cambia el estudio principal a atracción inicial ni acredita generalización a desconocidos**.

Fuente: [acta rellenada](https://app.notion.com/p/405512f7b5128167891acd7db4a12746), recuperada el 23-11-2026, y aclaraciones explícitas posteriores del investigador. Hay 22 temas «Revisado» y R23 «Pendiente». «Revisado» acredita tratamiento del tema, no ejecución o validez de todo lo anotado. Fecha y asistentes de la reunión no constan; la fecha de esta actualización no se presenta como fecha de reunión. Se preservan el [corte literal](../../archive/snapshots/meetings/ACTA_RECONCILIATION_SOURCE_2026-11-23.json) y el [registro de decisiones](../../archive/snapshots/meetings/POST_TUTOR_DECISIONS_2026-11-23.json).

## 1. Acuerdos incorporados y efecto sobre el diseño

| Acta | Resultado vigente | Qué falta para llevarlo a producción |
| --- | --- | --- |
| R01 | Investigar/construir Q mediante modelo de medida y ecuaciones estructurales (DEC-035) | Constructo, indicadores, dependencia A/B, identificación, puntuación, calibración y validación. No hay aún una fórmula SEM elegida |
| R02 | Se mantiene la propuesta actual; su referente contextual en la agendaR02/PROV-004/F1.04 es la línea española RAS7 (DEC-037). El acta no nombra literalmente RAS7 | Copia, anclajes, clave, omisiones y referencia temporal exactos. La orden de reducir ítems exige desarrollo adicional |
| R03 | TIPI-SPA: **10 ítems por persona, 20 por díada**, aclarado por el usuario (DEC-036) | Copia y clave española, instrucciones T0 y omisiones. Sustituye la candidatura principal BFI-2-S30, sin borrar su comparación histórica |
| R04 y extras | **Selección estadística de ítems con los datos del TFG**, aclarado por el usuario (DEC-038) | Pool candidato, criterio psicométrico/predictivo, algoritmo y evaluación reservada. No basta elegir el menor p-valor |
| R05 | T0 significa **antes del inicio de la relación** (DEC-032) | Instrucciones por bloque y evidencia de comprensión. Sigue siendo recuerdo, no medida prospectiva |
| R06 y extras | **Duración mínima de 3 meses; máximo 12 meses desde ruptura** para finalizadas, ambos fijados por el usuario (DEC-039) | Regla de cómputo y metadatos mínimos. Esto no fija qué periodo T1 se evalúa: ventana de satisfacción y tiempo desde ruptura son cosas distintas |
| R07 | Estudiar población, grupos y sesgos | Definir variables justificadas y denominadores. No se añade raza/origen étnico automáticamente por aparecer como ejemplo |
| R08 | **Una observación por par no ordenado A/B** (DEC-033) | Duplicados, reenvíos y reconciliaciones: precedencia explícita, nunca escoger por mayor Q |
| R09 | «Nada»: no hay una regla nueva de omisiones | Se mantienen no imputar T1 y no interpretar ausencia como cero; reglas por instrumento aún necesarias |
| R10 | Mantener código personal aleatorio estable y custodia separada (DEC-034) | Emisión, recuperación, identidad incierta y retirada; los códigos no autentican por sí solos a quien responde |
| R11 y R22 | Preparar consulta al órgano UMA competente y consultar condiciones de entrega/publicación (DEC-041) | Presentación institucional, roles, condiciones y respuesta. No consta aprobación ni se envía una consulta con esta actualización |
| R12 | Buscar solución de autorrespuesta bilateral en un único instrumento de Forms | Prototipo comparativo y verificación con casos ficticios. Una sesión compartida no garantiza privacidad ni independencia |
| R13 | «Puede que no sea necesario»: condición abierta | Se conserva el piloto del anteproyecto; no hay cancelación inequívoca. La modificación de escalas/flujo hace útil una comprobación breve |
| R14–16 | Mantener bloques propios/pair features, evaluación y límites (DEC-040) | Incorporar selección de ítems y SEM sin romper T0/T1, personas disjuntas o validación interna |
| R17–21 | **Esperar** para visión, ranking/fusión, asignación, Hopfield y demo (DEC-042) | Son tareas diferidas, no eliminadas del alcance |
| Extras | Estudiar estratificación y añadir comparador genético (DEC-043) | Separar captación, particiones y ponderación. Definir si el genético optimiza selección, ranking o asignación antes de implementarlo |
| R23 | Prioridades no rellenadas | El orden de trabajo de este informe es recomendación técnica, no una nueva orden atribuida al tutor |

## 2. Valoración de la dirección

**La dirección es coherente si se prioriza primero una medición y recogida defendibles.** La autorrespuesta de ambos evita atribuir a B las percepciones de A; una relación por par reduce duplicados; T0 anterior al vínculo limita contaminación conceptual; tres/doce meses hacen verificable la elegibilidad. Estos filtros no suprimen memoria, selección o supervivencia: las exparejas que acepten responder ambas pueden diferir mucho de las que no acepten. El resultado se referirá a la muestra elegible observada.

El mayor cambio de trabajo está en **seleccionar ítems empíricamente y construir Q mediante SEM**. Antes bastaba elegir/copiar instrumentos y definir una agregación; ahora se incorpora desarrollo de medida. Eso exige datos de ítems originales, no solo cinco puntuaciones Big Five y dos satisfacciones. El ahorro de preguntas no se obtiene en la primera recogida si todavía hay que administrar el conjunto candidato para seleccionar. Una reducción posterior será una forma experimental hasta tener evidencia de su validez, aunque proceda de un cuestionario validado.

Conviene distinguir tres operaciones. Seleccionar variables T0 para predecir Q busca rendimiento predictivo; reducir una escala de apego/persona busca preservar contenido y medida; seleccionar indicadores T1 cambia la definición de la etiqueta. Pueden producir conjuntos distintos. Una carga factorial alta, un p-valor pequeño y una buena predicción no son el mismo criterio. La selección guiada por Q debe realizarse dentro de entrenamiento/validación interna; no seleccionar una vez con todo el dataset y luego anunciar una CV independiente.

SEM **no crea un valor verdadero de calidad por producir una puntuación**. Un factor basado solo en dos totales A/B necesita restricciones adicionales para identificarse; imponerlas no prueba que exista calidad compartida ni elimina desacuerdo individual. Deben conservarse ambas perspectivas y estudiar el modelo de medida con indicadores y dependencia adecuados. Si la medición/puntuación se aprende con los mismos datos de evaluación, hay que definir su calibración y aplicación fuera de muestra. No se construirá una etiqueta con T0 y luego se evaluará un predictor T0 contra esa etiqueta como si fuera satisfacción independiente. [Investigación psicométrica](../../02_bibliografia_y_estado_del_arte/investigaciones_post_tutor/PSYCHOMETRICS_POST_TUTOR_2026-11-23.md).

La complejidad de SEM, reducción de instrumentos, visión y optimización cabe en el marco solo con comparaciones acotadas y decisiones por etapas. Se mantienen las **296 horas previstas**, sin inventar ampliación ni horas realizadas. Posponer la concreción de F6–F9 es razonable; no es razonable paralizar ahora todas las decisiones del formulario a la espera de elegir una red neuronal.

## 3. Orden recomendado y comprobación de siguientes pasos

| Orden | Trabajo concreto | Por qué va aquí / criterio de salida |
| --- | --- | --- |
| 1, en paralelo | Preparar expediente y consulta UMA; fijar instrumentos/pool y protocolo de selección; especificar SEM | Son los riesgos que condicionan qué preguntas pueden recogerse. Salida: documentación de medida y cauce institucional definidos, con pendientes explícitos |
| 2 | Precisar periodo T1, cómputo 3/12 meses, omisiones y regla de episodio/par | Sin ello no se sabe qué casos tienen un Q interpretable, aunque la longitud del instrumento esté decidida |
| 3, puede prototiparse ya | Un instrumento Forms con respuestas individuales enlazadas; probar privacidad, reenvíos y control de calidad con casos ficticios | Un enlace/código no verifica quién está al teclado. La solución debe documentar qué controla y qué solo solicita |
| 4 | Plan de captación/estratos y migración del contrato real | Objetivo 250–400 relaciones, no 500–800 personas independientes. Conservar componentes person-disjoint y metadatos de procedencia |
| 5 | Congelar versión de recogida y ejecutar comprobación/piloto autorizado | Revisar comprensión T0/T1, duración, autorrespuesta, emparejamiento de envíos e importación; corregir y versionar antes de escalar |
| 6 | Recoger, depurar con reglas predefinidas y estudiar medida/selección dentro del circuito reservado | Sin cambiar exclusiones, target o ítems mirando test. Si no hay soporte para SEM/reducción, documentar límites y llevar la contingencia al tutor |
| 7 | Evaluación tabular y RAW/PAIR; después complementarios y genético bien definido | Mantener baselines y comparar cada método sobre el mismo objetivo, datos y presupuesto |

**Correcto ahora:** consulta institucional, especificación psicométrica, flujo bilateral, metadatos y validación. **Todavía no procede:** lanzar el formulario antiguo, recopilar solo el supuesto ítem ganador, entrenar SEM sin definir la medida, estratificar rompiendo personas disjuntas o implementar un genético de «clasificación» sin problema objetivo.

## 4. Qué cambia en los documentos y en la infraestructura

DEC-032–043 registran los acuerdos y su procedencia; DEC-010 (un mes) queda sustituida por DEC-039. PROV-002 deja de ser la candidatura principal BFI; PROV-004 se ratifica en la línea RAS7; PROV-001 deja de ser la propuesta principal de desarrollo ante el encargo SEM. Las fórmulas simples conservan su interés como comparadores, no como acuerdos de calidad latente. Se mantienen históricos fechados y propuestas incompatibles claramente subordinadas a esta actualización.

El contrato **v0.1 sigue siendo un prototipo de ingeniería legado**: mínimo histórico de un mes, H operativa y sin metadatos suficientes para aplicar los doce meses o las nuevas mediciones. **No debe usarse para admitir datos reales bajo el nuevo protocolo.** La tarea de migración debe versionar esquema, conservación privada de ítems/versiones, ventana T1, scoring, elegibilidad y pruebas antes de activar recogida; esta revisión documental no cambia el código científico ni reescribe los resultados sintéticos.

Las tareas documentales F1.11/F1.12 quedan entregadas junto a F1.07/08/09/13/14/15. F1.16 consolida este acta; no significa que todas las decisiones operativas estén cerradas. F1.17 y los cierres de instrumentos, target/ventana y requisitos institucionales continúan abiertos. Las nuevas tareas concretan SEM, reducción, temporalidad, integridad bilateral, control de calidad, migración, captación y comparador genético, sin duplicar las tres tareas de cierre.

## 5. Investigación y recursos

La ampliación bibliográfica se organiza por problema y conserva el nivel real de lectura: texto completo focalizado, resumen o documentación consultada. Se han añadido21fichas (17artículos y4documentos oficiales) a **Bibliografía TFG**, deduplicadas por DOI/título, con aporte, limitación, prioridad y nota breve en el estilo existente. No se marcará una lectura completa por haber leído un resumen.

- [Psicometría, SEM y reducción de ítems](../../02_bibliografia_y_estado_del_arte/investigaciones_post_tutor/PSYCHOMETRICS_POST_TUTOR_2026-11-23.md).
- [Recogida bilateral, calidad e itinerario institucional](../../02_bibliografia_y_estado_del_arte/investigaciones_post_tutor/COLLECTION_INTEGRITY_POST_TUTOR_2026-11-23.md).
- [Estratificación, dependencia y optimización](../../02_bibliografia_y_estado_del_arte/investigaciones_post_tutor/EVALUATION_OPTIMIZATION_POST_TUTOR_2026-11-23.md).

El corte original del estado del arte de 42 referencias conserva su fecha; esta es una ampliación posterior motivada por el acta, no una afirmación de revisión sistemática exhaustiva.

## 6. Mapa para explicar el cambio

Perfil T0 recordado → representación RAW/PAIR → predictor supervisado → Q definido con medida T1 independiente.

En paralelo: respuestas T1 de A y B → estudio de medida/SEM → especificación y validación de Q.

El modelo de destino común permite estudiar un componente compartido sin confundirlo con los efectos actor/pareja de APIM. [Ledermann y Kenny2012](https://doi.org/10.1037/a0026624) y las [reglas de identificación de Kenny](https://davidakenny.net/cm/identify_formal.htm) motivan esta comprobación; no eligen el modelo delTFG. [Gonzalez2021](https://doi.org/10.1080/00273171.2020.1781585) aporta un marco para comparar reducción psicométrica y predictiva. [Zygar-Hoffmann y Schönbrodt2020](https://doi.org/10.1525/collabra.278) ayuda a separar satisfacción momentánea, retrospectiva y global; tres/doce meses no validan esa equivalencia. [Chu y Beasley1997](https://doi.org/10.1016/S0305-0548(96)00032-9) es un antecedente de asignación generalizada, no prueba de ventaja del genético en parejas.

El cauce institucional se verificó en [FuncionamientoUMA](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/funcionamiento/) y [sus instrucciones actuales](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/instrucciones-y-documentacion/instrucciones/): comprobar competencia y tramitar antes de iniciar reclutamiento. No consta trámite iniciado.

El conjunto de ítems se administra antes de seleccionar. La selección y el ajuste que se aprenden permanecen dentro del circuito de entrenamiento/calibración; la prueba reservada estima el comportamiento fuera de ese desarrollo. La recogida tiene una sola observación final por par, aunque el prototipo estudie envíos individuales enlazados. Visión, ranking, Hopfield y genético se retoman después, con etiquetas y objetivos propios.



## Mapa de la evaluación propuesta

Este circuito es una especificación pendiente de concretar, no una implementación ejecutada. La medidaT1 y la selección de predictores tienen criterios distintos.

```mermaid
flowchart LR
 D["Recogida bilateral: pool T0 y T1"] --> S["Separación por componentes de personas"]
 S --> TR["Datos de desarrollo"]
 S --> TE["Prueba reservada"]
 TR --> M["Desarrollar medida T1 y SEM"]
 TR --> X["Seleccionar T0 y ajustar predictor"]
 M --> F["Congelar medida, escala y reglas"]
 X --> F
 F --> A["Aplicar sin reajustar con el test"]
 TE --> A
 A --> E["Evaluar predicción e incertidumbre"]
```

La selección y el ajuste dentro de desarrollo incluyen validación interna cuando corresponda. Los procedimientos de calibración y comparación de puntuaciones latentes deben quedar definidos antes; este diagrama no elige un modeloSEM.


## Acceso y comprobación de seguimiento

[Informe enNotion](https://app.notion.com/p/421512f7b51281e08dabfa92c2eb467a?pvs=204). [Registro del periodo](https://app.notion.com/p/421512f7b5128125bc8aca89f28bd598?pvs=204).

Verificación:37tareas y grafo sin ciclos/destinos ausentes; F1=26tareas,19completadas/7abiertas;38decisiones;7preguntas existentes;63referencias sin DOIduplicado y42fichas previas preservadas. Son conteos administrativos, no porcentaje científico. [Evidencia](../../archive/snapshots/meetings/POST_TUTOR_NOTION_VERIFICATION_2026-11-23.json).


El [CSVexhaustivo deF1.09](https://app.notion.com/p/421512f7b512811dafbccccee0ed02ad) quedó adjunto tras permiso específico del investigador; la revisión automática había requerido esa autorización para la transferencia. Se corrigió enPROJECT_SCOPE la ubicación real de la copia firmada aEntregables/Anteproyecto; SHA-256 idéntico yPDF sin modificar.
