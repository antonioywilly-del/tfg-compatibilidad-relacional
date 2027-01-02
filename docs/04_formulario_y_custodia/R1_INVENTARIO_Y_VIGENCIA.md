# R1.1 · Inventario técnico, clasificación de vigencia y auditoría documental

**Revisión de E0.** El testigo de integridad `control_e0/testigo.sqlite` se mantiene fuera de Git y de las copias de E1–E3. El registro y el testigo son privados y se verifican juntos. Los comprobantes de E1 se limitan a referencias opacas y sellos de integridad.

**Adenda 02-01-2027 · [E0](E0_CAPTACION_Y_DISTRIBUCION_INVITACIONES.md) (solo TEST).** `src/tfg/captacion/`, `configs/captacion_test.json`, `custodia/operacion_test.py` y `tests/test_captacion.py` implementan el ensayo. Integraciones en gestor, flujo en memoria y propagación P3-C. Fuera de Git y de las copias E1–E3 quedan el perfil privado, registro, historial y tareas de E0. Sin lotes persistentes en esta demo, sin cambios al manifiesto v1.2.

**Fecha de auditoría original:** 30-12-2026 · **Revisión base R1:** `cccc75e` (ensayo P4 sobre `7f702ce`).

**Actualización:** depuración selectiva aprobada por el investigador sobre `7c6e76c` (F4 sintético + reorganización documental). La trazabilidad del ensayo P4 se mantiene; el código de producción sigue bloqueado.
**Propósito:** inventariar de forma clara qué archivos existen en la parte de formulario y custodia, cuáles están vigentes, cuáles son históricos o legados, qué contradicciones se detectaron y qué debe permanecer siempre fuera de GitHub.

---

## Resumen en una frase

El código y las pruebas están actualizados al cierre de **P4** (**49 variables**, **Google Forms API TEST**, **entornos P3-A**, **copias cifradas P3-B**, **retiradas/ciclo de vida P3-C**, **preflight P3-D** y **314 pruebas** en aquel corte), pero varios documentos anteriores se habían quedado anclados en fases previas (`E1–E3` o `P1`, con 46 variables y sin conexión API). Este inventario clasifica cada pieza sin borrar el historial.

### Leyenda de clasificación

- **Vigente (maestro R1):** fuente principal consolidada y en lenguaje claro.
- **Vigente (referencia técnica):** especificación o manual detallado que sigue siendo válido.
- **Histórico:** documento fiel a una fase anterior (`E1–E3`, `P1–P3` o acta P4); se conserva como registro pero **no** sustituye al maestro vigente.
- **Legado (`v0.1`):** código o configuración del primer prototipo sintético, conservado aislado.
- **Restringido / externo:** ficheros o carpetas que nunca deben subirse a Git ni compartirse.

---

## 1. Documentación en `docs/04_formulario_y_custodia/`

### 1.1. Documentos maestros consolidados en R1 y registro histórico P4

| Archivo | Estado | Función | Decisión |
| --- | --- | --- | --- |
| `README.md` | **Vigente (maestro R1)** | Puerta de entrada, resumen simple y mapa hacia capítulos de la memoria. | Conservar como índice principal de la carpeta. |
| [R1_PLAN_DOCUMENTAL.md — versión previa en Git](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/custodia_y_piloto_previos/R1_PLAN_DOCUMENTAL.md) | **Retirado del árbol actual** | Plan finalizado de las seis subtareas R1.1–R1.6. | Sus entregables vigentes se conservan; el plan está disponible en Git. |
| `R1_INVENTARIO_Y_VIGENCIA.md` | **Vigente (maestro R1)** | Este inventario clasificado y registro de contradicciones. | Actualizar solo ante cambios de bloque. |
| `ARQUITECTURA_CUSTODIA_Y_FLUJO.md` | **Vigente (maestro R1)** | Arquitectura definitiva consolidada (E1–P4) con diagramas Mermaid. | Fuente única de arquitectura de custodia. |
| `DICCIONARIO_DATOS_Y_49_VARIABLES.md` | **Vigente (maestro R1)** | Diccionario verificado de las 49 columnas de `X`, `M05_025`, `M01`, `Q14` y splits. | Fuente única de variables de entrada de ML. |
| `MATRIZ_TRAZABILIDAD_Y_VALIDACION.md` | **Vigente (maestro R1)** | Trazabilidad por bloques, pruebas y separación de evidencias P4. | Fuente única de validación técnica. |
| `RIESGOS_Y_CHECKLIST_APERTURA.md` | **Vigente (maestro R1)** | Registro unificado de riesgos, `PEND-01`–`07` y condiciones de apertura. | Fuente única de seguimiento de reservas. |
| `P4_ACTA_ACEPTACION_TECNICA.md` | **Histórico (acta cerrada)** | Acta fechada del cierre técnico del ensayo P4 (`30-12-2026 01:58 UTC`). | **No editar**; mantener intacta como evidencia histórica. |

