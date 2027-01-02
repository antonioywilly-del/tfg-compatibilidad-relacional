# Registro de decisiones

## DEC-078 — Ensayo de solicitud conjunta E0, 02-01-2027

Revisión de seguridad del 02-01-2027. Se exige una instancia TEST nueva con testigo local de integridad, referencias de intento y comprobantes autenticados de alta, pérdida y reemisión. El cambio afecta al almacenamiento del ensayo. El contrato de entrada y la metodología se mantienen. No se importan registros previos sin testigo.

Por petición del investigador se ensaya una ampliación de DEC-059 exclusivamente con contactos ficticios. El [manual E0](../04_formulario_y_custodia/E0_CAPTACION_Y_DISTRIBUCION_INVITACIONES.md) separa el registro administrativo de la custodia DEC-060. Sigue vigente el reconocimiento por código personal. El correo solo permite confirmar un contacto privado y distribuir mensajes en el simulador. Se añaden riesgos de revelación, conservación y retirada. No se altera el anteproyecto, el Formulario A ni la evaluación científica. Sin ratificación del tutor, CEUMA o DPD UMA. No se autoriza el canal real.

## Confirmación PEND-06 y PEND-07 · 29-12-2026

El investigador confirma mantener DEC-073 (M05_025 provisional principal, M01 referencia, PLS-SEM exploratorio) y conservar A48 sin más cambios, descriptiva fuera de X. No se altera Q, A48, puntuaciones ni el código de análisis. La ratificación del tutor y la futura prueba de comprensión/duración del piloto autorizado siguen pendientes.

## DEC-077 — PEND-05 · navegación de salida y cierre, 29-12-2026

El investigador comunica que ha reordenado las tres secciones finales de Forms: 25 Salida, 26 Consulta con el equipo, 27 Gracias por participar. Salida/Consulta regresan a la sección inicial, y la ruta normal tras A80 afirmativo salta directamente a la sección final (único envío previsto). Confirmar en ambos formularios los saltos por opción, los saltos por defecto, instrucciones y autoguardado; regresar no elimina automáticamente respuestas previas. Mantener validación E2 y protocolo de supresión remota pendiente. No se acredita verificación viva ni se autoriza producción.

## DEC-076 — PEND-04 · separación de estudios y aplazamiento, 29-12-2026

El investigador pospone PEND-04 en esta iteración: A y B disponen de consentimientos diferentes y se diseñarán extracciones distintas. No se mezcla B con A, no se modifica A02 ni se considera aprobado el aviso del Estudio A. Persisten los requisitos de consentimiento y autorización institucional antes de captar datos reales.

## DEC-075 — PEND-03 · opción A, 29-12-2026

El investigador elige informar del criterio H/M de DEC-072 en invitación y descripciones S00–S02, manteniendo las 80 preguntas sin A05b ni una nueva variable de orientación. Texto y procedimiento de inclusión pendientes de comprobación, y criterio/uso de datos potencialmente sensibles pendientes de ratificación institucional. Los roles siguen explícitos, no inferidos.

## DEC-074 — Revisión de redacción TIPI para PEND-01, 29-12-2026

El investigador ha comunicado haber editado manualmente el formulario TEST y el candidato definitivo siguiendo la propuesta de cinco cambios A20, A21, A23, A25 y A28. Se prepara el contrato de diseño FORM-A-P2.01-v1.2, pendiente de contrastar la captura autenticada de Forms y de ratificar con el tutor. Se recuperan los descriptores de TIPI-SPA v2 en los ítems 2, 5, 7 y 10, con ajuste de género coherente, y se regulariza la grafía de autodisciplinado/a. No cambian el orden, escalas 1–7, clave de inversión, instrucciones retrospectivas, criterios de elegibilidad, Q ni las 49 columnas. Se mantienen los enunciados ECR-12 y RAS-7, incluida la adaptación de DEC-071 y DEC-067. La aplicación retrospectiva y la adaptación de redacción no son una nueva validación psicométrica.

La revisión sustituye únicamente la parte TIPI de DEC-071. El snapshot auténtico del 19-12, el manifiesto TEST v1.1 y los resultados de ese ensayo son históricos. El nuevo esquema se identifica como PILOT_CSV_20261229; generar manifiesto TEST v1.2 desde la estructura real, con una instancia de ensayo limpia y sin mezclar respuestas anteriores. El formulario candidato sigue cerrado y PRODUCCION bloqueada. Esta decisión no cierra la aprobación formal PEND-01.


## DEC-073 — Jerarquía de variable objetivo Q: M05_025 principal, M01 baseline y PLS-SEM exploratorio, 28-12-2026

**Fuente:** decisión explícita del investigador al resolver la auditoría de discrepancias del 28-12-2026.

**Decisión vigente:**
- **Modelo principal de Q:** **`M05_025`** (media penalizada al mínimo con peso `w = 0,25` en escala `0–100`): `Q = 0,75 × ((x + y) / 2) + 0,25 × mín(x, y) = media − |x − y| / 8 = 0,625 × mín(x, y) + 0,375 × máx(x, y)`, donde `x = 25 × (R_H − 1)` y `y = 25 × (R_M − 1)` con `7/7` ítems RAS-7 orientados por miembro (equivalente exacto en sumas enteras `a, b ∈ 7..35`: `25 × (5 × (mín − 7) + 3 × (máx − 7)) / 56`).
- **Baseline de Q:** **`M01`** (media aritmética bilateral 50/50 en escala `0–100`: `(x + y) / 2`).
- **Alternativa exploratoria:** **`PLS-SEM`** (`DEC-055`), manteniendo la exigencia de no comparar predictores con etiquetas calibradas por `X` ni alterar el estimando principal al evaluar modelos.

**Implementación y límites:** funciones `compute_primary_q_m05_025()`, `compute_primary_q_from_items()` y `compute_baseline_q_m01()` añadidas en `src/tfg/data/target_candidates.py` con roles explícitos (`principal`/`baseline`/`exploratorio`). `q_sem` permanece `None` por defecto en la ingesta (`allow_populated_q=False`) y `ratified=False` hasta la ratificación formal con el tutor y la ejecución analítica. Las restantes variantes (`M02`–`M04`, `M05_050/075`, `M06`–`M10`) se conservan para sensibilidad.

## DEC-072 — Población de parejas heterosexuales con roles binarios H/M, 28-12-2026

**Fuente:** decisión explícita del investigador al resolver la auditoría de discrepancias del 28-12-2026.

**Decisión vigente:** el Estudio A se circunscribe a **parejas heterosexuales** con roles binarios distinguibles **`H` = hombre** y **`M` = mujer** (ratifica y eleva a criterio de inclusión el formato de `DEC-049`).

**Impacto y pendientes obligatorios:** resuelve la incoherencia previa entre `contract_hm.py`/`forms_hm.py` y `INCLUSION_AND_RECRUITMENT_PROPOSAL.md`. Antes de abrir la recogida se debe: (a) explicitar este criterio de inclusión en la invitación/`S02` de Google Forms A y en los PDFs del expediente ético conjunto (`01`, `02A`, `03A` en `MANUAL/Comite etica/`), y (b) revisar con el DPD el art. 9 del RGPD en la EIPD, dado que la composición de la pareja permite inferir orientación sexual. No cambia los 7 objetivos, 4 entregables, 10 fases ni 296 horas previstas.

## DEC-071 — Redacción variada de Google Forms A como versión principal, 28-12-2026

**Fuente:** decisión explícita del investigador al resolver la auditoría de discrepancias del 28-12-2026.

**Decisión vigente:** se adopta como **principal** la redacción variada vigente en **Google Forms A** (registrada en `docs/04_formulario_y_custodia/esquemas_piloto/PILOT_CSV_20261219.json`), por tratarse de una modificación intencional del investigador:
- En **RAS-7 (`S16`, `ras7_01`–`07`):** redacción adaptada que combina presente y pasado (`atiende/atendía`, `sientes/sentías`, `es/era`, `deseas/deseabas`, `cumple/cumplía`, `amas/amabas`, `hay/había`), compara la *relación* en `ras7_03` y omite *«que tenías al empezar»* en `ras7_05`. Se mantienen los anclajes 1–5 y la inversión `6 − x` en `ras7_04` y `ras7_07` (`DEC-066`, `DEC-067`).
- En **TIPI-SPA v2 (`S07`):** prevalece el enunciado vigente del formulario (p. ej. `tipi_07`: `7. Comprensiva, calido/a.`). Se documenta como revisión editorial menor opcional corregir la tilde `calido/a` → `cálido/a` (si se edita en Forms, regenerar `PILOT_CSV`).

**Efecto:** actualizado `docs/04_formulario_y_custodia/esquemas_piloto/PILOT_S16_20261218.json` (versión `2026-12-28`) para coincidir literalmente con `PILOT_CSV_20261219.json` y verificado mediante prueba automatizada en `tests/test_satisfaccion_global.py`.

## DEC-070 — Consolidación Git, aislamiento CLI v0.1 e integración contractual v0.2-hm (F4.01), 27-12-2026

**Fuente:** decisión explícita del investigador al ejecutar `F4.01`.

