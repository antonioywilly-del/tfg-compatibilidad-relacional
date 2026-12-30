# Formulario A, custodia de datos y preparación del dataset

**Corte documental consolidado (R1):** 30-12-2026 · **Base verificada:** `cccc75e` (ensayo P4 sobre `7f702ce`, 314 pruebas automatizadas).  
**Estado:** circuito técnico validado en entorno **`TEST` con datos 100 % ficticios** · **PRODUCCIÓN BLOQUEADA** (`0` participantes reales).

---

## Qué hace este sistema (en lenguaje sencillo)

Para entrenar los modelos de compatibilidad del TFG hacen falta respuestas reales de parejas, pero **sin guardar nombres, correos ni datos que identifiquen a nadie junto a sus respuestas**. El sistema de custodia resuelve ese problema en cuatro pasos:

1. **Entrega códigos privados sin correo:** a cada participante se le asigna un código personal y un código de invitación único para cada relación. La base de datos nunca guarda esos códigos en claro, solo su huella criptográfica (`HMAC-SHA-256`).
2. **Recoge respuestas desde Google Forms en solo lectura:** el gestor valida primero que el formulario no haya cambiado (manifiesto congelado) y descarga las respuestas usando el código de invitación para unir a los dos miembros (`H` y `M`) sin mezclar identidades con respuestas.
3. **Protege retiradas y copias de seguridad:** si alguien pide retirarse, el sistema bloquea su episodio o persona en un **diario externo de protección**, invalida las exportaciones antiguas y controla el cierre en seis destinos (incluida la comprobación de borrado en Google Forms). Las copias completas se guardan cifradas (`AES-256-GCM`).
4. **Genera los ficheros listos para modelar sin fugas:** solo cuando los dos informes están completos, autorizados y sin incidencias, se construyen la matriz **`X` (49 variables T0)**, el objetivo provisional **`y` (`M05_025`)**, la referencia **`M01`** y las **particiones sin personas repetidas** (4 pliegues de desarrollo + 1 bloque de reserva).

---

## Por dónde empezar (documentos maestros vigentes)

Si necesitas entender, revisar o citar esta parte del TFG, **estos seis documentos son la fuente principal**:

| Documento | Qué explica | Cuándo consultarlo |
| --- | --- | --- |
| [ARQUITECTURA_CUSTODIA_Y_FLUJO.md](ARQUITECTURA_CUSTODIA_Y_FLUJO.md) | Cómo funciona el sistema completo (capas, 3 bases SQLite, entornos, seguridad y 3 diagramas Mermaid). | Para entender o describir la ingeniería del sistema. |
| [DICCIONARIO_DATOS_Y_49_VARIABLES.md](DICCIONARIO_DATOS_Y_49_VARIABLES.md) | Las **49 columnas de `X`** (`46 + 3`), de qué pregunta del Formulario A salen, fórmulas, ausencias, `M05_025`, `M01`, `Q14` y particiones sin fugas. | Para modelado (`F4`–`F5`) y capítulo de datos/metodología. |
| [MATRIZ_TRAZABILIDAD_Y_VALIDACION.md](MATRIZ_TRAZABILIDAD_Y_VALIDACION.md) | Qué requisitos cubre cada módulo, qué pruebas automatizadas existen y qué demostró exactamente el ensayo P4 (separando simulación, Windows manual y OAuth `TEST`). | Para justificar validación técnica y cobertura de pruebas. |
| [RIESGOS_Y_CHECKLIST_APERTURA.md](RIESGOS_Y_CHECKLIST_APERTURA.md) | Todos los riesgos abiertos (Windows, copias, desastre total), el estado de `PEND-01`–`PEND-07` y las condiciones obligatorias antes de abrir recogida real. | Para reuniones con tutor, CEUMA, UMA y DPD, y para limitaciones en memoria. |
| [P4_ACTA_ACEPTACION_TECNICA.md](P4_ACTA_ACEPTACION_TECNICA.md) | **Registro histórico intacto** del cierre técnico del ensayo P4 (30-12-2026, 01:58 UTC). | Como evidencia fechada de lo ejecutado en Windows. |
| [R1_INVENTARIO_Y_VIGENCIA.md](R1_INVENTARIO_Y_VIGENCIA.md) | Inventario clasificado de todos los archivos, scripts, CLI, configuraciones, pruebas y contradicciones detectadas. | Para saber qué archivo es vigente, histórico o legado. |

**Operativa diaria (solo `TEST` y `PREPRODUCCION`):** consulta [P3_D_MANUAL_Y_PREPARACION.md](P3_D_MANUAL_Y_PREPARACION.md) para el procedimiento paso a paso y el comando `preflight`.

---

## Cómo aprovechar esta documentación en la memoria del TFG

