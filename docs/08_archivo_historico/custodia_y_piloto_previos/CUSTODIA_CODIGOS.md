# Custodia de códigos del piloto

**DEC-075 · PEND-03:** antes de emitir una invitación real, aplicar criterio de inclusión H/M del Estudio A y comunicarlo en la invitación; no registrar una nueva variable de orientación ni deducirla del orden. Sin autorización institucional no se emiten invitaciones reales.

**Actualización de estado — 28-12-2026 (Entregas 1–3 en entorno `TEST`, sin producción).**
- **Formulario A:** las secciones `S05`–`S19` (sin `S18`) están montadas y verificadas técnicamente en Google Forms A ([PILOT_QA_20261219.md](PILOT_QA_20261219.md)); la redacción variada vigente es la principal (`DEC-071`) y el Estudio A aplica roles binarios `H`/`M` (`DEC-072`). La recepción permanece pausada (`0` participantes reales).
- **Custodia persistente SQLite (Entrega 1 · [CUSTODIA_PERSISTENTE.md](CUSTODIA_PERSISTENTE.md)):** `configs/custodia_piloto.sql` contiene ya el esquema persistente para bases nuevas y `src/tfg/custodia/store.py` (`Custodia`, `ErrorCustodia`) implementa base principal + diario externo de retiradas/revocaciones/propagaciones (`BEGIN IMMEDIATE`, `journal_mode=DELETE`, `synchronous=FULL`), huellas HMAC-SHA-256 con clave externa (`archivo_clave` o `TFG_CUSTODIA_HMAC_HEX`), roles `H`/`M`, control `Q14`, vigencias UTC, copias firmadas `.mac` y restauración verificada. El esquema histórico en memoria del 14-12 se conserva en `tests/fixtures/custodia_piloto_legacy.sql` para `tools/custodia_piloto.py` y `tests/test_custodia_piloto.py`.
- **Recepción incremental simulada (Entrega 2 · [RECEPCION_FORMS_TEST.md](RECEPCION_FORMS_TEST.md)):** `src/tfg/data/forms_api.py` y `src/tfg/custodia/recepcion.py` (`recibir_test`) validan manifiesto congelado `TEST-*`, recorren páginas simuladas de `forms.responses.list`, deduplican por `(formId, responseId)` bajo HMAC, bloquean ediciones/reenvíos en cuarentena (`forms_control`, `forms_historial`, `forms_cuarentena`) sin heredar consentimiento, excluyen negativas sin enlazar personas y guardan informes aceptados en una base SQLite separada sin códigos ni IDs de persona/episodio.
- **Flujo `Forms JSON ficticio → X/y` (Entrega 3 · [FLUJO_HM_TEST.md](FLUJO_HM_TEST.md)):** `src/tfg/custodia/flujo_test.py` y `src/tfg/evaluation/matriz_hm.py` enlazan la custodia persistente con la matriz de ensayo (**29 predictores relacionales T0 → 46 características**, objetivos unificados `M05_025` exacto desde 7/7 ítems RAS y `M01` de referencia, `q_sem=None`, `ratified=False`), particiones por componentes conexas previas al filtro de $Q$ (4 pliegues + reserva ~20 %), controles anti-fugas y sello `vigente_test`.
- **Frontera `TEST` vs. producción:** toda la verificación usa **material 100 % ficticio en `TEST`** (`0` participantes reales). Siguen pendientes para producción (`F2.07`): la **conexión autenticada en vivo a Google Forms API**, el custodio y alojamiento institucional autorizados por la UMA, la verificación independiente de permisos NTFS/cifrado de volumen, la recuperación/rotación de claves, la resolución operativa de ediciones/borrados remotos y el cierre del expediente ético A+B.

> *Registro histórico del 14-12-2026 (prototipo inicial en memoria; conservado sin reescritura; su esquema original vive hoy en `tests/fixtures/custodia_piloto_legacy.sql`):*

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
