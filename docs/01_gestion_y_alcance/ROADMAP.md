# Plan de trabajo bajo el anteproyecto presentado

**30-12-2026 · Cierre técnico del ensayo operativo P4 y consolidación documental R1 (`DEC-074`–`DEC-077`).** Se completa la validación operativa `P4` en entorno `TEST` ficticio sobre Formulario A v1.2 (OAuth de lectura real en `TEST`, `X` de `6 × 49` → `5 × 49` tras retirada de E1, 6 destinos `VERIFICADO`, copia completa cifrada `.tfgbkp`, bloqueo sin diario vigente y restauración de nueva generación; [acta histórica P4](../04_formulario_y_custodia/P4_ACTA_ACEPTACION_TECNICA.md)) y se consolida toda la documentación de custodia y datos en lenguaje claro en `docs/04_formulario_y_custodia/` ([guía de entrada](../04_formulario_y_custodia/README.md), [arquitectura](../04_formulario_y_custodia/ARQUITECTURA_CUSTODIA_Y_FLUJO.md), [diccionario de 49 variables](../04_formulario_y_custodia/DICCIONARIO_DATOS_Y_49_VARIABLES.md), [trazabilidad y validación](../04_formulario_y_custodia/MATRIZ_TRAZABILIDAD_Y_VALIDACION.md) y [riesgos/checklist de apertura](../04_formulario_y_custodia/RIESGOS_Y_CHECKLIST_APERTURA.md)). Batería automatizada: **314 pruebas y 15 subpruebas**. **PRODUCCIÓN permanece bloqueada** (`0` participantes reales) hasta cerrar las reservas técnicas (permisos/propietario Windows en archivos nuevos, unidad C, copias en soporte físico externo, autoridad antirretroceso), las ratificaciones del tutor (`PEND-01`–`07`) y las autorizaciones institucionales (`CEUMA`/`UMA`/`DPD`). Se conservan intactas las 10 fases y las **296 horas previstas**; este hito es ingeniería y consolidación documental y no marca trabajo científico real como completado.

**28-12-2026 · Integración de custodia persistente SQLite, recepción incremental simulada y flujo `TEST` (`Forms JSON → X/y`, Entregas 1–3).** Se consolidan en el repositorio las tres entregas de ingeniería en entorno **`TEST`** con material 100 % ficticio (`0` participantes reales): (E1) custodia persistente SQLite + diario externo bajo HMAC-SHA-256, roles `H`/`M` (`DEC-072`), control `Q14`, copias firmadas `.mac` y restauración verificada (`configs/custodia_piloto.sql`, `src/tfg/custodia/store.py`, [CUSTODIA_PERSISTENTE.md](../04_formulario_y_custodia/CUSTODIA_PERSISTENTE.md)); (E2) recepción incremental simulada de Forms A por páginas con identidad nativa `(formId, responseId)` bajo HMAC, cuarentena de ediciones/reenvíos, negativas sin enlace y base separada de informes (`src/tfg/data/forms_api.py`, `src/tfg/custodia/recepcion.py`, [RECEPCION_FORMS_TEST.md](../04_formulario_y_custodia/RECEPCION_FORMS_TEST.md)); y (E3) flujo extremo a extremo `Forms JSON ficticio → X/y` (`src/tfg/custodia/flujo_test.py`, `src/tfg/evaluation/matriz_hm.py`, [FLUJO_HM_TEST.md](../04_formulario_y_custodia/FLUJO_HM_TEST.md)) con proyección controlada **29 predictores relacionales T0 → 46 características**, cálculo exacto unificado de `M05_025` (provisional principal desde 7/7 ítems RAS vía `target_candidates.compute_primary_q_from_items`, `M01` de referencia, `PLS-SEM` exploratorio, `q_sem=None`, `ratified=False`), particiones por **componentes conexas** previas al filtro de $Q$ (4 pliegues de desarrollo + bloque 0 de reserva ~20 %) y controles de fugas/vigencia. **Separación estricta `TEST` vs. producción:** quedan pendientes la **conexión autenticada en vivo a Google Forms API**, el alojamiento/custodia institucional autorizado (`F2.07`), el trámite ético A+B, el piloto humano y el entrenamiento de modelos con reales. Se conservan sin cambios las 10 fases y las **296 horas previstas**; este hito es ingeniería sintética y no marca trabajo científico como completado.

**28-12-2026 · Resoluciones de discrepancias (`DEC-071`–`DEC-073`).** El investigador adopta: (1) la redacción variada actual de Google Forms A como principal (`DEC-071`, `PILOT_S16` alineado con `PILOT_CSV_20261219.json`); (2) población de **parejas heterosexuales** con roles binarios `H`/`M` (`DEC-072`, reflejar en `S02`, expediente ético y EIPD/art. 9 RGPD antes de abrir recogida); y (3) jerarquía de $Q$: **`M05_025` principal**, **`M01` baseline** y **`PLS-SEM` alternativa exploratoria** (`DEC-073`, helpers exactos en `target_candidates.py`). Siguen 0 participantes reales, pendiente revisión/ratificación del tutor y trámite ético A+B.

**27-12-2026 · F4.01 ejecutada (ingeniería sintética, `DEC-070`).** Se endurece `.gitignore` (excluyendo `MANUAL/`, `output/`, `outputs/`, `*.pdf`, `*.xlsx` y archivos sensibles), se aísla la CLI legada `v0.1` en `src/tfg/cli.py` para que toda salida quede dentro de `--output` salvo `--update-legacy-artifacts`, y se integra el contrato real H/M (`v0.2-hm`, esquema `configs/relationship_hm_v02.schema.json`) desde `v043` hacia `src/tfg/` (`scoring.py`, `temporal.py`, `contract_hm.py`, `forms_hm.py`, `hm_derived.py`, `target_candidates.py`). Verificación completa: `107 passed, 15 subtests passed` en `pytest` + `verify_run.py` sobre corrida aislada. Siguen 0 participantes reales, `q_sem` sin ratificar y sin implementar `F4` (XGBoost real) ni `F6`–`F9`; se conservan las 10 fases y 296 horas previstas.

