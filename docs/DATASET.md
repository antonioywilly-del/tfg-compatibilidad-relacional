# Contrato del dataset

**18-12-2026 · DEC-067.** [S15 y S16](PILOT_S15_S16_20261217.md). Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. En el prototipo sintético 0.1.1, `referente_satisfaccion` toma `relacion_completa` para ambos estados y queda fuera de X. Los registros 0.1 con `ventana_t1` no se recodifican como globales. Regenerar los sintéticos desde la semilla. El [diccionario del piloto](PILOT_S16_20261218.json) concreta rango y orden del inventario de partida sin modificar las fuentes ni dar por implementado el importador.

**14-12-2026. DEC-060.** El [esquema separado de custodia](CUSTODIA_CODIGOS.md) reserva cinco tablas auxiliares. La vista de enlace para revisión solo contiene response_id, person_id y relationship_id. Se mantienen los 134 campos de diccionario de la plantilla de recogida.

**14-12-2026. [Plantilla de recogida](PILOT_ENTRY_20261214.md).** DEC-058 conserva 134 entradas de Variables_dtype en cinco tablas y separa los controles auxiliares. La persona y la relación se resuelven desde una invitación individual. La identificación estable permite particiones sin personas compartidas. La proyección H/M y la migración del contrato histórico siguen pendientes.

**Diseño solicitado 05-12-2026 — precedencia para la nueva plantilla:** [estructura por relación H/M](DATASET_HM_DESIGN.md), DEC-049: una fila por relación, 232 columnas, H=hombre/M=mujer y campos compartidos sin repetición personal. El formato A/B, contrato activo y CLI descritos más abajo siguen como ingeniería histórica; no se han migrado por crear esta plantilla. T0/T1, identidad estable y person-disjoint se mantienen.

