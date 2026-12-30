# Estructura de la versión piloto de Google Forms

**29-12-2026 · DEC-074–077:** [diseño consolidado v1.2](PEND_CONSOLIDACION_20261229.md): 80 preguntas, 27 pantallas; Salida 25, Consulta 26, Gracias por participar 27. Edición comunicada, pendiente de verificar API e interfaz. Las entregas fechadas inferiores son históricas.

**18-12-2026 · DEC-068.** S17 y S19 incorporadas sin S18. Se comprobaron en vista previa las tres opciones de S17 y el acceso desde S16 o por omisión en S15. 80 preguntas y 27 pantallas. Recepción pausada, cero respuestas.

**18-12-2026 · DEC-067.** [S15 y S16](PILOT_S15_S16_20261217.md). Valoración general y RAS de Moral en pantallas 22 y 23. Cierre provisional, consulta y salida en 24–26. Las notas fechadas anteriores son históricas.

**Histórico del 17-12-2026. DEC-065, sustituida por DEC-067.** [Entrega 6](PILOT_S15_S16_20261217.md). En la pantalla 22 se identifica el periodo de 30 días. Las dudas van a consulta y se omite la valoración cuando falta recuerdo o se prefiere no responder.

**17-12-2026. DEC-064.** [Entrega 5](../08_archivo_historico/entregas_piloto_anteriores/PILOT_S12_S14_20261217.md). Intereses en pantallas 18–19, hábitos en 20 y preferencias en 21. El máximo de distancia se registra por tramos y admite el código 5 sin límite. La rutina de pareja se concreta como horario natural. Cierre temporal en 22, consulta en 23 y salida en 24.

**17-12-2026. DEC-063.** [S09–S11 en revisión](../08_archivo_historico/entregas_piloto_anteriores/PILOT_S09_S11_20261216.md). Proyecto, cercanía y valores en pantallas 15–17. Cierre temporal en 18, consulta y salida en 19 y 20. Recepción pausada hasta nueva indicación. Esperar revisión antes de S12.

**16-12-2026. DEC-062.** [Entrega 3 en revisión](../08_archivo_historico/entregas_piloto_anteriores/PILOT_SCALES_20261216.md). Las dos rutas de S06 llevan a S07 y después a S08, pantallas 13 y 14. Cierre temporal en 15, consulta y salida en 16 y 17. Recepción pausada. Esperar revisión antes de S09.

**15-12-2026. DEC-061.** [Entrega 2 en revisión](../08_archivo_historico/entregas_piloto_anteriores/PILOT_CONTEXT_20261214.md). El tramo válido de S04 continúa a las instrucciones de S05 y al contexto de S06. Las pantallas 10–13 contienen instrucciones, contexto, sector condicional y cierre provisional. Consulta y salida quedan en 14–15. Recepción pausada. Esperar revisión antes de S07.

