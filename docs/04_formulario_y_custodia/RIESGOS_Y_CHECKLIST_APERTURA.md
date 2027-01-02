# R1.5 · Registro de riesgos, pendientes y condiciones para la apertura

## Adenda del 02-01-2027 · [E0](E0_CAPTACION_Y_DISTRIBUCION_INVITACIONES.md) sigue bloqueado fuera de TEST

- [ ] Tutor, CEUMA y DPD UMA deben revisar la ampliación de DEC-059, el aviso, el primer contacto con terceros y los riesgos de coacción o revelación a exparejas.
- [ ] Aprobar responsable, ubicación, separación efectiva de permisos, canales, gestión de rebotes y duplicados, identidad incierta y recuperación tras pérdida de códigos.
- [ ] Verificar minimización y trazas en cada proveedor. Acordar plazos, supresión y evidencia para Formulario 0, registro, buzones, versiones, papelera, temporales y copias.
- [ ] Ensayar por separado restauración coordinada y conciliación con el sistema autorizado. El simulador local no acredita entrega ni borrado.
- [ ] Verificar la actualidad del registro administrativo con evidencia independiente. El testigo local detecta una restauración parcial. Una reversión conjunta del registro y del testigo puede conservar un sello válido antiguo.

**Corte consolidado:** 30-12-2026 (`cccc75e`, contraste de [P4_ACTA_ACEPTACION_TECNICA.md](P4_ACTA_ACEPTACION_TECNICA.md), [P3_D_MANUAL_Y_PREPARACION.md](P3_D_MANUAL_Y_PREPARACION.md), [PEND_CONSOLIDACION_20261229.md](PEND_CONSOLIDACION_20261229.md), `DEC-074`–`DEC-077` y [05_etica_y_privacidad/](../05_etica_y_privacidad/)).  
**Estado:** **PRODUCCIÓN BLOQUEADA** (`0` participantes reales).

> **Regla de rigor:** **documentar un riesgo no lo resuelve.** Ningún punto de este documento puede darse por cerrado sin aportar la evidencia verificable indicada en la columna de cierre.

---

## 1. Explicación sencilla: qué separa el estado actual de una recogida real

El ensayo P4 demostró que el software funciona de principio a fin con datos ficticios en `TEST`, pero **aún no se pueden recoger datos de personas reales** porque quedan abiertas tres familias de requisitos:

1. **Correcciones técnicas del puesto Windows y copias:** eliminar la incidencia de propietario `Administradores` en archivos nuevos, resolver el cifrado/aislamiento del puesto (unidad `C:` sin cifrar), custodiar copias y testigos en soporte físico separado y definir cómo recuperar ante pérdida total del equipo.
2. **Decisiones metodológicas (`PEND-01` a `PEND-07`):** las decisiones del investigador ya están registradas, pero requieren **ratificación formal del tutor** y prueba visual/humana autorizada antes de congelar el formulario definitivo.
3. **Autorizaciones institucionales y privacidad:** dictamen favorable del **CEUMA**, condiciones y alojamiento aprobados por la **UMA** con revisión del **DPD** (aviso legal del Estudio A, art. 9 RGPD por el criterio `H`/`M`, plazos de conservación y borrado de copias).

---

## 2. Registro unificado de riesgos técnicos y operativos