**Diseño candidato nuevo — 03-12-2026:** [Dataset MVP 0.2-draft](DATASET_MVP_DESIGN.md), [diccionario/plantillas](dataset_mvp/README.md) y [Notion](https://app.notion.com/p/42b512f7b5128115b8fed759185290dc). DEC-047 registra ECR12 como base pedida para este diseño; copia/referente y omisiones pendientes. Cinco tablas lógicas separan ítems, contexto, autorrespuesta, T1 y derivados T0. Núcleo/reserva son propuestas, no reducción validada ni sustitución del pool de DEC-038. El contrato de abajo conserva su historia; estos metadatos no implementan migración, importación o scorer y no habilitan datos reales.

**Histórico F1.20 del 01-12-2026. Propuesta sustituida por DEC-067.** [Reglas temporales](F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md), [diccionario seguro](f1_20/TEMPORAL_METADATA_SPEC_2026-12-01.json). El investigador selecciona explícitamente el01-12 como propuesta de trabajo los últimos30 días comunes, hastaR0si vigente o rupturaEsi terminó. PROV-005 se precisa y conservaProvisional para el protocolo global; reglas de calendario/extremos/episodios, copia/adaptaciónRAS/Q y comparabilidad deben formalizarse. Fechas/tokens privados; I/Eporinformante con precisión/rangos,R0previo,rA/rB y eventos/compatibilidad/versiones. Sin día inventado ni T1imputado. Estado/duraciónobservada/fechas/ventanas/desfases excluidos deX. El contratov0.1 no se amplía o recodifica: migraciónF2.03 pendiente.

**Desarrollo F1.18 — 01-12-2026:** [EspecificaciónSEM](f1_18/SEM_MEASUREMENT_SPEC_2026-12-01.json) y [explicación](F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md). Conservar ítemsT1, satisfaccionesA/B y scoreQestimado/versión/precisión en custodia privada. T0 no participa en puntuaciónQ. Escala latente anclada, sin clip0–100 o mapeoH legado automático. El contrato activo no se modifica: migración/scorer siguen en F2.03 tras cierre.

**Actualización F1.19 — 25-11-2026:** [Banco documental de ítems](f1_19/CANDIDATE_ITEM_BANK_2026-11-25.json),29 posiciones/58 columnas bilaterales condicionado;44 T0 y14 T1. Metadatos de candidato, no contrato ejecutable. Guardar respuestas/versiones solo en custodia privada; no incorporarlas a Git/Notion. El esquema agregado v0.1 no se modifica ni admite por ello personas reales. La migración corresponde a F2.03 tras cerrar copias, omisiones, Q/T1 y cauce institucional. [Protocolo](F1_19_ITEM_SELECTION_PROTOCOL.md).

**Vigencia 23-11-2026, posterior al acta y a las aclaraciones del investigador:** TIPI-SPA10 por persona, selección estadística de ítems con datos TFG, duración mínima3 meses y ruptura máxima12 meses; T0 anterior al inicio, una observación por par y estudio SEM para Q. RAS7 se mantiene como línea. Copias, ventanaT1 y modelo exacto siguen por concretar. [Consolidación y orden de trabajo](POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). El prototipo v0.1 es legado de ingeniería y no habilita recogida real.

Marco: [anteproyecto presentado V2.1](PROJECT_SCOPE.md), aproximadamente 250–400 relaciones reales y Google Forms para recogida. La separación inicial/posterior y de personas train/test está comprometida. El contrato v0.1, target 0–100 e instrumentos son desarrollo operativo previo; el documento no valida su fórmula ni sus escalas. La versión anonimizada del dataset real para entrega sigue pendiente y se distingue de los datos de trabajo seudonimizados.

## Unidad, tiempo y alcance

Una fila representa una relación histórica entre dos personas. `a_` y `b_` son posiciones arbitrarias, no géneros. `person_a_id` y `person_b_id` identifican personas de forma estable entre relaciones; T0 es específico de cada relación y puede cambiar entre episodios. La garantía de separación depende de que esos códigos sean correctos. No reutilizar un código por dispositivo ni generar uno nuevo por cada relación.

T0 reconstruye las características **anteriores al inicio**, según DEC-032; la administración es retrospectiva. T1 recoge un resultado posterior, sin horizonte prospectivo común todavía. Duración y estado son T1_VALIDATION. `distancia_aproximada_km` se refiere a la distancia **al inicio**: no usar residencia actual para calcularla. Zona es una categoría gruesa relativa a la provincia de referencia del estudio, que deberá fijarse antes del piloto; no permite calcular kilómetros.

## Contratos y clasificación

`src/tfg/data/schema.py` es la fuente única del registro. `configs/relationship.schema.json` valida forma/tipos/rangos de una fila; `validate` añade consistencia temporal, unicidad, dos identidades distintas, elegibilidad, integridad del target y flags. [DATA_DICTIONARY](DATA_DICTIONARY.md) enumera cada columna de forma explícita.

| Clase | Uso permitido |
|---|---|
| CONTROL | Identidades, consentimientos, calidad de respuesta y procedencia; nunca inputs |
| T0_RAW | Valores individuales o contextuales T0 preparados para ML |
| T0_DERIVED | Transformaciones deterministas de T0 con linaje auditable |
| T1_TARGET | Satisfacción y calidad; compromiso/confianza reservados, no activos |
| T1_VALIDATION | Estado, duración y ventana; análisis secundarios, no inputs |
| EXPERIMENTAL_VISUAL | Atracción dirigida 1–5, actualmente null y excluida del predictor |

Aquí RAW significa variables personales puntuadas antes de construir features de pareja, no los ítems de un instrumento. El futuro importador conservará ítems originales y versión de instrumento en almacenamiento privado separado; no existe aún un scoring validado. No usar puntuaciones simuladas como si fueran BFI/ECR/CSI observados.

JSONL UTF-8, una relación por línea, sin NaN/Infinity. Categorías nominales como cadenas; selección múltiple de intereses como doce indicadores 0/1, todos null si la pregunta falta. `0` significa respuesta negativa, no ausencia. Puntuaciones ordinales propias 1–5 se convierten a (x−1)/4; numéricas estandarizadas por instrumento se normalizan según sus límites teóricos después del scoring correcto. No aplicar esa fórmula a todos los instrumentos sin revisar sus reglas. IDs nunca entran en modelos ni one-hot.

El contrato exige todas las claves: variables opcionales pueden valer null. Big Five/apego normalizados [0,1] son contratos de destino provisionales. No hay casting automático de cadenas a números. Categorías desconocidas se revisan en importación; el encoder de inferencia tolera nuevas categorías sin aprenderlas del test.

## Inclusión y exclusión

Diseño vigente: incluir relaciones actuales y finalizadas de **al menos tres meses**; para finalizadas, **no más de doce meses desde la ruptura al responder** (DEC-039). Exigir ambos consentimientos, ambas respuestas propias, dos identidades diferentes y ambas satisfacciones válidas. Adultos al responder y al inicio es una restricción **provisional** implementada para este prototipo. Una observación por par no ordenado A/B, confirmada por DEC-033. Duplicados, identidades dudosas, episodios repetidos, rango preferido invertido o falta de consentimiento se apartan para revisión; no corregir silenciosamente.

`datos_completos` indica ausencia de null en T0, no es condición de inclusión. `respuesta_valida` recoge revisión estructural/protocolaria y no significa calidad clínica. Se pueden imputar inputs T0 en train; nunca se imputa la satisfacción ni se supone que B respondió como A. Sin target bilateral la fila no entra en supervisado. Registrar motivos y conteos de exclusión en la importación futura, incluidos formularios abandonados cuando el consentimiento lo permita. No excluir valores extremos únicamente por tener un mal resultado.

## Target provisional

**Adenda documental F1.05, 26-10-2026:** [comparación de agregadores](TARGET_AGGREGATION_COMPARISON.md), [Notion](https://app.notion.com/p/405512f7b51281b0a67dcf0870346a66). Se propone A si el estimando acordado es satisfacción media bilateral y H/G/mínimo como sensibilidad. El contrato v0.1 descrito a continuación **conserva H**; no se cambia por preparar esta propuesta. PROV-001 sigue abierta y la referencia temporal/instrumento también.

S_A y S_B son satisfacciones normalizadas [0,1]. Q = 100 × 2 S_A S_B/(S_A+S_B); si ambas son cero, Q=0. No reemplazar faltantes por cero. El código permite calcular también aritmética, geométrica y mínimo; el contrato v0.1 de esta corrida usa solo armónica. Cambiar el target requiere cambiar configuración/versión y validación, no sobrescribir resultados históricos.

Los pesos .70/.20/.10 del compuesto son una hipótesis pendiente; compromiso y confianza se reservan como T1_TARGET nullable, sin inventar sus instrumentos. Duración no interviene en Q. Una relación larga no implica mayor calidad. La etiqueta de satisfacción bilateral no mide por sí sola todo el concepto de calidad relacional.

## Definición de features del par

Cada feature generada figura con fuentes y clasificación en `configs/feature_registry.json`; también se exporta linaje por ejecución. Las familias siguientes se aplican por nombre, no mediante selección ciega de columnas.

| Familia | Definición | Casos especiales e interpretación |
|---|---|---|
| Diferencia numérica | d(x,y)=abs(x−y)/(U−L), límites del contrato | Si falta un valor, null; edad usa 18–100. Valores y preferencias se conservan también RAW |
| Edad media | (edad_A+edad_B)/2 | Ambos presentes |
| Coincidencia nominal | 1 si x=y, 0 en otro caso | Con falta, null; igualdad de indeciso no es acuerdo sustantivo |
| Jaccard de intereses | tamaño(intersección)/tamaño(unión) | Unión vacía o cualquier ítem desconocido: null, no similitud perfecta |
| Distancia de valores | raíz(media_j((v_Aj−v_Bj)^2)) | Nueve valores [0,1]; faltante propaga null |
| Distancia personalidad | raíz(media_j((p_Aj−p_Bj)^2)) | Cinco dominios [0,1]; no asumir que cercanía es beneficiosa |
| Similitud valores/personalidad | 1−distancia | Hipótesis descriptiva, no etiqueta |
| Ajuste dirigido A→B | Media de siete términos: edad en rango, distancia permitida, hijos, objetivo, rutina, ocio nocturno, valor familia | Indicadores en los cuatro primeros; indiferente acepta cualquier opción conocida; últimos tres usan 1−d. Algún dato faltante produce null |
| Ajuste B→A | Mismas reglas invirtiendo papeles | La preferencia de A no sustituye la de B |
| Ajuste recíproco | H(ajuste_A_B, ajuste_B_A) | Ceros →0; ausencia →null; pesos iguales provisionales |

Coincidencias de hijos/modelo/objetivo y diferencias de apego/autonomía/conflicto/vida son **descriptores**. No se ha inventado una tabla que asegure qué estilos de apego o conflicto son compatibles. No hay filtros duros de hijos ni matriz moral de modelos de relación. Si el tutor propone incompatibilidades estructurales, versionar reglas y compararlas; no convertir distancias en verdad científica.

Las ablaciones quitan un bloque y **todas** las features que dependan de él. Por ejemplo quitar preferencias elimina ajuste dirigido/recíproco; quitar proyecto vital elimina los ajustes que usan deseo de hijos/objetivo del candidato. RAW + PAIR mantiene originales.

## Prevención de fugas y simetría

Se construye el grafo persona–persona y se agrupan sus componentes conexas; GroupKFold opera sobre componentes, no relaciones individuales ni solo person_a_id. Se comprueba persons_train ∩ persons_test = vacío en todos los folds. Una componente gigante no se rompe: reducir folds o revisar el diseño y documentar la pérdida de evaluabilidad.

Los transformadores aprenden medianas, indicadores, escalado y categorías solo en train. A/B se intercambia dentro del train después del split; cada orientación pesa 0.5 y en inferencia se promedian ambas. El tamaño estadístico sigue siendo el de relaciones/componentes, no el doble.

## Datos sintéticos y EDA

Semilla 20260927; 300 relaciones, cadenas de tres relaciones con cuatro personas para probar repetición de identidades. Aproximadamente 80% actuales (parámetro artificial), 2.5% de ausencia independiente por campo personal, duraciones 1–360 meses y puntuaciones artificiales. Los perfiles repetidos se mantienen constantes solo para simplificar el test. La señal en satisfacción se planta en amabilidad y similitud del valor familia más ruido; **no es una hipótesis confirmada sobre humanos**.

Las distribuciones no pretenden simular población, realismo demográfico ni sesgos causales. EDA calcula estado actual/finalizada, target por estado, faltantes, tamaño de componentes, errores por edad/duración/estado y mayores residuos. Estos gráficos son pruebas del flujo. Estado y duración artificiales son independientes del mecanismo de satisfacción; no interpretar el análisis como evidencia de survivorship bias real.

## Matriz conceptual de F1.01 — 24-10-2026

La [matriz de constructos y tiempos](CONSTRUCT_TIME_MATRIX.md), disponible como [informe en Notion](https://app.notion.com/p/403512f7b51281e4937bcb2dd3a15665), distingue constructo, variable prevista, quién responde, referencia temporal, recogida prevista, uso, evidencia y puntos abiertos. Sus 33 filas cubren las 225 variables de la unión esquema/features; el [anexo de correspondencia](https://app.notion.com/p/403512f7b512818d992cd3856fa9bc53) enlaza las fichas existentes y permite descargar el CSV. El [registro estructurado](CONSTRUCT_TIME_MATRIX.json) y la [correspondencia CSV](CONSTRUCT_VARIABLE_CROSSWALK.csv) conservan el detalle completo.

La frontera «antes del inicio/al comienzo» y el desfase del recuerdo deben concretarse en F1.06. Apego general/romántico, preguntas propias, redundancias y nombres de puntuaciones necesitan conciliación en F1.09 y F2. El linaje exclusivamente T0 de los 72 derivados verifica estructura, no validez semántica de un recuerdo. Se mantienen Q, ventanas, escalas y reglas del prototipo como están, con su condición provisional: no se modifica el contrato por completar la matriz.

## Necesidades temporales de F1.06 — 02-11-2026

[Informe F1.06](TEMPORAL_PROTOCOL_PROPOSAL.md) y [Notion](https://app.notion.com/p/40c512f7b512814085f2fde17bf2219e) distinguen inicio, referencia T0 previa, T1 y administración A/B. Proponen anclajes/precisión, intervalo evocado, fechas de respuesta, desfase y versiones de instrumento/instrucciones como controles privados, fuera de inputs. No están implementados. El prototipo admite solo actual/ultimo_mes_pre_ruptura; parsear fecha_medicion y duración no verifica esa cronología. Una relación de un mes natural puede no cubrir 30 días. Las otras ventanas requerirán versión nueva y validación tras acuerdo. No se altera el contrato ni se recodifican resultados históricos; las puntuaciones simuladas no validan recuerdo/equivalencia.

## Ratificación del núcleo bilateral — 23-11-2026

El investigador elige ambos informantes para el estudio principal. El registro sigue representando una relación y requiere las respuestas propias y satisfacciones válidas de ambos con referencia temporal compatible. La ratificación no exige cero faltantes T0 ni modifica por sí sola instrumentos, Q, ventana, duración mínima o población; esos cierres continúan pendientes. No se cambia el contrato v0.1 ni se generan nuevas corridas. [Fuente](BILATERAL_CONFIRMATION_2026-11-23.json).

## Desarrollo documental de inclusión, identidad y auditoría — 23-11-2026

[F1.07](INCLUSION_AND_RECRUITMENT_PROPOSAL.md) concreta acuerdos/propuestas, revisión de episodios/incompletos y denominadores; [F1.08](IDENTITY_AND_SPLIT_PROTOCOL.md) desarrolla códigos estables, custodia/pérdida y auditoría de componentes. [F1.09](VARIABLE_PAIR_FEATURE_AUDIT.md) y su [CSV](VARIABLE_PAIR_FEATURE_AUDIT.csv) trazan las 225 variables: 127 T0_RAW + 72 derivados candidatos y 26 campos excluidos de X. Las verificaciones de operaciones, linaje, faltantes y simetría usan casos ficticios; no validan psicológicamente el contenido o el recuerdo.

El [plan de sesgos](BIAS_AND_GENERALIZATION_PLAN.md) y el [borrador de datos](DATA_MANAGEMENT_PROTOCOL_DRAFT.md) distinguen conveniencia/participación bilateral, controles de recuerdo, trabajo seudonimizado y entrega anonimizada por revisar. No se cambia esquema/importador, elegibilidad final, referencia T1, Q operativa o corridas v0.1. Los metadatos y cierres reales se implementarán tras acuerdo y versionado; la documentación no habilita recogida. [Traspaso preparatorio a F2](F2_HANDOFF_DRAFT.md).


## Migración pendiente tras el acta

Conservar ítems y versiones instrumentales originales en almacenamiento privado; las225columnas actuales no son un banco de respuestas de ítems. TIPI10/persona sustituye BFI30 como dirección; apego/pool y copiaRAS se concretarán antes de recogida. El estudioSEM define su medida/calibración antes de producir Q. Las variables de elegibilidad, control yT1 nunca se convierten automáticamente enX. El código/configuraciónv0.1 aún aplica convenciones antiguas (un mes/H/ventana rígida): requiere versión posterior y pruebas de3/12meses, cronología, scoring y ausencia de fuga. No usarv0.1 como validador de admisión real.



## Población confirmada para el expediente — 24-11-2026

DEC-044:18añosomás al inicio y al responder, sin límite superior científico fijado. DEC-045:recogida exclusivamente enEspaña, distinta de localización del proveedor. Duración3meses y ruptura≤12siguen vigentes. La versiónlegadov0.1no habilita admisión real y su rango18–100es convención técnica, no techo poblacional acordado. El consentimiento nominal/firma del modeloUMA se custodia separado deML, salvo adaptaciónonline institucionalmente validada; no llamar anónimo al origen. [Preparación del expediente](ethics/UMA_APPLICATION_PREPARATION_2026-11-24.md).

