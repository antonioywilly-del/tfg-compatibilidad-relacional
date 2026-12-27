# Custodia de códigos del piloto

14 de diciembre de 2026. DEC-060. Esquema de ensayo para la opción B de DEC-059. El [Excel](../../outputs/custodia_20261214/Esquema_custodia.xlsx) muestra las cinco tablas vacías, el diccionario y un ejemplo con etiquetas ficticias. Las reglas se ejecutan en el [esquema SQLite](../../configs/custodia_piloto.sql) y el [prototipo en Python](../../tools/custodia_piloto.py). La base de ensayo se crea en memoria. No hay un servicio de emisión desplegado.

## Lo que recibe cada participante

| Código | Ejemplo ficticio | Cómo se usa |
| --- | --- | --- |
| Personal | `P-K7MP-4XRT-92AB-5NWH` | La persona lo guarda para que el custodio reconozca futuras participaciones. Nunca se pide en Forms. |
| Invitación | `W3DK-8FNH-62PQ` | Se introduce en S03 y solo corresponde a una persona en una relación. |

El prefijo P y los cuatro grupos del código personal son una propuesta de implementación. La invitación conserva el formato de S03. Los ejemplos no se han asignado. Cada código se genera de manera independiente mediante [secrets.choice](https://docs.python.org/es/3/library/secrets.html). El alfabeto de 32 símbolos excluye I, O, 0 y 1. Los 16 símbolos aleatorios del código personal ofrecen 32^16 combinaciones y los 12 de la invitación ofrecen 32^12. Los guiones y el prefijo son fijos. Los identificadores internos se generan aparte mediante secrets.token_hex(16). El identificador de respuesta lo asigna Forms.

El custodio calcula una huella [HMAC-SHA-256](https://docs.python.org/es/3/library/hmac.html) sobre el tipo de código y su valor. Para reconocer a quien vuelve, calcula la huella del código presentado y busca el mismo person_id. El prototipo entrega cada código al reservarlo y guarda solo la huella en SQLite. El índice único evita reasignar una huella. Ante una coincidencia durante el alta, se genera otro candidato, con un máximo de ocho intentos. El alta del par y sus dos invitaciones constituye una transacción. Si falla, se revierte completa.

## Cómo se unen los registros

```mermaid
erDiagram
    personas }|--o{ relaciones : "dos miembros distintos por par"
    personas ||--o{ invitaciones : recibe
    relaciones ||--o{ invitaciones : agrupa
    invitaciones ||--o{ envios : origina
    personas ||--o{ retiradas : solicita
    relaciones o|--o{ retiradas : delimita
```

| Tabla | Clave primaria | Vínculos y reglas |
| --- | --- | --- |
| personas | person_id | huella_personal única. Se conserva la identidad interna entre distintas relaciones. |
| relaciones | relationship_id | person_a_id y person_b_id remiten a personas. Orden técnico estable, dos personas distintas y par único. La asignación H/M queda fuera del código. |
| invitaciones | invitation_id | person_id debe pertenecer a relationship_id. Solo una invitación sin revocar por miembro y par. huella_invitacion única incluso tras la revocación. |
| envios | response_id | invitation_id enlaza con la invitación tras acreditar el consentimiento. Conserva fecha y versiones sin copiar respuestas sustantivas. |
| retiradas | retirada_id | Una solicitud verificada afecta a un par concreto o a toda la persona si relationship_id es nulo. La fecha de propagación queda vacía hasta comprobar los demás destinos. |

**Ejemplo de uso.** Una persona en dos relaciones mantiene un person_id. Cada relación incorpora a otra persona y genera dos invitaciones distintas. Con tres personas hay dos pares, cuatro invitaciones y, si todos responden una vez por relación, cuatro envíos. La identidad estable permite separar personas al formar particiones de entrenamiento y evaluación. Si se presenta un código desconocido o se ha perdido, el caso pasa a revisión. No inferir identidad por fechas o por la pareja.

**Interpretar el estado.** control_par distingue sin_envios, falta_un_envio, dos_envios, revisar y retirada. Una nueva importación del mismo response_id se rechaza. Si hay envíos distintos con la misma invitación, el par pasa a revisión. Una retirada bloquea el enlace del par afectado. El otro miembro mantiene su propio registro. La vista enlace_revision solo devuelve response_id, person_id y relationship_id para pares con un envío por miembro. A continuación se contrastan las fechas y los criterios de [S04](../08_archivo_historico/entregas_piloto_anteriores/PILOT_ENTRY_20261214.md). El estado dos_envios no acredita compatibilidad temporal ni inclusión científica.

## Verificación y límites

Desde la raíz del proyecto, ejecutar `python -m unittest discover -s tests -p "*pilot*.py" -v`. Los [ensayos de custodia](../../tests/test_custodia_piloto.py) y los [controles de entrada](../../tests/test_pilot_entry.py) usan casos ficticios. El prototipo presupone que el custodio verifica cada código personal en privado, que la evidencia procede del [adaptador de consentimiento](../../src/tfg/data/forms_consent.py) y que las retiradas ya se han verificado. No acredita la identidad física del portador. El registro en claro del ensayo anterior no se utiliza para almacenar las correspondencias de esta propuesta.

El código de invitación sí queda en la respuesta original de Forms si se envía. Retirarlo de las copias de análisis tras el enlace. El código personal, la clave HMAC y las huellas nunca se incorporan al análisis. Evitar cualquier registro real en Excel de ejemplo, Git, Notion o entornos de prueba.

La clave de ensayo es efímera. Para uso real quedan por acordar el custodio, el canal privado de entrega, la emisión y recuperación ante pérdida, el alojamiento autorizado, la conservación de la clave separada de la base, la protección de ficheros, copias, permisos, plazos y propagación de retiradas. HMAC no cifra la base y los vínculos entre personas siguen siendo información seudonimizada. No se ha habilitado recogida ni se ha avanzado a S05.