**Acuerdos técnicos aplicados:**
1. **Política de `.gitignore` y privacidad:** se excluyen completamente `MANUAL/` (expediente ético, firmas/DNI, bibliografía PDF, entregas firmadas, Ωnyx y entornos `.venv`), `output/`, `outputs/`, `Bibliografía/`, `Entregables/`, `*.pdf`, `*.xlsx`, `*.xls`, `*.docx`, `*.zip`, `*.csv`, `*.jsonl`, `*.sqlite*`, `*.db`, `*.ndjson` y `*.log`, versionando únicamente código limpio, configuraciones/esquemas, pruebas y documentación `.md`/`.json`.
2. **Aislamiento de la CLI sintética legada `v0.1`:** `python -m tfg.cli` mantiene compatibilidad, pero escribe todos sus artefactos (`relationships.jsonl`, `relationship.schema.json`, `synthetic_summary.md`, `manifest.json`) estrictamente dentro de `--output` y rechaza configuraciones reales o de otro contrato; solo actualiza rutas fijas legadas si se indica `--update-legacy-artifacts`. `scripts/verify_run.py` acepta `--output` y corridas sin ablaciones.
3. **Integración completa en Python del contrato `v0.2-hm` (`v043` → `src/tfg/`):** nuevos módulos desacoplados del legado (`tfg.data.scoring`, `tfg.data.temporal`, `tfg.data.contract_hm`, `tfg.data.forms_hm`, `tfg.features.hm_derived`, `tfg.data.target_candidates`) y esquema JSON Draft 2020-12 en `configs/relationship_hm_v02.schema.json`. Incorporan TIPI-SPA v2, Spanish ECR-12 (orden 2023), RAS-7 Moral (2008, inversión única `6 − x` en ítems 4 y 7), calendario civil `DEC-039`/`DEC-067`, ingesta CSV Forms A con vinculación H/M sin inferir roles por posición ni exponer códigos, derivados T0 (incl. Jaccard de 13 intereses y catálogo simétrico de 15 conflictos) y catálogo/evaluadores candidatos `M00`–`M10` sin fijar una `Q` definitiva (`q_sem = None`, `ras_valid = None`).

**Límites conservados:** validación exclusivamente con casos sintéticos en memoria (`107 passed, 15 subtests passed`). No se añaden participantes reales, no se ratifica `Q`, no se abre recogida ni se modifican los siete objetivos, cuatro entregables, diez fases o 296 horas previstas.

## DEC-069 — Expediente conjunto y estudio visual independiente, 19-12-2026

El investigador solicita una sola evaluación del TFG con seis documentos, información y consentimientos separados. A mantiene 250–400 relaciones. En B confirma 40–80 personas, una fotografía por participante y valoraciones de atracción de 1 a 5. Las fotos se eliminarán al terminar el tratamiento y como máximo al cierre de B. El tamaño sustituye las 20–40 personas de DEC-020. Se concreta parcialmente DEC-042, sin fijar una arquitectura ni acreditar la eficacia de la combinación.

