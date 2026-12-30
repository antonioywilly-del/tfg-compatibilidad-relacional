# F1.20 · Satisfacción general y criterios de elegibilidad

18 de diciembre de 2026 · [DEC-067](../01_gestion_y_alcance/DECISIONS.md) · [Texto y rutas de S15 y S16](../08_archivo_historico/custodia_y_piloto_previos/PILOT_S15_S16_20261217.md)

## Experiencia que se valora

Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. Una ventana breve restringía la satisfacción al tramo reciente o final. El investigador quiere que se considere el conjunto de la experiencia. La valoración es individual y retrospectiva. No se promedian periodos ni se pide a la pareja que acuerde una respuesta.

| Situación declarada | Experiencia incluida en T1 | Comprobación de S04 |
| --- | --- | --- |
| Vigente | Toda la relación hasta que responde cada persona, incluido el presente | Al menos tres meses desde el inicio al responder |
| Finalizada | Toda la relación desde el inicio hasta la ruptura | Al menos tres meses juntos y como máximo doce meses desde la ruptura hasta cada respuesta |
| Episodio dudoso o cambio de estado | No forzar una valoración de episodios distintos | Consultar o revisar antes de combinar respuestas |

## Reglas para los datos

1. Conservar por separado inicio, ruptura si procede, precisión de las fechas, estado, versión de formulario y fecha real de respuesta. El código individual sigue identificando a una persona en una relación. La información de custodia se mantiene separada.
2. Comprobar los límites de DEC-039 con meses de calendario e igualdad incluida. Sumar los meses al origen de una vez y ajustar al último día del mes de destino cuando sea necesario. Si una persona cumple el mínimo más tarde, esa fecha no corrige la respuesta anterior de la otra persona.
3. Ante un mes, año o intervalo aproximado, mantener los límites posibles. Si el resultado cambia según el día compatible, pasar a revisión. Si se desconoce el día exacto de la ruptura pero todos los días compatibles cumplen el filtro, la falta del día por sí sola no impide valorar la relación.
4. Contrastar las fechas individuales y el mismo episodio. Conservar ambas declaraciones. Revisar discordancias, estados que hayan cambiado y reconciliaciones ambiguas. No sumar etapas separadas ni usar el recuerdo de una persona para completar el de la otra.
5. Conservar el desfase entre respuestas como control. La diferencia de días en relaciones vigentes no invalida automáticamente el par. Los dos miembros pueden describir experiencias diferentes sin que eso sea una incoherencia.
6. La elegibilidad temporal no determina si se puede puntuar la RAS. Se requiere una valoración propia por miembro para el análisis bilateral. Conservar los siete ítems crudos de cada persona y la elección de S15. Versionar por separado cualquier recogida antigua con otro referente.

## Análisis y límites

Las preguntas T0 siguen referidas al contexto anterior al inicio. Excluir de X la respuesta de S15, los ítems y puntuaciones de satisfacción, duración, estado, fechas y controles de revisión. Mantener la separación por personas entre entrenamiento y evaluación. La satisfacción general puede estar influida por las experiencias recientes, la duración de la relación y la ruptura. Examinar las diferencias entre estados y la sensibilidad al desfase de respuesta y al tiempo desde la ruptura. No se presupone equivalencia psicométrica ni se fija una fórmula bilateral.

## Verificación y trazabilidad

El [prototipo de calendario](../../tools/verify_f1_20_temporal_rules.py) ejecutó [29 casos y 18 comprobaciones ficticias](reglas_temporales/TEMPORAL_ENGINEERING_CHECK_2026-12-18.json). Estos casos evalúan la lógica de fechas. La revisión manual del lenguaje y la validación con personas siguen pendientes.

El [informe anterior](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_HISTORY_2026-12-01.md), la [elección inicial](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/USER_WINDOW_SELECTION_2026-12-01.json), la tarjeta y el diagrama de diciembre se conservan como antecedentes sustituidos. Para configurar el piloto se aplica esta página.