### 1.2. Documentación técnica previa (23 archivos anteriores a R1)

| Archivo | Bloque / fecha | Estado | Relación con R1 y decisión |
| --- | --- | --- | --- |
| `P3_D_MANUAL_Y_PREPARACION.md` | P3-D · 29-12-2026 | **Vigente (referencia operativa)** | Manual diario del gestor (`panel`, `preflight`, menú). Enlazar al checklist unificado R1.5. |
| `FORMULARIO_A_ESPECIFICACION_V1.md` | P2.01 v1.2 · 29-12-2026 | **Vigente (referencia detallada)** | Especificación completa pregunta a pregunta (`A01–A80`, 27 secciones). Conservar íntegro. |
| `PEND_CONSOLIDACION_20261229.md` | Consolidación v1.2 · 29-12-2026 | **Vigente (referencia v1.2)** | Resumen de decisiones `DEC-074`–`077` y aceptación visual. Resumido en R1.5. |
| `PEND01_TIPI_REVISION_20261229.md` | PEND-01 · 29-12-2026 | **Vigente (referencia v1.2)** | Detalle de los 5 cambios TIPI y verificación estructural `forms.get`. Conservar. |
| [GOOGLE_FORM_PILOT_STRUCTURE.md (archivo)](../08_archivo_historico/custodia_y_piloto_previos/GOOGLE_FORM_PILOT_STRUCTURE.md) | Diseño piloto · 29-12-2026 | **Histórico (diseño inicial)** | Estructura anterior; v1.2 y los maestros R1 tienen precedencia. Conservar archivado. |
| `P2_02_FORMULARIOS_SEPARADOS_CHECKLIST.md` | P2.02 · 29-12-2026 | **Vigente (referencia P2)** | Checklist de separación de instancias de Google Forms. Conservar. |
| `P2_03_MANIFIESTO_CONGELADO.md` | P2.03 · 29-12-2026 | **Vigente (referencia P2)** | Reglas del manifiesto congelado v2 y huella SHA-256. Conservar. |
| `P2_04_P2_05_GOOGLE_FORMS_API_TEST.md` | P2.04–05 · 29-12-2026 | **Vigente (referencia P2)** | Detalle del cliente OAuth de escritorio y lectura paginada de Google Forms. Conservar. |
| `P2_06_P2_07_GESTOR_Y_CIRCUITO_GOOGLE.md` | P2.06–07 · 29-12-2026 | **Vigente (referencia P2)** | Integración Google en el gestor y casos especiales. Conservar. |
| `P2_08_ENSAYO_INTEGRAL_Y_ACEPTACION.md` | P2.08 · 29-12-2026 | **Histórico (evidencia P2)** | Registro del ensayo conectado P2 y hallazgo de milisegundos en `createTime`. Conservar intacto. |
| `P3_A_ENTORNOS_SEGURIDAD_Y_CONFIGURACION.md` | P3-A · 29-12-2026 | **Vigente (referencia P3)** | Detalle completo de entornos `TEST`/`PREPRODUCCION`/`PRODUCCION` y seguridad Windows. Conservar. |
| `P3_B_COPIAS_COMPLETAS_Y_RESTAURACION.md` | P3-B/B.1 · 29-12-2026 | **Vigente (referencia P3)** | Especificación binaria `.tfgbkp`, `.tfgkey`, `.tfgprot`, testigo y comandos. Conservar (ver nota P3-B.2). |
| `P3_B2_C1_CORRECCIONES.md` | P3-B.2/C.1 · 29-12-2026 | **Vigente (referencia P3)** | Reglas críticas: bloqueo sin diario vigente y comprobante firmado de barrido Google. Conservar. |
| `P3_C_RETIRADAS_CONSERVACION_Y_CICLO_DE_VIDA.md` | P3-C · 29-12-2026 | **Vigente (referencia P3)** | Detalle de 6 destinos de retirada, correspondencia cifrada y conservación. Conservar. |
| [GESTOR_CUSTODIA_TEST_ARQUITECTURA.md (archivo)](../08_archivo_historico/custodia_y_piloto_previos/GESTOR_CUSTODIA_TEST_ARQUITECTURA.md) | P1 · 28-12-2026 | **Histórico (superado por R1.2)** | Describe solo P1 (sin Google API, sin P3, 7 carpetas). Añadir aviso de vigencia hacia R1.2. |
| [GESTOR_CUSTODIA_TEST_GUIA_USUARIO.md (archivo)](../08_archivo_historico/custodia_y_piloto_previos/GESTOR_CUSTODIA_TEST_GUIA_USUARIO.md) | P1 · 28-12-2026 | **Histórico (superado por P3-D)** | Menú original P1 (12 opciones y mención a 46 cols). Añadir aviso hacia `P3_D_MANUAL_Y_PREPARACION.md`. |
| [FLUJO_HM_TEST.md (archivo)](../08_archivo_historico/custodia_y_piloto_previos/FLUJO_HM_TEST.md) | E3 · 28-12-2026 | **Histórico (superado por R1.3)** | Guía de parche `git apply` E3 y matriz antigua de 46 cols. Añadir aviso hacia R1.3. |
| [RECEPCION_FORMS_TEST.md (archivo)](../08_archivo_historico/custodia_y_piloto_previos/RECEPCION_FORMS_TEST.md) | E2 · 28-12-2026 | **Histórico (fase E2)** | Guía de parche `git apply` E2 (recepción simulada). Añadir aviso hacia R1.2. |
| [CUSTODIA_PERSISTENTE.md (archivo)](../08_archivo_historico/custodia_y_piloto_previos/CUSTODIA_PERSISTENTE.md) | E1 · 28-12-2026 | **Histórico (fase E1)** | Guía de parche `git apply` E1 (esquema SQLite inicial). Añadir aviso hacia R1.2. |
| [CUSTODIA_CODIGOS.md (archivo)](../08_archivo_historico/custodia_y_piloto_previos/CUSTODIA_CODIGOS.md) | Piloto inicial · dic 2026 | **Histórico (diseño previo)** | Planteamiento conceptual de custodia sin correo (`DEC-059`/`060`); menciona 46 cols. Conservar. |
| [FORM_DESIGN.md (archivo)](../08_archivo_historico/custodia_y_piloto_previos/FORM_DESIGN.md) | Diseño inicial · 28-12-2026 | **Histórico (resumen previo)** | Resumen temprano del formulario antes de P2.01 v1.2. Conservar. |
| [PILOT_QA_20261219.md (archivo)](../08_archivo_historico/custodia_y_piloto_previos/PILOT_QA_20261219.md) | QA 19-12-2026 | **Histórico (evidencia QA)** | Comprobación técnica del piloto del 19-12 (pareja ficticia y 134 variables Excel). Conservar. |
| [PILOT_S15_S16_20261217.md (archivo)](../08_archivo_historico/custodia_y_piloto_previos/PILOT_S15_S16_20261217.md) | Entrega 6 · 17-12-2026 | **Histórico (antecedente T1)** | Antecedente de S15 y S16 antes de consolidar `DEC-067` y v1.2. Conservar. |

