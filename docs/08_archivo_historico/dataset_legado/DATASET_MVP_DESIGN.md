# Dataset MVP del predictor de compatibilidad

**18-12-2026 · DEC-067.** [S15 y S16](../../04_formulario_y_custodia/PILOT_S15_S16_20261217.md). Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. Las propuestas temporales anteriores quedan como historial. [Reglas de elegibilidad](../../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md).

**Actualización posterior 05-12-2026:** el investigador solicita [una tabla ancha con miembros distinguibles H/M](DATASET_HM_DESIGN.md), `relationship_id` único y control/relaciones/derivados una sola vez (DEC-049). Las cinco tablas y posiciones A/B siguientes se conservan como diseño 0.2 histórico. La plantilla 0.3 se deriva exactamente del inventario `Variables.xlsx`, sin migrar la CLI ni cerrar copias, recetas o protocolo.

**Desarrollo SEM — 03-12-2026:** [modelo de medida y estructural candidato](../../06_modelos_y_variable_objetivo/SEM_MODEL.md), con implementación experimental aislada y comprobación sintética. Usa los 14 indicadores RAS T1 y cinco derivados simétricos T0. No activa `q_sem` en las plantillas ni sustituye las copias/reglas pendientes; el banco completo sigue disponible para selección y comparadores.

