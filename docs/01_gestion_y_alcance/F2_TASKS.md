# F2 — Estado operativo del diseño del formulario

**Corte vigente: 28-12-2026 (`DEC-071`–`DEC-073`, Entregas 1–3 de custodia `TEST`).** Marco de referencia: [PROJECT_SCOPE.md](PROJECT_SCOPE.md) (F2 conserva **30 horas previstas** dentro de las **296 horas** del anteproyecto). Sincronizado con [Tareas TFG en Notion](https://app.notion.com/p/e2b337fdb71947a286087495528f0c14) y [corte del 27 de diciembre](https://app.notion.com/p/443512f7b51281fb80e4c59257934372).

---

## 1. Qué ya está completado en F2 (ingeniería sintética / entorno `TEST`)

- **Formulario A montado y verificado técnicamente (`19-12-2026`):** `S00`–`S19` sin `S18` (`DEC-068`), 27 pantallas, 80 preguntas, 409 opciones, exportación ZIP/CSV verificada con pareja ficticia ([PILOT_QA_20261219.md](../04_formulario_y_custodia/PILOT_QA_20261219.md)). Recepción pausada (`0` participantes reales). Redacción variada vigente adoptada como principal (`DEC-071`).
- **Custodia, vinculación H/M y sensibilidad T1 (`v043`, `20`–`27 dic`):** ensayos sintéticos de lotes, incidencias, retiradas, puntuaciones TIPI/ECR-12/RAS-7, derivados T0 y sensibilidad `M01`–`M10`.
- **Integración contractual `v0.2-hm` (`F4.01` / `DEC-070`, actualizada con `DEC-071`–`DEC-073`):** lógica de ingesta Forms A, parejas heterosexuales `H`/`M` (`DEC-072`), reglas temporales `DEC-039`/`DEC-067` (mínimo 3 meses, ruptura ≤ 12 meses, T1 relación completa sin ventana de 30 días), scoring, derivados T0 y helpers exactos para `M05_025` principal provisional / `M01` de referencia / `PLS-SEM` exploratorio (`DEC-073`).
- **Custodia persistente SQLite, recepción incremental simulada y flujo `Forms JSON ficticio → X/y` (Entregas 1–3, `28-12-2026`, solo `TEST`):**
  - *Entrega 1 ([CUSTODIA_PERSISTENTE.md](../04_formulario_y_custodia/CUSTODIA_PERSISTENTE.md)):* SQLite persistente + diario externo (`configs/custodia_piloto.sql`, `src/tfg/custodia/store.py`), huellas HMAC-SHA-256 con clave externa, roles `H`/`M`, control `Q14`, retiradas/propagaciones, copias firmadas `.mac` y restauración verificada.
  - *Entrega 2 ([RECEPCION_FORMS_TEST.md](../04_formulario_y_custodia/RECEPCION_FORMS_TEST.md)):* recepción incremental simulada por páginas (`src/tfg/data/forms_api.py`, `src/tfg/custodia/recepcion.py`), manifiesto congelado `TEST-*`, identidad nativa `(formId, responseId)` bajo HMAC, cuarentena de ediciones/reenvíos, negativas sin enlace y base separada de informes.
  - *Entrega 3 ([FLUJO_HM_TEST.md](../04_formulario_y_custodia/FLUJO_HM_TEST.md)):* flujo `Forms JSON ficticio → X/y` (`src/tfg/custodia/flujo_test.py`, `src/tfg/evaluation/matriz_hm.py`) con proyección **29 predictores relacionales T0 → 46 características**, cálculo exacto unificado `M05_025` (7/7 ítems RAS, sin doble inversión ni truncamiento) + `M01` de referencia (`q_sem=None`, `ratified=False`), particiones por componentes conexas previas al filtro de $Q$ (4 pliegues de desarrollo + bloque 0 de reserva ~20 %), ajuste de escalado/imputación solo en *train* y controles de fugas/vigencia.

---

## 2. Tareas abiertas de F2 y bloqueos para pasar de `TEST` a producción

| Tarea en Notion | Estado | Qué falta para cerrarla |
| --- | --- | --- |
| [F1/F2 — Cierre con tutor y UMA](https://app.notion.com/p/3ea512f7b51281449b04fe4926e8b855) | Pendiente tutor | Ratificar formalmente `DEC-071`–`DEC-073` (`RAS`/`TIPI` de Forms A, parejas heterosexuales `H`/`M`, `M05_025` principal / `M01` baseline / `PLS-SEM` exploratorio), regla de incompletos, revisar/tramitar solicitud ética conjunta A+B (`DEC-069`) y confirmar convocatoria 2027. |
| [F2 — Resolver hallazgos de apertura de Forms A](https://app.notion.com/p/443512f7b51281a28a56f2b6d35b5fa7) | Siguiente | Aprobar y sustituir el borrador de aviso (`TAB-2026-12-13-DRAFT` → candidato `TAB-2027-01-V1` tras cierre CEUMA/DPD), explicitar el criterio de parejas heterosexuales (`DEC-072`) en `S02`/invitación (y revisar opcionalmente tilde en `TIPI-7`), acordar/probar procedimiento frente al botón «Enviar» en pantallas de salida/negativa y validar control de duplicados/ediciones/retiradas en custodia. |
| [F2.07 — Cuenta, accesos y custodia autorizados](https://app.notion.com/p/42b512f7b51281a18eeffcf9a274ac0c) | Bloqueado | Implantar en el entorno que autorice la UMA la cuenta del formulario, la **conexión autenticada real a Google Forms API** (manifiesto con IDs reales de producción), permisos NTFS/cifrado, separación de archivos, gestión/rotación de claves HMAC, resolución de ediciones/borrados remotos y continuidad de custodia. |
| [Realizar piloto del formulario](https://app.notion.com/p/3ea512f7b51281d99e91c683108e17db) | Bloqueado | Ejecutar piloto humano autorizado (tras cierres y visto bueno institucional): medir comprensión, duración real, fatiga móvil, omisiones e incidencias bilaterales. |
| F2.09 — Congelar versión para `F3` | Bloqueado | Corregir incidencias del piloto y fijar versión definitiva del paquete de recogida antes de iniciar captación en `F3`. |

*Nota:* el desglose histórico inicial del 3 de diciembre (49 tareas, antes de la reorganización de Notion del 27-12 a 33 tareas) se conserva en Git (`4753e25`). Ninguna tarea sintética en `TEST` habilita recogida, autentica la API de producción ni acredita validación psicométrica con personas reales.
