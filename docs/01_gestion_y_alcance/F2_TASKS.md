# F2 — Estado operativo del diseño del formulario y custodia

**Corte vigente:** 30-12-2026 (`DEC-071`–`DEC-077`, ensayo `P4` y consolidación documental `R1`).  
**Marco de referencia:** [PROJECT_SCOPE.md](PROJECT_SCOPE.md) (F2 conserva **30 horas previstas** dentro de las **296 horas** del anteproyecto).  
**Documentación maestra vigente de esta fase:** [docs/04_formulario_y_custodia/README.md](../04_formulario_y_custodia/README.md) y [RIESGOS_Y_CHECKLIST_APERTURA.md](../04_formulario_y_custodia/RIESGOS_Y_CHECKLIST_APERTURA.md).

---

## 1. Qué está completado en F2 (entorno `TEST` con datos 100 % ficticios)

- **Formulario A v1.2 (`FORM-A-P2.01-v1.2`, 29-12-2026):** 80 preguntas en 27 secciones, 5 enunciados TIPI revisados (`DEC-074`), criterio `H`/`M` en invitación/`S00`–`S02` sin `A05b` (`DEC-075`), separación A/B (`DEC-076`), navegación final 25 Salida / 26 Consulta / 27 Gracias (`DEC-077`) y manifiesto congelado `TEST` v1.2.
- **Custodia persistente, Google Forms OAuth `TEST`, copias cifradas y retiradas (`E1`–`E3`, `P1`–`P4`):**
  - Tres bases SQLite (principal, diario externo HMAC-SHA-256 e informes sin códigos ni IDs), cliente OAuth de solo lectura verificado en **`TEST`** (`P2.08` y `P4`), aislamiento de entornos (`TEST`/`PREPRODUCCION`/`PRODUCCION` bloqueada por código), copias completas cifradas `.tfgbkp` (`AES-256-GCM`) + sobres `.tfgkey` (`Scrypt`), bloqueo sin diario vigente, retiradas en 6 destinos con comprobante firmado de barrido Google y panel/`preflight`.
  - Flujo `Forms → X/y`: proyecta **29 predictores relacionales T0 → 49 características provisionales** (`46` base + `3` indicadores `DISC-02`/`DISC-03`), calcula `M05_025` principal provisional y `M01` de referencia (`DEC-073`, `q_sem=None`, `ratified=False`), forma componentes conexas antes del filtro por $Q$ y reparte en **4 pliegues de desarrollo + bloque 0 de reserva (~20 %)** con ajuste solo en entrenamiento y sello `vigente_test`.
- **Validación técnica y consolidación documental (`P4` + `R1`, 30-12-2026):** ensayo operativo integral `P4` cerrado en `TEST` ficticio ([P4_ACTA_ACEPTACION_TECNICA.md](../04_formulario_y_custodia/P4_ACTA_ACEPTACION_TECNICA.md)), documentación maestra consolidada en `docs/04_formulario_y_custodia/` y batería automatizada de custodia/contrato verificada (**314 pruebas** + **9 pruebas F4** = **323 casos recolectados**, `0` participantes reales).

---

## 2. Bloqueos y tareas abiertas para pasar de `TEST` a producción

**PRODUCCIÓN permanece bloqueada** (`0` participantes reales). El detalle completo de riesgos (`RSK-01`–`08`), pendientes (`PEND-01`–`07`) y checklist verificable de apertura se mantiene en una única fuente viva: [RIESGOS_Y_CHECKLIST_APERTURA.md](../04_formulario_y_custodia/RIESGOS_Y_CHECKLIST_APERTURA.md).

| Tarea en Notion | Estado | Qué falta para cerrarla |
| --- | --- | --- |
| [F1/F2 — Cierre con tutor y UMA](https://app.notion.com/p/3ea512f7b51281449b04fe4926e8b855) | Pendiente tutor | Ratificar `PEND-01`–`07` (TIPI v1.2, incompletos/`Q14`/ediciones, criterio `H`/`M`, `M05_025`/`M01`/`PLS` y 49 columnas), revisar estado de `SOLICITUD_COMITE/` (21-12) ante CEUMA/DPD y confirmar convocatoria/alcance 2027. |
| [F2 — Resolver hallazgos de apertura de Forms A](https://app.notion.com/p/443512f7b51281a28a56f2b6d35b5fa7) | Siguiente | Verificación visual en editor y vista previa de ambos formularios (`PEND-05`/`RSK-06`), aprobación institucional del aviso definitivo del Estudio A (`PEND-04`) y protocolo de supresión remota (`RSK-07`). |
| [F2.07 — Cuenta, accesos y custodia autorizados](https://app.notion.com/p/42b512f7b51281a18eeffcf9a274ac0c) | Bloqueado | Cerrar `RSK-01` (propietario/ACL Windows en cuenta no elevada), resolver requisitos UMA/DPD sobre puesto/cifrado (`RSK-02`), copias externas (`RSK-03`), autoridad antirretroceso (`RSK-04`), OAuth autorizado de `PREPRODUCCION` (`RSK-06`) y `preflight P3-D`. |
| [Realizar piloto del formulario](https://app.notion.com/p/3ea512f7b51281d99e91c683108e17db) | Bloqueado | Ejecutar piloto humano autorizado (comprensión, duración real, fatiga móvil y verificación bilateral) tras visto bueno ético/institucional. |
| F2.09 — Congelar versión para `F3` | Bloqueado | Corregir incidencias del piloto humano y congelar paquete definitivo antes de abrir captación real. |
