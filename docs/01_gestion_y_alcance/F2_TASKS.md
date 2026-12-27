# F2 — Estado operativo del diseño del formulario

**Corte vigente: 27-12-2026.** Marco de referencia: [PROJECT_SCOPE.md](PROJECT_SCOPE.md) (F2 conserva **30 horas previstas** dentro de las **296 horas** del anteproyecto). Sincronizado con [Tareas TFG en Notion](https://app.notion.com/p/e2b337fdb71947a286087495528f0c14) y [corte del 27 de diciembre](https://app.notion.com/p/443512f7b51281fb80e4c59257934372).

---

## 1. Qué ya está completado en F2 (ingeniería sintética)

- **Formulario A montado y verificado técnicamente (`19-12-2026`):** `S00`–`S19` sin `S18` (`DEC-068`), 27 pantallas, 80 preguntas, 409 opciones, exportación ZIP/CSV verificada con pareja ficticia ([PILOT_QA_20261219.md](../04_formulario_y_custodia/PILOT_QA_20261219.md)). Recepción pausada (`0` participantes reales).
- **Custodia, vinculación H/M y sensibilidad T1 (`v043`, `20`–`27 dic`):** ensayos sintéticos de lotes, incidencias, retiradas, puntuaciones TIPI/ECR-12/RAS-7, derivados T0 y sensibilidad `M01`–`M10`.
- **Integración contractual `v0.2-hm` (`F4.01` / `DEC-070`, `27-12-2026`):** lógica de ingesta Forms A, reglas temporales `DEC-039`/`DEC-067`, scoring, derivados T0 y candidatos `M00`–`M10` integrada y verificada en `src/tfg/` (`107 passed, 15 subtests passed`).

---

## 2. Tareas abiertas de F2 y bloqueos para cerrar la fase

| Tarea en Notion | Estado | Qué falta para cerrarla |
| --- | --- | --- |
| [F1/F2 — Cierre con tutor y UMA](https://app.notion.com/p/3ea512f7b51281449b04fe4926e8b855) | Pendiente tutor | Fijar copia única RAS-7 (ítems 3 y 5) y TIPI 7, ratificar regla principal de $Q$/PLS-SEM, revisar y tramitar solicitud ética conjunta A+B (`DEC-069`) y confirmar viabilidad de febrero 2027. |
| [F2 — Resolver hallazgos de apertura de Forms A](https://app.notion.com/p/443512f7b51281a28a56f2b6d35b5fa7) | Siguiente | Sustituir aviso `TAB-2026-12-13-DRAFT` por el texto legal definitivo, acordar y probar el procedimiento frente al botón «Enviar» en pantallas de salida/negativa y validar control de duplicados/retiradas en custodia. |
| [F2.07 — Cuenta, accesos y custodia autorizados](https://app.notion.com/p/42b512f7b51281a18eeffcf9a274ac0c) | Bloqueado | Implantar en el entorno que autorice la UMA la cuenta del formulario, permisos, separación de archivos y continuidad de custodia. |
| [Realizar piloto del formulario](https://app.notion.com/p/3ea512f7b51281d99e91c683108e17db) | Bloqueado | Ejecutar piloto humano autorizado (tras cierres y visto bueno institucional): medir comprensión, duración real, fatiga móvil, omisiones e incidencias bilaterales. |
| F2.09 — Congelar versión para `F3` | Bloqueado | Corregir incidencias del piloto y fijar versión definitiva del paquete de recogida antes de iniciar captación en `F3`. |

*Nota:* el desglose histórico inicial del 3 de diciembre (49 tareas, antes de la reorganización de Notion del 27-12 a 33 tareas) se conserva en Git (`4753e25`). Ninguna tarea sintética habilita recogida ni acredita validación psicométrica con personas reales.