### 1.3. Esquemas JSON críticos en `docs/04_formulario_y_custodia/esquemas_piloto/`

> **Regla obligatoria:** **no mover ni borrar** estos archivos. Varios módulos Python y pruebas los leen directamente por ruta fija.

| Archivo | Estado | Quién lo usa |
| --- | --- | --- |
| `FORMULARIO_A_SPEC_V1.json` | **Vigente (v1.2)** | `src/tfg/data/forms_manifest.py`, `tests/test_formulario_a_spec.py`, `tools/verificar_revision_form_a.py` |
| `PILOT_CSV_20261229.json` | **Vigente (v1.2)** | Contrato de importación vigente (`src/tfg/data/forms_hm.py`, `configs/custodia_piloto.sql` exige `PILOT_CSV_20261229`) |
| `PILOT_S16_20261218.json` | **Vigente (referencia RAS)** | `tests/test_satisfaccion_global.py` (enunciados literales RAS-7) |
| `PILOT_CSV_20261219.json` | **Histórico (v1.1)** | Snapshot del 19-12 y referencia para `tools/qa_forms_pilot.py` |
| `PILOT_S09_S11_20261216.json` | **Histórico (QA piloto)** | `tools/qa_forms_pilot.py` y entregas previas |
| `PILOT_S12_S14_20261217.json` | **Histórico (QA piloto)** | `tools/qa_forms_pilot.py` y entregas previas |

---

## 2. Código fuente, CLI y lanzadores

