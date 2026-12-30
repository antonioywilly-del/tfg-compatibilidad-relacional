# Contrato del dataset

**Corte vigente: 30-12-2026 (`DEC-049`–`DEC-077`, `F4.01`, custodia consolidada hasta P4 y R1).** Marco de referencia: [PROJECT_SCOPE.md](../01_gestion_y_alcance/PROJECT_SCOPE.md) (~250–400 relaciones históricas reales mediante Google Forms, **0 participantes reales recogidos**; **OAuth de solo lectura verificado en entorno `TEST` ficticio en P2.08/P4**, pero **entorno de producción bloqueado**).

El contrato operativo para recogida y análisis real es **`v0.2-hm`** (`0.2.0-hm-draft`), integrado en `src/tfg/` desde el paquete de custodia y sensibilidad `v043`. El prototipo inicial `v0.1.1` se conserva aislado únicamente como verificación sintética de ingeniería.

---

## 1. Contrato operativo vigente (`v0.2-hm`)

- **Implementación:** [contract_hm.py](../../src/tfg/data/contract_hm.py), [forms_hm.py](../../src/tfg/data/forms_hm.py), [scoring.py](../../src/tfg/data/scoring.py), [temporal.py](../../src/tfg/data/temporal.py), [hm_derived.py](../../src/tfg/features/hm_derived.py) y [target_candidates.py](../../src/tfg/data/target_candidates.py).
- **Esquema formal:** [configs/relationship_hm_v02.schema.json](../../configs/relationship_hm_v02.schema.json) (JSON Schema Draft 2020-12).
- **Unidad de registro (`DEC-006`, `DEC-033`, `DEC-049`, `DEC-072`):** una observación por relación histórica de **pareja heterosexual** entre dos miembros distinguibles (`person_h_id` = hombre, `person_m_id` = mujer), construida a partir de **dos envíos individuales privados** enlazados en custodia. Máximo una observación por par no ordenado (`Q14`).
- **Separación temporal (`DEC-032`, `DEC-039`, `DEC-067`, `DEC-071`):**
  - **T0:** características anteriores al inicio de la relación, recordadas retrospectivamente.
  - **T1:** satisfacción global con toda la relación desde el inicio hasta la respuesta (si vigente) o hasta la ruptura (si finalizada), medida con RAS-7 de Moral (2008) con la **redacción variada principal de Google Forms A** (`DEC-066`, `DEC-067`, `DEC-071`). Se retiran la ventana fija de 30 días y la tarjeta común.
- **Criterios de elegibilidad (`DEC-039`, `DEC-044`, `DEC-045`, `DEC-072`):** parejas heterosexuales (`H`/`M`), residencia/respuesta desde España, 18+ años al inicio y al responder, duración mínima de **3 meses de calendario** y, en relaciones finalizadas, máximo **12 meses de calendario** desde la ruptura hasta la respuesta de cada miembro.

### 1.1. Seis tablas lógicas del contrato `v0.2-hm`

| Tabla | Clave | Contenido principal | Uso en ML |
| --- | --- | --- | --- |
| `Entrada` | `response_id` | Versiones de formulario y consentimiento, cribado `18+`/España/3–12m, fechas declaradas (`AAAA`, `AAAA-MM` o `AAAA-MM-DD`), `dia_local`, `distancia_declarada` (tramo 0–4), `ruta_intereses` y `ruta_t1`. | Solo control (nunca predictor) |
| `control_respuesta` | `(relationship_id, person_id)` | `role_hm` (`H`/`M` desde custodia, nunca por orden del CSV), `response_id`, doble `consentimiento`, `respuesta_propia`, `fecha_respuesta`, `estado_declarado` (`vigente`/`finalizada`) y `estado_valido`. | Solo control (nunca predictor) |
| `t0_persona` | `(relationship_id, person_id)` | 69 campos brutos T0: 5 contexto (`edad`, `zona`, `estudios`, `situacion_laboral`, `sector_profesional`), 10 `tipi_01`–`10` (1–7), 12 `ecr12_01`–`12` (1–7, orden 2023), 3 proyecto vital, 6 cercanía/disponibilidad, 8 valores (1–5), 13 intereses binarios (incl. `mascotas`), 4 hábitos/conflicto (5 estilos), 8 preferencias (incl. `distancia_maxima_km` 0–4 o `5` = sin límite) + 7 medias T0 (`big_five_e/a/c/n/o`, `apego_ansiedad`, `apego_evitacion`). | **Entradas permitidas (`T0_RAW` / `T0_SCORE`)** |
| `t1_persona` | `(relationship_id, person_id)` | 7 ítems brutos `ras7_01`–`07` (1–5, sin invertir en el almacenamiento), `satisfaccion_ras` (media 1–5 orientada con `6 − x` en ítems 4 y 7; `None` si falta algún ítem) y `ras_valid` (`None` hasta cierre metodológico). | **Solo T1** (nunca predictor) |
| `relaciones` | `relationship_id` | `person_h_id`, `person_m_id`, precisiones de fechas, `distancia_inicial_tramo` (solo si H y M coinciden), `duracion_observada_dias`, `ruptura_observada`, `referente_satisfaccion = "relacion_completa"` y `q_sem` (`None` por defecto en ingesta hasta habilitar `M05_025` tras ratificación del tutor, `DEC-073`). | Enlace, splits y target |
| `derivados_par` | `relationship_id` | Derivados T0 de pareja: 15 `dif_abs_*` (5 Big Five, 2 Apego, 8 Valores), 3 `coincide_*` (proyecto vital), `jaccard_intereses` (13 intereses, unión vacía → `None`), ajustes de edad ($\tau=2{,}0$), distancia ($\alpha=0{,}7$), ocio nocturno, mascotas, rutina, valor familia, ritmo de relación y `combinacion_estilos_conflicto` (15 categorías simétricas). | **Entradas permitidas (`T0_DERIVED`)** |