| ID | Riesgo / reserva abierta | Qué ocurrió o qué limita hoy | Evidencia exigida para cerrarlo | Responsable | Estado |
| --- | --- | --- | --- | --- | --- |
| **RSK-01** | **Propiedad y ACL de archivos nuevos en Windows (`P4-D`)** | Durante P4-D, `resumen.json` e `informes.sqlite` quedaron con propietario `Administradores` y fallaron con acceso denegado/`ATTACH`. La reparación manual resolvió el ensayo ficticio, pero **no** es solución de código. | Corrección en código para archivos y subcarpetas derivados, comprobación de propietario/ACL de archivos derivados (no solo carpetas raíz), diagnósticos seguros de reanudación y ejecución completa del ciclo en una **cuenta Windows operativa no elevada**. | Investigador (desarrollo técnico; revisión técnica por confirmar) | **Abierto (bloqueante)** |
| **RSK-02** | **Unidad `C:` sin cifrar, CIM no verificable y rastros del puesto (`P4.3`)** | Aunque `D:` tiene BitLocker al 100 % del espacio usado (desbloqueo manual), `C:` no está cifrada y puede alojar temporales del sistema, memoria virtual o espacio previo no cifrado. | Auditoría del puesto, decisión aprobada sobre cifrado completo del equipo o puesto dedicado institucional (`F2.07`), revisión de temporales/cachés y diagnóstico `preflight` sin bloqueos. | Investigador + UMA / DPD (por confirmar) | **Abierto (bloqueante)** |
| **RSK-03** | **Falta de independencia física de copias, claves y testigos (`P4.7a`)** | En P4 todo convivió en carpetas separadas de la unidad `D:`. Separar carpetas en un mismo disco **no** protege frente a fallo de disco, robo o borrado del equipo. | Custodiar respaldos `.tfgbkp`, claves (`.tfgkey`/clave de copia) y testigos en **soportes/canales físicamente separados** (p. ej. USB/disco externo cifrado + segundo canal) y verificar SHA-256 sin exponer claves. | Investigador / custodio designado (por confirmar) | **Abierto (bloqueante)** |
| **RSK-04** | **Desastre total sin diario vigente (`P3-B.2` / `P4.7a`)** | El sistema bloquea correctamente la activación si falta el diario vigente (incluso con `.tfgprot` y testigo válidos), evitando reactivar retiradas; pero hoy, ante pérdida total del equipo, solo cabe inspección aislada. | Definir e implantar una autoridad antirretroceso independiente actualizada por evento y una política aprobada de recuperación ante desastre total, ensayada en fallo de disco sin desactivar controles. | Investigador + UMA / tutor (por confirmar) | **Abierto (bloqueante)** |
| **RSK-05** | **Copia activa y revisión P3-D de la generación restaurada (`P4.7c`/`P4.8`)** | En `TEST`, la generación activa es la restaurada; la configuración original está fuera de servicio (no volver a abrirla). Falta una nueva copia completa de esta generación activa. | Ejecutar `panel` y `preflight P3-D` sobre la configuración `TEST` restaurada y crear una nueva copia completa `.tfgbkp` de la generación activa en soporte independiente, conservando intactas las dependencias previas. | Investigador | **Abierto (operativo `TEST`)** |
| **RSK-06** | **`PREPRODUCCION` sin OAuth real y formulario definitivo sin revisar visualmente** | En P4 solo se usó `PREPRODUCCION` en local (sin OAuth). Además, `forms.get` no expone los saltos por defecto de fin de sección (`PageBreakItem`). | Configurar OAuth autorizado de `PREPRODUCCION`, ejecutar verificación visual completa en editor/vista previa de ambos formularios (`25 Salida → 1`, `26 Consulta → 1`, `A80 Sí → 27 Enviar`, sin autoguardado/edición) y superar `preflight P3-D`. | Investigador + tutor (por confirmar) | **Abierto (bloqueante)** |
| **RSK-07** | **Límites del borrado en servicios externos, SSD y envíos improcedentes (`P3-C.1`)** | El barrido OAuth acredita ausencia en `responses.list` en ese instante; Sheets, Drive, papelera, versiones, copias y SSD dependen de actuación manual. Además, la contingencia para negativas o envíos improcedentes sin consentimiento sigue en borrador. | Protocolo aprobado de supresión remota y de envíos improcedentes sin consentimiento, junto con plazos de conservación y borrado de copias/respaldos validados con el DPD. | Investigador + tutor + DPD UMA (por confirmar) | **Abierto (bloqueante)** |
| **RSK-08** | **Orden operativo de sincronización antes de restaurar (`P4-D` #4)** | Una sincronización ordinaria antes de restaurar puede avanzar la revisión y bloquear la restauración; el cierre de propagación puede invalidar una matriz intermedia. | Respetar en el procedimiento operativo el uso de la regeneración específica `P3-C` antes de restaurar, resincronización ordinaria después y comprobación de `vigente_test` al finalizar. | Investigador / operador | **Mitigado por procedimiento (revisar en código si se automatiza)** |

---

## 3. Estado consolidado de `PEND-01` a `PEND-07` y decisiones metodológicas

Todas las decisiones del investigador ya están documentadas en [DECISIONS.md](../01_gestion_y_alcance/DECISIONS.md) (`DEC-073`–`DEC-077`) y [PEND_CONSOLIDACION_20261229.md](PEND_CONSOLIDACION_20261229.md), pero **todas requieren ratificación o comprobación formal** antes de abrir recogida real:

| Pendiente | Decisión actual del investigador | Qué falta acreditar para cerrarlo | Responsable |
| --- | --- | --- | --- |
| **PEND-01** (`DEC-074`) | Cinco enunciados TIPI revisados (`A20`, `A21`, `A23`, `A25` con tilde `cálido/a`→`amable` TIPI-SPA v2, `A28`) en v1.2. | Contraste estructural del candidato definitivo cuando proceda y **ratificación formal del tutor** (manteniendo constancia de que la adaptación retrospectiva no equivale a nueva validación psicométrica). | Investigador + tutor |
| **PEND-02** | Reglas conservadoras implementadas en código (sin imputar RAS ni parciales ECR-12, `Q14` bloqueado sin elegir automáticamente, `EDICION` en cuarentena). | Formalizar y ratificar en el protocolo las reglas definitivas de incompletos, casos límite T0/T1, `Q13`, resolución de pares repetidos `Q14` y tratamiento de ediciones remotas. | Tutor + investigador |
| **PEND-03** (`DEC-075`) | **Opción A:** informar el criterio de parejas heterosexuales `H`/`M` (`DEC-072`) en invitación y descripciones `S00`–`S02`, sin añadir pregunta `A05b` ni nueva variable de orientación. | Confirmar texto literal en invitación y ambos editores, actualizar anexos éticos y obtener **valoración del tutor y DPD sobre el art. 9 del RGPD** (posible inferencia de orientación sexual). | Investigador + tutor + DPD UMA |
| **PEND-04** (`DEC-076`) | Pospuesto en esta entrega: Estudio A y Estudio B se mantienen separados en consentimientos y extracciones. | Aprobación institucional del **aviso por capas y consentimiento del Estudio A** (el aplazamiento de B no desbloquea la recogida de A). | CEUMA + UMA + DPD |
| **PEND-05** (`DEC-077`) | Reordenación final comunicada: `25 Salida` → `1`, `26 Consulta con el equipo` → `1`, `A80 Sí` → `27 Gracias por participar` (único envío). | Verificación visual en editor y vista previa de ambos formularios (saltos por defecto, instrucciones de cierre sin enviar, autoguardado/edición desactivados) y aprobación del protocolo de supresión remota. | Investigador + tutor + DPD |
| **PEND-06** (`DEC-073`) | Mantener `M05_025` como objetivo principal provisional, `M01` como baseline y `PLS-SEM` como alternativa exploratoria, junto con las **49 columnas** de `X` (`46 + 3`). | **Ratificación formal del tutor** de `M05_025`, `M01`, `PLS-SEM` y las 3 columnas adicionales `DISC-02`/`DISC-03` antes de habilitar `q_sem` o entrenar sobre datos reales. | Tutor |
| **PEND-07** | Conservar `A48` (`contacto_habitual`) sin cambios como variable descriptiva fuera de `X`. | Ratificación del tutor y prueba de comprensión y duración en un **piloto humano autorizado**. | Tutor + investigador |

---

## 4. Requisitos institucionales consolidados (Tutor, CEUMA, UMA y DPD)

La documentación detallada de privacidad y ética vive en [05_etica_y_privacidad/](../05_etica_y_privacidad/) ([ETHICS.md](../05_etica_y_privacidad/ETHICS.md), [EIPD_AND_RISK_ASSESSMENT.md](../05_etica_y_privacidad/EIPD_AND_RISK_ASSESSMENT.md), [RECORD_OF_PROCESSING_ACTIVITIES.md](../05_etica_y_privacidad/RECORD_OF_PROCESSING_ACTIVITIES.md) y [LAYERED_NOTICE_AND_FORMS_CONSENT.md](../05_etica_y_privacidad/LAYERED_NOTICE_AND_FORMS_CONSENT.md)). Antes de abrir recogida real deben quedar acreditados:

- **Tutor académico (IP firmante según normativa UMA):** conformidad sobre el protocolo metodológico (`PEND-01`–`07`, escalas, `Q`, reglas `Q14`/ediciones), firma del expediente ético y aprobación del paso a piloto humano.
- **Comité de Ética (CEUMA):** resolución/dictamen ético favorable aplicable al Estudio A (y separación documentada del Estudio B visual).
- **Universidad de Málaga (UMA, responsable del tratamiento):** designación formal de custodios, operadores y suplencia, cuenta institucional y alojamiento autorizado (`F2.07`), y autorización de prestadores externos (Google Workspace/Forms).
- **Delegado de Protección de Datos (DPD UMA):** revisión de la EIPD y ficha RAT, valoración del art. 9 RGPD (`PEND-03`), bases jurídicas, textos de aviso/consentimiento, ejercicio de derechos/retiradas, **plazos concretos de conservación por tipo de dato (incluidos respaldos cifrados)** y procedimiento de supresión y entrega anonimizada al cierre.

---

## 5. Checklist verificable único previo a cualquier apertura

Este listado unifica el checklist de [P3_D_MANUAL_Y_PREPARACION.md](P3_D_MANUAL_Y_PREPARACION.md) con las reservas de [P4_ACTA_ACEPTACION_TECNICA.md](P4_ACTA_ACEPTACION_TECNICA.md). **Producción seguirá bloqueada** hasta completar todos los bloques y emitir una decisión explícita de habilitación en un bloque de ingeniería distinto:

### A. Técnico, Windows y recuperación
- [ ] Corregir en código la causa de propietario/ACL incorrectos en archivos y subcarpetas creados en Windows (`RSK-01`) y superar el ciclo completo en una **cuenta operativa no elevada**.
- [ ] Resolver el cifrado y protección del puesto de trabajo (`C:` sin cifrar, temporales, espacio previo) conforme a las condiciones aprobadas (`RSK-02`).
- [ ] Implantar independencia física verificable de copias `.tfgbkp`, claves y testigos (soportes/canales separados, cotejo SHA-256) (`RSK-03`).
- [ ] Definir y ensayar la autoridad antirretroceso independiente y la política de recuperación ante fallo total de disco sin diario vigente (`RSK-04`).
- [ ] Ejecutar `panel`/`preflight P3-D` sobre la generación activa `TEST` restaurada y generar su nueva copia completa independiente (`RSK-05`).

### B. Formulario definitivo y `PREPRODUCCION`
- [ ] Verificar visualmente en editor y vista previa los saltos por defecto, textos `PEND-03`, cierre sin envío y desactivación de autoguardado/edición/resumen en ambos formularios (`PEND-05`, `RSK-06`).
- [ ] Acreditar OAuth autorizado y superar `preflight P3-D` completo en `PREPRODUCCION` con aislamiento verificado (`--comparar-con`) (`RSK-06`).
- [ ] Aprobar el protocolo de supresión remota y la contingencia de envíos improcedentes o negativas sin consentimiento (`RSK-07`).

### C. Metodología y tutor
- [ ] Documentar la ratificación formal del tutor sobre `PEND-01` a `PEND-07` (`TIPI v1.2`, incompletos/`Q14`/`EDICION`, `H`/`M`, `M05_025`/`M01`/`PLS-SEM`, `49` columnas y `A48`).
- [ ] Superar piloto humano autorizado de comprensión y duración antes de la recogida masiva.

### D. Institución, ética y privacidad
- [ ] Acreditar dictamen favorable del CEUMA aplicable al Estudio A (manteniendo A y B separados).
- [ ] Acreditar revisión del DPD y autorización UMA: responsable/custodios/suplencia, art. 9 RGPD, aviso y consentimiento aprobados, cuentas/prestadores, plazos de conservación por tipo de dato (incluidos respaldos) y procedimiento de supresión.
- [ ] Emitir revisión independiente de resultados y decisión formal de apertura en un bloque de código separado (nunca mediante edición informal de un JSON).