### 2.1. Paquete de custodia (`src/tfg/custodia/`) — Definitivos y vigentes

| Módulo | Líneas | Clasificación | Responsabilidad principal |
| --- | ---: | --- | --- |
| `store.py` | 957 | **Definitivo (E1)** | Base principal SQLite + diario externo HMAC, transacciones `BEGIN IMMEDIATE`, roles H/M, retiradas, copias E1 y restauración base. |
| `recepcion.py` | 342 | **Definitivo (E2)** | Recepción incremental por páginas, cuarentena de ediciones/reenvíos y base separada `informes.sqlite`. |
| `flujo_test.py` | 334 | **Definitivo (E3)** | Selección de episodios elegibles, exportación `X`/`y`/`M01`/pliegues y sello criptográfico `vigente_test`. |
| `config.py` | 1.357 | **Definitivo (P1–P3)** | Configuración por entorno (`TEST`/`PREPRODUCCION`/`PRODUCCION` bloqueada), aislamiento de directorios y claves externas. |
| `consultas.py` | 1.003 | **Definitivo (P1–P3)** | Consultas agregadas de solo lectura sin exponer huellas HMAC, códigos ni valores RAS. |
| `servicios.py` | 3.503 | **Definitivo (P1–P3)** | Capa de servicios operativos: altas, episodios, invitaciones, consentimientos, lotes, Google sync, incidencias y exportaciones. |
| `seguridad.py` | 1.481 | **Definitivo (P3-A)** | Diagnóstico Windows (NTFS, ACL, propietario, BitLocker), separación entre configuraciones y preparación de `PREPRODUCCION`. |
| `copias_completas.py` | 2.912 | **Definitivo (P3-B/B.2)** | Copias cifradas `.tfgbkp` (`AES-256-GCM`), sobres `.tfgkey` (`Scrypt`), `.tfgprot`, testigo HMAC, transferencia e inspección aislada. |
| `ciclo_vida.py` | 1.723 | **Definitivo (P3-C/C.1)** | Retiradas en 6 destinos, correspondencia cifrada `responseId`, verificación Google OAuth firmada y política de conservación. |
| `preflight.py` | 435 | **Definitivo (P3-D)** | Panel unificado y revisión previa (`APTO`/`BLOQUEADO`/`PENDIENTE`/`NO VERIFICABLE`) con códigos de salida estándar. |
| `gestor.py` | 3.368 | **Definitivo (CLI + Menú)** | Punto de entrada `python -m tfg.custodia.gestor` (menú interactivo + 22 subcomandos). |
| `demo_test.py` | 620 | **Auxiliar (demo)** | Demostración integral ficticia reproducible en carpeta temporal externa. |
| `__init__.py` | 49 | **Definitivo** | Exportación pública del paquete `tfg.custodia`. |

**Subcomandos CLI vigentes en `python -m tfg.custodia.gestor` (22):** `menu`, `plantilla`, `init`, `diagnostico`, `participante`, `par`, `episodio`, `invitacion`, `consentimiento`, `lote`, `panel`, `preflight`, `incidencia`, `retirada`, `ciclo-vida`, `exportar`, `vigencia`, `copia`, `formulario`, `google`, `entorno`, `demo`.

**Lanzador de escritorio Windows:** `INICIAR_CUSTODIA_TEST.cmd` (**auxiliar operativo TEST**, arranca el menú con `.venv\Scripts\python.exe` en UTF-8).

### 2.2. Contrato de datos, Google Forms y matriz analítica (`src/tfg/{data,features,evaluation}/`)