### 1.2. Reglas *fail-closed* y privacidad (`DEC-059`, `DEC-060`)
- **Custodia separada:** el código personal permanente (`P-...`) nunca entra en Forms; el código de invitación (`XXXX-XXXX-XXXX`) se resuelve en custodia y se elimina antes de generar las tablas analíticas ([CUSTODIA_CODIGOS.md](../08_archivo_historico/custodia_y_piloto_previos/CUSTODIA_CODIGOS.md)).
- **Bloqueo de PII:** `validate_hm_tables()` rechaza cualquier clave identificable (`email`, `nombre`, `telefono`, `dni`, `codigo`, `foto`, etc.).
- **Sin imputación silenciosa:** las omisiones T0/T1 permanecen en `None` (nunca se recodifican a cero). Sin 7/7 ítems RAS válidos, `satisfaccion_ras` queda en `None`.
- **Integridad de datos:** se rechazan fechas imposibles (`2024-02-31`), edades `<18`, rangos de edad preferida invertidos, `sector_profesional` residual si no trabajaba, contradicciones entre filtro de intereses/S15 y sus ítems, pares repetidos (`Q14`) y distancias comunes inventadas ante desacuerdo H/M.
- **Target $Q$ decidido por el investigador (`DEC-073`), pendiente de ratificación del tutor:** **`M05_025`** (`0,75 × media + 0,25 × mín` en escala 0–100, con 7/7 ítems RAS-7 por miembro) es el modelo principal, **`M01`** (media aritmética 50/50) el *baseline* y **`PLS-SEM`** (`DEC-055`) la alternativa exploratoria. Los helpers exactos están en [target_candidates.py](../../src/tfg/data/target_candidates.py); `q_sem` se mantiene en `None` durante la ingesta por defecto (`allow_populated_q=False`) hasta la ratificación formal.
- **Correspondencia de conteos entre esquemas (para evitar confusiones):**
  - `configs/relationship_hm_v02.schema.json` (`0.2.0-hm-draft`): **180 campos** planos por relación (`85 h_* + 85 m_* + 10 compartidas`, `additionalProperties: false`); los derivados T0 viven aparte en la tabla `derivados_par`.
  - Diseño ancho histórico `DEC-049` / `SEM_DYADIC_HM.md`: **232 columnas** (incluía metadatos y derivados en una sola fila).
  - Inventario Excel `Variables_dtype.xlsx`: **135 entradas** (134 combinaciones tabla/variable cotejadas en [PILOT_QA_20261219.md](../08_archivo_historico/custodia_y_piloto_previos/PILOT_QA_20261219.md)).
  - Prototipo legado `v0.1.1` (`configs/relationship.schema.json`): **153 campos** A/B.

### 1.3. Prevención de fugas y particiones
- Todas las fuentes de `derivados_par` se validan con `assert_hm_t0_contract()` para garantizar linaje exclusivamente `T0_RAW`/`T0_SCORE`.
- `compute_hm_components()` agrupa relaciones en componentes conexas por persona (`person_h_id`, `person_m_id`) sobre enlaces autorizados **antes de filtrar por $Q$** para ejecutar splits `person-disjoint` sin personas compartidas entre *train*, validación y reserva.