| Capítulo / sección de la memoria | Documentos de referencia directa | Qué sacar de ellos |
| --- | --- | --- |
| **Diseño del estudio y recogida de datos** | [FORMULARIO_A_ESPECIFICACION_V1.md](FORMULARIO_A_ESPECIFICACION_V1.md) · [DICCIONARIO_DATOS_Y_49_VARIABLES.md](DICCIONARIO_DATOS_Y_49_VARIABLES.md) · [SCALES_AND_SCORING_GUIDE.md](../03_diseno_metodologico_y_datos/SCALES_AND_SCORING_GUIDE.md) | Estructura del Formulario A v1.2 (80 preguntas, 27 secciones), separación T0/T1, reglas 3–12 meses y escalas TIPI/ECR-12/RAS-7. |
| **Privacidad, ética y custodia de datos** | [ARQUITECTURA_CUSTODIA_Y_FLUJO.md](ARQUITECTURA_CUSTODIA_Y_FLUJO.md) · [RIESGOS_Y_CHECKLIST_APERTURA.md](RIESGOS_Y_CHECKLIST_APERTURA.md) · [05_etica_y_privacidad/](../05_etica_y_privacidad/) | Seudonimización sin correo, separación de bases SQLite, retiradas en 6 destinos, copias cifradas y límites ético-legales. |
| **Ingeniería de características y prevención de fugas** | [DICCIONARIO_DATOS_Y_49_VARIABLES.md](DICCIONARIO_DATOS_Y_49_VARIABLES.md) · [DATASET.md](../03_diseno_metodologico_y_datos/DATASET.md) | Tabla de las 49 columnas de `X`, exclusión de T1/identificadores, `M05_025` vs `M01`, `Q14` y splits por componentes conexas (`GroupKFold`). |
| **Validación técnica y pruebas del sistema** | [MATRIZ_TRAZABILIDAD_Y_VALIDACION.md](MATRIZ_TRAZABILIDAD_Y_VALIDACION.md) · [P4_ACTA_ACEPTACION_TECNICA.md](P4_ACTA_ACEPTACION_TECNICA.md) | Batería de 314 pruebas automatizadas, resultados del ensayo integral P4 con datos ficticios y distinción frente a validación científica real. |
| **Limitaciones, amenazas a la validez y trabajo futuro** | [RIESGOS_Y_CHECKLIST_APERTURA.md](RIESGOS_Y_CHECKLIST_APERTURA.md) · [P4_ACTA_ACEPTACION_TECNICA.md](P4_ACTA_ACEPTACION_TECNICA.md) | Incidencia de propietario/ACL en Windows, unidad C sin cifrar, independencia física de copias, autoridad antirretroceso y aprobaciones pendientes. |

---

## Documentos de referencia técnica y archivo histórico de fases

Los documentos detallados de diseño y construcción de cada bloque se conservan íntegros para trazabilidad. Consulta [R1_INVENTARIO_Y_VIGENCIA.md](R1_INVENTARIO_Y_VIGENCIA.md) para ver la vigencia exacta de cada uno:

- **Especificación detallada del formulario (vigentes de referencia):** [FORMULARIO_A_ESPECIFICACION_V1.md](FORMULARIO_A_ESPECIFICACION_V1.md), [PEND_CONSOLIDACION_20261229.md](PEND_CONSOLIDACION_20261229.md), [PEND01_TIPI_REVISION_20261229.md](PEND01_TIPI_REVISION_20261229.md), [GOOGLE_FORM_PILOT_STRUCTURE.md](GOOGLE_FORM_PILOT_STRUCTURE.md).
- **Manual operativo vigente (`TEST`/`PREPRODUCCION`):** [P3_D_MANUAL_Y_PREPARACION.md](P3_D_MANUAL_Y_PREPARACION.md).
- **Memorias técnicas detalladas de cada bloque (consulta en profundidad):** `P2_02` a `P2_08`, `P3_A`, `P3_B`, `P3_B2_C1`, `P3_C`.
- **Histórico de construcción (superados por los documentos maestros de R1):** `CUSTODIA_CODIGOS.md`, `CUSTODIA_PERSISTENTE.md`, `RECEPCION_FORMS_TEST.md`, `FLUJO_HM_TEST.md`, `GESTOR_CUSTODIA_TEST_ARQUITECTURA.md`, `GESTOR_CUSTODIA_TEST_GUIA_USUARIO.md`, `FORM_DESIGN.md`, `PILOT_S15_S16_20261217.md`, `PILOT_QA_20261219.md`.
- **Esquemas JSON usados por el código (`esquemas_piloto/`):** **no mover ni borrar**; los cargan directamente `src/tfg/data/forms_hm.py`, `src/tfg/data/forms_manifest.py`, `tools/qa_forms_pilot.py` y `tests/test_satisfaccion_global.py`.
- **Plan de esta consolidación:** [R1_PLAN_DOCUMENTAL.md](R1_PLAN_DOCUMENTAL.md).