| Módulo | Líneas | Clasificación | Responsabilidad principal |
| --- | ---: | --- | --- |
| `src/tfg/data/contract_hm.py` | 693 | **Definitivo (`v0.2-hm`)** | Contrato formal de 6 tablas, validación *fail-closed*, bloqueo de PII y cálculo de componentes conexas (`compute_hm_components`). |
| `src/tfg/data/scoring.py` | 188 | **Definitivo (`v0.2-hm`)** | Puntuación exacta sin imputación de TIPI-SPA v2, Spanish ECR-12 (2023) y RAS-7 Moral (inversión única en ítems 4 y 7). |
| `src/tfg/data/temporal.py` | 190 | **Definitivo (`v0.2-hm`)** | Reglas de calendario civil `DEC-039`/`DEC-067` (mín. 3 meses, máx. 12 desde ruptura, rangos `AAAA`/`AAAA-MM` sin inventar días). |
| `src/tfg/data/forms_consent.py` | 161 | **Definitivo (`v0.2-hm`)** | Validación de consentimiento por capas versionado. |
| `src/tfg/data/forms_hm.py` | 544 | **Definitivo (`v0.2-hm`)** | Traducción de envíos del Formulario A a tablas del contrato `v0.2-hm` sin inferir roles H/M. |
| `src/tfg/data/forms_api.py` | 193 | **Definitivo (E2/P2)** | Adaptador de páginas de Google Forms API v1 y detección de ediciones reales (con tolerancia de truncamiento a ms). |
| `src/tfg/data/forms_manifest.py` | 1.164 | **Definitivo (P2.03/P3-A)** | Congelación de manifiesto v2, huella SHA-256 canónica y registro de formularios permitidos por entorno. |
| `src/tfg/data/google_forms_client.py` | 827 | **Definitivo (P2.04–05)** | Cliente OAuth de solo lectura (`forms.get`, `responses.list`) con aislamiento de entorno y renovación controlada de token. |
| `src/tfg/data/target_candidates.py` | 326 | **Definitivo (`DEC-073`)** | Catálogo `M00`–`M10`; helpers exactos de `M05_025` (principal provisional) y `M01` (referencia). |
| `src/tfg/features/hm_derived.py` | 482 | **Definitivo (`v0.2-hm`)** | Cálculo de los 50 derivados de pareja estrictamente T0 y guardián anti-fugas `assert_hm_t0_contract`. |
| `src/tfg/evaluation/matriz_hm.py` | 264 | **Definitivo (E3/P2.01)** | Proyección controlada a **49 columnas**, cálculo de `y`/`M01`, partición `GroupKFold` (4 pliegues + reserva) y ajuste solo en entrenamiento. |
| `src/tfg/evaluation/splits.py` | 33 | **Definitivo** | Comprobación `assert_disjoint` de que ninguna persona aparece en dos bloques distintos. |
| `src/tfg/sem/ordinal.py` | 305 | **Experimental (`SEM`)** | Prototipo probit ordinal EAP para exploración T1 (no produce etiquetas de entrenamiento). |
| `src/tfg/cli.py`, `data/{schema,synthetic,target}.py`, `features/pairs.py`, `compatibility/models.py`, `evaluation/{eda,metrics}.py` | — | **Legado (`v0.1` aislado)** | Primer prototipo sintético (153 columnas A/B). Prohibido para datos reales; aislado en `--output`. |

### 2.3. Scripts y utilidades auxiliares (`tools/` y `scripts/`)

| Grupo | Archivos | Clasificación | Para qué sirven |
| --- | --- | --- | --- |
| Verificación de formulario v1.2 | `tools/verificar_revision_form_a.py` | **Auxiliar vigente** | Contrasta manifiesto v1.2 frente a captura `forms.get` (80 preguntas, 5 TIPI, saltos A80). |
| QA y auditorías de piloto/contrato | `tools/qa_forms_pilot.py`, `tools/check_pilot_entry.py`, `tools/audit_person_components.py`, `tools/verify_f1_20_temporal_rules.py` | **Auxiliares de verificación** | Auditorías puntuales de piloto, componentes, variables, calendario y modelo SEM. |
| Prototipo histórico de custodia | `tools/custodia_piloto.py` | **Legado (piloto en memoria)** | Primer prototipo en memoria anterior a E1; usa `tests/fixtures/custodia_piloto_legacy.sql`. |
| Expediente ético UMA anterior | [herramientas archivadas](../08_archivo_historico/expediente_uma_2026_11/herramientas/) | **Histórico** | Generación y empaquetado del expediente de noviembre; el preparador de PDF retirado es recuperable desde Git. No reutilizar como expediente vigente. |
| Bibliografía y SEM en R | `scripts/sem_dyadic_hm.R`, `tools/run_sem_synthetic.py`, `tools/extend_f1_10_sem_bibliography.py` y scripts bibliográficos vigentes | **Auxiliares metodológicos / experimentales** | Prototipos SEM/R; los verificadores y generadores anteriores se han archivado en [herramientas SEM/PLS](../08_archivo_historico/exploracion_sem_pls/herramientas/) y [dataset legado](../08_archivo_historico/dataset_legado/herramientas/). |

### 2.4. F4 sobre contrato H/M `v0.2-hm`