### 1.4. Flujo persistente `TEST`: custodia SQLite, recepción Google Forms y matriz `X` (49) / `y` (E1–P4)
Integrado y verificado exclusivamente en **entorno `TEST` con datos 100 % ficticios** (`0` participantes reales; OAuth de solo lectura probado en `TEST` durante P2.08 y P4, mientras `PREPRODUCCION` OAuth y el entorno institucional de producción `F2.07` siguen pendientes y **producción permanece bloqueada**):

- **Almacenamiento persistente, recepción Google y seguridad (`E1`–`P3`):** `configs/custodia_piloto.sql` y `src/tfg/custodia/` gestionan custodia SQLite + diario externo bajo HMAC-SHA-256 + base separada de informes, manifiesto congelado v2 (`FORM-A-P2.01-v1.2`), cliente OAuth de solo lectura, aislamiento de entornos (`TEST`/`PREPRODUCCION`/`PRODUCCION` bloqueada), copias completas cifradas (`.tfgbkp` AES-256-GCM) y retiradas en 6 destinos. Ver [ARQUITECTURA_CUSTODIA_Y_FLUJO.md](../04_formulario_y_custodia/ARQUITECTURA_CUSTODIA_Y_FLUJO.md).
- **Proyección `29 predictores relacionales T0 → 49 características` (`E3` + `P2.01`):** `src/tfg/custodia/flujo_test.py` y `src/tfg/evaluation/matriz_hm.py` seleccionan 29 de los 50 derivados T0 del contrato H/M (21 derivados quedan fuera de `X`) y los proyectan en **49 columnas provisionales exactas** en `matriz/X.csv`: las **46 características base** (`00..45`: 25 en `CONTINUAS` + 3 acuerdos binarios + 15 indicadores nominales `bl_*` + 3 indicadores base `indecision_hijos`, `indecision_matrimonio`, `ausente_jaccard`) más **3 indicadores explícitos `P2.01`** (`46..48`: `indecision_modelo_relacion`, `indecision_mascotas`, `ausente_apego_bloque` por `DISC-02`/`DISC-03`). Una omisión genérica en T0 no se equipara con indecisión (`REVISION_T0`). Ver tabla completa en [DICCIONARIO_DATOS_Y_49_VARIABLES.md](../04_formulario_y_custodia/DICCIONARIO_DATOS_Y_49_VARIABLES.md).
- **Objetivos y particiones sin fugas (`E3`–`P4`):** `matriz/y.csv` (`M05_025` principal provisional exacto desde 7/7 ítems RAS mediante `target_candidates.compute_primary_q_from_items`, sin doble inversión y rechazando fraccionarios) y `matriz/M01.csv` (`M01` de referencia) se alinean por posición y nunca entran en `X` (`q_sem=None`, `ratified=False`, `PLS-SEM` exploratorio). Los bloques se reparten con `GroupKFold(n_splits=5, shuffle=False)` sobre componentes conexas previas al filtro de $Q$ (**4 pliegues de desarrollo + bloque 0 de reserva ~20 %**); las medianas de `jaccard_intereses`, `dif_abs_apego_ansiedad` y `dif_abs_apego_evitacion`, junto con la estandarización poblacional de las 25 columnas `CONTINUAS`, se ajustan solo con cada entrenamiento (`control/ajuste_N.json`, `control/linaje.json`, sello `vigente_test`). Véase [DICCIONARIO_DATOS_Y_49_VARIABLES.md](../04_formulario_y_custodia/DICCIONARIO_DATOS_Y_49_VARIABLES.md).

---

## 2. Prototipo sintético legado (`v0.1.1`, conservado aislado)

El primer prototipo de ingeniería (`src/tfg/data/schema.py`, `configs/relationship.schema.json`, 153 columnas normalizadas A/B con `calidad_relacion_0_100` armónica, duración mínima de 1 mes, 12 intereses sin mascotas y 9 valores con `carrera`) **no admite datos reales** y se mantiene exclusivamente para verificar el pipeline tabular sintético (`300` relaciones, semilla `20260927`, `180` ajustes OOF). Su diccionario y plantillas históricas se conservan en [08_archivo_historico/dataset_legado/](../08_archivo_historico/dataset_legado/).