**14-12-2026. DEC-059.** [Opción B](../08_archivo_historico/entregas_piloto_anteriores/PILOT_ENTRY_20261214.md#participaciones-sucesivas-sin-correo). La persona guarda un código permanente para futuras participaciones. S03 mantiene únicamente la invitación individual de la relación. No se pide correo para reconocer a quien vuelve.

**14-12-2026. [Entrega 1 en revisión manual](../08_archivo_historico/entregas_piloto_anteriores/PILOT_ENTRY_20261214.md).** DEC-058 actualiza el mapa histórico inferior. S00–S04 están en el original con recepción pausada. S03 pide un único código por persona y relación. En S04 cada miembro declara sus fechas y el equipo contrastará las dos respuestas después. El inventario vigente contiene 134 entradas. No avanzar a S05 hasta la revisión.

**Actualización de S00–S01 · 13-12-2026.** DEC-057 reúne la bienvenida y el [consentimiento por capas](../05_etica_y_privacidad/LAYERED_NOTICE_AND_FORMS_CONSENT.md) en el bloque de entrada del formulario existente «Piloto TFG · Compatibilidad relacional». La decisión afirmativa lleva a la casilla individual vinculada con `control_respuesta.consentimiento`. La negativa lleva a Salida. El borrador sigue privado y el siguiente bloque es S02.

**12 de diciembre de 2026 · Propuesta estructural · DEC-054.** Fuente principal: `MANUAL/Dataset/Variables_dtype.xlsx`, leído de nuevo en esta fecha. Se prepara el esquema completo para construir después por bloques. No se crea un Google Form, se redacta íntegramente el cuestionario o se abre recogida.

[Versión en Notion](https://app.notion.com/p/434512f7b51281cca06edc650f47faab) · [Decisión DEC-054 / Notion DEC-036](https://app.notion.com/p/434512f7b5128189bdfdce62bd42b2a1) · Correspondencia con el Excel actual (`STRUCTURE_AND_MAPPING.json`, *histórico en Git `4753e25`*).

## 1. Organización general recomendada

**Un formulario individual común para todas las relaciones.** Cada persona enviaría una respuesta por relación y contestaría únicamente sobre sí misma. Dos respuestas individuales vinculadas formarían posteriormente una observación de relación en la tabla de análisis.

No se propone una respuesta conjunta en la que una persona complete las preguntas de ambas ni una batería duplicada «H y M» dentro del mismo envío. El diseño H/M del dataset de análisis se obtiene al unir las respuestas mediante la correspondencia privada de identidades y roles. A/B como orden de participación no equivale automáticamente a H/M. El Excel conserva referencias A/B históricas: esta correspondencia debe concretarse antes de implementar, sin deducir sexo del nombre o alterar la población por inferencia.

La respuesta individual contiene tres partes claramente separadas: **entrada y relación de referencia**, **características previas T0**, y **satisfacción posterior T1**. La evaluación del piloto va al final y queda fuera de las variables del modelo.

## 2. Qué contiene el Excel actual

La lectura actual devuelve **135 entradas de variables** en la hoja Variables, además de su encabezado. La revisión de diciembre anterior documentaba 153: se conserva como historial y no se reutiliza su recuento para esta estructura. El archivo actual tiene SHA-256 `6376573631630ba4e1249214456400336b213ea342febd756c5948d71a7a0df5`.

| Contenido personal que requiere respuestas | Campos por persona |
| --- | ---: |
| Contexto previo | 5 |
| TIPI10 | 10 |
| ECR12 | 12 |
| Proyecto y deseos | 3 |
| Cercanía, hábitos de contacto y disponibilidad | 6 |
| Valores | 8 |
| Intereses | 13 |
| Hábitos y conducta | 4 |
| Preferencias sobre la pareja | 8 |
| **Subtotal T0 personal** | **69** |
| RAS7 T1 | 7 |
| **Total personal T0 + RAS** | **76** |

La distancia previa del par, controles, consentimiento, fechas y comentarios del piloto se cuentan aparte. Los trece intereses pueden recogerse con una multiselección que genere trece columnas. Si los demás ítems se presentan individualmente, el núcleo equivaldría a 64 unidades de pregunta, antes de distancia, controles y bifurcaciones; una cuadrícula puede cambiar el número de elementos visibles, no el número de respuestas a ítems. No se presenta ese número como duración ni longitud total del formulario.

## 3. Mapa completo de secciones

Los códigos son referencias de diseño. El formulario muestra títulos sencillos y utiliza subsecciones cuando una respuesta determina el recorrido.

| Código | Título para la persona participante | Contenido | Tipo de presentación y organización |
| --- | --- | --- | --- |
| S00–S01 | Bienvenida, información y consentimiento | Finalidad, responsable, autorrespuesta privada, duración por medir e información por capas | Decisión individual. Sí abre una casilla obligatoria y No lleva a Salida sin preguntas. |
| S02 | Comprobación de participación | 18+ al responder y antes del inicio; participación desde España | Subfiltros breves, cada decisión con su ruta; sin pedir DNI o nacimiento |
| S03 | Tu participación y la relación | Código personal estable y código de relación; comprobación de referencia | Respuesta corta o enlace individual previsto; nunca nombres de la pareja |
| S04 | La relación sobre la que responderás | Estado y episodio; fechas/precisión; mínimos de duración y recencia | Opción única que abre S04-V o S04-F; rama de duda/revisión |
| S05 | Antes de iniciar esta relación | Instrucción común de recuerdo T0 y posibilidad de no recordar | Texto de transición; sin puntuación |
| S06 | Tu situación antes del inicio | Contexto personal y distancia previa del par | Cinco campos personales y una declaración de distancia; sección corta |
| S07 | Cómo eras habitualmente | Diez ítems TIPI-SPA v2 | Diez respuestas en orden original, con formato móvil legible |
| S08 | Cómo vivías tus vínculos afectivos | Doce ítems Spanish ECR-12 | Doce respuestas en su orden verificado; referente previo pendiente de fijar |
| S09 | Qué buscabas en una relación | Modelo de relación, hijos y matrimonio | Tres preguntas categóricas diferenciadas |
| S10 | Contacto y tiempo que deseabas | Ritmo, contacto, encuentros, independencia, hábito y disponibilidad | Seis preguntas, distinguiendo deseos de conducta/capacidad |
| S11 | Qué era importante para ti | Ocho prioridades de valores | Ocho respuestas con anclajes 1–5 por concretar; revisar uso móvil de cuadrícula |
| S12 | Tus intereses | Trece aficiones del inventario | Multiselección con ruta distinta para ninguno/no recuerdo/no respuesta |
| S13 | Hábitos y desacuerdos | Horario, ocio nocturno, autonomía y estilo de conflicto | Cuatro preguntas; no convertir categorías de conflicto en una nota |
| S14 | Qué preferencias tenías sobre tu pareja | Edad, distancia y preferencias concretas | Ocho campos; números, opciones únicas y conjuntos según significado |
| S15 | La relación en su conjunto | Confirmar que puede valorar toda la relación | Solo la respuesta afirmativa dirige a S16 |
| S16 | Tu satisfacción general con la relación | Siete preguntas de Moral (2008) adaptadas | Opcionales de 1 a 5, con anclajes específicos |
| S17 | Revisión de tu participación | Declaración de respuesta propia e incidencias necesarias | Confirmación individual, sin pedir justificar o consensuar valoraciones |
| S18 | Omitida por el investigador | Sin preguntas | Sin pantalla |
| S19 | Finalización | Agradecimiento, contacto y procedimiento de retirada previsto | Confirmación neutra; sin respuestas, puntuaciones o estado de participación del otro |

### Ramas de S04

| Rama | Qué debe permitir | Continuación |
| --- | --- | --- |
| S04-V, vigente | Inicio y precisión, duración mínima hasta la respuesta de cada persona | S05 o consulta si hay dudas |
| S04-F: relación finalizada | Identificar inicio y ruptura con su precisión, verificar mínimo de tres meses y límite de doce desde ruptura para quien responde | S05 cuando la referencia sea evaluable; incidencias a revisión |
| S04-R: duda factual | Indicar que no se identifica el episodio o hay una fecha/estado incierto | Ruta de revisión definida; no fingir una fecha exacta ni inclusión automática |
| Salida | Negativa de consentimiento o incumplimiento claro | Cierre neutral, sin administrar las escalas |

Las fechas aproximadas pueden ser válidas como información: se conserva su precisión y se evalúan límites. «No recuerdo el día» no equivale necesariamente a «no puedo identificar la relación». Las reconciliaciones o episodios contradictorios requieren una regla de revisión, no sumar duraciones por comodidad.

## 4. Contenido de cada bloque personal

### S06 — Contexto previo

| Campo | Qué representa | Organización propuesta |
| --- | --- | --- |
| `edad` | Años antes del inicio | Número entero; no edad actual |
| `zona` | Tipo de entorno previo: rural, urbano o periurbano | Opción única; no dirección o coordenada |
| `estudios` | Estudios en ese momento | Opciones del inventario con etiquetas comprensibles |
| `situacion_laboral` | Situación previa | Opción única; conserva las situaciones estudiante/trabajo diferenciadas |
| `sector_profesional` | Sector aplicable en ese momento | Pregunta condicionada si procede; diferenciar no aplica y no respuesta |
| Declaración de distancia T0 | Distancia aproximada entre residencias previas | Respuesta numérica opcional; cada informe se conserva antes de reconciliar `distancia_aproximada_km` |

El Excel referencia una declaración individual de distancia que no figura actualmente en control_respuesta. Es un pendiente de transporte, no permiso para escribir ambas respuestas directamente sobre una sola celda reconciliada. Tampoco `zona` sirve para calcular kilómetros: su unidad «km» en el archivo es incoherente con su dominio categórico.

### S07 y S08 — Instrumentos T0

| Bloque | Variables | Forma de integración |
| --- | --- | --- |
| TIPI10 | `tipi_01`–`tipi_10` | Mantener copia TIPI-SPA v2 y orden; puntuar e invertir después, conservando originales |
| ECR12 | `ecr12_01`–`ecr12_12` | Mantener selección/orden documentados; distinguir referente previo de apego hacia esta pareja ya formada |

No se redactan aquí nuevas traducciones ni se agrupan los ítems por el factor que calcularán: el orden procede de la copia. Para móvil se propone una pregunta por ítem; una cuadrícula breve solo se elegiría si la prueba de uso demuestra legibilidad. Las omisiones no se codifican como un octavo valor dentro del rango 1–7. Etiquetas, formato de omisión y adaptación temporal se cerrarán con la [guía de escalas](../03_diseno_metodologico_y_datos/SCALES_AND_SCORING_GUIDE.md).

### S09 — Proyecto y deseos

`modelo_relacion`, `deseo_hijos`, `actitud_matrimonio`. Separar deseo propio de lo que se aceptaría en otra persona. El Excel del 14 de diciembre ya contempla una sola respuesta para `deseo_hijos`. Se pregunta por el futuro, incluidos más hijos si ya se tenían. Se distinguen indecisión, indiferencia y omisión.

### S10 — Cercanía y disponibilidad

| Campos | Qué mantener separado |
| --- | --- |
| `ritmo_relacion`, `contacto_deseado`, `encuentros_deseados`, `independencia_deseada` | Ritmo y necesidades deseadas antes del inicio |
| `contacto_habitual` | Hábito previo en vínculos cercanos, con referente claro |
| `encuentros_disponibles` | Capacidad previa para verse, no contacto que finalmente ocurrió |

En el Excel, encuentros deseados/disponibles tienen unidad **días por semana, 0–7**. La redacción futura debe preguntar días, no número ilimitado de encuentros, para conservar ese dominio. Una respuesta 0 válida no se confunde con ausencia. Se revisará el posible solapamiento entre independencia deseada y necesidad de autonomía de S13, sin eliminar un campo por inferencia.

### S11 — Valores

Ocho contenidos: `valor_familia`, `valor_independencia`, `valor_aventura`, `valor_crecimiento_personal`, `valor_estabilidad`, `valor_salud`, `valor_situacion_economica`, `valor_vida_social`.

Cada uno conserva su respuesta. No se añade una pregunta de «valores totales» ni se fuerza una escala psicológica única. Las etiquetas core/extension del archivo son prioridades de trabajo, no evidencia de validez o una autorización para suprimir el bloque de reserva. La estructura completa los conserva identificados para la revisión de carga.

### S12 — Intereses

Trece opciones: actividades sociales, cine, cultura, deporte, gastronomía, lectura, música, naturaleza, ocio nocturno, tecnología, viajes, videojuegos y mascotas. Corresponden a `interes_*`.

Propuesta de navegación: primero distinguir si la persona puede indicar intereses, no tenía ninguno de la lista, no recuerda o prefiere no responder. Solo en el primer caso se muestra la lista multiselección. Esto permite reservar el cero para una negativa y mantener ausente un bloque no respondido. No confiar en una casilla «Ninguno» que pueda marcarse simultáneamente con aficiones; Google Forms no resuelve por sí solo esa exclusividad semántica.

### S13 — Hábitos y conducta

`horario_vital`, `frecuencia_ocio_nocturno`, `necesidad_autonomia`, `estilo_conflicto`. Mantener las cuatro respuestas diferenciadas. El estilo de conflicto es categórico; no se crea una escala «constructivo–destructivo» con códigos arbitrarios. El título de hábitos del Diccionario todavía menciona preferencia_rutina, aunque la variable de este bloque es horario_vital.

### S14 — Preferencias sobre la pareja

| Campos | Formato propuesto | Revisión necesaria |
| --- | --- | --- |
| `preferencia_edad_min`, `preferencia_edad_max` | Dos enteros | Relación mínimo ≤ máximo, a comprobar; no son la edad del otro |
| `distancia_maxima_km` | Número no negativo | Distancia aceptada, distinta de distancia factual |
| `preferencia_hijos` | Conjunto de categorías aceptadas si se mantiene el dominio | Aclarar deseo futuro frente a tener hijos previamente |
| `preferencia_ocio_nocturno_pareja` | Opción única | No confundir con ocio propio |
| `preferencia_mascotas` | Opción única | Preferencia de convivencia, no interés ni tenencia factual |
| `preferencia_rutina_pareja` | Opción única según dominio actual | El dominio actual habla de cronotipo; confirmar si esa es la definición pretendida |
| `preferencia_valor_familia_pareja` | Categorías aceptadas, si esa es la intención | No sustituir por la prioridad familiar propia |

Las validaciones entre preguntas no se presuponen disponibles como reglas nativas: se documentan para la comprobación/importación posterior. No se pregunta al participante si «encaja» con su pareja ni se rellena con su opinión un ajuste que deba calcularse.

## 5. Transición T1 y satisfacción

Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. El mínimo de tres meses se comprueba hasta la respuesta de cada persona en relaciones vigentes y hasta la ruptura en las finalizadas. En estas últimas rige también un máximo de doce meses desde la ruptura hasta cada respuesta.

[Guía de la entrega 6](PILOT_S15_S16_20261217.md). La pantalla 22 lleva a S16 solo si se puede valorar la relación. Las dudas van a consulta y las omisiones a S17. La pantalla 23 recoge siete respuestas individuales T1 de 1 a 5.

## 6. Datos que no deben presentarse como preguntas

| Grupo | Ejemplos | Tratamiento posterior |
| --- | --- | --- |
| Puntuaciones personales | `big_five_*`, `apego_ansiedad`, `apego_evitacion`, `satisfaccion_ras` | Calcular desde ítems y receta verificada |
| Objetivo | `q_sem`, `q_status` | Desarrollar/registrar tras medida y modelo, no pedir una nota de compatibilidad |
| Derivados del par | `dif_abs_*`, `coincide_*`, `jaccard_intereses`, `ajuste_*` | No preguntar; su presencia en el Excel tampoco decide su inclusión en APIM/PLS |
| Resultados temporales | `duracion_observada_dias`, `ruptura_observada` | Obtener desde referencia/estado aprobados; no introducirlos como T0 |
| Validez | `ras_valid`, `estado_valido` | Determinar mediante reglas, no pedir al participante declarar que sus datos son válidos |
| Metadatos de envío | `response_id`, `fecha_respuesta` | Generar o conservar desde el sistema |
| Referencias reconciliadas | `inicio_precision`, `fin_precision`, distancia del par | Conservar informes originales y resolver con precisión/estado de revisión |

Los cinco nuevos factores opcionales del [informe de nivel C](../06_modelos_y_variable_objetivo/LEVEL_C_HYPOTHESES_PLSSEM.md) no se incorporan a esta estructura como preguntas nuevas: no forman parte del inventario elegido ni están adoptados como escalas. Las fotografías tampoco pertenecen a este piloto tabular.

## 7. Metadatos pendientes que el Excel no cubre por completo

La hoja control_respuesta actual tiene ocho entradas, dos de ellas claves; el Diccionario sigue anunciando quince variables de control. Hay referencias a controles ausentes. Para implementar el protocolo se necesitará definir un transporte mínimo auxiliar, **fuera de los predictores**:

- Versiones de formulario, consentimiento, instrumentos y receta de puntuación.
- Fechas de inicio/ruptura declaradas individualmente, con precisión; no usar una sola columna datetime para representar a la vez fecha y grado de precisión.
- Declaración individual de distancia previa antes de reconciliarla.
- Episodio compartido, versión de formulario y respuesta al filtro de valoración global.
- Declaraciones de elegibilidad 18+ en ambos momentos y participación en España.
- Correspondencia privada persona–relación–rol y disposición de incidencias.
- Canal de captación, cuando se justifique en el protocolo, solo como control de cobertura.

Estos metadatos proceden de F1.20/F2 y de la necesidad de vincular respuestas. Sus nombres definitivos no se añaden silenciosamente al Excel o al contrato. La especificación de cada uno corresponde al siguiente trabajo del flujo, antes de importar respuestas reales.

## 8. Bifurcaciones que debe prever Google Forms

| Decisión | Recorrido previsto |
| --- | --- |
| No acepta participar | Salida sin escalas; resolver en la implementación cómo evitar guardar datos innecesarios |
| Incumple claramente una condición de edad/territorio | Salida neutral |
| Vigente/finalizada | Una de las dos ramas temporales; después vuelven al recorrido común |
| No recuerda con precisión o hay episodio ambiguo | Ruta de revisión; no sustituir por una fecha inventada |
| Sector profesional no aplicable | Omitir el sector específico, conservando no aplica |
| Intereses: lista/ninguno/no recuerdo/no respuesta | Mostrar multiselección solo si procede |
| No puede valorar T1 | Ruta de incidencia/partial prevista, sin asignar satisfacción cero |
| Participante de prueba técnica o piloto con personas | Versiones/destinos de datos separados; no tratar datos ficticios como personas |

Google permite saltar secciones desde preguntas de **opción única o desplegable**, no desde cualquier tipo de campo. Los filtros críticos se ubicarán como decisiones finales de su subsección para evitar rutas contradictorias. La comparación de fechas, códigos, intervalos y dos respuestas requiere comprobación adicional; no se promete resolverla con saltos nativos. [Ayuda oficial sobre bifurcaciones](https://support.google.com/docs/answer/141062?hl=es).

La opción de Forms «Enviar formulario» finaliza enviando una respuesta: no equivale a salir sin conservar datos. La salida por no consentimiento debe diseñarse y comprobarse específicamente. Un esquema documental no garantiza todavía ese comportamiento.

## 9. Cierre y evaluación del piloto

S17 (24) pregunta «¿Has respondido personalmente y por separado, sin acordar tus respuestas con tu pareja o expareja?». Solo el sí confirma `respuesta_propia` y abre S19. La negativa y las dudas van a consulta (26) con instrucción de cerrar sin enviar. Excluir de análisis cualquier envío sin confirmación.

Se omite S18 por decisión del investigador.

El tiempo de envío de Forms no mide cuánto se tardó en contestar. La duración real se estudiará con un procedimiento de piloto acordado o con una estimación declarada identificada como tal; no se obtiene restando marcas que aún no existen. Se conservan por separado comentarios de comprensión y datos de escalas. No se incorporan automáticamente datos piloto a la muestra definitiva si cambian copia, orden o instrucciones.

S19 (25) agradece la participación y explica el envío y la retirada mediante a.vera.3@uma.es. Se guardó la confirmación posterior sin mostrar resultados ni ofrecer otro envío. Consulta y salida quedan en 26 y 27.

## 10. Cómo lo construiremos por entregas

| Entrega posterior | Contenido a concretar y revisar |
| --- | --- |
| 1. Entrada y circuito | S00–S04: información, consentimiento, filtros, códigos, ramas y referencia compartida |
| 2. Instrucciones y contexto | S05–S06: T0, contexto y distancia con omisiones/precisión |
| 3. Escalas T0 | S07–S08: copias y formato de TIPI/ECR, sin reordenar por factores |
| 4. Banco propio | S09–S14: deseos, cercanía, valores, intereses, hábitos y preferencias |
| 5. T1 y cierre | S15, S16, S17 y S19 en revisión |
| 6. Comprobación del recorrido | [Ensayo del 19 de diciembre](PILOT_QA_20261219.md) realizado con dos respuestas ficticias. Pendientes las condiciones de apertura y el piloto con personas. |

Revisar el aviso y la retirada, la copia RAS de S16, el manejo de las salidas y la evidencia de envío antes de abrir. El original y la copia permanecen pausados.

## 11. Incidencias de la fuente y trazabilidad

Se conserva el Excel intacto. Además de los controles ausentes, se identifican para revisión: `zona` categórica con unidad km; `deseo_hijos` categoría con dominio de conjunto; `inicio_precision`/`fin_precision` tipados como fecha-hora pese a su nombre y función reconciliada; descripción de hábitos desactualizada; `interes_mascotas` con procedencia copiada de videojuegos; Jaccard todavía definido para doce intereses aunque existen trece; derivados con fuentes mal nombradas o comparaciones entre dos preferencias en vez de preferencia/perfil. No se reparan ni se adoptan esos derivados por esta entrega.

La extracción y correspondencia originales se guardaron en `docs/form_pilot_20261212/` *(conservadas en el historial Git `4753e25`)*; la versión operativa de cabeceras del piloto vigente reside en [PILOT_CSV_20261219.json](esquemas_piloto/PILOT_CSV_20261219.json). Se comprueba cobertura de todas las entradas actuales, distinguiendo preguntas, controles, claves y cálculos; las referencias de 153 filas/232 columnas son antecedentes, no la descripción literal del archivo actual.

Recursos: [PROJECT_SCOPE](../01_gestion_y_alcance/PROJECT_SCOPE.md), [FORM_DESIGN](FORM_DESIGN.md), [F2](../01_gestion_y_alcance/F2_TASKS.md), [identidad H/M](../08_archivo_historico/dataset_legado/DATASET_HM_DESIGN.md), [guía de escalas](../03_diseno_metodologico_y_datos/SCALES_AND_SCORING_GUIDE.md), [F1.19](../03_diseno_metodologico_y_datos/F1_19_ITEM_SELECTION_PROTOCOL.md) y [F1.20](../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md). La antigua meta de 100 relaciones para enero queda como antecedente histórico no vigente; no es el tamaño del piloto ni evidencia de que esta versión ya pueda difundirse.

DEC-054 registra la petición de preparar **solo la estructura piloto** desde el inventario actual. El recorrido individual, sus formatos y rutas son propuestas para la construcción por etapas. Se conserva el anteproyecto, siete objetivos, cuatro entregables, diez fases y 296 horas; no se crea/publica Forms, envía invitaciones o recoge datos.