| Archivo | Clasificación | Función |
| --- | --- | --- |
| `src/tfg/data/synthetic_hm.py` | F4, generador ficticio vigente | Generación de conjuntos coherentes con el contrato, reproducibles por semilla y componentes. |
| `src/tfg/compatibility/f4_hm.py` | F4, motor experimental vigente | Comparación de Dummy, Ridge, RF, GB, XGBoost y PLS exploratorio, ablaciones, bootstrap y validación por componentes. |
| `src/tfg/compatibility/cli_f4.py` | F4, CLI experimental vigente | Ejecuta y guarda artefactos de F4 sobre sintéticos y paquetes de prueba. |

**Integración con custodia (`02-01-2027`, cerrada en `TEST`/`PREPRODUCCION`):** `cargar_paquete_hm` (`f4_hm.py`) y `cli_f4.py` (`--config-custodia`) exigen verificación *fail-closed* de `control/sello` mediante `flujo_test.vigente_test` frente al diario HMAC para cualquier paquete de custodia (`TEST`/`PREPRODUCCION` o con `control/sello`), rechazando paquetes sin sesión/configuración, alterados, suplantados o invalidados tras una retirada, y permitiendo sin custodia únicamente paquetes sintéticos puros (`SINTETICO_F4` / `PREPARADA_SINTETICA_F4`). Cubierto por 13 pruebas en `tests/test_f4_hm.py`. La habilitación de `PRODUCCION` sigue bloqueada y depende de autorizaciones institucionales y ratificación metodológica.

---

## 3. Configuraciones y plantillas (`configs/`)

| Archivo | Clasificación | Función |
| --- | --- | --- |
| `custodia_piloto.sql` | **Definitivo (E1)** | Esquema SQLite `STRICT` + vistas + triggers inmutables de la base principal (`user_version=1`). |
| `entornos_forms_registry.json` | **Definitivo (P3-A)** | Registro maestro de qué `form_id` puede usarse en `TEST`, `PREPRODUCCION` o `PRODUCCION` (bloqueado). |
| `manifiesto_form_a_test_api_v2_v1_2.json` | **Definitivo (`TEST` v1.2)** | Manifiesto congelado vigente del Formulario A v1.2 en entorno `TEST`. |
| `pend01_form_a_test_estructura_esperada.json` | **Vigente (v1.2)** | Estructura esperada para validar la revisión `PEND-01`/`PEND-05` con `verificar_revision_form_a.py`. |
| `custodia_gestor_test.template.json` | **Vigente (plantilla)** | Plantilla JSON limpia para configurar `TEST` (sin claves ni datos). |
| `custodia_gestor_preproduccion.template.json` | **Vigente (plantilla)** | Plantilla JSON limpia para configurar `PREPRODUCCION`. |
| `custodia_gestor_produccion.template.json` | **Vigente (plantilla bloqueada)** | Plantilla de referencia de `PRODUCCION`; el código mantiene el entorno bloqueado. |
| `politica_conservacion_p3c.template.json` | **Vigente (plantilla)** | Plantilla parametrizable de plazos de conservación (no fija plazos legales sin aprobación DPD). |
| `requisitos_institucionales_p3a.template.json` | **Vigente (plantilla)** | Plantilla de lista de requisitos institucionales para `preflight --requisitos`. |
| `relationship_hm_v02.schema.json` | **Definitivo (`v0.2-hm`)** | JSON Schema Draft 2020-12 de los 180 campos planos por relación. |
| `manifiesto_form_a_test_api_v2.json` | **Histórico (`TEST` v1.1)** | Manifiesto congelado anterior a la edición TIPI/salida v1.2. Se conserva por trazabilidad. |
| `forms_test_registry.json` | **Histórico (P2)** | Registro inicial de pruebas P2 antes del registro unificado `entornos_forms_registry.json`. |
| `baseline.json`, `feature_registry.json`, `relationship.schema.json` | **Legado (`v0.1`)** | Configuraciones exclusivas del prototipo sintético `v0.1`. |

---

## 4. Batería de pruebas automatizadas (`tests/`)

Corte P4: **314 casos** en **21 archivos** (más 15 subpruebas con `unittest.subTest`). Estado de referencia F4 en `7c6e76c`: **323 casos y 15 subpruebas** verificados en Linux con datos ficticios. El parche RSK-01 no forma parte de esta revisión.