B reutilizará componentes del estudio de calidad relacional. El borrador propone reutilizar métodos con perfiles ficticios, sin vincular datos personales entre muestras. La forma de presentar las fotos y los controles requieren revisión. No se modifican los objetivos, entregables, fases ni horas. [Expediente y comprobaciones](../05_etica_y_privacidad/ETHICS.md) · [Registro en Notion](https://app.notion.com/p/43b512f7b51281f0926ac6afa1c98e23).

## DEC-068 — Declaración individual y cierre, 18-12-2026

El investigador solicita S17 y S19 y considera innecesaria la evaluación opcional S18. S17 registra la declaración individual. Solo la confirmación da paso al cierre S19. No se modifica la obligación de revisar el piloto antes de la recogida.

## DEC-067 — Satisfacción general con la relación, 18-12-2026

**Decisión del investigador.** Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio.

**Motivo.** Limitar la valoración al tramo más reciente o al periodo previo a la ruptura dejaría fuera el resto de la relación. Se busca la apreciación general de cada persona, sin prescribir el peso de cada etapa ni pedir un promedio de meses.

**Efecto.** Queda sin efecto la propuesta temporal del 1 de diciembre (PROV-005, F1.20), el referente de DEC-065 y la cláusula de 30 días de DEC-066. Se conservan la RAS de Moral, el filtro de recuerdo y omisión y las fechas individuales de S04. El mínimo de tres meses se comprueba hasta la respuesta de cada persona en relaciones vigentes y hasta la ruptura en las finalizadas. En estas últimas rige también un máximo de doce meses desde la ruptura hasta cada respuesta. DEC-039 conserva su alcance. La diferencia entre fechas de respuesta se registra para revisión. La fórmula de Q y la comparabilidad entre estados siguen abiertas.

[Formulario y verificación](../08_archivo_historico/custodia_y_piloto_previos/PILOT_S15_S16_20261217.md) · [Reglas de fechas](../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md) · [Decisión en Notion](https://app.notion.com/p/43a512f7b51281328d0ec71cbf195dce). El texto de las decisiones anteriores conserva el historial.

## DEC-066 — Versión de RAS para S16, 17-12-2026

El investigador elige [Moral (México, 2008), tabla 1, p. 6](https://dialnet.unirioja.es/descarga/articulo/2585639.pdf#page=6) porque ofrece las siete preguntas y sus anclajes. Esta decisión resuelve la elección abierta en DEC-065. Para [S16](../08_archivo_historico/custodia_y_piloto_previos/PILOT_S15_S16_20261217.md) se mantienen el orden de los siete ítems, el rango 1–5 y el sentido de cada respuesta. Se adapta el referente marital a cualquier pareja, en pasado y durante los 30 días de S15. Se permiten omisiones individuales. Es una adaptación de piloto pendiente de revisión.

Conservar las respuestas brutas individuales T1 en `ras7_01`–`ras7_07`. Los ítems 4 y 7 tienen sentido desfavorable. La orientación posterior para satisfacción es 6 − x en ambos. No se calcula la puntuación en Forms. La gestión de incompletos y el objetivo bilateral quedan abiertos.

## DEC-065 — Periodo individual de valoración *(sustituida por DEC-067)*, 17-12-2026

> **Sustituida en su componente de 30 días por `DEC-067` (18-12-2026).** Se conserva el control de recorrido `S15` (valoración, consulta, falta de recuerdo y omisión voluntaria) aplicado ahora a toda la relación.

El investigador solicita S15–S16 y pide decidir la versión de RAS tras comparar las alternativas. En [S15](../08_archivo_historico/custodia_y_piloto_previos/PILOT_S15_S16_20261217.md) se aplica el periodo de F1.20 y se conserva la declaración separada de fechas de DEC-058. La pregunta obligatoria distingue comprensión y recuerdo suficientes, consulta, falta de recuerdo y omisión voluntaria. Solo la primera opción permite la valoración. La pregunta es de control y queda fuera de los predictores.

## DEC-064 — Intereses, hábitos y preferencias, 17-12-2026

[Entrega 5](../08_archivo_historico/entregas_piloto_anteriores/PILOT_S12_S14_20261217.md). El investigador solicita S12–S14 y confirma la sexta opción «No tenía un límite de distancia» para S14. Los tramos 0–4 coinciden con S06 y el 5 solo se usa en la preferencia. Conservar la tabla antigua de Notion como antecedente. Por indicación del investigador, S13 y S14 usan los cinco horarios de FORMULARIO RECURSOS. S12 distingue selección, ninguno y omisiones. Se mantienen los 25 campos T0. Recepción pausada, sin avanzar a S15.

## DEC-063 — Proyecto, cercanía y valores, 16–17 de diciembre de 2026

El investigador solicita [S09–S11](../08_archivo_historico/entregas_piloto_anteriores/PILOT_S09_S11_20261216.md) y aclara que el deseo futuro incluye tener más hijos si ya se tenían. El Excel vigente recoge una sola categoría. El borrador usa una persona cercana como referente provisional del contacto habitual. La elección queda para revisión. Se distinguen el ritmo de compromiso, el contacto a distancia, los días deseados y disponibles, la independencia en pareja y ocho prioridades personales. Son 17 preguntas opcionales T0. Recepción pausada y revisión antes de S12.

## DEC-062 — Escalas previas al inicio, 16-12-2026

El investigador solicita [S07 y S08](../08_archivo_historico/entregas_piloto_anteriores/PILOT_SCALES_20261216.md). Confirma que el referente de S08 es la experiencia general en relaciones anteriores y que se puede omitir el bloque si era la primera o no se puede valorar. En ambas escalas se deja en blanco por falta de recuerdo, inaplicabilidad o preferencia de omitir. Se pierde la distinción entre estos motivos. Se conserva el 4 como respuesta neutral.

El piloto usa TIPI-SPA v2 y Spanish ECR-12 en el orden de 2023, con instrucciones retrospectivas y etiquetas de acuerdo adaptadas. Se mantienen los 22 campos T0, la separación de T1 y la recepción pausada. La revisión manual precede a S09. Sin decisión sobre prorrateo ni validación científica de la adaptación.

## DEC-061 — Instrucciones y contexto previo, 14–15 de diciembre de 2026

El investigador autoriza la [entrega 2](../08_archivo_historico/entregas_piloto_anteriores/PILOT_CONTEXT_20261214.md) en el original y elige cinco tramos de distancia con límites inferiores de 0, 5, 20, 50 y 150 km. Se codifican de 0 a 4. El 5 queda fuera de S06. Cada envío conserva su declaración hasta la revisión del par. Bachillerato y FP se agrupan con los estudios no universitarios posteriores a la ESO dentro de los seis niveles existentes. S05 orienta la respuesta individual previa al inicio. S06 incluye la pregunta condicional de sector. Se mantiene la recepción pausada y la revisión manual antes de S07. Sin cambios en la fuente, la custodia ni T1.

## DEC-060 — Esquema de custodia y generación de códigos, 14-12-2026

El investigador solicita explicar la generación aleatoria y crear el esquema de almacenamiento. Se entrega un [prototipo de custodia](../08_archivo_historico/custodia_y_piloto_previos/CUSTODIA_CODIGOS.md) con cinco tablas y 23 campos, separado del inventario de análisis. El prefijo P, los 16 caracteres aleatorios del código permanente, las huellas HMAC y el ensayo SQLite son propuestas técnicas. Se conservan la opción B, el código de invitación de S03 y la revisión manual antes de S05. No se elige destino de producción ni se abre la recogida.

## DEC-059 — Reconocer participaciones sucesivas sin registro por correo, 14-12-2026

El investigador elige la opción B. Cada persona recibe un código personal aleatorio que conserva para volver a participar durante el estudio. Se prescinde del registro previo por correo electrónico. Sigue vigente DEC-058. En S03 solo se introduce la invitación individual de esa relación. El identificador interno de persona permanece estable conforme a DEC-034.

El [circuito de custodia](../08_archivo_historico/entregas_piloto_anteriores/PILOT_ENTRY_20261214.md#participaciones-sucesivas-sin-correo) queda por implementar. La decisión no selecciona proveedor ni custodio, no autoriza la recogida y no supone la revisión de S00–S04. La pérdida del código puede impedir reconocer participaciones previas y afectar a la separación por persona.

## DEC-058 — Recogida individual y entrega 1 de Forms, 14-12-2026

El investigador solicita una plantilla nueva con las mismas variables y trabajar sobre el formulario existente por entregas. Confirma un código individual por persona y relación, fechas declaradas por separado con revisión posterior, pausa de respuestas en el original y revisión manual de S00–S04 antes de S05. Se refuerza la instrucción de responder a solas sin acordar respuestas.

[Entrega 1 y controles](../08_archivo_historico/entregas_piloto_anteriores/PILOT_ENTRY_20261214.md). El código de invitación se resuelve en custodia, manteniendo el identificador de persona de DEC-034. Se sustituye la propuesta de dos códigos visibles. Se aplaza la conciliación hasta recibir ambos informes. Sigue pendiente resolver la referencia común antes de T1. Se conserva la historia de DEC-054 a DEC-057 y el contrato previo. El original estaba publicado y se dejó cerrado a respuestas. Forms no muestra una hoja vinculada en la comprobación del 14. La plantilla vacía y el prototipo local no habilitan datos reales.

## DEC-057 — Entrada unificada del piloto en Google Forms, 13-12-2026

**Fuente:** el investigador pide implementar S00 junto con S01 en una única versión de trabajo que se ampliará por bloques.

**Aplicación:** se edita el formulario institucional existente y se nombra «Piloto TFG · Compatibilidad relacional». Una pantalla reúne bienvenida, información por capas y decisión. Las rutas afirmativa y negativa abren respectivamente la casilla individual y la salida sin preguntas. Se verifican ambas en vista previa y la vinculación a la hoja privada con cero respuestas. S02 es el siguiente bloque previsto.

## DEC-056 — Protección de datos y cuenta para Google Forms, 13-12-2026

**Fuente:** el investigador pide evaluar la necesidad de EIPD y los riesgos, preparar el RAT, redactar las cláusulas por capas y conectar la casilla de Google Forms con `consentimiento`. En la misma conversación indica la cuenta `a.vera.3@uma.es`.

**Aplicación:** [cribado y matriz de riesgos](../05_etica_y_privacidad/EIPD_AND_RISK_ASSESSMENT.md), [ficha RAT](../05_etica_y_privacidad/RECORD_OF_PROCESSING_ACTIVITIES.md), [cláusulas y configuración](../05_etica_y_privacidad/LAYERED_NOTICE_AND_FORMS_CONSENT.md). La valoración preliminar identifica perfilado y uso innovador con riesgo. Propone cerrar una EIPD antes de recoger datos y validar con la UMA la ficha RAT, el inventario final, el encargo y transferencias, los plazos, la custodia y la acreditación digital.

**Implementación:** bajo `a.vera.3@uma.es`, el borrador sin publicar presenta las dos capas, dirige la negativa a Salida y solicita por separado la casilla obligatoria. Está conectado a una hoja privada que calcula `control_respuesta.consentimiento` con fecha y versión. Se verificaron ambas rutas en vista previa y el cálculo con ficticios. El adaptador local quedó comprobado con diez respuestas simuladas. El manifiesto de la API, la prueba de un envío completo y la unión al dataset H/M corresponden a la versión que se autorice. El equipo debe comprobar vigencia y demás requisitos antes de analizar el par.

**Seguimiento:** actualizado en las páginas existentes de [revisión de privacidad](https://app.notion.com/p/422512f7b51281c29caccbb4a55313d9) y [estructura piloto](https://app.notion.com/p/434512f7b51281cca06edc650f47faab).

## DEC-055 — Dirección de Q compuesto y predicción PLS-SEM, 12-12-2026

**Fuente:** petición explícita del investigador: «Usar modelo compuesto de PLS SEM para la predicción de Q. Como es conveniente hacerlo?».

**Confirmado:** desarrollar la vía compuesta/PLS para la predicción del objetivo bilateral. Esto amplía la restricción inicial de DEC-051 en lo necesario para estudiar la arquitectura de Q y su evaluación. **Pendiente:** estimando exacto, receta, pesos, estructura completa, software y validación. No se interpreta la petición como aprobación de pesos 50/50, Mode B o un segundo orden concreto.

**Propuesta:** [plan de Q compuesto y predicción](../06_modelos_y_variable_objetivo/PLS_Q_PREDICTION_PLAN.md). Se recomienda para el piloto Q bilateral predefinido y PLS como predictor; una variante con pesos aprendidos necesita validación y calibración T1 separada de X o revisión explícita del protocolo. Media bilateral y componente común F1.18 son estimandos distintos; se conserva el historial sin activar una fórmula como fallback.

**Impacto:** actualización documental de F1.18/F1.19 y planificación posterior F2.03. Se mantienen T0/T1, autorrespuesta bilateral, comparación con etiqueta común, particiones por personas, baselines, stack, siete objetivos, cuatro entregables, diez fases y 296 horas. No se cambia el Excel, ejecuta estimación o completa validación por esta recomendación. Gestión en las páginas existentes de F1.18 en Notion, conservando sus estados históricos.

**Sincronizado:** añadida la dirección y su propuesta al [informe existente F1.18](https://app.notion.com/p/429512f7b51281c686dcd44abe96c22f) y al contenido de la [tarea existente](https://app.notion.com/p/421512f7b512810e8e18dc89bb45581a), sin alterar propiedades/estado ni duplicar bases. Ambas escrituras confirmadas sin avisos.

## DEC-054 — Estructura piloto de Google Forms desde Variables_dtype, 12-12-2026

**Fuente:** petición explícita del investigador de comenzar una versión piloto, generando solo la estructura completa y su organización desde el Excel, sin crear el formulario de golpe.

**Confirmado:** preparar la estructura y construir después por etapas. **Propuesto, no implementado:** [esquema completo](../08_archivo_historico/custodia_y_piloto_previos/GOOGLE_FORM_PILOT_STRUCTURE.md), formulario individual común con dos envíos vinculados por relación; ramas vigente/finalizada, T0/T1 separados y evaluación del piloto fuera de predictores. Se mantiene la tabla final por relación y la correspondencia H/M por definir sin confundirla con A/B.

**Fuente actual:** Excel con 135 entradas y hash registrado, diferente de la revisión 153 anterior. Se mapean sus 135 entradas, 69 campos T0 personales y 7 RAS; los controles temporales/de versión ausentes se señalan como pendientes de transporte. El Excel permanece intacto y no se añaden factores o preguntas psicológicas no adoptados.

**Impacto:** material preparatorio F2.01/04/05/06 en local y Notion. No se crea/publica Forms, redacta todo el banco o ejecuta piloto/captación; las copias de escalas, reglas de omisión, privacidad y cauce institucional conservan sus pendientes. Sin completar tareas científicas, alterar stack, siete objetivos, cuatro entregables, diez fases o 296 horas.

**Correspondencia Notion:** [DEC-036 / ID repositorio DEC-054](https://app.notion.com/p/434512f7b5128189bdfdce62bd42b2a1) y [estructura piloto](https://app.notion.com/p/434512f7b51281cca06edc650f47faab), bajo F2.04. La tarea conserva su estado y criterios pendientes; solo se actualizan enlace de entrega, resumen y material preparatorio.

## DEC-053 — Explorar la medida y los módulos PLS-SEM de nivel C, 09-12-2026

**Fuente:** petición explícita del investigador de ampliar las hipótesis C con una justificación detallada basada en fuentes del proyecto, indicar variables latentes adicionales si fueran necesarias y explicar su incorporación a PLS-SEM.

**Confirmado:** desarrollar propuestas concretas de medida y extensiones modulares, precisando el límite anterior de DEC-051/052. **No adoptado como modelo final:** [informe E01–E07](../08_archivo_historico/exploracion_sem_pls/LEVEL_C_HYPOTHESES_PLSSEM.md), alternativas observadas, cinco procesos latentes opcionales y condiciones diádicas/temporales de estimación. No se ratifican factores nuevos, indicadores propios, mediaciones, prioridades empíricas o causalidad.

**Impacto:** documentación local/Notion enlazada con F1.19/F1.10 y ampliación focal de la evidencia de N03. Sin nuevas referencias o bases, cambios de estado científico, cuestionario publicado, datos reales o implementación del estimador. Se mantienen los siete objetivos, cuatro entregables, diez fases y 296 horas. Los procesos posteriores quedan separados del predictor T0; las limitaciones de equivalencia entre PLS y AFC/APIM se conservan explícitas.

**Correspondencia Notion:** [DEC-035 / ID repositorio DEC-053](https://app.notion.com/p/431512f7b512812bbad7c470e678dd4d) y [desarrollo de nivel C](https://app.notion.com/p/431512f7b51281499556d170505fe47e), bajo la página existente de constructos. Se mantienen el capítulo Borrador y los estados de tareas/fases.

## DEC-052 — Relaciones causales candidatas justificadas, 07-12-2026

**Fuente:** petición explícita del investigador de desarrollar una lista de posibles relaciones causales justificadas con la teoría actual del proyecto, respecto a la tarea de constructos candidatos.

**Confirmado:** ampliar DEC-051 con un banco teórico de relaciones candidatas. **Propuesto, no adoptado como modelo:** [diez hipótesis de apego/personalidad y siete preguntas exploratorias](../08_archivo_historico/exploracion_sem_pls/CANDIDATE_CAUSAL_RELATIONS.md), diferenciando actor/pareja, satisfacción individual T1, respaldo asociativo directo/indirecto, mecanismos interpretativos y límites de la medida retrospectiva. Las fuentes existentes no demuestran causalidad; la confirmación de este encargo no ratifica hipótesis, signos, mediaciones o una estructura PLS-SEM final.

**Impacto:** se amplían los documentos de F1.19 y la síntesis F1.10 en local y en la página existente de Notion. Se reutiliza bibliografía sin duplicar fichas ni alterar sus estados de lectura. El mapa conceptual conserva su función organizativa. Permanecen abiertos Q bilateral, copias/scoring, validación, potencia y protocolo; no se seleccionan ítems, se entrena, recoge o estima con personas. Se mantienen los siete objetivos, cuatro entregables, diez fases y 296 horas previstas.

**Correspondencia Notion:** [DEC-034 — Relaciones causales candidatas justificadas](https://app.notion.com/p/42f512f7b5128160a5c9c941f67fb353), ID repositorio DEC-052. [Documento existente ampliado](https://app.notion.com/p/42e512f7b51281b392b6d4e23f4dcfdd); F1.19 conserva su estado documental y el capítulo Estado del arte sigue Borrador.

**Sincronización DEC-051 — 07-12-2026:** incorporada la [ficha Notion](https://app.notion.com/p/42e512f7b512815f90efcf5e5de63a57?pvs=204) que faltaba. La numeración Notion `DEC-033` conserva su propia secuencia; no renumera el ID local ni confirma validaciones pendientes.

**Sincronización DEC-050 — 07-12-2026:** incorporada la [ficha Notion](https://app.notion.com/p/42e512f7b51281058892cbddcd016ce5?pvs=204) que faltaba. La numeración Notion `DEC-032` conserva su propia secuencia; no renumera el ID local ni confirma validaciones pendientes.

**Sincronización DEC-048 — 07-12-2026:** incorporada la [ficha Notion](https://app.notion.com/p/42e512f7b51281019034c43c694d5de3?pvs=204) que faltaba. La numeración Notion `DEC-031` conserva su propia secuencia; no renumera el ID local ni confirma validaciones pendientes.

## DEC-051 — Selección de ítems y candidatos para PLS-SEM, sin diseñar el modelo, 06-12-2026

**Fuente:** petición explícita del investigador de generar en Notion un documento teórico sencillo sobre selección de ítems desde `MANUAL/Dataset/Variables_dtype.xlsx`, presentar sus constructos como candidatos para PLS-SEM, usar satisfacción de la pareja como objetivo y crear un mapa interactivo de nodos para organizarlos. El investigador exige **no diseñar todavía el modelo posible**.

**Alcance de esta entrega:** [marco teórico](../08_archivo_historico/exploracion_sem_pls/ITEM_SELECTION_PLS_THEORY.md), nueve familias personales candidatas y satisfacción como objetivo conceptual. Se distinguen preguntas, bloques, puntuaciones y derivados; el mapa no tiene flechas, hipótesis o relaciones. La representación reflexiva/formativa/observada y los modos de estimación se explican sin asignarlos definitivamente. La fórmula/agregación bilateral de satisfacción, copia/rango RAS y validación permanecen abiertas. PLS-SEM es una vía candidata solicitada, no un modelo estimado o reemplazo automático de los antecedentes AFC/APIM.

**Impacto:** conserva el banco original, los prototipos previos, separación T0/T1, autorrespuesta bilateral, particiones por personas y baselines. No adopta software nuevo, altera el stack comprometido, elimina ítems ni completa selección/validación científica por documentar. Mantiene siete objetivos, cuatro entregables, diez fases y296 horas. Gestión en F1.19 existente, sin duplicar bases o tareas; documento y mapa nuevos como entregables solicitados.

## DEC-050 — AFC diádico separado, APIM distinguible y DRSA selectiva, 05-12-2026

**Fuente:** petición explícita del investigador de clasificar todas las columnas del CSV0.3 y diseñar modelo de medida/estructural en dos pasos, módulos Ωnyx y sintaxis R/lavaan. Exige no forzar AFC reflexivo en TIPI/intereses/hábitos, estimar efectos actor/pareja por rol, correlacionar errores homólogos y contrastar invarianza/igualdad.

**Dirección solicitada:** seis factores candidatos (ansiedad, evitación y RAS por miembro), parámetros inicialmente libres H/M, compuestos TIPI observados, contextos/proyectos/preferencias observados. `dif_abs_*` se conserva en el esquema pero queda fuera del SEM propuesto; DRSA se reserva a dominios comparables con hipótesis previa. [Arquitectura y auditoría](../08_archivo_historico/exploracion_sem_pls/SEM_DYADIC_HM.md), [script R](../../scripts/sem_dyadic_hm.R).

**Estado:** propuesta especificada y prototipo de ingeniería; no selección empírica, invarianza real, efecto humano, potencia suficiente o Q ratificado. ECR utiliza solo la clave condicionada al orden2023 ya documentado; RAS sigue bloqueado hasta confirmar copia/rango/clave. La medición aceptada se reestima conjuntamente en el SEM, sin fabricar etiquetas ML condicionadas a T0. WLSMV ordinal principal propuesto, MLR como sensibilidad justificada; no se adopta un único estimador universal.

**Impacto/historial:** la nueva propuesta H/M prioriza APIM frente al bloque simétrico de cinco características de DEC-048 y añade errores homólogos. Ese prototipo previo y sus resultados ficticios permanecen sin reescritura. Esta entrega no migra contrato, elimina ítems de recogida, sustituye baselines/visión/matching/Hopfield ni cambia siete objetivos, diez fases o296 horas. F1/F2 conservan sus pendientes científicos; registro en la tarea SEM existente de Notion sin duplicar bases.

**Actualización 05-12-2026:** DEC-049 adopta para la nueva plantilla una fila por relación, miembros distinguibles H=hombre/M=mujer, identificadores sin repetición de columnas y control/relaciones/derivados únicos. Los diseños A/B y la CLI anteriores permanecen como historial. [Especificación H/M](../08_archivo_historico/dataset_legado/DATASET_HM_DESIGN.md).

## DEC-049 — Instancia relacional y miembros distinguibles H/M, 05-12-2026

**Fuente:** petición explícita del investigador de usar las variables de `Variables.xlsx`, con cada instancia exclusivamente una pareja/relación, `relationship_id` único, sufijos `_H`/`_M` solo en variables personales y sin duplicar derivados, relaciones o control. Aclaración expresa: «H = hombre y M = mujer».

**Confirmado:** plantilla ancha con una sola fila por relación y miembros distinguibles H/M. Las claves compartidas se unifican; `relationship_id`, `person_id_H` y `person_id_M` aparecen una vez. Se conserva identidad personal estable, exclusión de IDs de X, separación T0/T1 y splits person-disjoint. La unicidad de la relación no implica unicidad de cada persona entre relaciones. La decisión precisa DEC-033 para esta representación, conservando la revisión de pares/episodios repetidos.

**Representación técnica diseñada:** 232 columnas y correspondencia con las 153 filas del inventario. Los controles que conservan declaraciones individuales se codifican como un objeto H/M en una sola columna; no es una agregación científica ratificada. Se corrige el nombre direccional duplicado de la fila 153 con trazabilidad y se señalan perfiles/reglas ausentes. [Especificación](../08_archivo_historico/dataset_legado/DATASET_HM_DESIGN.md).

**Impacto:** sustituye posiciones A/B arbitrarias por hombre/mujer en esta nueva plantilla; otras composiciones no están representadas por este formato. Hay que adaptar importación y evaluar el modelado distinguible antes de trasladar suposiciones de intercambiabilidad del prototipo SEM. No se modifican implementación/resultados previos, ni se cierra copia/receta RAS, Q, instrumentos o criterios institucionales. Se conservan diez fases y 296 horas; no se completan F2/F3 ni trabajo científico por generar una plantilla vacía.

## Historial anterior a DEC-049

**Precisión 03-12-2026:** DEC-047 registra ECR-12 como base de apego solicitada para el diseño MVP. Copia/referente, instrucciones T0 y omisiones siguen pendientes; los registros históricos de familia abierta no reabren la dirección elegida ahora. [Diseño](../08_archivo_historico/dataset_legado/DATASET_MVP_DESIGN.md).

**Vigencia 23-11-2026, posterior al acta y a las aclaraciones del investigador:** TIPI-SPA10 por persona, selección estadística de ítems con datos TFG, duración mínima3 meses y ruptura máxima12 meses; T0 anterior al inicio, una observación por par y estudio SEM para Q. RAS7 se mantiene como línea. Copias, ventanaT1 y modelo exacto siguen por concretar. [Consolidación y orden de trabajo](../08_archivo_historico/cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). El prototipo v0.1 es legado de ingeniería y no habilita recogida real.

Fuente de DEC-001 a DEC-027: instrucciones del investigador, recibidas el 2026-09-27. Constituyen acuerdos históricos compatibles con el marco salvo sustituciones posteriores explícitas que se registran aquí. Desde el 2026-10-15 gobierna el [anteproyecto presentado](PROJECT_SCOPE.md); no todos sus detalles aparecen en él. Las recomendaciones de implementación posteriores no cambian su condición.

## Anteproyecto presentado incorporado el 2026-10-15

Fuente: indicación explícita del usuario y PDF V2.1, con hash/páginas en PROJECT_SCOPE. Estado conocido: presentado; no se infiere aprobación administrativa ni fecha exacta de presentación.

| ID | Estado | Decisión | Impacto |
|---|---|---|---|
| DEC-028 | Confirmada | Mantener todo el trabajo bajo la propuesta presentada; registrar posteriores cambios explícitos y su impacto | Prevalece sobre borradores y alternativas previas incompatibles, conservando historial |
| DEC-029 | Confirmada | Título: Predicción de Compatibilidad Relacional y Recomendación de Emparejamientos mediante Aprendizaje Automático Multimodal | Sustituye el título provisional; p. 1 |
| DEC-030 | Confirmada | Diez fases con 35/30/40/40/25/30/20/30/21/25 horas, total 296 | Horas previstas; excluyen preparación de presentación y defensa; sin fechas u horas reales inventadas; p. 4 |
| DEC-031 | Confirmada | Python, NumPy/Pandas, scikit-learn/XGBoost, PyTorch/Torchvision, Matplotlib, Streamlit; Google Forms, Notion, VS Code y Git/GitHub | XGBoost es parte del entorno presentado; demo Streamlit, sin necesidad de FastAPI ni alternativa LightGBM; p. 5 |

Escalas, fórmula del target, ventanas T1 y arquitectura CNN/Hopfield continúan abiertas; PROV-001 a PROV-009 no se dan por resueltas. Los DEC locales no se renumeran para coincidir con Notion: usar su propiedad ID repositorio.

**Ratificación durante la revisión bibliográfica, 15-10-2026:** ante la contradicción del adjunto antiguo, el usuario eligió expresamente «Mantener el anteproyecto presentado». No se adopta atracción inicial con 50–100 personas como tarea principal. La [revisión bibliográfica](../02_bibliografia_y_estado_del_arte/AUDIT.md) mantiene calidad relacional con 250–400 relaciones y visual complementario. CSI se reclasifica como principal por pertinencia; no se cierra por ello su selección ni la agregación del target. Las recomendaciones de Elastic Net, evaluación, matching y transferencia son propuestas para fases posteriores, sin cambios al código científico en esta entrega.

| ID | Decisión confirmada |
|---|---|
| DEC-001 | Se predice calidad relacional esperada para dos desconocidos. |
| DEC-002 | Solo variables T0 pueden utilizarse como inputs. |
| DEC-003 | Cada observación representa una relación histórica. |
| DEC-004 | Objetivo de aproximadamente 250–400 relaciones. |
| DEC-005 | Histórico: un único formulario por pareja; **precisada y sustituida por `DEC-054`/`DEC-058`** (dos envíos individuales separados vinculados por código en custodia). |
| DEC-006 | Dentro del formulario cada miembro responde personalmente sus secciones. |
| DEC-007 | Documentar el posible sesgo de rellenar el formulario conjuntamente. |
| DEC-008 | Se aceptan relaciones actuales y finalizadas. |
| DEC-009 | Se espera desequilibrio a favor de actuales; analizar survivorship bias. |
| DEC-010 | Histórico: mínimo de un mes, **sustituido por DEC-039: tres meses** el23-11-2026. |
| DEC-011 | **Precisado por DEC-032:** T0 anterior al inicio, reconstruido retrospectivamente. |
| DEC-012 | La reconstrucción retrospectiva introduce recall e hindsight bias. |
| DEC-013 | Target calidad_relacion_0_100 observado en T1. |
| DEC-014 | Duración, satisfacción, confianza, compromiso y ruptura no son inputs. |
| DEC-015 | Núcleo psicológico: Big Five, apego, autonomía y gestión de conflicto. |
| DEC-016 | Valores, proyecto vital, estilo de vida y expectativas son principales. |
| DEC-017 | Generar features explícitas del par. |
| DEC-018 | Preferencias permiten ajuste A→B y B→A. |
| DEC-019 | MBTI, Eneagrama, signos zodiacales y equivalentes no son predictores principales. |
| DEC-020 | Histórico: aproximadamente 20–40 participantes visuales; **sustituida por `DEC-069`** (40–80 personas, 1 foto por participante, borrado al cierre). |
| DEC-021 | Atractivo físico inicialmente de 1 a 5. |
| DEC-022 | Compatibilidad y atracción mutua son señales distintas. |
| DEC-023 | CNN con transfer learning. |
| DEC-024 | Hopfield tiene un papel experimental en la fase final. |
| DEC-025 | Hopfield debe compararse con rankings más simples. |
| DEC-026 | Resultado final: investigación y aplicación sencilla. |
| DEC-027 | Train y test deben ser person-disjoint. |

## Decisiones técnicas de esta iteración

| ID | Estado | Elección y motivo | Alternativa / condición de revisión |
|---|---|---|---|
| TEC-001 | Implementada | Agrupar componentes conexas del grafo de personas antes de CV | GroupKFold por relationship_id no evita personas compartidas |
| TEC-002 | Implementada | Simetría por entrenamiento con ambas orientaciones y promedio de predicciones | Representación invariante pura; comparar más adelante |
| TEC-003 | Implementada | Contrato cerrado y lista positiva de T0 con linaje | Nunca inferir inputs como todas las columnas salvo target |
| TEC-004 | Implementada | Pipelines de imputación/encoding/escalado dentro de cada train | Ningún ajuste global previo a CV |
| TEC-005 | Implementada | No publicar datos ni modelos reales; artefactos locales excluidos | Publicar únicamente agregados revisados |

## Decisiones científicas provisionales — corte histórico anterior al acta completada

**Historial:** candidaturas y estados descritos a continuación corresponden a la preparación previa. Para la vigencia actual consultar DEC-032–043 al final; PROV-001/002 están sustituidas como dirección prioritaria.

Documento de preparación del 2026-10-21: [TUTOR_DECISION_BRIEF](../08_archivo_historico/cortes_anteriores/TUTOR_DECISION_BRIEF.md). Sus identificadores DT01–DT08 organizan la discusión; no son decisiones DEC nuevas. PROV-001–009 conservan su estado. En ese corte inicial todavía no se había comunicado una reunión ni nuevos acuerdos del tutor. El usuario comunicó su revisión el 20-11-2026; véase la ratificación y lectura del acta del 23-11 al final del registro.

| ID | Recomendación provisional | Alternativas y motivo | Cierre necesario |
|---|---|---|---|
| PROV-001 | Priorizar documentalmente Q_A = 100·(S_A+S_B)/2 si se acuerda satisfacción media bilateral; H/G/mínimo como sensibilidad | F1.05, 26-10-2026: matiza la candidatura histórica H; significado del índice, compensación, ceros y origen explícitos. H sigue implementada en v0.1, sin cambio operativo ni validación psicológica inferida | Acordar estimando, instrumento/copia, normalización, omisiones, ventana, regla principal y sensibilidad con el tutor antes del análisis |
| PROV-002 | Mantener BFI-2-S español de 30 ítems como candidato para cinco dominios | F1.02, 24-10-2026: evidencia española y claves documentadas; XS/TIPI alternativas por carga y completo si cabe. No usar facetas sin justificación y resolver incidencia de clave | Acordar versión/copia, instrucciones retrospectivas, omisiones y carga con el tutor; no se adopta ni implementa aún |
| PROV-003 | Priorizar documentalmente Spanish ECR-12 (2020) si se busca apego romántico previo; ECR-RS general9 como alternativa de alcance amplio | F1.03, 24-10-2026: distinguir bloque general9 y global compuesto de vínculos; no medir apego desarrollado con esta pareja como T0. No hay selección operativa | Acordar constructo, versión/copia española, instrucciones retrospectivas, rango, omisiones y carga con el tutor |
| PROV-004 | Priorizar para discusión y piloto la línea española de RAS de siete ítems; CSI-4 sigue como alternativa | Recomendación documental de F1.04, 23-10-2026; antecedentes españoles frente a variación 5/7 puntos. No hay comparación directa que demuestre superioridad. CSI más largo sigue como alternativa si procede | Formulario/versionado exacto, condiciones de uso, ventana temporal y acuerdo del tutor; no se adopta ni implementa aún |
| PROV-005 | F1.06 (02-11-2026): T0 anterior al inicio, recordado; discutir actual/pre-ruptura con anclajes explícitos y no recuerdo. Treinta días pre-final solo como concreción candidata de último mes | A/B/C/D: por estado, intervalo reciente de igual longitud, tramo común desde inicio o global; cambian estimando, recuerdo y población evaluable. Igual duración no prueba equivalencia | Tutor antes de recoger: instrumento/ventana, referencia A-B, metadatos y piloto; no adoptada |
| PROV-006 | Ratificada por DEC-044 el 24-11: 18+ al inicio y al responder | Antecedente del prototipo; el contrato real debe implementar sin inferir techo de edad | Confirmada en edad por el investigador; condiciones institucionales por cerrar |
| PROV-007 | Rango esperado de 20–30 minutos por pareja en sesión | Reducir bloques opcionales tras medir tiempo real | Piloto; tiempo aún no medido |
| PROV-008 | Códigos personales aleatorios estables entre relaciones, separados de contacto | Una sola relación por persona simplifica enlace pero restringe estudio | Protocolo de seudonimización |
| PROV-009 | Distancias/coincidencias descriptivas y ajuste de preferencias con igual peso | Aprender interacciones en train; no afirmar compatibilidad psicológica a priori | Validación experimental |

Cuando llegue una decisión del tutor: añadir fecha, motivo, fuente y decisiones sustituidas; actualizar QUESTIONS_TUTOR, ROADMAP, contrato/formulario, tests y experimentos afectados. No reetiquetar retrospectivamente una decisión provisional como confirmada sin registro.

### Revisión documental de PROV-004 — 23-10-2026

Se completa [F1.04, comparación de satisfacción](../02_bibliografia_y_estado_del_arte/SATISFACTION_INSTRUMENT_COMPARISON.md), a petición del investigador. La candidatura inicial era CSI-4 frente a RAS, recogida el 21-10-2026 en DT01. La revisión propone priorizar la línea española de RAS para discusión/piloto por cercanía poblacional y antecedentes diádicos, manteniendo CSI-4 como alternativa. Se identifican versiones RAS de cinco/siete ítems y cinco/siete categorías; evidencia española reciente de CSI-4 de distinto alcance; y ausencia de validación retrospectiva verificada. No es un cambio de alcance ni un acuerdo de selección. PROV-004, PROV-005 y PROV-001 siguen abiertas; no se cambia el formulario, el contrato ni el código científico. La comparación se entrega en la tarea existente de Notion y se enlaza desde el estado del arte y el cierre de instrumentos. Los materiales del tutor del 21-10-2026 conservan su fecha e historial; esta es una adenda posterior.

### Revisión documental de PROV-002 — 24-10-2026

Se completa [F1.02, comparación de personalidad](../02_bibliografia_y_estado_del_arte/PERSONALITY_INSTRUMENT_COMPARISON.md). La candidatura inicial de BFI-2-S se mantiene y se concreta en la edición española de 30 ítems y cinco dominios. Se incorpora Gallardo-Pujol et al. (2022), formularios y claves oficiales en español, contraste S/XS/TIPI y referencia al completo. La clave de facetas del formulario S contiene una posible inconsistencia que se señala sin corregirla; no afecta al recuento de dominios verificado. No se declara válida la reconstrucción retrospectiva, no se elige instrumento ni se modifica el código científico. La recomendación y las condiciones de cierre se registran en la tarea y documentos existentes; PROV-002 permanece abierta y F1 conserva 35 horas previstas.

### Revisión documental de PROV-003 — 24-10-2026

[F1.03](../02_bibliografia_y_estado_del_arte/ATTACHMENT_INSTRUMENT_COMPARISON.md) compara ECR-RS y alternativas. La candidatura inicial era ECR-RS global (DT03, 21-10-2026). Se matiza con una prioridad documental de Spanish ECR-12 de Guzmán-González et al. (2020), contrastado con su forma/puntuación de 2023, si el constructo buscado es romántico y anterior a la relación. ECR-RS general directo de nueve ítems sigue como alternativa distinta para relaciones cercanas en general; no se confunde con promediar varios vínculos. Se identifican límites de edad, población, traducción y retrospectividad, y una discrepancia de etiquetas en la publicación española de preadolescentes. PROV-003 continúa abierta: no se elige escala, no se modifica el formulario definitivo ni el código científico y no se añade una nueva decisión DEC. La comparación y los enlaces se guardan en la tarea existente, Estado del arte y preparación del tutor.

## Organización bibliográfica del 2026-10-21


Por petición del investigador se remodela Tema en la base de Notion existente: una de siete áreas por documento y Subtemas multiselección para conceptos transversales. Las 42 referencias quedan clasificadas y se conservan sus notas, lectura y demás metadatos. Criterios, correspondencia previa y comprobación en [NOTION_TAXONOMY](../02_bibliografia_y_estado_del_arte/NOTION_TAXONOMY.md). Es una decisión de organización documental; no cierra PROV-001–009, no añade decisiones científicas DEC ni convierte lecturas pendientes en trabajo completado.

## Organización operativa de F1 — 22-10-2026

El investigador solicita identificar y añadir las tareas concretas de F1 en la base existente, con una explicación sencilla. Se añade «Qué hay que hacer», se crean 17 tareas y se reutilizan cuatro de revisión/cierre, conservando sus estados e historial. Las tres tareas metodológicas compartidas mantienen F2 y añaden F1. Se usan las opciones vigentes de Estado, Prioridad y Área y se enlazan dependencias y capítulos existentes. [Desglose verificado](../08_archivo_historico/cortes_anteriores/F1_TASKS.md). Es planificación de trabajo autorizada, sin decisiones científicas DEC nuevas ni cierre de PROV-001–009. Se mantienen diez fases, 296 horas previstas y 35 para F1.

## Trazabilidad de trabajo y recomendaciones en Notion — 24-10-2026

Por petición explícita del investigador se actualiza el estado de trabajo del panel, F1/F2 y el registro del periodo, enlazando F1.10, F1.02, F1.03 y F1.04. Se incorporan a la base existente las fichas [PROV-002](https://app.notion.com/p/403512f7b51281c58b38c3bec835b7db), [PROV-003](https://app.notion.com/p/403512f7b512815bbea1e460f7f6b31e) y [PROV-004](https://app.notion.com/p/403512f7b5128138b2dec3350b9bca0c), todas Provisional, conservando los mismos ID locales y su evolución del 21 al 24 de octubre. No son nuevos acuerdos DEC ni respuestas del tutor. El cierre mantiene sus tres criterios pendientes.

F1.05 pasa de Bloqueado a Siguiente al estar completada su única dependencia registrada, F1.04. Se documenta motivo y fecha; el cambio permite preparar alternativas, sin iniciar/completar la tarea ni elegir Q. Las demás tareas conservan sus estados. [Informe de trazabilidad y comprobación](../08_archivo_historico/cortes_anteriores/NOTION_TRACEABILITY_2026-10-24.md) y [registro en Notion](https://app.notion.com/p/403512f7b512810e8abde80e6de5bce9). Se mantienen alcance y presupuesto; no se registra una reunión ni horas realizadas.

## Matriz conceptual y temporal de F1.01 — 24-10-2026

Se completa [F1.01](../08_archivo_historico/dataset_legado/CONSTRUCT_TIME_MATRIX.md): 33 filas conceptuales y 225 variables trazadas, separando referencia temporal y administración prevista, información personal y del par, resultados y controles. El [informe en Notion](https://app.notion.com/p/403512f7b51281e4937bcb2dd3a15665) y el [anexo](https://app.notion.com/p/403512f7b512818d992cd3856fa9bc53) están enlazados desde la tarea. No se añade un DEC nuevo ni se cierran PROV-001–009. Las propuestas de instrumentos y agregaciones conservan su estado y procedencia.

Se documentan tensiones que requieren trabajo posterior: anterior/al comienzo, texto generado «apego global», orientación de puntuaciones, preguntas propias y redundancias, armónica/ventana rígidas del prototipo frente a decisiones abiertas, y metadatos de recuerdo/versiones aún insuficientes. F1.06 y F1.09 pasan de Bloqueado a Siguiente porque su única dependencia era F1.01. La matriz no las inicia ni completa; tampoco cambia esquema, features, Q, scoring, instrumentos o el formulario. Metodología y Diseño del dataset reciben aportes parciales en Borrador, pendientes de revisión del tutor.

## Revisión documental de PROV-001 — F1.05, 26-10-2026

Se entrega [F1.05](../06_modelos_y_variable_objetivo/TARGET_AGGREGATION_COMPARISON.md), disponible en [Notion](https://app.notion.com/p/405512f7b51281b0a67dcf0870346a66) y [anexo/CSV](https://app.notion.com/p/405512f7b51281159972d8770d8f5f90). La candidatura anterior era Q=100·H(S_A,S_B), preservada en la implementación y corridas v0.1. La revisión propone priorizar documentalmente A si se acuerda satisfacción media bilateral; H/G/mínimo pasan a sensibilidad con significados diferenciados. Si se quiere representar al miembro menos satisfecho, mínimo es la alternativa más directa. No es una selección aprobada, no se añade un DEC nuevo y PROV-001 sigue abierta.

Se conservan S_A/S_B y se propone describir su discrepancia como T1, nunca input. No se imputan satisfacciones ni se elige fórmula por menor error. Normalizar primero con límites teóricos fijados define el índice; recodificar escala y límites conjuntamente lo conserva, mientras agregar nativamente primero puede definir otra H/G. La reciprocidad de preferencias no valida agregar satisfacción.

La [ficha PROV-001](https://app.notion.com/p/405512f7b51281e7b49dca345f305814) registra problema, motivo, alternativas, historia e impacto. Cierre de target/ventana sigue Pendiente tutor; instrumentos y ventanas continúan abiertos. Cambiar la fórmula en el futuro requiere acuerdo, versionado y validaciones coherentes, sin alterar retrospectivamente el prototipo. Se registra también una [precisión del CSI original](../02_bibliografia_y_estado_del_arte/CORRIGENDUM_CSI_2026-10-26.md), sin cambiar su clave o selección.

## Desarrollo documental de PROV-005 — F1.06, 02-11-2026

Se completa [informe F1.06](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md), en [Notion](https://app.notion.com/p/40c512f7b512814085f2fde17bf2219e). Se conserva como antecedente la propuesta actual al responder/último mes pre-ruptura. Se precisa la frontera T0 anterior al inicio y se comparan cuatro alternativas T1. La concreción de 30 días completos pre-final excluyendo el día de ruptura es candidata, no regla aprobada ni equivalencia con mes natural. Si se desea etapa común hay que elegir y justificar un tramo desde inicio, con sus efectos en población/estimando. La referencia por estado exige límites y análisis diferenciados si son viables.

Se incorpora [PROV-005](https://app.notion.com/p/40c512f7b512816080a5fc5a72fef883) a la base existente con idéntico ID, Estado Provisional y sin reunión origen. No se añade un DEC científico confirmado ni se cierran Q09/Q15. Las dos ampliaciones de memoria se usan a nivel de resumen, sin alterar el corpus histórico de 42 ni estados de lectura. Contrato, scorer, generador y corridas v0.1 conservados. Cambios de formulario, metadatos e importador esperan acuerdo/versionado.

## Ratificación bilateral del investigador — 23-11-2026

El investigador confirma en esta conversación: «Nos quedamos con la propuesta de ambos responden». Se ratifica DEC-006 para el estudio principal: cada miembro aporta sus propias respuestas y satisfacción de una misma relación, con la referencia temporal que se acuerde. Se mantienen la unidad relacional y los acuerdos compatibles DEC-003/005/008; no se crea un identificador duplicado ni se adopta la alternativa de informante único. [Ratificación en Notion](https://app.notion.com/p/3ea512f7b512812191bbfe7dce84b26d).

El usuario comunicó el 20-11 que había realizado la revisión con el tutor. El [acta](https://app.notion.com/p/405512f7b5128167891acd7db4a12746), consultada el 23-11, contiene anotaciones y conserva todos los estados Pendiente; fecha exacta de reunión/asistentes no informados. Sus menciones a TIPI-SPA20, selección de ítems, ecuaciones estructurales, ventanas, muestreo, algoritmo genético y posible omisión del piloto necesitan concreción antes de su adopción. La confirmación de ambos informantes no cierra esos puntos, las PROV o los criterios de tareas. Evidencia (`BILATERAL_CONFIRMATION_2026-11-23.json`, *histórico en Git `4753e25`*).

## Avance documental autónomo — 23-11-2026

Por autorización del investigador para avanzar en las tareas que no requieran decisiones nuevas, se preparan las ocho entregas F1.07/08/09/11/12/13/14/15 y los borradores parciales F1.16/F1.17. El [índice de entregas](../08_archivo_historico/cortes_anteriores/F1_TASKS.md) y el registro de ejecución (`F1_EXECUTION_LOG.json`, *histórico en Git `4753e25`*) conservan resultados, verificaciones y estado de sincronización. Completar criterios de un informe documental no confirma su selección científica ni cierra F1.

La fuente del núcleo bilateral es el mensaje explícito del investigador del 23-11, «Nos quedamos con la propuesta de ambos responden», ya registrado en DEC-006 y su evidencia (`BILATERAL_CONFIRMATION_2026-11-23.json`, *histórico en Git `4753e25`*). Este avance no añade DEC ni convierte PROV-001–009 o las notas del acta en acuerdos confirmados. No se adoptan TIPI-SPA20, selección de ítems, SEM, otra ventana/duración, cuotas, un genético o la supresión del piloto por inferencia.

Se documentan [inclusión](../03_diseno_metodologico_y_datos/INCLUSION_AND_RECRUITMENT_PROPOSAL.md), [identidad](../03_diseno_metodologico_y_datos/IDENTITY_AND_SPLIT_PROTOCOL.md), [auditoría T0/PAIR](../08_archivo_historico/dataset_legado/VARIABLE_PAIR_FEATURE_AUDIT.md), [preguntas/experimentos](../07_arquitectura_y_experimentos/RESEARCH_EXPERIMENT_MATRIX.md), [evaluación y congelación](../07_arquitectura_y_experimentos/EVALUATION_AND_FREEZE_PLAN.md), [sesgos](../07_arquitectura_y_experimentos/BIAS_AND_GENERALIZATION_PLAN.md), [visual/ranking/Hopfield](../07_arquitectura_y_experimentos/VISUAL_RANKING_HOPFIELD_QUESTIONS.md) y [gestión de datos](../05_etica_y_privacidad/DATA_MANAGEMENT_PROTOCOL_DRAFT.md). La congelación real sigue pendiente, con execution_ready=false; la consulta institucional queda redactada sin destinatario específico confirmado ni envío. F1.16/F1.17 permanecen bloqueadas por los cierres científicos/institucionales. No se cambian contratos, Q operativa, fuentes T0/T1, corridas o alcance; las verificaciones nuevas son de ingeniería con ejemplos ficticios.


## Acuerdos comunicados mediante acta — registro 23-11-2026

Fuente: [acta rellenada](https://app.notion.com/p/405512f7b5128167891acd7db4a12746) y respuestas explícitas del usuario. Fecha real de reunión no comunicada. El corte de notas Pendiente anterior se conserva como historial; el nuevo corte tiene22Revisado y R23Pendiente.

| ID | Decisión vigente | Procedencia | Impacto y pendiente |
| --- | --- | --- | --- |
| DEC-032 | Las entradas T0 deben referirse a antes del inicio de la relación, mediante autorrespuesta retrospectiva. | R05 | Precisa DEC-011; no transforma el diseño en prospectivo ni fija una ventana previa de meses. |
| DEC-033 | Cada par no ordenado A/B aporta una sola observación de relación histórica. | R08 | Concreta DEC-003 y Q14; la precedencia ante envíos repetidos y reconciliaciones se especificará en importación. |
| DEC-034 | Mantener códigos personales aleatorios estables entre relaciones y custodia separada de ML; IDs excluidos de X. | R10 | Adopta el diseño de PROV-008; emisión, recuperación, roles y soporte de Forms requieren implementación. |
| DEC-035 | Desarrollar y evaluar un modelo de medida/ecuaciones estructurales como vía para obtener Q, conservando satisfacción bilateral como operacionalización de partida. | R01 y R02 | Nueva dirección metodológica; no hay modelo identificado ni fórmula aprobada. A/H/G/mínimo quedan como antecedentes o comparadores; H solo operativa en ingeniería v0.1. |
| DEC-036 | Cambiar la dirección de BFI-2-S30 a TIPI-SPA de diez ítems por persona (veinte por díada). | R03 y aclaración explícita del usuario 23-11-2026 | Sustituye la candidatura principal de PROV-002. Deben fijarse copia española, clave, omisiones e instrucciones retrospectivas; no se inventa una versión de veinte ítems por persona. |
| DEC-037 | Mantener la propuesta actual de RAS española de siete ítems como línea de satisfacción a integrar en el diseño. | R02; referente contextual de agenda R02/PROV-004/F1.04, no mención literal de RAS-7 | Ratifica la dirección de PROV-004, con copia, anclajes, clave, omisiones y referencia temporal todavía por fijar. El encargo posterior de reducción no crea una RAS abreviada validada. |
| DEC-038 | Investigar y realizar selección estadística de ítems con los datos del TFG para reducir la carga de personalidad, apego y satisfacción. | R04, extras y aclaración explícita del usuario 23-11-2026 | Requiere recoger un pool candidato y definir criterios; selección de predictores solo dentro de train, y desarrollo del target con calibración/validación explícita. Una forma reducida resultante será experimental. |
| DEC-039 | Incluir relaciones con duración mínima de tres meses; si finalizaron, máximo doce meses desde la ruptura al responder. | Extras y aclaración explícita del usuario 23-11-2026 | Sustituye el mínimo histórico de un mes de DEC-010. No define el periodo T1 evaluado ni elimina recall bias; el contrato v0.1 es legado y necesita migración antes de datos reales. |
| DEC-040 | Mantener las preguntas propias/características del par, plan analítico y tratamiento de sesgos existentes; conservar separación T0/T1, personas disjuntas y preprocesamiento/selección dentro de entrenamiento. | R14, R15 y R16 | Mantener la dirección no adopta automáticamente los nuevos borradores del agente ni parámetros no acordados. Estratificación se estudiará subordinada a dependencia de personas. |
| DEC-041 | Preparar la consulta y documentación para el cauce de investigación humana de la UMA, incluida versión de entrega y publicación. | R11 y R22 | El acuerdo encarga una acción; no constituye aprobación ética ni autorización para recoger o publicar. La actualización no envía mensajes. |
| DEC-042 | Esperar para concretar visión, ranking/fusión, asignación, Modern Hopfield y demo; retomarlos en sus fases una vez estabilizada la recogida principal. | R17–R21 | No se eliminan OBJ-05/06/07 ni F6–F9 del anteproyecto; siguen 296 horas previstas y arquitecturas abiertas. |
| DEC-043 | Incorporar el algoritmo genético como comparador por especificar en la línea de recomendación/asignación, frente a ranking/Hopfield y matching cuando corresponda. | Acción extra del acta | No se interpreta automáticamente «clasificación» como una tarea supervisada ni se selecciona un genético. Antes: objetivo, representación, restricciones, datos, presupuesto y baseline común. |

PROV-002 (BFI principal) y PROV-001 (A principal) quedan sustituidas como dirección prioritaria, con su historia conservada. PROV-004 se ratifica en la línea RAS7; copia y aplicación pendientes. PROV-008 se acepta como diseño de identidad, con implementación/custodia pendientes. PROV-005 queda resuelta solo en T0 y elegibilidad, no en ventana T1. PROV-003 sigue abierta para apego/pool. Las propuestas de omitir piloto o recoger categorías sensibles no se adoptan por inferencia.



## Confirmaciones para el expediente ético — 24-11-2026

| ID | Estado | Decisión y fuente | Impacto |
| --- | --- | --- | --- |
| DEC-044 | Confirmada | El investigador confirma personas de 18 años o más al inicio de la relación y al responder | Cierra PROV-006 en edad; no fija techo de edad ni criterio clínico. La casilla oficial >18 se aclara en texto como 18+ |
| DEC-045 | Confirmada | El investigador confirma recogida exclusivamente enEspaña | Delimita territorio de participación, no ubicación del proveedor ni ausencia de transferencias |

Confirma también no haber iniciado invitaciones/reclutamiento/piloto real a24-11. Es estado comunicado, no decisión científica ni resolución institucional. Identificación administrativa: Antonio Vera Bermán, a.vera.3@uma.es, GradoIngInformáticaPlan2010,ETSIIUMA. Las normas oficiales asignan tutor como IPfirmante; la hoja oficial identificaUMAresponsableQ2918001E eIPinterno. DNI/firmas quedan para completar localmente. [Preparación del expediente](../08_archivo_historico/expediente_uma_2026_11/UMA_APPLICATION_PREPARATION_2026-11-24.md). La propuesta de tramitar primero tabular y consultar ampliaciónvisual no elimina objetivos ni se convierte aquí en decisión científica nueva.

## Especificación de DEC-036/038 — 25-11-2026

F1.19 completa la entrega documental: [Informe F1.19](../03_diseno_metodologico_y_datos/F1_19_ITEM_SELECTION_PROTOCOL.md), fuente TIPI-SPA v2 con clave/omisiones propuestas, pool candidato y separación de medir constructos, predecir Q y construir Q. No se añade una decisión científica confirmada. La selección hacia atrás por grupos A/B, Ridge alpha10, cobertura y reglas de evaluación son propuestas para congelar antes de datos, no acuerdos atribuidos al tutor. El banco de29 posiciones/58 respuestas es condicionado a copias ECR/RAS y no es la carga completa de Forms.

Se mantienen DEC-032–045 y las preguntas pendientes: RAS exacta/anclajes/clave; referente/copia de apego; instrucciones y omisiones; Q/F1.18 y T1/F1.20. La discrepancia documental de RAS se conserva con fuentes, sin adoptar una escala de otro país o rango por inferencia. Tres criterios documentales cumplidos; ninguna forma breve seleccionada o validada. [Entrega en Notion](https://app.notion.com/p/423512f7b51281dca993ee4f5c315c25).

## Desarrollo de DEC-035 — 01-12-2026

[Informe F1.18](../08_archivo_historico/exploracion_sem_pls/F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md) especifica CFA bilateral y Q compartido bajo ambas cargas superiores 1 y componentes específicos no correlacionados. F1.18 completa tres criterios documentales con comprobación estructural ficticia (siete rangos/once checks PASS). No hay SEM ordinal con personas, target ratificado o validación psicológica. No se crea nueva DEC confirmada ni se atribuye al tutor la parametrización propuesta. Copia/ancla RAS, estimando y T1 siguen por ratificar; A/H no se activan como fallback. [Notion](https://app.notion.com/p/429512f7b51281c686dcd44abe96c22f?pvs=204).

## Precisión de PROV-005 y desarrollo de DEC-039 — 01-12-2026 (F1.20)

El investigador selecciona explícitamente el 01-12 como propuesta de trabajo los últimos 30 días comunes, hasta R0 si vigente o ruptura E si terminó. PROV-005 se precisa y conserva Provisional para el protocolo global; reglas de calendario/extremos/episodios, copia/adaptación RAS/Q y comparabilidad deben formalizarse. [Informe F1.20](../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md) · [elección literal](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/USER_WINDOW_SELECTION_2026-12-01.json) · [Notion](https://app.notion.com/p/429512f7b51281cc9864d50cbd212417?pvs=204). No se añade nueva DEC científica confirmada ni se atribuye acuerdo del tutor. 3/12 siguen confirmados; meses naturales / intervalo `[ancla−30, ancla)` y R0 previo son propuestas operativas.

32 casos ficticios y 18 comprobaciones de calendario PASS; 17 textos y 35 casos de decisión, sin Forms real/personas/contrato modificado. Fechas aproximadas pueden mantener ancla de evento si ambos reconocen periodo y todos los valores plausibles pasan filtros. 12 meses en la fecha real de CADA respuesta; no día 15, proxy o consenso de satisfacción.


## DEC-046 — Calendario de entrega y defensa 2027

**Confirmado por el investigador** en la revisión iniciada el 2 de diciembre de 2026: febrero corresponde a la entrega; la defensa será en marzo. Segundo llamamiento: solicitud y memoria del **8 al 19 de febrero de 2027**, informe del tutor hasta el **23 de febrero** y defensa del **8 al 18 de marzo**. El día individual sigue por asignar. [Calendario oficial ETSI Informática](https://www.uma.es/etsi-informatica/info/162386/calendario-tfg-2026-27/) y aclaración literal (`SCHEDULE_AND_USER_CLARIFICATION.json`, *histórico en Git `4753e25`*). [Registro Notion](https://app.notion.com/p/42a512f7b51281d58cb2eb2046a85aa8).

**Impacto:** separar entrega de defensa y conservar margen de revisión. Borrador completo el 31 de enero es una meta interna propuesta; no es un plazo oficial o un compromiso acordado del tutor. Las 296 horas son el presupuesto original, no horas restantes. No cambian objetivos, entregables, fases ni metodología por esta decisión administrativa. [Revisión y plan condicionado](../08_archivo_historico/cortes_anteriores/PROJECT_REVIEW_2026-12-02.md).


## Registro de planificación — Desglose de F2, 03-12-2026

**Fuente:** petición explícita del investigador de consultar los pendientes de F1, dividir el trabajo de F2 y añadir las tareas a Notion. Se concreta el trabajo dentro de la fase presentada, sin adoptar nuevas decisiones científicas ni alterar los siete objetivos, cuatro entregables, diez fases o 296 horas.

**Aplicación:** [F2_TASKS](F2_TASKS.md) y la fase existente de Notion reúnen once tareas operativas (cinco reutilizadas y seis nuevas F2.04–09), más dos cierres compartidos con F1. Se distinguen banco candidato, instrucciones, consentimiento, entorno autorizado, integración de versión candidata, comprobación con ficticios, piloto y corrección/congelación. Las dependencias se actualizan para que la captación de F3 espere a la versión de recogida. No se fijan copias de instrumentos, Q, cuenta, plazos de conservación, fechas ni horas reales por inferencia.

**Impacto:** F1/F2 permanecen En progreso y conservan 35/30 horas previstas; no son horas restantes. F1 sigue con tres cierres abiertos. Se conservan estados e identificadores anteriores, sin duplicar bases ni restaurar la tarea de instrumentos eliminada. Consulta de vuelta: 49 tareas activas, dependencias sin ciclos o destinos ausentes. Evidencia (`F2_TASK_BREAKDOWN_VERIFICATION_2026-12-03.json`, *histórico en Git `4753e25`*).

## DEC-047 — Base ECR-12 del diseño del dataset, 03-12-2026

**Fuente:** petición explícita del investigador de diseñar el dataset mínimo con T0 de contexto personal, apego basado en ECR12 y TIPI10; T1 acorde a RAS7 y resultados posteriores; deseos, preferencias, conducta y ajuste del par; utilizar informe/anexo F1.01 y mostrarlo en un apartado nuevo de Notion.

**Confirmado:** ECR-12 es la base de apego de este diseño, precisando la dirección antes abierta de PROV-003. TIPI10 y RAS7 mantienen los acuerdos previos. **Pendiente:** copia específica, referente, adaptación T0, omisiones y condiciones de aplicación. No se atribuye al investigador o tutor la clave concreta de una copia todavía no ratificada ni una validación retrospectiva.

**Desarrollo propuesto:** [diseño 0.2-draft](../08_archivo_historico/dataset_legado/DATASET_MVP_DESIGN.md), [metadatos y plantillas](../08_archivo_historico/dataset_legado/dataset_mvp/README.md) y [apartado Notion](https://app.notion.com/p/42b512f7b5128115b8fed759185290dc). Núcleo/reserva, categorías y nuevas preguntas/derivados son propuestas para revisión, no selección empírica ni autorización de eliminar el pool inicial de DEC-038. Las 225 correspondencias históricas se conservan; el anexo Notion actual contiene 214 filas y se documentan sus once ausencias, sin reparar fuentes históricas por inferencia.

**Impacto:** sin cambio de siete objetivos, cuatro entregables, diez fases o 296 horas. No se modifica la CLI/contrato v0.1, no se produce Q ni se recoge o valida con personas. F2.03/F2.04 reciben el enlace preparatorio y conservan estados/criterios. [Decisión en la base existente](https://app.notion.com/p/42b512f7b51281bfb02ce451e2b0e489); PROV-003 conserva Provisional solo para la concreción pendiente.

## DEC-048 — Desarrollo del modelo SEM con el dataset propuesto, 03-12-2026

**Nota posterior 05-12-2026:** el diseño H/M de DEC-049 requiere revisar las hipótesis de intercambiabilidad antes de trasladar este prototipo a la nueva estructura. Esta anotación no cambia la implementación o resultados históricos.

**Fuente:** petición explícita del investigador: «Quiero usar ecuaciones estructurales SEM para este proyecto. Realiza el modelo con los datos propuestos en el proyecto».

**Confirmado:** desarrollar un modelo SEM concreto apoyado en el diseño MVP, dando continuidad a DEC-035. **Propuesto, no ratificado por el tutor:** medición ordinal intercambiable de RAS A/B y SEM estructural compacto con cinco T0 simétricos (medias de ansiedad, evitación y estabilidad emocional, diferencia de estabilidad e intereses Jaccard). Se conservan el banco y los demás predictores para comparadores; no es una reducción empírica validada.

**Implementación:** [modelo y ecuaciones](../06_modelos_y_variable_objetivo/SEM_MODEL.md), `src/tfg/sem/ordinal.py`, demo sintética aislada y pruebas. Backend experimental de máxima verosimilitud marginal probit mediante cuadratura; no se atribuye WLSMV/robustez a esta implementación ni se reemplaza automáticamente la ruta candidata de F1.18. El calibrador del target solo recibe T1; la calibración estructural condicionada a T0 tiene prohibido producir etiquetas Q. Sin clip 0–100 o contingencia H.

**Impacto:** desarrolla F1/F2/F4/F5/F10 dentro de los siete objetivos, cuatro entregables, diez fases y 296 horas originales. No modifica la CLI/contrato v0.1, PDF firmado, captación o expediente institucional. No existen datos reales para estimar resultados; el ajuste ficticio solo verifica ingeniería. Copia RAS/ancla/omisiones, interpretación de Q, elección final del estimador, protocolo, recuperación ordinal, dependencia e invariancia permanecen pendientes. No se asignan horas reales ni se completan el cierre de Q o F2.03 por este prototipo.
