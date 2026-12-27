# F1.17 — Paquete preparatorio de traspaso a F2

**Vigencia 23-11-2026, posterior al acta y a las aclaraciones del investigador:** TIPI-SPA10 por persona, selección estadística de ítems con datos TFG, duración mínima3 meses y ruptura máxima12 meses; T0 anterior al inicio, una observación por par y estudio SEM para Q. RAS7 se mantiene como línea. Copias, ventanaT1 y modelo exacto siguen por concretar. [Consolidación y orden de trabajo](POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). El prototipo v0.1 es legado de ingeniería y no habilita recogida real.

**23-11-2026. Versión documental de preparación; F1 y F2 siguen en progreso.** No es una congelación científica, autorización de recogida ni formulario listo para participantes. [Alcance](../../01_gestion_y_alcance/PROJECT_SCOPE.md): diez fases/296horas previstas,35enF1 y30enF2, sin horas reales o fechas objetivo inventadas.

## 1. Material disponible y puerta de publicación

| Área | Material disponible | Condición pendiente para publicar/recoger |
| --- | --- | --- |
| Bibliografía y constructos | F1.01–06/F1.10; estado del arte y comparaciones | Concretar instrumentos/copia, instrucciones y significado del resultado a partir de las notas del tutor |
| Población/inclusión | [F1.07](../../03_diseno_metodologico_y_datos/INCLUSION_AND_RECRUITMENT_PROPOSAL.md) | Población/canales, regla adulta/duración/episodio y revisión de incompletos aprobadas |
| Identidad y enlace | [F1.08](../../03_diseno_metodologico_y_datos/IDENTITY_AND_SPLIT_PROTOCOL.md), auditor de componentes | Circuito real de emisión/custodia/recuperación y privacidad verificada |
| Preguntas y características del par | [F1.09](../../03_diseno_metodologico_y_datos/VARIABLE_PAIR_FEATURE_AUDIT.md) y CSV | Selección final y reconciliación de copias/semántica; el inventario no adopta todas las preguntas |
| Objetivos/experimentos y evaluación | [F1.11](../../07_arquitectura_y_experimentos/RESEARCH_EXPERIMENT_MATRIX.md), [F1.12](../../07_arquitectura_y_experimentos/EVALUATION_AND_FREEZE_PLAN.md) | Completar parámetros de congelación antes de evaluación real |
| Sesgos y cobertura | [F1.13](../../07_arquitectura_y_experimentos/BIAS_AND_GENERALIZATION_PLAN.md) | Operacionalizar captación, metadatos mínimos y análisis que los datos permitan |
| Complementarios | [F1.14](../../07_arquitectura_y_experimentos/VISUAL_RANKING_HOPFIELD_QUESTIONS.md) | Protocolos/datos/arquitectura de sus fases; no bloquea elegir ahora cada capa de una CNN |
| Privacidad e institución | [F1.15](../../05_etica_y_privacidad/DATA_MANAGEMENT_PROTOCOL_DRAFT.md) | Responsable, cuenta, permisos, base/plazos, información final y cauce aplicable |
| Acuerdos | [Consolidación parcial F1.16](ACTA_CONSOLIDATION_DRAFT.md) | Precisar anotaciones y completar cierres; bilateral ratificado no cierra el resto |

Los informes documentales pueden estar entregados mientras estas puertas siguen abiertas. No se propone F1 completada. La [lista de congelación](../../07_arquitectura_y_experimentos/ANALYSIS_FREEZE_CHECKLIST.json) conserva valores pendientes y execution_ready=false.

## 2. Qué preparará F2 cuando estén los cierres

1. Construir una versión identificada de información/participación y formularios privados, con copia exacta de instrumentos y claves/omisiones autorizadas.
2. Reflejar referencia T0/T1 y relación/episodio común; distinguir administración A/B, falta de recuerdo, negativa y no aplica donde proceda.
3. Implementar enlace por relación y códigos personales según protocolo, sin mostrar respuestas individuales o puntuaciones al otro miembro.
4. Preparar importación/scoring versionados y validación manual de casos, con separación entre fuente privada, trabajo seudonimizado y entrega.
5. Ejecutar las comprobaciones de plataforma con personas/valores ficticios antes de un piloto real autorizado; conservar evidencia sin participantes en Notion/Git.
6. Realizar el piloto previsto con el alcance que se concrete, registrar comprensión/carga/privacidad/omisiones/captación y corregir antes de congelar la recogida.

## 3. Guion de comprobaciones sin participantes reales

| Escenario ficticio | Qué comprobar | Resultado actual |
| --- | --- | --- |
| A completa su parte y B abre su acceso | B no puede ver respuestas privadas de A ni enlaces que las expongan | No implementado/no probado |
| Atrás, reabrir, cuenta/dispositivo compartido y borrador | Ausencia de exposición en todo el flujo, no solo al enviar | No probado; checklist F1.15 |
| Una persona no consiente o abandona | No se crea Q ni se reutiliza contenido fuera del protocolo | Regla diseñada; interfaz/importador pendientes |
| Una satisfacción o versión es inválida | Se revisa el caso; no se rellena con cero o con la otra persona | Regla diseñada; scoring real pendiente |
| Anclajes A/B distintos o ruptura entre respuestas | Se detecta la incidencia y se aplica revisión acordada | Metadatos/procedimiento pendientes |
| Código perdido, duplicado o par repetido | No se fabrican identidades/independencia; se conserva trazabilidad | Diseño F1.08, circuito pendiente |
| Corrección, exportación o retirada de prueba | Todos los destinos/versiones/derivados quedan inventariados | No probado |
| Puntuación manual de la copia elegida | Ítems/inversiones/omisiones/rango/normalización/Q concuerdan | No ejecutable hasta cierre de copias y Q |

## 4. Registro del piloto propuesto

Preparar una ficha por versión con: problemas de comprensión T0/T1, tiempo observado, omisiones, falta de recuerdo, privacidad interpersonal, incidencias de enlace, revisiones y diferencias entre conteos de personas/relaciones/díadas válidas. No recoger información de quien no consiente para completar estadísticas. Los criterios de avance y el uso de datos del piloto deben acordarse; no se decide aquí si se incorporan a entrenamiento.

Un piloto cognitivo/técnico no valida por sí solo la adaptación retrospectiva o la equivalencia entre estados. No seleccionar ítems porque hagan mejorar la métrica de un modelo en esos casos. La nota del acta sobre su necesidad no elimina el piloto comprometido sin precisar qué se quiere modificar.

## 5. Estado de F1.17

Este paquete prepara la lista de comprobación y qué materiales recibirá F2. Los campos finales de formulario/scoring/protocolo siguen pendientes, F1.16 conserva bloqueos y F1 no tiene cierre suficiente. Por ello F1.17 continúa abierta/bloqueada, sin marcar sus criterios o completar fases por crear el paquete. Las tareas existentes de Forms, piloto, importación y recogida conservan su dependencia de los cierres.