| Bloque | Archivos de prueba | Casos (`def test_`) | Qué valida |
| --- | --- | ---: | --- |
| Custodia E1 y piloto legado | `test_custodia_store.py`, `test_custodia_piloto.py` | 29 | SQLite `STRICT`, HMAC, diario externo, triggers, copias E1, restauración, roles H/M y `Q14`. |
| Recepción E2 y flujo E3 | `test_recepcion_forms.py`, `test_flujo_hm.py` | 49 | Paginación, cuarentena de ediciones/reenvíos, 49 columnas, `M05_025`/`M01`, splits sin fugas y vigencia. |
| Gestor P1 y operativa Google P2 | `test_custodia_gestor.py`, `test_formulario_a_spec.py`, `test_forms_manifest.py`, `test_google_forms_client.py`, `test_p2_06_p2_07_operativa_google.py`, `test_pend_consolidacion.py` | 45 | Menú/CLI, especificación v1.2, manifiesto congelado, cliente OAuth simulado, sync/export y revisión v1.2. |
| Seguridad, copias, retiradas y preflight P3 | `test_p3a_entornos_seguridad.py`, `test_p3b_copias_completas.py`, `test_p3c_retiradas_ciclo_vida.py`, `test_p3d_preflight.py` | 46 | Aislamiento `TEST`/`PREPROD`/`PROD`, `.tfgbkp`/`.tfgkey`/`.tfgprot`/testigo, bloqueo sin diario, 6 destinos, verificación Google y `preflight`. |
| Contrato `v0.2-hm`, piloto y SEM | `test_contract_hm.py`, `test_pilot_entry.py`, `test_qa_forms_pilot.py`, `test_satisfaccion_global.py`, `test_sem.py` | 32 | Escalas TIPI/ECR-12/RAS-7, calendario civil, derivados T0, linaje anti-fugas, `M00`–`M10` y SEM ordinal. |
| Aislamiento legado `v0.1` | `test_cli_isolation.py`, `test_pipeline.py` | 17 | Aislamiento de `--output` y pipeline sintético `v0.1`. |
| F4 sintético H/M | `test_f4_hm.py` | 9 | Generación sintética, preprocesamiento por train, particiones, modelos, ablaciones y CLI. No acredita vigencia criptográfica de un paquete custodia. |

*(Nota: la diferencia entre 218 funciones `def test_` y 314 casos recolectados corresponde a las parametrizaciones de `pytest.mark.parametrize`.)*

---

## 5. Qué debe permanecer fuera de GitHub (comprobación de `.gitignore`)

La revisión de [.gitignore](../../.gitignore) (endurecido en el commit `7f702ce`, P4-A) confirma que **ya quedan excluidos**:

- **Bases de datos y exportaciones:** `*.sqlite*`, `*.db`, `*.csv`, `*.parquet`, `*.jsonl`, `*.tsv`, `*.sav`, `*.dta`, `*.feather`, `resumen.json`, `linaje.json`, `ajuste_*.json`, `control/sello`.
- **Claves, credenciales y copias:** `*.key`, `*.key.*`, `*.hmac`, `*.mac`, `*.pem`, `*.tfgbkp*`, `*.tfgkey*`, `*.tfgprot*`, `*credentials*.json`, `*credenciales*.json`, `*client_secret*.json`, `*token*.json`, `*oauth*.json`, `*testigo*.json`, `registro_copias_p3b.json`, `.claves/`, `copias_seguridad/`.
- **Lotes, respuestas y configuraciones operativas privadas:** `lote*.json`, `*respuestas*.json`, `*responses*.json`, `*participantes*.json`, `*invitaciones*.json`, `*consentimientos*.json`, `estructura_test_forms_get.json`, `config_custodia*.json`, `config_gestor*.json`, `google_sync_tmp_*`, `TFG_CUSTODIA_TEST*/`.
- **Documentación binaria y carpetas locales externas:** `MANUAL/` (bibliografía PDF, borradores éticos con firmas/DNI, scripts auxiliares externos y archivos de trabajo), `Entregables/` (anteproyecto firmado), `output/`, `outputs/`, `tmp/`, `*.pdf`, `*.xlsx`, `*.docx`, `*.zip`, `*.patch`.
- **Datos administrativos locales del expediente UMA:** `UMA_CONFIRMED_INPUTS_2026-11-24.json` y `UMA_FORM_VALUES_2026-11-24.json`.
- **Auxiliares externos fuera del repositorio Git:** el asistente operativo usado en el ensayo `P4-D`, las instancias locales de ensayo `TEST`/`PREPRODUCCION` en volumen cifrado independiente y los respaldos/scripts previos guardados fuera del repositorio **no forman parte de Git** ni deben incorporarse con datos o rutas personales.

---

## 6. Contradicciones y desfases detectados (registrados sin borrar historial)

