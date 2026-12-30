# F1.09 — Auditoría de variables y características del par frente a T0

**18-12-2026 · DEC-067.** [S15 y S16](../custodia_y_piloto_previos/PILOT_S15_S16_20261217.md). Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. Las propuestas temporales anteriores quedan como historial. [Reglas de elegibilidad](../../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md).

**Vigencia 23-11-2026, posterior al acta y a las aclaraciones del investigador:** TIPI-SPA10 por persona, selección estadística de ítems con datos TFG, duración mínima3 meses y ruptura máxima12 meses; T0 anterior al inicio, una observación por par y estudio SEM para Q. RAS7 se mantiene como línea. Copias, ventanaT1 y modelo exacto siguen por concretar. [Consolidación y orden de trabajo](../cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). El prototipo v0.1 es legado de ingeniería y no habilita recogida real.

**Fecha: 23 de noviembre de 2026. Entrega documental y verificación de ingeniería.** [Tarea F1.09](https://app.notion.com/p/400512f7b5128105afaede37933293c4). Se mantiene el anteproyecto presentado y la ratificación de que **ambos miembros responden por sí mismos**. No se seleccionan escalas, ítems, fórmula de Q, ventana T1, pesos o arquitectura; tampoco se modifica el contrato v0.1 ni el formulario.

## Resumen ejecutivo

Se revisan **225 variables, sin omisiones ni duplicados**: los 153 campos de observación del contrato y los 72 derivados registrados en F1.01. De ellas, 127 son entradas T0 brutas y 72 derivados T0: **199 columnas candidatas antes de preprocesar**. Las otras 26 son controles, resultados T1, validación o atracción experimental y quedan fuera de X y de su linaje. Este recuento no equivale a preguntas de formulario, ítems psicométricos, participantes o dimensiones después del one-hot encoding.

La ejecución del constructor confirma la separación estructural: introducir valores arbitrarios en los 26 campos excluidos no altera sus entradas; los 72 derivados dependen exclusivamente de T0_RAW. Se comprueban además simetría, cálculos de referencia, faltantes, ceros y las 13 ablaciones por bloque con cinco casos ficticios en memoria. **El código hace lo que declara; eso no demuestra que las respuestas reconstruyan el pasado, que los instrumentos estén elegidos o que la semejanza prediga calidad.**

El principal trabajo pendiente es semántico: asegurar que cada respuesta se refiere a características **anteriores al inicio**, distinguir lo propio de lo deseado en otra persona y concretar instrumentos/normalización. La expresión generada «apego global», las categorías «otro/indeciso» y varias preguntas cercanas requieren revisión. Los resúmenes tienen redundancias exactas y pesos iguales provisionales; se documentan, sin eliminar campos. Los ajustes dirigidos cubren siete aspectos declarativos y no constituyen aceptación mutua, elegibilidad completa ni calidad futura observada.

El [CSV exhaustivo](VARIABLE_PAIR_FEATURE_AUDIT.csv) contiene una fila por nombre técnico con procedencia, orientación, operación, linaje, tiempos, uso, faltantes, fundamento y acciones candidatas. La evidencia verificable (`VARIABLE_PAIR_FEATURE_AUDIT_EVIDENCE_2026-11-23.json`, *histórico en Git `4753e25`*) conserva recuentos, comprobaciones y hashes. La auditoría cumple sus tres criterios documentales; las decisiones científicas siguen abiertas.

## 1. Fuentes, alcance y significado de la cobertura

Se contrastan [AGENTS.md](../../../AGENTS.md), [alcance](../../01_gestion_y_alcance/PROJECT_SCOPE.md), [decisiones](../../01_gestion_y_alcance/DECISIONS.md), [dataset](../../03_diseno_metodologico_y_datos/DATASET.md), [diccionario](DATA_DICTIONARY.md), [diseño](../custodia_y_piloto_previos/FORM_DESIGN.md) y [plantillas de preguntas](FORM_ITEMS.md) con el [esquema](../../../configs/relationship.schema.json), [registro de features](../../../configs/feature_registry.json), [schema.py](../../../src/tfg/data/schema.py) y [pairs.py](../../../src/tfg/features/pairs.py). Se parte de la [matriz F1.01](CONSTRUCT_TIME_MATRIX.md) y su [correspondencia JSON](CONSTRUCT_TIME_MATRIX.json), incorporando la precisión temporal de [F1.06](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md). Las tres comparaciones instrumentales y [F1.05](../../06_modelos_y_variable_objetivo/TARGET_AGGREGATION_COMPARISON.md) delimitan qué está propuesto y qué implementado.

La justificación bibliográfica utiliza la síntesis y las fichas ya existentes del proyecto; no se declara una nueva lectura íntegra de los artículos ni una nueva validación empírica. «Fuentes S0–S15» en el CSV remite al catálogo de F1.01, reproducido en la evidencia. Se distingue esa procedencia de la operación matemática comprobada en el código y de las acciones de diseño propuestas aquí.

| Clase | Número | Unidad y uso |
|---|---:|---|
| T0_RAW | 127 | 63 variables propias por persona × 2, más distancia inicial del par; candidatas a X |
| T0_DERIVED | 72 | Funciones deterministas de esas entradas; candidatas a X |
| CONTROL | 14 | Identidad, protocolo e integridad; enlace/validación, nunca X |
| T1_TARGET | 7 | Satisfacción A/B, Q y cuatro reservas inactivas de compromiso/confianza; nunca X |
| T1_VALIDATION | 3 | Estado, duración y ventana; auditoría externa, nunca X |
| EXPERIMENTAL_VISUAL | 2 | Valoraciones dirigidas de atracción, separadas del predictor principal |
| **Unión** | **225** | **153 campos observados + 72 derivados** |

La unión coincide exactamente con los 225 nombres de F1.01 y sus enlaces de Notion. La matriz tiene 33 filas conceptuales: 31 contienen variables existentes; **V02, fotos/protocolo visual, y V03, relevancia independiente para ranking, no tienen campos implementados**. Se conservan como necesidades de diseño, sin inventar columnas. El formulario documenta 63 plantillas personales y 27 filas comunes; al aplicar A/B a las personales se cubren los 153 campos. Las plantillas de puntuaciones representan bloques de varios ítems pendientes, no una pregunta única. Tampoco se ha recontado en esta entrega la base Formulario de Notion.

## 2. Inventario razonado de los 13 bloques personales y el contexto del par

En esta tabla cada nombre base genera exactamente `a_<nombre>` y `b_<nombre>`. «Contrastes» significa un derivado univariado por nombre base: diferencia numérica o coincidencia nominal según contrato. El CSV despliega todos los nombres completos y sus fuentes exactas.

| Matriz / bloque | Nombres base exactos | T0_RAW A+B | Contrastes | Justificación y revisión necesaria |
|---|---|---:|---:|---|
| T01 contexto | `edad`, `zona`, `estudios`, `sector_profesional`, `situacion_laboral` | 10 | 5 | Situación propia previa. Edad actual no sustituye edad inicial; dos códigos de zona no dan distancia entre domicilios. Categorías amplias no expresan afinidad. |
| T03 personalidad | `big_five_o`, `big_five_c`, `big_five_e`, `big_five_a`, `big_five_n` | 10 | 5 | Cinco dominios propios; comparar rasgos de ambos y representación de semejanza. Copia, clave, omisiones y orientación abiertas; no facetas o autocalificaciones únicas por defecto. F1.02 y Großmann/Joel. |
| T04 apego | `apego_ansiedad`, `apego_evitacion` | 4 | 2 | Dimensiones propias anteriores. Romántico previo, general y global compuesto son referentes diferentes. F1.03 y asociaciones actor/pareja justifican investigar, no validar retrospectividad. |
| T05 autonomía | `necesidad_autonomia` | 2 | 1 | Necesidad propia, distinta de cuánto contacto se desea o de lo importante que sea la independencia. Pregunta propia provisional. |
| T06 flexibilidad | `flexibilidad` | 2 | 1 | Disposición previa; no adaptación alcanzada con esa pareja. Operacionalización propia pendiente de revisión. |
| T07 conflicto | `estilo_conflicto` | 2 | 1 | Tendencia anterior, nunca evaluación de conflictos de la relación objetivo. «Mixto» compartido no describe necesariamente la misma combinación. |
| T08 intereses | `interes_deporte`, `interes_viajes`, `interes_naturaleza`, `interes_videojuegos`, `interes_cine`, `interes_musica`, `interes_lectura`, `interes_tecnologia`, `interes_cultura`, `interes_gastronomia`, `interes_ocio_nocturno`, `interes_actividades_sociales` | 24 | 12 | Selección propia de actividades antes del inicio. Falta de respuesta no es desinterés; semejanza de intereses es una hipótesis, no etiqueta de calidad. |
| T09 valores | `valor_familia`, `valor_carrera`, `valor_estabilidad`, `valor_aventura`, `valor_independencia`, `valor_crecimiento_personal`, `valor_situacion_economica`, `valor_vida_social`, `valor_salud` | 18 | 9 | Importancia propia previa. No confundir valor familia con integración familiar ni carrera con empleo/centralidad del trabajo. Nueve preguntas propias, no una escala validada por el contrato. |
| T10 proyecto vital | `modelo_relacion`, `objetivo_relacional`, `deseo_hijos`, `actitud_matrimonio` | 8 | 4 | Posiciones de cada persona; no acuerdos finalmente alcanzados ni preferencias atribuidas a la otra. Coincidencia nominal no demuestra compatibilidad efectiva. |
| T11 expectativas | `ritmo_relacion`, `contacto_deseado`, `encuentros_deseados`, `independencia_deseada` | 8 | 4 | Lo que se deseaba previamente, no frecuencia real ni satisfacción con su cumplimiento. Puede relacionarse con autonomía sin ser el mismo constructo. |
| T12 límites | `limites_amistades`, `limites_tiempo_individual`, `privacidad_deseada`, `espacio_personal` | 8 | 4 | Posiciones previas sobre amistades, tiempo, privacidad y espacio. Revisar solapamientos con expectativas; no fusionar por compartir palabras. |
| T13 estilo de vida | `integracion_familiar`, `movilidad_geografica`, `preferencia_rutina`, `centralidad_trabajo`, `frecuencia_ocio_nocturno`, `horario_vital`, `preferencia_mascotas` | 14 | 7 | Hábitos o posiciones propios anteriores; no cambios por la relación. Rutina propia y rutina deseada en el candidato son distintos datos. |
| T14 preferencias | `preferencia_edad_min`, `preferencia_edad_max`, `distancia_maxima_km`, `preferencia_hijos`, `preferencia_objetivo_relacional`, `preferencia_rutina_pareja`, `preferencia_ocio_nocturno_pareja`, `preferencia_valor_familia_pareja` | 16 | 8 | Deseos acerca del candidato antes de conocer el resultado. No reconstruirlos desde las características de la pareja elegida. Las preferencias A/B pueden diferir y aun así cada candidato ajustarse a la otra persona. |
| **Subtotal personal** | **63 bases, todas aplicadas a A/B** | **126** | **63** | **Ninguna base omitida** |
| T02 contexto diádico | `distancia_aproximada_km`, sin prefijo personal | **1** | — | Distancia declarada al inicio; no la actual ni una conversión automática de `zona`. |

La bilateridad ratificada el 23-11 exige que cada miembro aporte su propio perfil y satisfacción. No se incorpora una rama de informante único ni se pide a A completar el perfil o satisfacción de B. A/B son posiciones intercambiables, no géneros ni dos observaciones independientes.

La evidencia del proyecto es más directa para personalidad/apego y separación actor/pareja que para la selección concreta de preguntas propias de autonomía, valores, límites o hábitos. Estos bloques tienen procedencia de alcance/acuerdos y operacionalización provisional; **no se atribuye validación a cada pregunta por citar literatura general sobre relaciones**. [F1.10](../../02_bibliografia_y_estado_del_arte/STATE_OF_THE_ART.md), [F1.02](../../02_bibliografia_y_estado_del_arte/PERSONALITY_INSTRUMENT_COMPARISON.md), [F1.03](../../02_bibliografia_y_estado_del_arte/ATTACHMENT_INSTRUMENT_COMPARISON.md).

## 3. Los 72 derivados: qué significan y qué no establecen

| Familia | Número | Regla exhaustiva y linaje |
|---|---:|---|
| Diferencias | 50 | Un `par_diferencia_<base>` por cada base numérica: `abs(a_base−b_base)/(máximo−mínimo)` del contrato. |
| Coincidencias | 13 | Un `par_coincidencia_<base>` por cada base nominal: 1 si los dos códigos conocidos son iguales, 0 si difieren; null si falta alguno. |
| Resúmenes | 6 | `par_edad_media`, `par_jaccard_intereses`, `par_distancia_valores`, `par_similitud_valores`, `par_distancia_personalidad`, `par_similitud_personalidad`. |
| Ajustes dirigidos | 2 | `par_ajuste_a_b` y `par_ajuste_b_a`; preferencias propias contrastadas con atributos de la otra persona. |
| Resumen recíproco | 1 | `par_ajuste_reciproco`, armónica de los dos ajustes dirigidos. |
| **Total** | **72** | **Todos sus orígenes son T0_RAW; ninguno añade un resultado observado.** |

Las 50 diferencias incluyen diferencias **entre preferencias**, como los dos límites de edad preferida. Eso no equivale a ajustar la edad de B al intervalo deseado por A. Del mismo modo, `par_coincidencia_preferencia_hijos` compara dos deseos acerca de candidatos; `par_ajuste_a_b` compara `a_preferencia_hijos` con `b_deseo_hijos`. No se sustituyen uno por otro.

Una diferencia pierde nivel y signo: edades 20/30 y 60/70 dan la misma distancia normalizada, aunque `par_edad_media` las distingue. Coincidir en «otro», «sin_definir» o «indeciso» solo acredita el mismo código; dos «otros» pueden contener proyectos incompatibles. Tampoco dos personas con altas necesidades propias tienen automáticamente un buen ajuste: el significado de la dirección y del constructo precede al cálculo.

La distancia de valores es `sqrt(mean((A_i−B_i)^2))` sobre nueve componentes y la de personalidad sobre cinco. Cada componente tiene el mismo peso implícito; sus similitudes son exactamente `1−distancia`. No son información independiente. Jaccard usa los 12 intereses binarios: intersección/ unión; evita premiar dos ausencias, pero una unión vacía produce null. En esos resúmenes basta un componente ausente para propagar null; no existe aquí prorrateo psicométrico.

### Ajuste dirigido: siete términos, iguales y parciales

Para A→B, y de forma inversa para B→A, el constructor promedia con peso **1/7**:

1. Edad de B dentro de `[a_preferencia_edad_min, a_preferencia_edad_max]`, extremos incluidos.
2. Distancia inicial del par no superior a `a_distancia_maxima_km`.
3. `a_preferencia_hijos` igual a `b_deseo_hijos`, o preferencia «indiferente».
4. `a_preferencia_objetivo_relacional` igual a `b_objetivo_relacional`, o «indiferente».
5. `1−abs(a_preferencia_rutina_pareja−b_preferencia_rutina)`.
6. `1−abs(a_preferencia_ocio_nocturno_pareja−b_frecuencia_ocio_nocturno)`.
7. `1−abs(a_preferencia_valor_familia_pareja−b_valor_familia)`.

Si falta una fuente requerida, falta ese ajuste completo; «indiferente» no autoriza rellenar un atributo desconocido. Edad/distancia y coincidencias aportan términos binarios; los otros tres son continuos normalizados. Darles el mismo peso no demuestra igual importancia. Este índice omite, entre otros, matrimonio, modelo relacional, mascotas y varias expectativas/límites; tampoco convierte esas omisiones en irrelevancia. No implementa restricciones duras de elegibilidad.

El resumen recíproco calcula `2xy/(x+y)`: ambos ceros producen 0; una dirección ausente produce null. Sus 30 entradas de linaje contienen **29 nombres distintos**, pues la distancia común aparece en ambas direcciones. Se conserva esa secuencia exacta, sin confundir repeticiones con variables adicionales. Este uso de la armónica es diferente del agregador del target Q: modificar Q en una futura versión no obliga por sí mismo a cambiar el ajuste recíproco.

Ejemplo ficticio comprobado: A→B tiene términos `[1,1,1,1,1,0.3,1]` y da **0.9**; B→A `[1,0,0,1,0.9,1,0.5]` da **0.628571**. Su armónica es **0.740187**. Son ajustes a preferencias declaradas, no probabilidades, etiquetas de atracción o satisfacción. La literatura recíproca motiva examinar ambas direcciones; no elige un operador universal ni demuestra que Modern Hopfield sea superior. [Palomares et al.](https://doi.org/10.1016/j.inffus.2020.12.001), [Pizzato et al.](https://doi.org/10.1007/s11257-012-9125-0), según F1.10.

## 4. Separación temporal y exclusiones concretas

**Referencia temporal y momento de respuesta son distintos.** Los rasgos, hábitos, contexto y preferencias deben referirse al periodo anterior al inicio definido, pero se contestan después, con conocimiento de parte o todo el desenlace. El cálculo posterior de una distancia no cambia ese referente ni convierte el diseño en prospectivo. La etiqueta `T0_RAW` solo controla su clasificación informática.

La precisión propuesta por F1.06 debe comprobarse en todos los bloques: empleo anterior frente al actual; tendencias de conflicto previas frente a discusiones con esta pareja; independencia deseada frente a lo que finalmente ocurrió; apego previo frente a inseguridad desarrollada en el vínculo; preferencias previas frente a justificar retrospectivamente a quien se eligió. Si las citas/interacciones empezaron antes de formalizar la relación, una señal previa a la formalización puede seguir sin estar disponible para recomendar desconocidos. Estas son incidencias semánticas, no algo que resuelva un split correcto.

Los campos excluidos se inventarían individualmente en el CSV y se agrupan aquí sin omitir ninguno:

| Uso | Nombres exactos | Requisito |
|---|---|---|
| Identidad (3) | `relationship_id`, `person_a_id`, `person_b_id` | Enlace, duplicados y separación por personas/componentes; sin identidad como predictor. |
| Administración/procedencia (3) | `fecha_medicion`, `schema_version`, `is_synthetic` | Control; no aprovechar fechas, versión o origen como atajo predictivo. |
| Participación/validez (8) | `consentimiento_a`, `consentimiento_b`, `respuesta_propia_a`, `respuesta_propia_b`, `mayor_edad_actual_a`, `mayor_edad_actual_b`, `datos_completos`, `respuesta_valida` | Control de inclusión e integridad. `datos_completos` describe ausencia de null en T0; no adopta por sí mismo una regla de casos completos. |
| Resultado activo (3) | `satisfaccion_a`, `satisfaccion_b`, `calidad_relacion_0_100` | Resultados posteriores, nunca entradas. No copiar B desde A, imputar T1 ni poner 0 por no respuesta. |
| Resultado reservado (4) | `compromiso_a`, `compromiso_b`, `confianza_a`, `confianza_b` | Nullable e inactivo en formulario mínimo; no componente aprobado de Q. |
| Validación (3) | `estado_relacion`, `duracion_relacion_meses`, `referente_satisfaccion` | Estratificación/auditoría según protocolo; nunca entrada ni etiqueta automática de calidad. |
| Visual (2) | `atraccion_a_b`, `atraccion_b_a` | Rama experimental; no inyectar al predictor T0 principal ni confundir con satisfacción. |

v0.1 exige la correspondencia `actual→actual` y `finalizada→ultimo_mes_pre_ruptura`, y comprueba Q con H. **F1.05 propone documentalmente A si el estimando es satisfacción media bilateral; H sigue operativa.** F1.06 discute opciones y 30 días pre-final como concreción candidata, sin adoptarla. La fecha ISO única, duración y etiqueta de ventana no permiten verificar por sí solas inicio/final del episodio, intervalos efectivos A/B, tiempo de recuerdo ni versiones instrumentales. Serían metadatos mínimos a concretar en F2, fuera de X; no se añaden aquí.

Se mantiene la posibilidad de T0 faltante en campos nullable. Las edades iniciales y controles requeridos por el contrato se distinguen de esos faltantes; no se inventan datos para hacer pasar la validación. La imputación de entradas del pipeline se ajusta en train, según inspección de `models.py`; no es imputación del resultado ni recuperación del pasado. Los person-disjoint splits y la selección/preprocesamiento dentro de train deben mantenerse en las fases de evaluación. [Kapoor y Narayanan](https://doi.org/10.1016/j.patter.2023.100804), [Roberts et al.](https://doi.org/10.1111/ecog.02881), sintetizados en F1.10.

## 5. Hallazgos, redundancias y acciones candidatas

Los identificadores siguientes enlazan las observaciones del CSV. Una acción candidata indica qué preparar o discutir; no es una elección de escala/target ni una modificación ya autorizada del instrumento.

| ID | Hallazgo y consecuencia | Acción candidata posterior |
|---|---|---|
| H01 | «Al inicio/al comienzo» del borrador no garantiza el T0 anterior de F1.06. El recuerdo puede incorporar el desenlace. | Alinear instrucciones y comprobar comprensión/disponibilidad por bloque; registrar incertidumbre sin inventar exactitud. |
| H02 | «Apego global validado pendiente» es un texto generado insuficiente; elección y orientación Big Five/apego abiertas. `big_five_n` no define por sí solo cómo invertir estabilidad emocional. | Acordar copia, clave, normalización, omisiones y referente a partir de F1.02/03; versionar adaptación, sin cambiarla aquí. |
| H03 | Autonomía/valor independencia/expectativa independencia/límites de tiempo-espacio se solapan; también carrera-centralidad-empleo y familia-integración. No son equivalentes por nombre. | Preparar contraste semántico y carga de preguntas; conservar diferencias de definición. No fusionar o recortar automáticamente. |
| H04 | Coincidir en códigos amplios o indefinidos no demuestra contenido compartido. «Indeciso» también recibe coincidencia mecánica en ciertos ajustes. | Revisar vocabulario y significado con casos ficticios; cualquier recodificación exige decisión y versión posteriores. |
| H05 | Zona relativa a una provincia no es proximidad entre las dos personas. Dos códigos iguales pueden cubrir domicilios lejanos. | Fijar referente de zona y comprobar distancia inicial declarada con minimización; no inferir kilómetros de zona. |
| H06 | Rango 0–1, edades 18–100 y distancias 0–20000 son convenciones técnicas. Escalas propias 1–5 no acreditan equidistancia; frecuencias espaciadas desigualmente requieren cautela. | Documentar unidad/transformación por campo. No llamar a una diferencia normalizada importancia psicológica o probabilidad. |
| H07 | Similitud=1−distancia en personalidad/valores; los otros derivados también son funciones de raw. Más columnas no añaden personas ni información observada independiente. | Registrar complementos y correlación entre familias; comparar representaciones y regularización/ablaciones, sin retirar columnas en esta entrega. |
| H08 | Jaccard/RMS requieren bloque completo; unión vacía de intereses es null. Faltante no equivale a incompatibilidad. | Mantener trazas de omisiones e imputación solo en train; no inventar prorrateo de escalas ni ceros. |
| H09 | Dos perfiles de preferencias semejantes no equivalen a buen ajuste dirigido. El índice dirigido cubre siete aspectos, no todos los bloques. | Explicar cobertura parcial y contrastar preferencias con atributos correctos; no anunciar compatibilidad total o restricciones duras. |
| H10 | Peso 1/7 y pesos iguales de RMS son hipótesis de representación. Una escala común no demuestra importancia igual. | Mantener PROV-009 abierta; cualquier aprendizaje/selección de pesos usa solo train y evaluación independiente. No tratar todas las 199 columnas como un índice de igual peso. |
| H11 | Ajuste recíproco, atracción bilateral, satisfacción Q y recuperación Hopfield son resultados/operaciones distintos. | Evaluarlos por separado; no validar ranking con los scores que lo construyen ni usar pares históricos ausentes como rechazos. |
| H12 | La simetría de 70 derivados no significa que las 127 columnas personales sean individualmente invariantes. Dos ajustes cambian de dirección al intercambiar A/B. | Mantener A/B arbitrarios; `SymmetricRegressor` implementa aumento con peso total 1/relación y promedio de predicciones por ambas orientaciones. No contar orientaciones como relaciones nuevas. Inspección estática, sin entrenamiento nuevo. |
| H13 | T1/control/visual excluidos por lista positiva y linaje, pero ello no valida instrucciones, normalización ni resultado. | Conservar contrato y añadir controles semánticos en protocolo; ninguna satisfacción, ruptura, duración o ventana entra indirectamente en X. |
| H14 | Metadatos actuales insuficientes para la cronología propuesta por F1.06; flags de completitud y fecha no la certifican. | Concretar metadatos temporales/versiones y reglas de incidencias antes de recoger; no agregarlos como features por defecto. |
| H15 | No hay un banco de respuestas a ítems individuales que permita resolver «ítem significativo», TIPI20 o SEM desde estas 225 columnas. | Preparar aclaración y viabilidad metodológica; no adoptar notas ambiguas ni seleccionar ítems con todo el dataset. |
| H16 | Fotos y etiquetas independientes de ranking no están implementadas en esta matriz. | Diseñar evidencia y protocolo de las fases complementarias cuando proceda; no suplir etiquetas con los propios scores. |
| H17 | Ambos miembros autorresponden, ratificado 23-11; no se ratificaron escalas, Q o ventanas. | Mantener procedencia bilateral, concordancia de referente y tratamiento de no respuesta; no usar proxy B ni crear rama individual por inferencia. |

Las redundancias exactas no son necesariamente un fallo de código. Pueden ser inocuas para algún modelo y afectar regularización, interpretación o importancias de otro. El ensayo defendible es raw frente a raw+derivados y ablaciones completas de familias, con las mismas particiones y sin seleccionar sobre test. No se concluye que deba mantenerse o eliminarse una feature concreta antes de la evidencia. Großmann y Joel fundamentan esta comparación y sus límites de traslado, no una regla universal de similitud. [Großmann et al.](https://doi.org/10.1371/journal.pone.0213569), [Joel et al.](https://doi.org/10.1073/pnas.1917036117).

### Notas de tutor pendientes, sin adopción

Se consulta el [acta existente](https://app.notion.com/p/405512f7b5128167891acd7db4a12746) el 23-11. Sigue rotulada borrador y sus asuntos continúan Pendiente. La reunión fue comunicada el 20-11; no se inventa su fecha exacta ni asistentes.

- **R03, «TIPI-SPA 20»:** F1.02 documenta TIPI de diez ítems por persona. Veinte podría referirse al total bilateral u otra cosa; no se ha identificado una copia española de veinte ítems elegida para este estudio. No se cambia BFI-2-S ni se transforma el total bilateral en longitud de escala.
- **R04, «ítem más significativo»:** faltan criterio, constructo, datos y objetivo. Un campo `big_five_*` es una puntuación de dominio, no un ítem. Elegir por asociación con Q en toda la muestra introduciría selección sobre el resultado/test; seleccionar predictores dentro de train tampoco convierte una escala recortada en una forma validada. No se elige ningún ítem.
- **R01, ecuaciones estructurales para obtener un valor único:** faltan estimando, indicadores, modelo identificado, medida, tamaño/estimador y validación. APIM fundamenta dependencia actor/pareja, no impone SEM ni proporciona por sí solo Q. Las siete columnas T1 no son siete indicadores observados activos intercambiables: cuatro son reservas. No se adopta factor latente ni se usa un modelo entrenado sobre todo el dataset para producir etiquetas de evaluación.

Estos puntos se remiten al cierre metodológico con tutor. La ratificación bilateral es la única decisión nueva incorporada como vigente; la auditoría no convierte anotaciones incompletas en acuerdos científicos.

## 6. Verificación reproducible y límites de sus resultados

El script [audit_variable_pair_features.py](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/tools/audit_variable_pair_features.py) es de solo lectura. Se ejecutó con Python 3.12.14, NumPy 2.3.5 y Pandas 3.0.1. Crea cinco fixtures T0 en memoria; no lee participantes, no guarda datos ficticios ni entrena modelos. Las filas se diseñan para comprobar operaciones del constructor, no para pasar por el validador completo como relaciones reales.

Comprobaciones relevantes:

- Cobertura 225/225, igualdad de nombres/clases con esquema Python/JSON y registro; 127 raw y 72 derivados; correspondencia exacta de fuentes F1.01/registro/ejecución; cobertura de las 63 plantillas personales y 27 filas comunes.
- Las 199 features tienen fuentes T0; los 26 campos excluidos añadidos con valores centinela no alteran ninguna feature.
- Al intercambiar A/B se conservan **70 derivados** y se intercambian exactamente los **dos ajustes dirigidos**.
- Ejemplos numéricos independientes de ajustes, armónica y RMS; nulls en coincidencias, vectores y preferencias; unión de intereses vacía; ambos ajustes cero; coincidencia de categorías amplias e «indiferente» con candidato desconocido.
- Complementos exactos distancia/similitud y **13 ablaciones** que retiran todo derivado dependiente de cada bloque, incluidos los multibloque. Ejemplo: retirar valores elimina 32/199 columnas, pues también elimina ambos ajustes y su recíproco.
- Inventario CSV sin omisiones/duplicados y coherente con roles, fuentes y metadatos del registro. Los hashes de diez archivos científicos/de contrato revisados no cambian durante la ejecución.

Ejecutar desde la raíz con `python -B tools/audit_variable_pair_features.py`. La evidencia JSON conserva cada comprobación y los resultados completos de ablación. **No se midió fiabilidad, validez retrospectiva, calidad predictiva ni utilidad de recomendación.** No se reejecuta entrenamiento o batería general: no se modificó el código científico y estas comprobaciones verifican los riesgos concretos de la auditoría.

## 7. Los tres criterios de F1.09 cubiertos

| Criterio literal | Evidencia entregada | Límite que permanece |
|---|---|---|
| «Inventario de bloques, procedencia, momento temporal y derivados del par con su justificación.» | Secciones 1–4, 13 bloques/63 bases, contexto diádico, seis clases, 72 derivados y CSV de 225 filas con fuentes y ambos momentos. | Preguntas/instrumentos y metadatos definitivos por acordar; no se afirma que el inventario valide cada campo. |
| «Se distinguen rasgos propios, coincidencias/distancias y ajuste de preferencias A→B/B→A.» | Secciones 2–3, familias/orientaciones del CSV, ejemplo 0.9/0.628571/0.740187 y prueba de swap. | No se presupone utilidad incremental, reciprocidad observada o beneficios de Hopfield. |
| «Linaje sin satisfacción, ruptura, duración ni otro T1 como entrada; pesos iguales se mantienen como hipótesis descriptiva por validar.» | Lista de 26 exclusiones, linaje completo, prueba con centinelas y 13 ablaciones; H06/H10/H13 y fórmulas explícitas. | No se adopta ponderación, fórmula de Q ni ventanas; la temporalidad sustantiva depende también de la recogida. |

Esta entrega permite preparar F1.11 y contrastar hipótesis/experimentos con los bloques reales. El cierre F1.16 y el desarrollo de F2 requieren concretar las decisiones abiertas y trasladarlas después, con versión y procedencia, al diseño, instrumentos y código afectados. No se da por completada la fase científica o la recogida por existir este inventario.