**27-12-2026 · F2 en curso y consolidación de custodia/Notion.** Entre el 20 y el 27 de diciembre se han desarrollado y probado con casos sintéticos la custodia, la recepción de lotes, las incidencias, la vinculación H/M, la calibración AFC ordinal en R/`lavaan` y el análisis de sensibilidad/criterios de 20 reglas `M01`–`M10` en `MANUAL/SCRIPTS/custodia/V04/v043` (`T10`–`T12.9.10`, ensayos en `onedrive/TFG_CUSTODIA_TEST_ENSAYO`). Todo ello es ingeniería sintética (0 participantes reales). Se sincroniza el espacio de Notion al [corte del 27 de diciembre de 2026](https://app.notion.com/p/443512f7b51281fb80e4c59257934372). Prioridades inmediatas a ~6 semanas de la ventana de entrega (8–19 feb 2027): reunión de cierre con tutor y trámite ético A+B (copia RAS/TIPI, regla Q/PLS-SEM y viabilidad de febrero), resolver hallazgos de apertura de Forms A, consolidar Git/CLI/contrato (`F4.01`) y levantar esqueletos sintéticos de `F4`/`F6`–`F9` en paralelo. Se mantienen las 10 fases y las 296 horas previstas.

**19-12-2026 · F2 en curso.** [Recorrido y exportación del estudio A](../04_formulario_y_custodia/PILOT_QA_20261219.md) probados con una pareja ficticia. Antes de abrir quedan las condiciones de privacidad, la revisión de la RAS y el control de envíos identificables en custodia. Pendientes la revisión humana y el piloto con personas.

**19-12-2026 · DEC-069.** F2 continúa en curso. [Expediente con A y B](../05_etica_y_privacidad/ETHICS.md) preparado para revisión. Antes de reclutar, verificar con tutor y UMA la solicitud conjunta, las firmas, el circuito de consentimiento y la protección de datos de cada estudio. F6 mantiene sus 30 horas. Quedan por validar la carga, visualización y eliminación de imágenes y la evaluación sin personas compartidas. Sin recogida ni cierre científico por esta entrega.

**18-12-2026 · DEC-068.** S17 y S19 incorporadas, sin S18. Revisar el cierre y concretar la retirada antes de abrir la recogida. F2 en curso.

**18-12-2026 · DEC-067.** [S15 y S16](../04_formulario_y_custodia/PILOT_S15_S16_20261217.md). Revisar manualmente la valoración de la relación completa antes de S17. Se retira la tarea de emitir tarjetas y sincronizar una ventana de satisfacción. Pendientes el contraste bilateral del episodio, la revisión de la adaptación de Moral (2008), la regla de incompletos, la importación y la autorización del piloto. F2 en curso. Las entradas inferiores reflejan el historial.

**17-12-2026. DEC-065.** [Entrega 6](../04_formulario_y_custodia/PILOT_S15_S16_20261217.md). Probados en vista previa los dos estados de relación y las rutas de consulta y omisión. Antes de abrir el piloto queda por implementar la entrega de las tarjetas, verificar la concordancia de periodos y acordar el tratamiento de parciales. F2 en curso.

**17-12-2026. DEC-064.** [Entrega 5](../08_archivo_historico/entregas_piloto_anteriores/PILOT_S12_S14_20261217.md). Pruebas de rutas en vista previa completadas. Revisar a mano horarios, límites y selecciones antes de S15. Comprobar la ubicación de las atribuciones y la importación de edades y conjuntos antes de abrir la recogida. F2 en progreso.

**17-12-2026. DEC-063.** [S09–S11](../08_archivo_historico/entregas_piloto_anteriores/PILOT_S09_S11_20261216.md) probados en vista previa. Revisar la referencia de contacto habitual y la claridad de las preguntas antes de S12. Importación y piloto con participantes pendientes. F2 en progreso.

**16-12-2026. DEC-062.** [S07–S08](../08_archivo_historico/entregas_piloto_anteriores/PILOT_SCALES_20261216.md) incorporados al original y probados en vista previa. Revisar la claridad del referente, las omisiones y la carga en móvil antes de S09. Faltan verificar importación, condiciones de uso y puntuación incompleta. F2 en progreso.

**15-12-2026. DEC-061.** [Entrega 2](../08_archivo_historico/entregas_piloto_anteriores/PILOT_CONTEXT_20261214.md) montada en Forms. Revisar a mano S05 y S06 antes de S07. Comprobar el destino de respuestas, los motivos de ausencia y la conciliación de distancia en la importación. Verificar la compatibilidad con las preferencias antes de calcular ajustes. F2 en progreso. Recogida pausada.

**14-12-2026. DEC-060.** [Esquema de custodia](../04_formulario_y_custodia/CUSTODIA_CODIGOS.md) ensayado en memoria con ficticios. Quedan pendientes entrega privada, recuperación, control de accesos y claves, destino institucional e integración de Forms y retiradas. S00–S04 permanecen en revisión manual.

**14-12-2026. DEC-059.** En F2 queda por probar con ficticios la entrega privada del código personal permanente, la segunda participación con otra invitación, la pérdida, los duplicados y la retirada sin registro por correo. Acordar custodio, soporte y medidas de continuidad. Se mantiene la revisión manual antes de S05.

**14-12-2026. F2 en curso.** [Entrada y circuito S00–S04](../08_archivo_historico/entregas_piloto_anteriores/PILOT_ENTRY_20261214.md) en revisión manual. DEC-058. La recepción sigue pausada. Esperar confirmación antes de S05. Antes de recibir datos, comprobar el destino privado de consentimiento, custodia, revisión bilateral y referencia común T1, además de los requisitos institucionales. Se mantiene la planificación presentada.

**Entrada del piloto — 13-12-2026:** DEC-057 reúne S00–S01 en [el bloque inicial](../04_formulario_y_custodia/GOOGLE_FORM_PILOT_STRUCTURE.md) del formulario institucional existente, con ambas rutas comprobadas. La siguiente ampliación es S02, comprobación de participación.

**Protección de datos — 13-12-2026:** DEC-056 aporta el [cribado EIPD y análisis de riesgos](../05_etica_y_privacidad/EIPD_AND_RISK_ASSESSMENT.md), [RAT de proyecto](../05_etica_y_privacidad/RECORD_OF_PROCESSING_ACTIVITIES.md) y el [borrador S00–S01 en Forms UMA con hoja privada de consentimiento](../05_etica_y_privacidad/LAYERED_NOTICE_AND_FORMS_CONSENT.md). Rutas comprobadas en vista previa y fórmula con casos ficticios. La recogida espera al cierre de la EIPD, la revisión institucional, la versión aprobada de los textos y la comprobación del flujo completo en la cuenta autorizada.

**Q compuesto/PLS solicitado — 12-12-2026:** DEC-055 y [plan de predicción](../06_modelos_y_variable_objetivo/PLS_Q_PREDICTION_PLAN.md) desarrollan la nueva dirección. Próximo paso propuesto en F1.18/F1.19: acordar estimando/receta T1, contribución de ambos miembros y validación; después prototipar estructura PLS acotada y scorer reproducible en F2.03. La propuesta inicial usa pesos bilaterales predefinidos; los aprendidos requieren validación/calibración separada de X. No se cambia la etiqueta del Excel o los estados de las tareas por esta nota; se mantienen pendientes de RAS, protocolo, potencia y las296horas previstas.

**Estructura piloto solicitada — 12-12-2026:** DEC-054 y [organización de Google Forms](../04_formulario_y_custodia/GOOGLE_FORM_PILOT_STRUCTURE.md) preparan el recorrido completo desde el Excel actual135entradas. Se conservan69campos personalesT0 y7RAS; los cómputos/derivados se separan de preguntas. Propuesta: un formulario individual común, vinculación privada de dos envíos, ramas temporales y comentarios piloto aparte. Siguiente entrega:S00–S04, entrada/códigos/referencia, antes del resto de baterías. No se crea Forms ni se ejecuta piloto; estados/criterios F2 y296horas se conservan.

**Exploración E01–E07 — 09-12-2026:** DEC-053 y [desarrollo de nivel C para PLS-SEM](../06_modelos_y_variable_objetivo/LEVEL_C_HYPOTHESES_PLSSEM.md) distinguen extensiones con datos T0 actuales de cinco medidas psicológicas opcionales. Se recomienda revisar una pregunta por módulo, completar semántica/perfiles y comprobar medida/potencia antes de elegir la estructura; los procesos posteriores no se incorporan al predictor previo. Se amplía la lectura focal de N03 sin altas bibliográficas. No se añaden ítems al formulario, ejecuta selección o validación, cambian estados de tareas/fases ni se alteran las 296 horas.

**Relaciones candidatas solicitadas — 07-12-2026:** DEC-052 y [banco teórico](../06_modelos_y_variable_objetivo/CANDIDATE_CAUSAL_RELATIONS.md) amplían F1.19/F1.10 con diez hipótesis de apego/personalidad y siete preguntas exploratorias. Se distinguen respaldo asociativo, mecanismo propuesto y causalidad no identificada. Próxima revisión: priorizar preguntas por teoría y calidad de medida antes de diseñar el modelo; resolver perfiles factuales ausentes, referencia temporal y contenido de escalas. No se adopta una estructura PLS-SEM ni se ejecuta selección empírica. Se reutilizan las 75 referencias del catálogo sin altas; estados de tareas/fases y 296 horas previstas se conservan.

**F1.10 ampliada — 07-12-2026:** [síntesis SEM/PLS](../02_bibliografia_y_estado_del_arte/SEM_PLS_UPDATE_2026-12-07.md), decisiones DEC-047–051 consolidadas y9 referencias nuevas en catálogo/Notion (75). F1.10 completa esta ampliación documental; capítulo Borrador y validación científica pendientes. Se conserva la restricción de no diseñar todavía PLS-SEM, sin tareas/bases nuevas, horas reales o cambios de las296 previstas.

**Selección de ítems y candidatos PLS-SEM — 06-12-2026:** DEC-051 y [marco teórico](../06_modelos_y_variable_objetivo/ITEM_SELECTION_PLS_THEORY.md) organizan las familias de `Variables_dtype.xlsx`: nueve bloques personales y satisfacción como objetivo conceptual. Se prepara documento en Notion y mapa de nodos movibles, sin definir modelo, rutas, modos o agregación diádica. Se detectan13 intereses frente al título12 y discrepancia de hábitos; ítems y scores se cuentan por separado. F1.19 conserva el historial y sus pendientes empíricos; no se cierran validación, instrumentos, F1/F2 ni se alteran diez fases/296 horas.

**Arquitectura SEM diádica solicitada — 05-12-2026:** DEC-050 y [especificación H/M](../06_modelos_y_variable_objetivo/SEM_DYADIC_HM.md) separan AFC de seis factores candidatos, APIM actor/pareja por rol y DRSA selectiva. [Prototipo R/lavaan](../../scripts/sem_dyadic_hm.R), tabla exhaustiva232 columnas y auditoría; el CSV solo contiene encabezados. Se conserva el prototipo simétrico anterior como historial. Antes de inferencia real: cerrar copias/clave RAS y referente temporal, probar medida/invarianza, justificar complejidad por simulación y adaptar importación/identidades. F1/F2 y validación científica conservan sus pendientes; no se amplían diez fases/296 horas ni se eliminan baselines/visión/matching/Hopfield.

**Estructura H/M solicitada — 05-12-2026:** [DEC-049 y diseño por relación](../08_archivo_historico/dataset_legado/DATASET_HM_DESIGN.md) concretan una plantilla vacía de 232 columnas desde las 153 filas de `Variables.xlsx`. Una fila por relación, `relationship_id` único, miembros hombre/mujer distinguibles, claves personales una sola vez y control/relaciones/derivados compartidos. Se entregan diccionario, correspondencia y esquema de fila; faltan migración/importación F2.03, reglas de ajustes sin perfil homólogo, copia/receta RAS y modelo Q. F1/F2 conservan En progreso; no cambia F3, las fases, las 296 horas o la condición de datos reales pendientes.

**Diseño del dataset solicitado — 03-12-2026:** disponible [Dataset MVP 0.2-draft](../08_archivo_historico/dataset_legado/DATASET_MVP_DESIGN.md), también en [apartado nuevo de Notion](https://app.notion.com/p/42b512f7b5128115b8fed759185290dc), con diccionario, correspondencia histórica y cinco plantillas vacías. DEC-047 precisa la dirección ECR12 pedida por el investigador. Núcleo/reserva y preguntas/derivados nuevos son propuestas: revisar en F2.04, cerrar copias/omisiones/Q/T1 y después implementar F2.03 sin usar la CLI v0.1 para personas. Las tareas conservan sus estados y criterios pendientes; no se amplían fases, horas o alcance.

**Estado vigente — corte 2 de diciembre de 2026, consolidado el 3 de diciembre:** F1 y F2 siguen En progreso. F1 conserva 25 tareas activas: 22 Completado como entregas documentales o preparación, y tres abiertas (cierre metodológico Pendiente tutor, ética En progreso y F1.17 Bloqueado). Las especificaciones F1.18–20 no son un protocolo aprobado ni resultados con personas. [Revisión integral](../08_archivo_historico/cortes_anteriores/PROJECT_REVIEW_2026-12-02.md) y [estado vigente en Notion](https://app.notion.com/p/42a512f7b5128130b8f3f71511d758dc). Se mantienen 296 horas previstas; no se infieren horas realizadas o restantes.

Marco vigente desde el 2026-10-15: [PROJECT_SCOPE](PROJECT_SCOPE.md), PDF V2.1 presentado. La p. 4 establece **296 horas previstas** en diez fases, sin incluir preparación de presentación y defensa. Solicitud y memoria: 8–19 de febrero de 2027; informe del tutor: hasta el 23 de febrero; defensa: 8–18 de marzo, día individual pendiente (DEC-046). Las horas realizadas y la capacidad semanal no constan. La defensa queda fuera de las 296 horas previstas.

| Fase | Denominación presentada | Horas previstas | Estado y criterio de salida |
|---|---|---:|---|
| F1 | Revisión bibliográfica y diseño metodológico | 35 | En progreso: 22 entregas/preparaciones completadas y tres tareas abiertas entre 25 activas. F1.18–20 especificados; copias/instrucciones, ratificación/ejecución Q, reglas finales T1 e institución pendientes |
| F2 | Diseño del formulario | 30 | En progreso: borrador; cerrar escalas/protocolo, construir Google Forms y realizar piloto |
| F3 | Recogida y preparación de datos | 40 | Pendiente: aproximadamente 250–400 relaciones reales, privacidad, limpieza y trazabilidad |
| F4 | Modelo de compatibilidad | 40 | Pendiente con datos reales: regresión regularizada, RF, GB y XGBoost; cuatro baselines sintéticos existentes |
| F5 | Análisis de variables y sesgos | 25 | Pendiente con datos reales: ablaciones, interpretabilidad, edad/generación, selección y retrospectividad |
| F6 | Experimento de atracción visual | 30 | Pendiente: protocolo independiente, valoraciones y CNN por transferencia con PyTorch/Torchvision |
| F7 | Integración y matching | 20 | Pendiente: combinar señales y evaluar ranking/matching con relevancia adecuada |
| F8 | Redes de Hopfield | 30 | Pendiente: implementar y evaluar recuperación/ordenación Modern Hopfield frente a rankings simples |
| F9 | Aplicación demostradora | 21 | Pendiente: demo Streamlit con perfil de entrada y candidatos ordenados |
| F10 | Evaluación y memoria | 25 | En progreso documental: cuatro capítulos con borradores parciales; evaluación global, resultados, discusión, resto de capítulos y revisión académica pendientes |
| **Total** | | **296** | Horas planificadas; no equivalen a trabajo ejecutado |

## Evidencia existente y entregables

La organización, contrato, EDA, cuatro baselines y ablaciones de ITERATION_001 están completados como infraestructura transversal, sin introducir fases formales ni horas adicionales. El anteproyecto está presentado según la declaración del usuario; no se infiere aprobación administrativa. ITERATION_001 conserva el estado histórico del 27 de septiembre.

Los siete objetivos y cuatro entregables se trazan en PROJECT_SCOPE. Un dataset sintético no completa el entregable real; una carpeta reservada no acredita visión, Hopfield ni demo; una métrica artificial no acredita resultados científicos.

## Dependencias y prioridades

La selección de escalas bloquea la publicación del formulario, pero no el trabajo técnico independiente. Resolver el procedimiento institucional antes de reclutar. Google Forms es el recurso de recogida presentado; comprobar sus controles de privacidad y autorrespuesta al implementar. La calidad del dataset precede a la evaluación multimodal. Un resultado negativo se documenta y no obliga a añadir complejidad fuera de alcance.

Propuesta histórica de reducción, no eliminación aprobada por el acta: prioridad de reducción de carga: retirar flexibilidad y sector profesional antes de Big Five, apego y conflicto; eliminar compromiso/confianza del target inicial; fusionar conceptos repetidos sin confundir autonomía general e independencia deseada. No eliminar retrospectivamente preguntas por correlaciones con test.

## Plan hasta la entrega

El calendario condicionado, los puntos de revisión de viabilidad y las tareas F4.01/F6.01/F7.02/F8.01/F9.01/F10.01/F10.02 están en la [revisión integral](../08_archivo_historico/cortes_anteriores/PROJECT_REVIEW_2026-12-02.md). Prioridad inmediata: cierre de copias/Q/T1 y estado institucional, F2.01 con ficticios, F2.02 y Git/CLI; después migración, piloto autorizado y captación. Redactar memoria en paralelo. Borrador completo el 31 de enero: meta interna propuesta, sin compromiso de resolución ética o captación.

## Historial de siguientes pasos previo al acta completada

El 2026-10-21 se preparó el [documento de decisiones para el tutor](../08_archivo_historico/cortes_anteriores/TUTOR_DECISION_BRIEF.md), también disponible en PDF y Notion. El documento organiza la reunión; no completa el cierre metodológico de F1/F2 ni aporta horas realizadas o una fecha de reunión.

La auditoría del 15-10-2026 aporta [fichas y recomendaciones priorizadas](../02_bibliografia_y_estado_del_arte/METHODOLOGY_AND_PRIORITIES.md). La [clasificación de Notion del 21-10-2026](../02_bibliografia_y_estado_del_arte/NOTION_TAXONOMY.md) organiza las 42 referencias; conserva cuatro Leído, treinta Leyendo y ocho Por leer. No cambia fases ni horas; no declara completada la revisión sistemática del campo o el cierre metodológico.

1. Reunión de cierre metodológico: escalas españolas, ventana T1, target y procedimiento UMA.
2. Concretar Google Forms privado, realizar piloto y versionar instrumentos/codificación.
3. Incorporar importador real y auditoría de identidad, congelar plan de análisis y comenzar recogida autorizada.

## Desglose operativo de F1 — 22-10-2026

Por petición del investigador se concretan 17 tareas en Tareas TFG y se reutilizan las cuatro existentes de revisión/cierre. La columna «Qué hay que hacer» explica las acciones; una vista de F1 muestra 21 tareas abiertas. F1.01 (matriz T0/T1), F1.02 (personalidad) y F1.10 (síntesis) quedan Siguiente. Las dos tareas históricas completadas de organización se conservan. [Plan y comprobación](../08_archivo_historico/cortes_anteriores/F1_TASKS.md). No se cambia presupuesto, alcance ni decisiones científicas, y crear tareas no completa F1.

## Ejecución de F1.10 — 23-10-2026

Síntesis temática entregada en el capítulo Estado del arte de Notion y en [STATE_OF_THE_ART](../02_bibliografia_y_estado_del_arte/STATE_OF_THE_ART.md). Usa las 42 referencias del corpus y distingue hallazgos, inferencias, versiones y lagunas. Se completan los tres criterios de la tarea; el capítulo permanece Borrador y no se registra revisión del tutor. La consulta posterior de la vista de F1 devuelve 20 tareas pendientes. No se cierra F1, no se modifican las 35 horas previstas y no se resuelven instrumentos, Q, ventanas, protocolo ni arquitectura. Registro de ejecución (`F1_EXECUTION_LOG.json`, *histórico en Git `4753e25`*).

## Ejecución de F1.04 — 23-10-2026

[Comparación de satisfacción](../02_bibliografia_y_estado_del_arte/SATISFACTION_INSTRUMENT_COMPARISON.md) entregada: constructo, versiones españolas, población, carga, condiciones de uso, puntuación, omisiones y retrospectividad. La recomendación documental prioriza la línea española de RAS de siete ítems para discusión/piloto y mantiene CSI-4 como alternativa; no confirma una elección ni cambia el protocolo. El resultado se incorpora a la tarea existente y se enlaza desde Estado del arte y cierre de instrumentos. F1.04 completa la comparación; el cierre de instrumentos continúa Pendiente tutor. F1 conserva 35 horas previstas, sin fechas ni horas reales inventadas. La planificación inicial y los estados anteriores se conservan como historial.

## Ejecución de F1.02 y acceso a F1.04 — 24-10-2026

Por petición del investigador, el informe completo de satisfacción pasa a una [subpágina de F1.04](https://app.notion.com/p/403512f7b512819f8260cc0264ca0ac0), enlazada desde la tarea. Se conserva su contenido del 23-10-2026 y sus criterios completados, sin duplicar la tarea o las bases.

Se entrega [F1.02, comparación de personalidad](../02_bibliografia_y_estado_del_arte/PERSONALITY_INSTRUMENT_COMPARISON.md): evidencia española, población, carga bilateral, claves por versión, condiciones de uso, faltantes y reconstrucción T0. Se mantiene BFI-2-S español como candidato de cinco dominios; no se elige ni implementa una escala. El resultado queda en una subpágina accesible desde F1.02 y se enlaza en los documentos existentes. La tarea de cierre de instrumentos continúa Pendiente tutor; F1 En progreso, 35 horas previstas, sin horas reales ni fechas inventadas.

## Ejecución de F1.03 — 24-10-2026

[Comparación de apego](../02_bibliografia_y_estado_del_arte/ATTACHMENT_INSTRUMENT_COMPARISON.md) entregada: distingue apego romántico, general y específico; ECR-RS general9 frente al global compuesto; versiones españolas y alcance de sus muestras; puntuación, inversiones, faltantes y retrospectividad. Se propone priorizar documentalmente Spanish ECR-12 si el constructo es romántico y previo, manteniendo ECR-RS general9 como alternativa distinta. El informe se enlaza al inicio de la tarea de Notion y desde Estado del arte/preparación del tutor. Completar la comparación no elige instrumento, publica formulario ni cierra F1. Se conservan 35 horas previstas y el cierre de instrumentos Pendiente tutor.

## Consolidación del seguimiento — 24-10-2026

Se actualizan panel, F1/F2 y [registro de Notion](https://app.notion.com/p/403512f7b512810e8abde80e6de5bce9) con las cuatro entregas documentales recientes y las fichas PROV-002/003/004, todas provisionales. F1 conserva 23 tareas vinculadas: 7 Completado y 16 abiertas. F1.05 pasa Bloqueado → Siguiente porque F1.04 es su única dependencia registrada y ya está completada; F1.01 conserva Siguiente. El cambio no inicia la tarea ni elige Q. Los demás estados, las 35/30 horas previstas de F1/F2 y el total de 296 se conservan. [Trazabilidad, límites y verificación](../08_archivo_historico/cortes_anteriores/NOTION_TRACEABILITY_2026-10-24.md).

## Ejecución de F1.01 — 24-10-2026

[Matriz de constructos y momentos](../03_diseno_metodologico_y_datos/CONSTRUCT_TIME_MATRIX.md) entregada en [Notion](https://app.notion.com/p/403512f7b51281e4937bcb2dd3a15665), con [anexo de 225 variables y CSV](https://app.notion.com/p/403512f7b512818d992cd3856fa9bc53). Sus tres criterios quedan verificados. Se distingue T0 recordado de medición prospectiva, se mantienen fuera de entradas resultados y controles, y cada fila tiene fuentes, objetivos y puntos Q/PROV. Las 225 fichas existentes y el contrato no se modifican.

F1.06 y F1.09 pasan Bloqueado → Siguiente al completarse F1.01, su única dependencia; F1.05 conserva Siguiente. Tras la entrega, F1 tiene 23 tareas: 8 Completado y 15 abiertas (3 Siguiente, 5 Bloqueado, 4 Backlog, 3 Pendiente tutor). Es seguimiento de tareas, no porcentaje científico. F1/F2 conservan En progreso, 35/30 horas previstas y el presupuesto total de 296, sin fechas u horas reales inventadas. Los cortes anteriores se conservan como historial.

## Ejecución de F1.05 — 26-10-2026

[Informe de alternativas Q](../06_modelos_y_variable_objetivo/TARGET_AGGREGATION_COMPARISON.md) entregado en [Notion](https://app.notion.com/p/405512f7b51281b0a67dcf0870346a66) con [anexo/CSV de 64 cálculos](https://app.notion.com/p/405512f7b51281159972d8770d8f5f90); sus tres criterios quedan verificados. Se propone A si el estimando es satisfacción media bilateral, con H/G/mínimo como sensibilidad; H permanece operativa y PROV-001 abierta. No hay cambio de scorer, contrato o nuevos entrenamientos. Se registra una precisión documental del CSI con historial.

Solo F1.05 cambia de estado de tarea. F1 tiene 23 tareas, 9 Completado y 14 abiertas: 2 Siguiente, 5 Bloqueado, 4 Backlog y 3 Pendiente tutor. F1.06/F1.09 siguen disponibles; F1.11 conserva sus dependencias pendientes. Modelos de compatibilidad inicia Borrador parcial y Metodología amplía su Borrador, sin revisión del tutor. F1/F2 conservan En progreso y 35/30 horas previstas, total 296 sin nuevas fechas/horas realizadas. [Registro semanal con corte 26-10](https://app.notion.com/p/405512f7b512815489fcfb767ab483b0).

## Preparación de reunión con el tutor — 26-10-2026

Se recopilan Q01–Q15, PROV-001–009 y los ocho temas DT anteriores en [23 temas pendientes](../08_archivo_historico/reuniones_anteriores/TUTOR_MEETING_REGISTER_2026-10-26.md). La [guía sencilla](../08_archivo_historico/reuniones_anteriores/TUTOR_MEETING_GUIDE_2026-10-26.md), en [Notion](https://app.notion.com/p/405512f7b5128106bba2ea2193ed5dca), reúne un mapa, ocho fichas por componentes, un PDF de diez láminas y una guía interactiva con simulador ficticio de Q. Se prepara un [acta vacía](../08_archivo_historico/reuniones_anteriores/TUTOR_MEETING_MINUTES_2026-10-26.md) para acuerdos, condiciones y acciones.

La ruta de 45 minutos es orientativa: reunión, duración, responsables y fechas reales por acordar. Se priorizan resultado/instrumentos/temporalidad y condiciones de recogida/piloto; el detalle de evaluación y de las fases visual/Hopfield queda trazado. No se cierran decisiones ni tareas por preparar materiales. F1 conserva 23 tareas, 9 completadas y 14 abiertas; F1.06/F1.09 Siguiente. F1/F2 En progreso, 35/30 horas previstas dentro de las 296. A sigue siendo propuesta documental condicional y H continúa operativa en v0.1. Verificación de Notion (`TUTOR_MEETING_NOTION_VERIFICATION_2026-10-26.json`, *histórico en Git `4753e25`*).

## Ejecución de F1.06 — 02-11-2026

Se entrega [informe F1.06](../08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md), [Notion](https://app.notion.com/p/40c512f7b512814085f2fde17bf2219e), con textos T0, cuatro alternativas temporales, metadatos propuestos, doce casos y condiciones de análisis/piloto. Se añade a la preparación del tutor la [ficha breve](../08_archivo_historico/reuniones_anteriores/F1_06_TUTOR_BRIEF_2026-11-02.md), también en [Notion](https://app.notion.com/p/40c512f7b512817fadace39fcfbf9e4a); R05/R06 incorporan lo decisivo. [PROV-005](https://app.notion.com/p/40c512f7b512816080a5fc5a72fef883) permanece Provisional. Treinta días pre-final es candidato, sin ventana adoptada ni nuevas escalas. La misma longitud no iguala etapa ni prueba equivalencia.

F1 tiene 23 tareas, 10 completadas y 13 abiertas (1 Siguiente, 5 Bloqueado, 4 Backlog, 3 Pendiente tutor). Solo F1.06 cambia; F1.09 Siguiente, F1.11 aún Bloqueado. F1/F2 En progreso, 35/30 horas previstas dentro de 296. Se conservan código, contrato y corridas; no hay recogida o piloto. [Seguimiento 2–8 de noviembre, corte 2](https://app.notion.com/p/40c512f7b51281dc8e44e2f1b1d2b5cf). Los cortes anteriores son históricos.

## Ratificación bilateral y próximos pasos — 23-11-2026

El investigador mantiene el estudio principal con respuestas propias de ambos miembros; DEC-006 ratificada, sin cambio de alcance o código. Consulta fresca de Tareas TFG:23 vinculadas a F1,10 Completado y13 abiertas (1 Siguiente,5 Bloqueado,4 Backlog,3 Pendiente tutor). No se cambia ningún estado por planificar.

Orden propuesto: (1) precisar las anotaciones del acta e instrumentos; (2) ejecutar F1.09 y preparar F1.07 en paralelo; (3) cerrar instrumentos/Q/ventanas y preparar F1.08/F1.15/cauce institucional; (4) F1.11/F1.12 y F1.13/F1.14, integrando muestreo/sesgos y delimitación experimental; (5) F1.16/F1.17 con acuerdos y evidencias; (6) F2, formulario/scoring versionados, comprobaciones y piloto; (7) importación y recogida F3, seguidas de modelos y experimentos previstos. La consulta institucional puede prepararse desde ahora, sin envío autorizado.

La mención del acta a ecuaciones estructurales, TIPI-SPA20, selección de ítems, ampliación temporal, algoritmo genético o posible omisión de piloto no se convierte en método adoptado sin precisar significado/impacto. Se conservan diez fases,296 horas previstas y35/30 para F1/F2, sin fechas u horas reales inventadas. [Plan en Notion](https://app.notion.com/p/405512f7b5128106bba2ea2193ed5dca), evidencia (`BILATERAL_CONFIRMATION_2026-11-23.json`, *histórico en Git `4753e25`*).

## Avance documental autónomo — 23-11-2026

Se preparan F1.07/08/09/11/12/13/14/15 como entregas documentales: [índice y materiales](../08_archivo_historico/cortes_anteriores/F1_TASKS.md), ejecución y estado de verificación (`F1_EXECUTION_LOG.json`, *histórico en Git `4753e25`*). Incluyen inclusión, identidad/componentes, auditoría exhaustiva de variables/derivados, matriz de EXP-001–009, evaluación/congelación, sesgos, experimentos complementarios y protocolo de datos. Las pruebas de componentes y de operaciones T0/PAIR usan solo casos ficticios, sin reentrenar ni recoger participantes.

**Conteo objetivo de sincronización:** 23 tareas F1, 18 Completado como entregas documentales y cinco abiertas —tres cierres existentes Pendiente tutor y F1.16/F1.17 Bloqueado—. Es un objetivo hasta la lectura de vuelta de Notion; no se presenta como verificado todavía. El corte anterior 10/13 se conserva como historial. No equivale a porcentaje científico, horas realizadas o fase cerrada.

Están disponibles la [consolidación parcial del acta](../08_archivo_historico/cortes_anteriores/ACTA_CONSOLIDATION_DRAFT.md) y el [traspaso preparatorio a F2](../08_archivo_historico/cortes_anteriores/F2_HANDOFF_DRAFT.md). Falta precisar con fuente suficiente instrumentos/carga y notas del acta; Q/ventanas; población/episodios/captación; circuito real de identidad/privacidad; y cauce institucional. Después se actualizarán con versión los documentos y el código afectados, se concretará Forms/scoring y se realizarán comprobaciones/piloto bajo el protocolo. El [checklist de congelación](../07_arquitectura_y_experimentos/ANALYSIS_FREEZE_CHECKLIST.json) permanece no ejecutable. La arquitectura complementaria de F6–F8 puede concretarse en sus fases sin inventar ahora etiquetas o resultados.

F1/F2 siguen En progreso y conservan 35/30 horas previstas dentro de las 296 del anteproyecto. No se inventan nuevas fechas objetivo u horas reales. La ratificación bilateral sigue teniendo como fuente al investigador; no se atribuyen al tutor acuerdos todavía ambiguos.


## Orden operativo después del acta — 23-11-2026

1. En paralelo: especificar medidaSEM/pool/selección, preparar expedienteUMA y prototipar autorrespuesta con casos ficticios.
2. Fijar ventanaT1, cómputo3/12 y copias/scoring; versionar contrato real y plan de captación, con condiciones institucionales.
3. Comprobar/pilotar versión autorizada, cerrar importación y después recoger. Selección/ajustes dentro de entrenamiento; complementarios/genético se concretan en sus fases.

Se conserva duraciónmínima3meses y ruptura≤12por aclaración explícita; el protocolo anterior un mes queda histórico. No se modifica código ni se declara entrenamiento o autorización.



## Preparación para la evaluación ética — 24-11-2026

La tareaRequisitoséticosUMA sigueEn progreso: expediente/consulta preparados enmodelosoficiales y fuentes actuales. Adultos18+enambosmomentos yEspaña quedan confirmados; no hay reclutamiento. Siguiente: revisiónIP, cerrar preguntas/privacidad/cuentas/conservación y consultar competencia/formalización; después firmas/trámite/respuesta. F1/F2y296horas no cambian. [Preparación del expediente](../05_etica_y_privacidad/expediente_uma/UMA_APPLICATION_PREPARATION_2026-11-24.md).

## F1.19 entregada — 25-11-2026

[Informe F1.19](../03_diseno_metodologico_y_datos/F1_19_ITEM_SELECTION_PROTOCOL.md) y anexo/evidencia (`F1_19_EVIDENCE_2026-11-25.json`, *histórico en Git `4753e25`*). Estado verificado en Notion:37 tareas totales;26 de F1,20 Completado/6 abiertas. F1.19 completa solo la especificación; F1/F2 siguen En progreso,35/30 horas previstas dentro de296, sin horas reales nuevas.

Siguiente paso sustantivo: F1.18, especificar y comprobar Q/SEM con puntuación fuera de muestra y escala común; en paralelo cerrar copias/referente de apego y copia RAS. Después integrar F1.20, banco/scoring/privacidad en F2.01/F2.03 y revisar expediente. No se inicia otra tarea, publica Forms o recoge datos por inferencia. El cierre institucional continúa En progreso y F1.17 Bloqueado.

## Avance F1.18 — 01-12-2026

[Informe F1.18](../06_modelos_y_variable_objetivo/F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md) · [ficha del tutor](../06_modelos_y_variable_objetivo/estudio_sem_q/TUTOR_BRIEF_2026-12-01.md). F1.18 completa tres criterios documentales con comprobación estructural ficticia (siete rangos/once checks PASS). No hay SEM ordinal con personas, target ratificado o validación psicológica. Siguiente definición:F1.20 (ventanaT1/filtros3/12), en paralelo con copia/anclaRAS y ratificación del target. Después F2.03 implementará contrato/calibrador/scorer, con comprobación/piloto autorizado y privacidadF2.01/cauceUMA. No se inicia otra tarea por inferencia.

Consulta activa:36 tareas,25 vinculadas aF1,21 Completado y4 abiertas (2 Pendiente tutor,1 En progreso,1 Bloqueado). La antigua tarea de cierre de instrumentos ya figuraba eliminada en la consulta inicial; no se recrea ni se interpreta su eliminación como acuerdo científico. Sus pendientes siguen en el informe y cierre target/T1. F1/F2 En progreso,35/30 horas previstas dentro de296, sin horas reales nuevas. Bibliografía66 tras3adiciones.

## Avance F1.20 — 01-12-2026

[Informe F1.20](../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md) · [textos/casos](../08_archivo_historico/ventana_30d_sustituida/FORM_TEXT_AND_CASES_2026-12-01.md). El investigador selecciona explícitamente el01-12 como propuesta de trabajo los últimos30 días comunes, hastaR0si vigente o rupturaEsi terminó. PROV-005 se precisa y conservaProvisional para el protocolo global; reglas de calendario/extremos/episodios, copia/adaptaciónRAS/Q y comparabilidad deben formalizarse. 32casos ficticios y18comprobaciones de calendario PASS;17textos y35casos de decisión, sin Formsreal/personas/contrato modificado. 

Corte activo verificado:36tareas totales,25F1,22Completado y3abiertas (target/T1 Pendiente tutor, UMA En progreso, F1.17 Bloqueado). Solo cambia el estado deF1.20; F1/F2 En progreso,35/30horas previstas dentro de296, sin horas reales nuevas. La tarea eliminada de cierre de instrumentos no se recrea; bibliografía66 sin cambios. 

Siguiente preparación autónoma posible:F2.01 con casos ficticios, preregistro/tarjeta común antesT1 y autorrespuesta privada. En paralelo, formalizar con tutor copia/anclaRAS, reglas temporales/episodios y comparabilidad/Q. F2.03 migrará contrato tras cierres; revisar expedienteUMA antes de presentar/pilotar/recoger. No se inicia otra tarea por inferencia.


## Desglose operativo de F2 — 03-12-2026

Por petición del investigador se consulta el estado activo de Notion y se concreta [F2 en once tareas operativas](F2_TASKS.md), reutilizando cinco y añadiendo seis (F2.04–09) a la base existente. F2 conserva además dos cierres compartidos con F1: 13 tareas vinculadas en total. Banco candidato, instrucciones y coherencia documental pueden prepararse con casos ficticios; integración, comprobación completa, piloto y versión de recogida respetan los cierres científicos/institucionales y sus dependencias.

F1 conserva 25 tareas: 22 entregas/preparación Completado y tres abiertas: cierre de instrumentos/Q/T1 Pendiente tutor, requisitos éticos UMA En progreso y F1.17 Bloqueado. La revisión manual de los PDF del expediente y la retirada de notas no acreditan presentación o autorización. F1/F2 siguen En progreso, con 35/30 horas previstas y 296 globales, sin nuevas fechas u horas reales. Lectura de vuelta: 49 tareas activas, grafo acíclico y sin dependencias ausentes; estados anteriores conservados. Evidencia (`F2_TASK_BREAKDOWN_VERIFICATION_2026-12-03.json`, *histórico en Git `4753e25`*).

## Modelo SEM del MVP — 03-12-2026

Por petición explícita del investigador (DEC-048), se concreta el [modelo de medida y estructural](../06_modelos_y_variable_objetivo/SEM_MODEL.md) con implementación ordinal experimental aislada. RAS T1 mide satisfacción bilateral; cinco candidatos T0 simétricos estudian su asociación. La calibración de Q nunca incorpora T0. [Evidencia sintética](../06_modelos_y_variable_objetivo/estudio_sem_q/SYNTHETIC_CHECK.json), sin personas o validación científica; las demás variables se conservan para baselines y selección dentro de train.

Próximo paso: revisar copia RAS, marcador/corte, omisiones, restricciones/estimando y bloque T0 con el tutor; fijar backend/precisión y ejecutar recuperación bajo tamaños/componentes de calibración. Después integrar F2.03 con contrato y protocolo autorizados. WLSMV sigue como candidato pendiente; el backend marginal ML es experimental. F1/F2 y el cierre científico conservan sus estados, sin horas reales ni modificación de las 296 previstas. No se considera completado el SEM científico por la existencia del código o su ajuste con sintéticos.