| Desfase detectado | Dónde aparecía | Situación real verificada en código (`cccc75e`) | Cómo se resuelve en R1 |
| --- | --- | --- | --- |
| **46 vs. 49 columnas en `X`** | `FLUJO_HM_TEST.md`, `GESTOR_CUSTODIA_TEST_GUIA_USUARIO.md`, `CUSTODIA_CODIGOS.md`, `DATASET.md`, `ARCHITECTURE.md` | `matriz_hm.py` exporta **49 columnas** (`46` base + `3` indicadores de `DISC-02`/`DISC-03`) e imputa también `dif_abs_apego_*` cuando falta el bloque completo S08. | Documentado con tabla completa en R1.3 y sincronizado en `DATASET.md` y `ARCHITECTURE.md`. |
| **«Sin conexión a Google Forms API» y «solo TEST»** | `GESTOR_CUSTODIA_TEST_ARQUITECTURA.md`, `DATASET.md`, `ARCHITECTURE.md` | Desde P2 y P3-A existe cliente OAuth de lectura para `TEST` (verificado en P2.08 y P4) y entorno `PREPRODUCCION` (sin OAuth real acreditado todavía). `PRODUCCION` sigue bloqueada. | Reflejado en R1.2, R1.4 y sincronizado en `DATASET.md` y `ARCHITECTURE.md`. |
| **Número de pruebas desfasado (`107` / `214`)** | `INVENTORY.md` (107), `ARCHITECTURE.md` (214) | La batería actual recolecta **314 pruebas** (+ 15 subpruebas). | Actualizado en R1.4, `INVENTORY.md` y `ARCHITECTURE.md`. |
| **Guías E1–E3 escritas como instalación por `.patch`** | `CUSTODIA_PERSISTENTE.md`, `RECEPCION_FORMS_TEST.md`, `FLUJO_HM_TEST.md` | Todo el código ya está integrado en Git; los `.patch` son historial de entrega. | Se conservan con aviso de vigencia en cabecera apuntando a R1.2 y R1.3. |
| **Corte de `docs/README.md` y `ROADMAP.md` en 28/29-12** | `docs/README.md`, `ROADMAP.md` | Ya se cerró P4 (`30-12-2026`) y se consolidaron `DEC-074`–`077`. | Sincronizado en R1.6. |
| **Pendientes y reservas repartidos en 4 documentos** | `P4_ACTA_ACEPTACION_TECNICA.md` §5, `P3_D_MANUAL_Y_PREPARACION.md`, `PEND_CONSOLIDACION_20261229.md`, `EIPD_AND_RISK_ASSESSMENT.md` | Mismos riesgos y `PEND-01`–`07` repetidos con distinto detalle. | Unificados en una sola tabla maestra en R1.5, enlazando `05_etica_y_privacidad/`. |

## Actualización: decisiones de depuración selectiva

- API reservada, prototipo v0.1, configuraciones legadas, manifiesto TEST v1.1 y esquemas JSON de piloto necesarios se conservan en su ubicación original.
- Herramientas archivadas: `check_construct_nodes.cjs`, `prepare_item_selection_context.py`, `build_design_tables.py`, `document_sem_hm_columns.py`, `verify_f1_18_identification.py`, `check_sem_hm_prototype.R`, `build_uma_ethics_annexes.py`, `package_uma_ethics.py`. Los originales permanecen íntegros, con rutas históricas, fuera de herramientas activas.
- Bibliografía octubre: `REMAINING_REVIEW_2026-10-22.md` y `GUIDED_REVIEW.md` en [archivo bibliográfico](../08_archivo_historico/bibliografia_2026_10/). El segundo se conserva por falta de prueba de equivalencia íntegra con las notas actuales.
- Resumen sintético v0.1: [archivo de ITERATION_001](../08_archivo_historico/cortes_anteriores/synthetic_summary.md). Los resúmenes regenerados se ignoran, no se sobrescribe la evidencia archivada.
- Retirados del árbol actual: `tools/audit_variable_pair_features.py`, `tools/prepare_uma_ethics_pdfs.py`, `R1_PLAN_DOCUMENTAL.md` y la carpeta archivada `ventana_30d_sustituida/`. La última versión de todos permanece en [el árbol Git previo](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/tree/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1). Las decisiones vigentes DEC-067 y las pruebas temporales se conservan.
- Se preservan el acta P4, los archivos de custodia y sus pruebas, las autorizaciones pendientes y la producción bloqueada. Esta depuración solo afecta archivos versionados seleccionados, no OneDrive, `TFGMANUAL` ni el almacenamiento operativo.