**Diseño 0.2-draft · 03-12-2026 · Sin datos de participantes.** Apartado de trabajo solicitado por el investigador. Fuentes principales: [Informe F1.01](https://app.notion.com/p/403512f7b51281e4937bcb2dd3a15665) y [Anexo F1.01](https://app.notion.com/p/403512f7b512818d992cd3856fa9bc53). Se incorporan los acuerdos posteriores de [PROJECT_SCOPE](../../01_gestion_y_alcance/PROJECT_SCOPE.md), F1.18–20 y DEC-032–047. No sustituye el contrato legado ni habilita recogida real.

## 1. Qué representa el dataset

Una observación analítica es **un par no ordenado y su relación histórica**, con autorrespuesta de ambos miembros. A/B son posiciones arbitrarias. Cada persona tiene identidad seudónima estable y un perfil T0 específico de esa relación; no se reutiliza automáticamente su perfil de otro episodio.

El objetivo principal sigue siendo predecir calidad relacional esperada a partir de información anterior al inicio. **T0 es recuerdo retrospectivo**, aunque T0 y T1 se contesten hoy. La duración, ruptura, satisfacción y adaptación vivida con esta pareja pertenecen a T1; no entran en X. No se crean ejemplos negativos emparejando desconocidos sin desenlace observado.

La petición actual fija ECR-12 como base de apego del diseño, junto a TIPI10 y RAS7. **La familia elegida no resuelve copia, referente, adaptación temporal ni omisiones**. El núcleo compacto siguiente es una propuesta para revisar; no es una reducción empírica validada ni cancela el pool necesario para DEC-038. Las variables propias de F1.01 conservadas como reserva siguen disponibles.

## 2. Cinco tablas lógicas y una vista de entrenamiento

Son tablas de archivos privados futuros, no cinco bases nuevas de Notion. Notion contiene exclusivamente este diseño y sus metadatos.

| Tabla | Granularidad / clave | Contenido | Uso |
| --- | --- | --- | --- |
| `relaciones` | Una fila por `relationship_id` | Miembros A/B, episodio, contexto geográfico previo, fechas reconciliadas con precisión, ancla común, estado y duración observados | Enlace/control y resultados; solo distancia previa puede ser X |
| `control_respuesta` | Una fila aceptada por relación/persona | Consentimiento y versión, fechas reales de respuesta, declaraciones originales sobre episodio/fechas/estado, referencia T0/T1, elegibilidad y revisión | Nunca X |
| `t0_persona` | Una fila por relación/persona | Ítems TIPI/ECR, contexto personal, deseos, preferencias, hábitos y conducta previos | Fuente de X |
| `t1_persona` | Una fila por relación/persona | Siete respuestas RAS, satisfacción calculada y ajuste vivido opcional | Indicadores de Y / análisis posterior; nunca X |
| `derivados_par` | Una fila por relación y versión de features | Contrastes, coincidencias y ajustes dirigidos calculados exclusivamente desde T0 | X candidata; linaje explícito |

Claves foráneas: ambos registros personales deben pertenecer a los dos miembros distintos de `relaciones`. Una sola versión aceptada de cada respuesta; las correcciones conservan historial privado. Episodios repetidos o contradictorios pasan a revisión antes de seleccionar una observación; no son filas independientes por defecto.

La vista `ml_relacion` pivota los perfiles como `a_*`, `b_*`, añade una lista permitida de derivados T0 y enlaza Y por `relationship_id`. Identidades y componente de personas se transportan como claves de partición, nunca como columnas del modelo. La inferencia debe ser invariante al intercambio A/B; cualquier aumento A/B ocurre solo tras el split y conserva peso total uno por relación.

## 3. T0: núcleo candidato, con respuesta propia de A y B

Los nombres son bases sin prefijo. `t0_persona` distingue persona/relación mediante claves, no mediante dos formularios de terceros. Las categorías siguientes son propuestas de codificación; no son textos finales ni escalas validadas.

| Bloque | Campos del núcleo | Formato / interpretación | Procedencia |
| --- | --- | --- | --- |
| Contexto personal | `edad`, `zona`, `estudios`, `situacion_laboral`, `sector_profesional` | Edad cumplida antes del inicio, zona amplia sin dirección y categorías amplias versionadas | T01 de F1.01 |
| Personalidad | `tipi_01` … `tipi_10` | Diez respuestas enteras 1–7; TIPI-SPA v2 identificado en F1.19 | Actualiza los cinco agregados históricos de personalidad |
| Apego | `ecr12_01` … `ecr12_12` | Doce respuestas 1–7 de la copia Spanish ECR-12 identificada; tendencia romántica anterior, no apego generado por la pareja objetivo | Bloque de apego; F1.19; dirección elegida ahora |
| Proyecto y deseos | `modelo_relacion`, `objetivo_relacional`, `deseo_hijos`, `actitud_matrimonio` | Nominales; permitir indecisión y no recuerdo sin confundirlos con incompatibilidad | T10 |
| Cercanía deseada | `ritmo_relacion`, `contacto_deseado`, `encuentros_deseados`, `independencia_deseada` | Ritmo ordinal; contacto y encuentros en categorías de frecuencia explícitas; independencia ordinal | T11 |
| Valores mínimos | `valor_familia`, `valor_independencia` | Importancia propia 1–5 propuesta; no prueba de valores validada | Selección de trabajo de T09 |
| Intereses | Doce `interes_*` de F1.01 | Deporte, viajes, naturaleza, videojuegos, cine, música, lectura, tecnología, cultura, gastronomía, ocio nocturno, actividades sociales; 0/1 solo si bloque contestado | T08; posible multiselección |
| Hábitos y conducta previa | `preferencia_rutina`, `frecuencia_ocio_nocturno`, `necesidad_autonomia`, `estilo_conflicto` | Rutina/autonomía ordinales, ocio en frecuencia; conflicto nominal, referido a tendencia previa en vínculos cercanos | T05/T07/T13 |
| Conducta/disponibilidad para contraste | `contacto_habitual_previo`, `encuentros_disponibles_previo` | Dos preguntas propias nuevas: frecuencia habitual de contacto y días/semana que se podían dedicar a una relación antes del inicio | Propuesta actual; no confundir disponibilidad con conducta observada |
| Preferencias sobre el candidato | `preferencia_edad_min`, `preferencia_edad_max`, `distancia_maxima_km`, `preferencia_hijos`, `preferencia_objetivo_relacional` | Intervalo de edad, límite geográfico y categorías de proyecto aceptadas; separar indiferencia de dato ausente | Selección de trabajo de T14 |

Fuera de los perfiles, `distancia_aproximada_km` describe distancia entre las residencias anteriores al inicio. No se deduce de zona gruesa ni se sustituye por distancia actual. Si los informes discrepan se conservan ambos en control y se revisa el dato factual.

**Deseo** significa lo que yo quería; **preferencia**, qué aceptaba o buscaba en la otra persona; **conducta**, cómo actuaba habitualmente antes; **disponibilidad**, qué podía ofrecer. No se pregunta cuánto me satisfizo esta pareja para reconstruir ninguna de esas cuatro cosas. Las dos preguntas nuevas son experimentales y requieren redacción/piloto; pueden retirarse del núcleo si no resultan comprensibles, dejando sin calcular sus derivados.

### Puntuaciones conservadas, siempre derivadas de los ítems

TIPI produce cinco medias en 1–7: E=(1+6R)/2, A=(2R+7)/2, C=(3+8R)/2, ES=(4R+9)/2, O=(5+10R)/2; R=8−respuesta. Si se exporta el nombre histórico `big_five_n`, N=8−ES; registrar la orientación. No existe un total TIPI.

Para **la numeración abreviada 2023 del Spanish ECR-12 documentado en F1.19**: ansiedad=media(2,3,7,8,10,12), evitación=media(1,4,5,6,9,11R), R=8−respuesta. Esa clave no se aplica a otra forma ECR por compartir longitud. Se conservan ambas dimensiones, sin categorías clínicas automáticas. [Estudio ECR-12](https://doi.org/10.1186/s41155-020-00145-w), [orden 2023](https://teps.cl/index.php/teps/article/download/592/404/2910), [TIPI del autor](https://gosling.psy.utexas.edu/scales-weve-developed/ten-item-personality-measure-tipi/).

Como regla conservadora candidata: dimensión TIPI con 2/2 ítems y dimensión ECR con 6/6 válidos; si faltan, score ausente, sin prorrateo automático. Ratificar estas reglas antes de aplicar. La evidencia contemporánea de estas escalas no valida la reconstrucción retrospectiva del TFG.

### Reserva que se conserva de F1.01

Veinte campos personales propios quedan en extensión propuesta: `flexibilidad`; los siete valores restantes (`carrera`, `estabilidad`, `aventura`, `crecimiento_personal`, `situacion_economica`, `vida_social`, `salud` con prefijo `valor_`); los cuatro límites (`limites_amistades`, `limites_tiempo_individual`, `privacidad_deseada`, `espacio_personal`); `integracion_familiar`, `movilidad_geografica`, `centralidad_trabajo`, `horario_vital`, `preferencia_mascotas`; y las tres preferencias sobre candidato `preferencia_rutina_pareja`, `preferencia_ocio_nocturno_pareja`, `preferencia_valor_familia_pareja`.

Esta priorización reduce el prototipo propuesto, **no autoriza eliminar preguntas de la primera recogida**: revisar cobertura con F2.04 y el pool de F1.19 antes de congelarlo. La selección empírica posterior se aprende dentro del entrenamiento y elimina también cualquier derivado que dependa de ítems retirados.

## 4. T1: satisfacción individual y resultados del par

| Nivel | Campos | Significado y regla |
| --- | --- | --- |
| RAS original, por persona | `ras7_01` … `ras7_07`, versión de copia | Conservar siete respuestas crudas separadas; rango y clave quedan sin fijar hasta cotejar la copia española |
| Satisfacción individual calculada | `satisfaccion_ras`, `ras_valid`, `scoring_version` | Score nativo según copia fijada, separado para A/B; ningún agregado 0–100 heredado por defecto |
| Target bilateral candidato | `q_sem`, `q_status`, `measurement_model_version`, `calibration_id` | Q pendiente de receta ratificada y calibrador entrenado; queda null hasta poder calcularlo legítimamente |
| Estado observado | `estado_en_ancla`, `estado_actual_a`, `estado_actual_b`, `estado_actual_reconciliado`, `fecha_estado_observado` | Distinguir estado durante T1 del observado al responder y permitir discrepancias; vigente/finalizada/revisión |
| Duración y ruptura | Inicio y fin como intervalos/precisión; `duracion_observada_dias`, límites inferior/superior y `ruptura_observada` | Si sigue vigente, duración hasta fecha de corte: está censurada por la derecha y no es duración final; si no hay fecha exacta, conservar rango |
| Recencia | `dias_desde_ruptura_a`, `dias_desde_ruptura_b` o sus intervalos | Recencia respecto a cada respuesta, no respecto al envío conjunto |
| Ajuste vivido opcional | `ajuste_contacto_vivido`, `ajuste_encuentros_vivido`, `ajuste_autonomia_vivido` | Tres preguntas propias T1, 1–5 candidatas: grado de adecuación percibida en esa ventana; no componen RAS ni Q por defecto |

La duración y el estado son **resultados secundarios/descriptivos**, no etiquetas equivalentes a compatibilidad. Una relación más larga no se considera mejor por definición. No se fusionan con RAS para fabricar Q. Compromiso/confianza siguen reservados según F1.01, fuera del mínimo y de X. Los ajustes vividos son una extensión opcional, no nuevas escalas validadas.

**RAS7 aún tiene una discrepancia documental 1–5/1–7 y copia española incompleta en el expediente del proyecto.** No se rellena con traducción libre ni se adopta la tabla inglesa de apuntes como copia española final. Se almacenan posiciones administrativas, sin scorer activado. F1.19 conserva los antecedentes; F1.18 desarrolla SEM como propuesta. Si se aprende el calibrador, se ajusta dentro del train correspondiente y puntúa evaluación con parámetros fijados; no se calibra globalmente antes del split.

## 5. Variables de ajuste calculadas desde T0

| Familia candidata | Variables / operación | Condición |
| --- | --- | --- |
| Contraste psicológico | `dif_abs_big_five_{o,c,e,a,n}`, `dif_abs_apego_{ansiedad,evitacion}` = valor absoluto A−B | Usar los scores individuales además de contrastes; poca diferencia no significa buena compatibilidad |
| Valores y conducta | Diferencias de familia/independencia/rutina; distancia ordinal de ocio nocturno; `coincide_estilo_conflicto` | Solo comparar escalas con significado y unidades comunes; nominales no se restan |
| Intereses | `jaccard_intereses` = intersección/unión de las selecciones | Bloques contestados; si unión vacía, null y no uno por defecto |
| Proyecto | `coincide_modelo_relacion`, `coincide_objetivo_relacional`, `coincide_deseo_hijos`, `coincide_actitud_matrimonio` | Indecisión/ausencia no se convierten en desacuerdo; coincidencia nominal no acredita calidad |
| Preferencia → perfil | `ajuste_edad_a_b`, `ajuste_distancia_a_b`, `ajuste_hijos_a_b`, `ajuste_objetivo_a_b` y sus cuatro inversas | A→B significa cuánto cumple B lo declarado por A; no comparar preferencias A contra preferencias B |
| Deseo → conducta/disponibilidad | `brecha_contacto_a_b`, `brecha_encuentros_a_b` y sus inversas | Contrastar deseo de A con conducta/disponibilidad previa de B; alinear unidades; no usar contacto vivido en T1 |
| Reciprocidad | `ajustes_bilaterales_completos`, `n_criterios_desajuste_a_b`, `n_criterios_desajuste_b_a` | Contar criterios fallidos solo con todos los componentes válidos; si faltan, null con cobertura separada |

Para edad: comprobar si edad de B está en el intervalo declarado por A. Para distancia: distancia previa del par ≤ máximo de A. Para hijos/objetivo: comprobar pertenencia a las categorías que A aceptaba; no codificar 'indiferente' como un deseo específico. Los criterios son descriptores de ajuste declarado, no una regla automática de descarte del candidato.

**No se adopta un índice global ponderado de compatibilidad ni los antiguos `par_ajuste_*` como verdad científica.** Se proponen componentes auditables; medias, mínimos o pesos recíprocos quedan como posibles comparadores. El predictor aprenderá si aportan información frente al baseline T0 sin derivados. Incluir A→B y B→A de forma intercambiable, con agregación simétrica o predicción simetrizada.

Ejemplo enteramente ficticio: A desea 3 encuentros/semana y B declaraba disponibilidad de 1 antes del inicio; brecha A→B=−2 si se define disponible−deseado. La percepción de A de si ese ritmo funcionó durante la relación se registra en T1 y nunca se utiliza para calcular esa brecha T0.

## 6. Controles mínimos y reglas de integridad

- `relationship_id`, `person_id`, slot A/B, versión de diseño/formulario/instrumento/instrucciones, respuesta aceptada, referencia T0 anterior, fecha de respuesta y procedencia retrospectiva. Identidad nominal y contactos se custodian por separado; sus valores no se guardan en Notion/Git.
- Consentimiento individual/versión y declaraciones 18+ al inicio y al responder, participación en España; no pedir fecha de nacimiento para estos filtros. Estado/fechas aportados por A y B se conservan antes de reconciliar.
- Conservar límites y precisión de las fechas por persona y comprobar el episodio común. No asignar días ficticios.
- T1 según DEC-067. Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. El mínimo de tres meses se comprueba hasta la respuesta de cada persona en relaciones vigentes y hasta la ruptura en las finalizadas. En estas últimas rige también un máximo de doce meses desde la ruptura hasta cada respuesta.
- Duración mínima de 3 meses y ruptura como máximo 12 meses al contestar **cada miembro**; elegibilidad, misma referencia temporal y disponibilidad de Y son controles separados. Desfase A/B y cambios de estado se registran; no se inventa una tolerancia máxima.
- Distinguir `no_recuerdo`, `prefiero_no_responder`, `no_aplica`, `no_recogido`, `error_tecnico` y `invalido` en un mapa de motivos por campo. No usar cero, punto medio ni respuesta de la otra persona como sustituto. La estructura del campo permite null sin declarar obligatoria una respuesta sensible.
- No imputar RAS/Q para crear un target bilateral. La elegibilidad principal requiere autorrespuesta de ambos, referencia compatible y medida válida bajo reglas ratificadas; no exige automáticamente cero ausencias T0.
- Particiones por componentes conexas de identidades personales; entrenamiento, imputación, selección y calibración dentro del split correspondiente. Mantener baselines y trazabilidad de versiones/semillas.

## 7. Dimensión y trazabilidad frente a las 225 variables

F1.01 inventaría 127 T0 agregadas, 72 derivadas y 26 de control/T1/visual. **No son 225 preguntas.** El MVP evita activar las 72 derivadas automáticamente y conserva ítems originales.

El núcleo candidato tiene **60 columnas sustantivas T0 por persona**: 22 ítems psicológicos, 36 campos propios heredados (incluidos doce indicadores de aficiones) y dos propuestas nuevas de conducta/disponibilidad. Son **49 preguntas T0 si las doce aficiones se administran como una sola multiselección**, más siete RAS: 56 por persona / 112 respuestas de preguntas por díada, sin controles, consentimiento, distancia, extensiones ni ajustes T1 opcionales. No es una medición de minutos ni la carga final de Forms. El núcleo psicológico conserva 29 ítems por persona / 58 respuestas por par.

La reserva de veinte campos propios permite recuperar las 56 bases personales no psicológicas de F1.01. Con ella se obtienen 80 columnas T0/persona (78 al reemplazar siete scores históricos por 22 ítems, más dos nuevas); no se elimina información del inventario histórico. Los scores y derivados son columnas calculadas, no preguntas adicionales.

El directorio `docs/dataset_mvp/` entrega diccionario por campo, correspondencia de los 225 nombres antiguos y cinco plantillas CSV vacías. Son artefactos de diseño con metadatos; no deben rellenarse con participantes dentro del repositorio. La futura fuente privada se acordará según protocolo; la versión anonimizada de entrega se prepara aparte. Visión y fotos quedan para sus fases, sin eliminarlas del alcance.

**Discrepancia de la fuente Notion consultada:** el anexo conserva el título de 225 variables, pero su tabla actual devuelve 214 filas. Respecto a la correspondencia local íntegra faltan `a_apego_ansiedad` y los diez campos `a_big_five_*`/`b_big_five_*`. La correspondencia entregada conserva los 225 nombres y marca cuáles se observaron realmente en Notion. El informe también presenta diferencias de numeración de los bloques de personalidad/apego respecto al archivo local; se enlazan por constructo y nombre, sin inferir equivalencia por el número. No se corrigen las fuentes históricas como parte de este diseño.

## 8. Qué se puede trabajar a continuación

1. Revisar núcleo/reserva y las dos preguntas nuevas en F2.04; resolver redacción, categorías y copia de instrumentos. No declarar reducción validada ni omitir el pool de desarrollo.
2. Formalizar copia/referente ECR, copia/rango RAS, omisiones, Q/SEM y reglas T1 con las tareas abiertas. TIPI10 y dirección ECR12/RAS7 no necesitan volver a elegirse.
3. Implementar el contrato nuevo y scorer en F2.03, aislados del legado; comprobar cronología, claves, linaje, simetría y faltantes con casos ficticios. Formularios/piloto/recogida siguen el protocolo y cauce institucional existentes.

Diseñar este esquema no completa F2.03/F2.04 ni F1, no supone validación con personas y no cambia los siete objetivos, cuatro entregables, diez fases o 296 horas del anteproyecto.
