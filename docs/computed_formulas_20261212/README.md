# Fórmulas documentadas en Variables_dtype

Actualización del 12-12-2026, solicitada por el investigador. Se completan las **38 filas cuyo tier es computed**, en la columna K (`formula`) de `MANUAL/Dataset/Variables_dtype.xlsx`. Son especificaciones de un diccionario, no cálculos de participantes ni fórmulas ejecutables de Excel. Se amplía K y se ajustan el texto y las alturas de esas filas. Se conservan las hojas, las demás celdas, los colores y los recursos nativos del archivo. La copia original queda en `Variables_dtype_before.xlsx`.

## Procedencia

| Recurso del proyecto | Uso |
| --- | --- |
| [Guía de escalas y puntuación](../SCALES_AND_SCORING_GUIDE.md), §3, §4, §5 y §8 | TIPI-SPA v2, ECR-12 español/orden 2023, cautelas RAS y propuesta de omisiones |
| [Especificación TIPI](../f1_19/TIPI_SOURCE_SPEC_2026-11-25.md) | Procedencia de la copia y clave de sus cinco rasgos |
| [Pool de apego y satisfacción](../f1_19/ATTACHMENT_SATISFACTION_POOL_2026-11-25.md) | Copias y claves identificadas; RAS pendiente de cotejo definitivo |
| [Diseño H/M](../DATASET_HM_DESIGN.md), derivados y correcciones | Direcciones preferencia→perfil, Jaccard de 12 intereses enumerados y ajustes pendientes |
| [Diseño MVP](../DATASET_MVP_DESIGN.md) | Ajustes dirigidos y target bilateral condicionado a modelo/calibrador |
| [SEM diádico](../SEM_DYADIC_HM.md) | Separación de medida y estructura; un APIM no define por sí solo un Q único; derivados históricos no se adoptan como predictores por aparecer en el esquema |
| [F1.20](../F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md), §2–6 | Episodio, corte común, duración observada/censura, incertidumbre y elegibilidad diferenciada de Q |
| [Hipótesis de nivel C](../LEVEL_C_HYPOTHESES_PLSSEM.md), E06 | Comparar preferencias con características del receptor; no comparar dos preferencias como si una fuera un perfil |
| [Estructura piloto](../GOOGLE_FORM_PILOT_STRUCTURE.md), S14 y auditoría | Contradicciones del esquema vigente y semánticas sin cerrar |

Las referencias bibliográficas de instrumentos se mantienen en la guía y en los anexos enlazados. No se incorporan fuentes externas nuevas ni se cambia su estado de lectura.

## Convenciones y límites

- A y B son los miembros distintos de la misma relación. No equivalen automáticamente a H y M. En los ajustes, A→B significa que el perfil de B se evalúa frente a la preferencia de A; la inversa requiere intercambiar los roles y conservarla separada en la implementación.
- Las puntuaciones TIPI/ECR mantienen su escala nativa 1–7. Se aplican las inversiones una sola vez. `big_five_n` es neuroticismo, inverso de estabilidad emocional; no se crea un total TIPI ni ECR.
- Las reglas de completitud 2/2, 6/6 y 7/7 se identifican como **propuestas conservadoras existentes, pendientes de ratificar**, no como reglas de los autores. `null` significa ausente/no calculable; nunca es equivalente al cero válido.
- RAS y Q conservan su situación pendiente. La celda RAS explica el algoritmo general y un ejemplo condicionado a la copia, sin declarar adoptada la variante 1–5. `q_status` ofrece una propuesta operativa explícita de precedencia, no una política de inclusión ratificada.
- La duración puntual requiere fechas exactas reconciliadas y un corte documentado. Con fechas aproximadas se mantiene null en el campo numérico puntual, conservando el intervalo en metadatos separados que todavía faltan en este esquema.
- Jaccard conserva los **12 intereses enumerados en sources**; no se añade mascotas automáticamente. Se explicita unión vacía y datos ausentes.
- `coincide_deseo_hijos` y `ajuste_hijos` quedan condicionados a resolver el tipo categoría/conjunto y su significado. Ocio requiere una tabla de aceptación; mascotas, un perfil factual homólogo; rutina, confirmar el significado y las correspondencias. No se inventan umbrales o nuevas observaciones.
- Las coincidencias conservan la regla histórica del derivado para `no_decidido`, sin borrar esa categoría de la autorrespuesta original. Los contrastes absolutos permanecen descriptivos y no implican compatibilidad ni seleccionan predictores APIM/PLS.

## Incidencias conservadas fuera de K

La petición se limita a las fórmulas. No se modifica la referencia errónea `valor_estabilidadl` en `sources`, aunque la fórmula usa el nombre correcto. Tampoco se corrigen las fuentes antiguas que comparan dos preferencias o emplean nombres ausentes. Las celdas K indican los operandos correctos y las condiciones pendientes. `ras_valid` sigue siendo tier `core`, por lo que queda fuera de las 38 filas modificadas. El resto de contradicciones del inventario permanece documentado en la estructura piloto.

## Verificación y alcance

`FORMULA_SPEC.json` conserva las 38 especificaciones por tabla/nombre/fila y el hash de origen. Se contrastan valores y estilos no editados mediante lectura tipada, así como hojas, dimensiones, filtros, validaciones y partes nativas. Ejemplos ficticios independientes comprueban TIPI (incluido N), ECR (incluido el inverso 11), Jaccard y sus casos vacío/ausente, límites de edad, distancia cero y pertenencia a conjuntos. Esto comprueba documentación y aritmética; no valida instrumentos, participantes o modelos.

La edición se autoriza con la petición actual. No cambia decisiones metodológicas, no ratifica propuestas, no modifica alcance o planificación y no cierra tareas científicas. No se crean nuevas decisiones ni bases de Notion por esta aclaración del diccionario local.
