# Especificación versionada del Formulario A · Compatibilidad relacional (`P2.01`)

| Campo | Valor |
| --- | --- |
| **Identificador de especificación** | `FORM-A-P2.01-v1.2` *(resueltas `DISC-01`–`DISC-07`; revisión PEND-01/03/04/05 pendiente de ratificación y comprobación API/UI)* |
| **Estado** | **Candidata cerrada para integración `TEST` en P2 · Recepción real pausada (`0` participantes reales)** |
| **Fecha de corte** | `29-12-2026` |
| **Contrato de datos asociado** | `v0.2-hm` (`0.2.0-hm-draft`, `configs/relationship_hm_v02.schema.json`) |
| **Fuentes vinculantes** | [PILOT_CSV_20261229.json](esquemas_piloto/PILOT_CSV_20261229.json) (revisión de diseño; snapshot original del 19-12 preservado) · [PILOT_S09_S11_20261216.json](esquemas_piloto/PILOT_S09_S11_20261216.json) · [PILOT_S12_S14_20261217.json](esquemas_piloto/PILOT_S12_S14_20261217.json) · [PILOT_S16_20261218.json](esquemas_piloto/PILOT_S16_20261218.json) · [FORMULARIO_A_SPEC_V1.json](esquemas_piloto/FORMULARIO_A_SPEC_V1.json) |
| **Decisiones incorporadas** | `DEC-032`, `DEC-033`, `DEC-034`, `DEC-036`, `DEC-037`, `DEC-039`, `DEC-044`, `DEC-045`, `DEC-047`, `DEC-049`, `DEC-054`, `DEC-056`–`DEC-064`, `DEC-066`–`DEC-077` |
| **Ámbito del bloque P2** | **Exclusivamente Formulario A (calidad relacional tabular).** El ensayo visual del Formulario B (`DEC-069`) queda fuera de este bloque y tendrá integración propia. |

> [!IMPORTANT]
> **Separación estricta entre infraestructura auténtica de Google y recogida con personas reales (P2):** esta especificación fija el contrato único entre Google Forms A, la metodología del TFG y el código Python (`src/tfg/`) para conectar el **gestor de custodia `TEST`** con un **Google Form real en modo de pruebas (`TEST-*`)** usando únicamente **participantes y respuestas ficticias**. **No autoriza la apertura del formulario original UMA ni la recogida de datos de personas reales**, que siguen bloqueadas por las ratificaciones pendientes de la [Sección 8](#8-decisiones-pendientes-de-ratificación-tutor-ceuma-y-dpd).

---

## 1. Resumen ejecutivo y alcance del circuito P2

El circuito objetivo de P2 une los componentes ya verificados en P1 (`E1` + `E2` + `E3`) con un Google Forms auténtico mediante Google Forms API:

```text
Gestor de custodia (TEST)
   ↓ Emisión de invitaciones individuales XXXX-XXXX-XXXX (roles H/M)
Google Forms A (copia real de pruebas P2, prefijo TEST-*)
   ↓ Respuestas de participantes ficticios (móvil y ordenador)
Google Forms API (forms.get + forms.responses.list paginado)
   ↓ Descarga autenticada, verificación de manifiesto y validación fail-closed
Custodia persistente E1 + Recepción incremental E2 (SQLite + diario + informes separados)
   ↓ Vinculación H/M, doble consentimiento, Q14, elegibilidad temporal 3m/12m
Procesamiento E3 (flujo_test.py + matriz_hm.py)
   ↓
X.csv (49 columnas T0), y.csv (M05_025 provisional), M01.csv y particiones person-disjoint
```

### Métricas estructurales verificadas del Formulario A (`FORM-A-P2.01-v1.0`)

| Magnitud | Valor exacto | Verificación en código |
| --- | ---: | --- |
| Pantallas (secciones de Google Forms) | **27** (`S00`–`S19` sin `S18`, más `CONSULTA` y `SALIDA`) | `PILOT_QA_20261219.md` |
| Preguntas únicas en Forms | **80** (`A01`–`A80`) | `len(spec.titles) - 1 == 80` (`forms_api.py`) |
| Columnas en contrato CSV / API | **81** (`fecha_respuesta` + `A01`–`A80`) | `PILOT_CSV_20261229.json` |
| Opciones totales cerradas | **409** | `tests/test_formulario_a_spec.py` |
| Obligatorias siempre (control / salto) | **14** (`A01`–`A10`, `A17`, `A58`, `A72`, `A80`) | Navegación y `forms_consent.py` / `forms_hm.py` |
| Obligatorias condicionales (rama activa) | **3** (`A11`, `A12` en finalizadas; `A59` mín. 1 si `A58 = Sí`) | `forms_hm.py` |
| Opcionales sustantivas (T0 / T1) | **63** (`A13`–`A16`, `A18`–`A57`, `A60`–`A71`, `A73`–`A79`) | Blanco → `None` sin imputar |
| Campos `t0_persona` brutos / puntuaciones T0 | **69** brutos + **7** medias (`big_five_*`, `apego_*`) | `contract_hm.HM_PERSON_FIELDS` (76) |
| Ítems `t1_persona` (RAS-7) | **7** brutos (`1..5`) + `satisfaccion_ras` + `ras_valid` | `scoring.RAS7_ITEMS` |
| Proyección E3 hacia modelos (`X.csv`) | **29** derivados relacionales T0 → **49** columnas *(+3 indicadores explícitos `DISC-02`/`03`)* | `matriz_hm.BASE` / `X_COLUMNAS` |

### Configuración obligatoria de Google Forms (copia P2 y futuro despliegue autorizado)

| Ajuste en Google Forms | Valor obligatorio | Motivo técnico / privacidad |
| --- | --- | --- |
| Recopilar direcciones de correo electrónico | **Desactivado** | `DEC-059`: sin correo electrónico en Forms; vinculación solo por código de invitación en custodia. |
| Permitir modificar respuestas tras enviar | **Desactivado** | `RECEPCION_FORMS_TEST.md`: cualquier edición (`createTime != lastSubmittedTime`) pasa a cuarentena `EDICION`. |
| Limitar a 1 respuesta (inicio de sesión Google) | **Desactivado** | Una misma persona puede participar en más de una relación histórica (`DEC-034`, `DEC-059`). |
| Ver gráfico de resumen y respuestas de texto | **Desactivado** | Confidencialidad interpersonal (`DEC-006`/`ETHICS.md`). |
| Mostrar enlace para enviar otra respuesta | **Desactivado** | Evita reenvíos accidentales con el mismo código (`REENVIO`). |
| Orden de preguntas aleatorio | **Desactivado** | TIPI-SPA v2, Spanish ECR-12 (orden 2023) y RAS-7 conservan su orden validado y las ramas dependen de la secuencia. |
| Autoguardado para todos los encuestados | **Desactivado** | Evita dependencia de cuenta Google y persistencia no deseada en dispositivos compartidos. |
| Zona horaria del manifiesto (`timezone`) | **`Europe/Madrid`** (o `Atlantic/Canary` si se separa) | `forms_api.py` exige `Europe/Madrid`, `Atlantic/Canary` o `UTC`. En España usar `Europe/Madrid` (verificado `ZoneInfo` en `.venv`). |
| Prefijos obligatorios en P2 (`entorno=TEST`) | `form_id`: `TEST-*` · `notice_version`: `TEST-*` | Bloqueo de seguridad en `forms_api.py` y `custodia/config.py` hasta despliegue autorizado `F2.07`. |

---

## 2. Arquitectura de pantallas, navegación condicional y motivos de exclusión

### 2.1. Mapa de las 27 pantallas (`S00`–`S19` sin `S18`)

| Pantalla | Código | Bloque | Preguntas | Regla de continuación |
| ---: | --- | --- | --- | --- |
| 1 | `S00`–`S01a` | Entrada y consentimiento | `A01` | `Sí` → 2 · `No` → 25 (`SALIDA`) |
| 2 | `S01b` | Consentimiento expreso | `A02` | Marcada obligatoria → 3 |
| 3 | `S02a` | Cribado edad actual | `A03` | `Sí` → 4 · `No` → 25 (`SALIDA`) |
| 4 | `S02b` | Cribado edad al inicio | `A04` | `Sí` → 5 · `No` → 25 (`SALIDA`) |
| 5 | `S02c` | Cribado territorio (España) | `A05` | `Sí` → 6 · `No` → 25 (`SALIDA`) |
| 6 | `S03a` | Confirmación de referencia | `A06` | Primera respuesta + código → 7 · Reenvío/duda → 26 (`CONSULTA`) |
| 7 | `S03b`–`S04a` | Código, inicio y mínimo 3m | `A07`, `A08`, `A09` | `A09 = Sí` → 8 · `No` → 25 (`SALIDA`) · `Duda/NR` → 26 (`CONSULTA`) |
| 8 | `S04b` | Estado actual | `A10` | `Vigente` → 10 · `Finalizada` → 9 · `Duda` → 26 (`CONSULTA`) |
| 9 | `S04-F` | Ruptura y máximo 12m | `A11`, `A12` | `A12 = Sí` → 10 · `No` → 25 (`SALIDA`) · `Duda/NR` → 26 (`CONSULTA`) |
| 10 | `S05` | Instrucción retrospectiva T0 | *(sin preguntas)* | Continuar → 11 |
| 11 | `S06a` | Contexto T0 y distancia | `A13`–`A17` | `A17` empleo (3 opciones) → 12 · Resto (7 opciones) → 13 |
| 12 | `S06b` | Sector profesional (cond.) | `A18` | Continuar → 13 |
| 13 | `S07` | Personalidad T0 (TIPI-SPA v2) | `A19`–`A28` | Continuar → 14 |
| 14 | `S08` | Apego previo (Spanish ECR-12) | `A29`–`A40` | Continuar → 15 |
| 15 | `S09` | Proyecto vital T0 | `A41`–`A43` | Continuar → 16 |
| 16 | `S10` | Cercanía y disponibilidad T0 | `A44`–`A49` | Continuar → 17 |
| 17 | `S11` | Valores personales T0 (8) | `A50`–`A57` | Continuar → 18 |
| 18 | `S12a` | Filtro de intereses T0 | `A58` | `Sí` → 19 · `Ninguno` / `No recuerdo` / `Prefiero no responder` → 20 |
| 19 | `S12b` | Selección de intereses (cond.) | `A59` | Mín. 1 casilla → 20 |
| 20 | `S13` | Hábitos y conflicto T0 | `A60`–`A63` | Continuar → 21 |
| 21 | `S14` | Preferencias sobre pareja T0 | `A64`–`A71` | Continuar → 22 |
| 22 | `S15` | Transición T1 (relación completa) | `A72` | `Sí` → 23 · `Duda` → 26 (`CONSULTA`) · `No recuerdo`/`Prefiero no` → 24 |
| 23 | `S16` | Satisfacción global (RAS-7) | `A73`–`A79` | Continuar → 24 |
| 24 | `S17` | Declaración individual | `A80` | `Sí individual` → 27 · `No individual` / `Duda` → 26 (`CONSULTA`) |
| 25 | `SALIDA` | Negativa o no elegible | *(sin preguntas)* | Cerrar; si pulsa Siguiente, volver a la pantalla 1 sin enviar |
| 26 | `CONSULTA` | Dudas, corrección o no individual | *(sin preguntas)* | Cerrar y consultar al equipo; si pulsa Siguiente, volver a la pantalla 1 sin enviar |
| 27 | `S19` | Gracias por participar | *(sin preguntas)* | Único botón **Enviar** previsto (`S18` omitida por `DEC-068`) |

### 2.2. Diagrama de navegación condicional

```mermaid
flowchart TD
    P1["P1 · S00-S01a: A01 Participación"]
    P2["P2 · S01b: A02 Casilla consentimiento"]
    P35["P3-P5 · S02: A03 18+ ahora / A04 18+ inicio / A05 España"]
    P6["P6 · S03a: A06 Referencia y primera respuesta"]
    P7["P7 · S03b-S04a: A07 Código, A08 Inicio, A09 >=3 meses"]
    P8["P8 · S04b: A10 Estado actual"]
    P9["P9 · S04-F: A11 Ruptura, A12 <=12 meses"]
    P10["P10 · S05: Instrucción T0 anterior al inicio"]
    P11["P11 · S06a: A13-A17 Contexto + Distancia + Situación laboral"]
    P12["P12 · S06b: A18 Sector profesional"]
    P1317["P13-P17 · S07-S11: TIPI, ECR-12, Proyecto, Cercanía, Valores"]
    P18["P18 · S12a: A58 Filtro intereses"]
    P19["P19 · S12b: A59 13 intereses (mín. 1)"]
    P2021["P20-P21 · S13-S14: Hábitos, Conflicto, Preferencias"]
    P22["P22 · S15: A72 Valoración relación completa (T1)"]
    P23["P23 · S16: A73-A79 RAS-7 (1-5)"]
    P24["P24 · S17: A80 Declaración individual"]
    P25["P25 · SALIDA (cerrar sin enviar)"]
    P26["P26 · CONSULTA (cerrar sin enviar)"]
    P27["P27 · S19: Gracias por participar / Enviar"]

    P1 -- "Sí" --> P2
    P1 -- "No" --> P25
    P2 --> P35
    P35 -- "Todo Sí" --> P6
    P35 -- "Algún No" --> P25
    P6 -- "Sí, primera vez" --> P7
    P6 -- "Reenvío / Duda" --> P26
    P7 -- "A09 = Sí" --> P8
    P7 -- "A09 = No" --> P25
    P7 -- "A09 = Duda / NR" --> P26
    P8 -- "Seguimos juntos" --> P10
    P8 -- "Ha terminado" --> P9
    P8 -- "Duda" --> P26
    P9 -- "A12 = Sí" --> P10
    P9 -- "A12 = No" --> P25
    P9 -- "A12 = Duda / NR" --> P26
    P10 --> P11
    P11 -- "A17 empleo (3 opc.)" --> P12
    P11 -- "A17 resto (7 opc.)" --> P1317
    P12 --> P1317
    P1317 --> P18
    P18 -- "Sí, indicar cuáles" --> P19
    P18 -- "Ninguno / No recuerdo / Omitir" --> P2021
    P19 --> P2021
    P2021 --> P22
    P22 -- "Sí, valorar en conjunto" --> P23
    P22 -- "No recuerdo / Prefiero no" --> P24
    P22 -- "Duda" --> P26
    P23 --> P24
    P24 -- "Sí, individual" --> P27
    P24 -- "No / Duda" --> P26
    P25 -- "Siguiente, sin enviar" --> P1
    P26 -- "Siguiente, sin enviar" --> P1
```

### 2.3. Motivos de exclusión, cuarentena y revisión (Forms ↔ `recepcion.py` ↔ `flujo_test.py`)

| Origen / situación | Comportamiento en Google Forms | Estado en E2 (`recepcion.py`) | Estado en E3 (`flujo_test.py`) |
| --- | --- | --- | --- |
| `A01 = No, prefiero salir` | Dirige a P25 (`SALIDA`); se debe cerrar sin enviar. Si un envío negativo llega por otra vía, se rechaza. | `NEGATIVA` (0 informes, 0 altas consentimiento, sin buscar código). | Excluido (no llega a informes). |
| Falta `A01` o `A02`, texto alterado o versión distinta | Impedido por obligatoriedad si el formulario está bien configurado; atrapado por `forms_consent.py`. | `SIN_EVIDENCIA` + incidencia `CONSENTIMIENTO`. | Excluido. |
| Edición posterior (`createTime != lastSubmittedTime`) o cambio de contenido con mismo `responseId` | Desactivado en configuración; si ocurre, detectado por `forms_api.py`. | `EDICION` (cuarentena en `forms_cuarentena`, bloquea código y episodio). | Excluido (`SIN_DOS_INFORMES_AUTORIZADOS` / cuarentena). |
| Mismo código de invitación usado con dos `responseId` distintos | Aviso en `A06`; si ocurre, detectado por `recepcion.py`. | `REENVIO` + incidencia `REENVIO`. | Excluido / revisión. |
| Código mal formado, desconocido, revocado o emitido después del envío | Regex en `A07`; verificación HMAC en custodia. | `CODIGO_INVALIDO` + incidencia (sin registrar código en texto claro). | Excluido. |
| Incumple `A03`, `A04`, `A05`, `A09`, `A12` o falla calendario (`2024-02-31`, `NR`, `<3m`, `>12m`) | Saltos a P26/P25; si se envía o hay fecha imposible/ambigua, `forms_hm.py` y `temporal.py` rechazan. | `REVISION` + incidencia `REVISION`. | Excluido. |
| Respuestas residuales tras retroceder (`fin_declarado` en vigente, `sector_profesional` sin empleo, `intereses` sin `A58=Sí`, `ras7_*` sin `A72=Sí`) | Posible si el participante retrocede en Forms. | `REVISION` (`forms_hm.py` rechaza *fail-closed*). | Excluido. |
| `preferencia_edad_min > preferencia_edad_max` o edad `< 18` o `> 120` | Forms no valida entre `A64` y `A65`; `forms_hm.py` y `contract_hm.py` rechazan. | `REVISION`. | Excluido. |
| `A80` ≠ `Sí, he respondido de forma individual` | Dirige a P26 (`CONSULTA`); si envía, `forms_hm.py` rechaza. | `REVISION`. | Excluido. |
| Par repetido entre episodios (`Q14`, `DEC-033`) | Detectado en custodia al crear/evaluar episodios. | Episodio en `REVISION_Q14`. | Excluido (`REVISION_Q14`); no afecta a otras parejas de la persona. |
| Retirada de consentimiento (`E1`) | Solicitud a `a.vera.3@uma.es`. | Episodio `RETIRADA`. | Excluido e invalida `vigente_test()`. |
| Falta el otro miembro del episodio o falta en el barrido completo | Un solo envío recibido. | Episodio incompleto (`VINCULACION`). | `SIN_DOS_INFORMES_AUTORIZADOS` / `AUSENTE_EN_BARRIDO`. |
| Desacuerdo bilateral H/M de estado, fechas no solapadas o `distancia_declarada` distinta (`A16`) | Detectado al contrastar ambos informes. | Incidencia `TEMPORAL` o `REVISION` (`advertencia-hm`). | `REVISION_CONCORDANCIA`. |
| `A72` = `No la recuerdo` / `Prefiero no valorar`, o `< 7/7` ítems RAS en `A73`–`A79` | Válido en Forms (se guarda el informe, sin imputar). | `ACEPTADA` (contado en `sin_recuerdo` / `omisiones`). | `SIN_RECUERDO`, `OMISION_T1` o `RAS_INCOMPLETA` (sirve de puente en componentes conexas si está autorizado, pero no entra en `y.csv`). |
| Falta algún dato T0 necesario para las 46 columnas de `X` (excepto `jaccard_intereses`) | Permitido en Forms al ser opcionales. | `ACEPTADA`. | `REVISION_T0` (regla conservadora de E3; ver [Sección 7](#7-auditoría-de-discrepancias-y-tensiones-forms--metodología--python)). |

> [!WARNING]
> **PEND-05 · DEC-077 (edición manual comunicada, no verificada):** P25 SALIDA y P26 CONSULTA regresan a P1 si se continúa; P27 Gracias por participar es la única sección con envío previsto. Volver a P1 no garantiza limpiar las respuestas del navegador. La ruta A80 afirmativa debe saltar directamente a P27. Comprobar todos los saltos y el cierre sin envío en interfaz; `forms.get` no acredita el salto por defecto al finalizar una sección. E2 mantiene el rechazo de envíos improcedentes y la supresión remota sigue pendiente de protocolo autorizado. 

---

## 3. Criterios de inclusión, consentimiento y circuito de códigos

1. **Criterios de inclusión vigentes (`DEC-039`, `DEC-044`, `DEC-045`, `DEC-072`):**
   - **Edad:** 18 años o más al responder (`A03`) y 18 años o más al iniciar la relación (`A04`). Sin techo científico de edad (cota técnica `120` en `contract_hm.py`).
   - **Territorio:** participación desde España (`A05`).
   - **Población y roles (`DEC-072`):** **parejas heterosexuales** con roles binarios distinguibles **`H` = hombre** y **`M` = mujer**, asignados explícitamente en custodia (`role_hm`) y nunca inferidos por orden de envío. **PEND-03 / DEC-075:** el investigador eligió Opción A: explicitar el criterio en la invitación y `S00`–`S02`, mantener 80 preguntas, sin A05b. Falta confirmar los textos y ratificación tutor/DPD.
   - **Duración y recencia (`DEC-039`, `DEC-067`):** mínimo **3 meses de calendario** (hasta la respuesta propia si sigue vigente; hasta la ruptura si terminó) y, si terminó, máximo **12 meses de calendario** desde la ruptura hasta la respuesta propia de cada miembro.
   - **Unicidad por par (`Q14`, `DEC-033`):** máximo una observación por par no ordenado `{person_h_id, person_m_id}`.
2. **Consentimiento por capas (`DEC-056`, `DEC-057`, `LAYERED_NOTICE_AND_FORMS_CONSENT.md`):**
   - Capa 1 + Capa 2 antes de pedir códigos ni respuestas.
   - Doble evidencia verificada por `forms_consent.py`: `A01 == "Sí, quiero participar"` (`RADIO` obligatorio) **y** `A02 == "He leído la información del estudio y consiento que la Universidad de Málaga trate mis datos para la investigación tabular descrita."` (`CHECKBOX` obligatorio, sin opción «Otra», descripción exacta `Versión de la información: <notice_version>`).
   - **Versionado de aviso:** en el formulario original pausado figura `TAB-2026-12-13-DRAFT` (bloqueado por defecto en `forms_hm.py`). Para **P2 (`TEST`)** se usará una versión con prefijo `TEST-*` (p. ej. `TEST-FORM-A-V1`). Para **producción** se usará la versión que aprueben CEUMA/DPD/tutor (borrador candidato `TAB-2027-01-V1`, `PEND-04`), resolviendo la armonización entre casilla única (`A02`) y las tres declaraciones de `03A` (incluyendo art. 9.2.a RGPD por `DEC-072` y `A41`).
3. **Circuito de códigos sin correo (`DEC-034`, `DEC-058`, `DEC-059`, `DEC-060`):**
   - **Código personal permanente (`P-...`, 16 símbolos):** se entrega fuera de Google Forms y **nunca** se introduce en `A07`. Sirve para reconocer participaciones sucesivas en custodia sin correo electrónico.
   - **Código individual de invitación por relación (`A07`):** formato `XXXX-XXXX-XXXX` del alfabeto `[A-HJ-NP-Z2-9]` (excluye `0`, `1`, `I`, `O`). Se resuelve en custodia mediante huella HMAC-SHA-256 a `(person_id, relationship_id, role_hm)` y se elimina de todas las tablas analíticas (`Entrada`, `control_respuesta`, `t0_persona`, `t1_persona`, `relaciones`, `derivados_par`, `informes.sqlite`, `X.csv`, `y.csv`).

---

## 4. Separación T0/T1 y satisfacción global RAS-7

- **T0 (`S05`–`S14`, preguntas `A13`–`A71`):** información **retrospectiva anterior al inicio de la relación**, recordada individualmente sin consultar a la pareja (`DEC-032`). Alimenta únicamente `t0_persona` (y `Entrada.distancia_declarada` → `relaciones.distancia_inicial_tramo`), los derivados `T0_DERIVED` y la matriz `X.csv`. Ninguna fecha, estado, duración, control o respuesta T1 entra en `X` (verificado por `hm_derived.assert_hm_t0_contract()` y `control/linaje.json`).
- **T1 (`S15`–`S16`, preguntas `A72`–`A79`):** valoración individual de **toda la relación en su conjunto** (`referente_satisfaccion = "relacion_completa"`, `DEC-067`): desde el inicio hasta hoy si sigue vigente, o desde el inicio hasta la ruptura si terminó. **Se confirma que el intervalo descartado de 30 días (`PROV-005` / `DEC-065`) y la tarjeta común NO se recuperan en ninguna pregunta, instrucción ni módulo Python.**
- **RAS-7 de Moral (2008) adaptada (`DEC-066`, `DEC-067`, `DEC-071`):**
  - 7 ítems (`ras7_01`–`ras7_07`) con la **redacción variada vigente de Google Forms A** (`DEC-071`, presente/pasado, `ras7_03` comparando la relación, `ras7_05` sin «que tenías al empezar»), escala ordinal **1–5** con anclajes específicos por ítem, opcionales, sin invertir ni sumar en Google Forms.
  - **Corrección de ítems inversos:** solo **`ras7_04`** y **`ras7_07`** tienen sentido desfavorable. `scoring.orient_ras7()` y `scoring.score_ras7()` aplican **`6 − x` una sola vez** sobre una copia de análisis, exigiendo **7/7 ítems** (sin imputación).
  - **Cálculo de $Q$ (`DEC-073`, pendiente de ratificación formal `PEND-06`):** `M05_025` principal provisional (`0,75 × media + 0,25 × mín` en escala `0–100`, mediante `target_candidates.compute_primary_q_from_items(..., items_already_oriented=True)` sin doble inversión), `M01` (media aritmética 50/50) como *baseline* y `PLS-SEM` como alternativa exploratoria. En ingesta, `relaciones.q_sem` y `t1_persona.ras_valid` permanecen en `None` (`ratified = False`).

---

## 5. Tabla maestra de correspondencia (`Pregunta – Variable – Tipo – Opciones – Regla`)

> **Convenciones de la tabla:**
> - **Código `A00`:** metadato automático del sistema (`Marca temporal` en CSV / `createTime` y `lastSubmittedTime` en Google Forms API).
> - **Uso en `X` (46 cols):** indica si el dato entra en la matriz `X.csv` de E3 (`matriz_hm.py`) o queda reservado en `t0_persona` / `t1_persona` / control.
> - **Oblig.:** `Sí` = obligatoria siempre · `Cond.` = obligatoria solo si la rama está activa · `No` = opcional (blanco → `None`).

### 5.0. Metadato del sistema (Columna 81 del contrato)

| Cód. | Bloque / Pant. | Origen Forms / CSV | Variable y tabla Python | Rol / Uso `X` | Tipo Forms / Python | Oblig. | Opciones | Regla de validación y ausencia |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `A00` | Sistema | `Marca temporal` (CSV) / `createTime`, `lastSubmittedTime` (API) | `control_respuesta.fecha_respuesta` + `Entrada.dia_local` | `CONTROL` · No en `X` | Metadato RFC 3339 → ISO 8601 UTC ns + `YYYY-MM-DD` local | Autom. | — | `forms_api._sello()` normaliza a UTC con 9 decimales (ns); exige `0 < creada <= enviada <= ahora`. Si `creada != enviada` → cuarentena `EDICION`. `dia_local` se calcula en la zona horaria del manifiesto (`Europe/Madrid` en España). |

### 5.1. Entrada, consentimiento, cribado, código y fechas (`S00`–`S04`, Pantallas 1–9, `A01`–`A12`)

| Cód. | Bloque (P.) | Enunciado literal en Google Forms A | Variable y tabla Python | Rol / Uso `X` | Tipo Forms / Python | Oblig. | Opciones literales → codificación Python | Regla de validación, saltos y exclusión |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `A01` | `S00`–`S01a` (P1) | ¿Quieres participar voluntariamente en este estudio? | `participacion` → `control_respuesta.consentimiento` | `CONTROL` · No en `X` | `RADIO` → `bool` | Sí | `Sí, quiero participar` → `True` · `No, prefiero salir` → `False` | `Sí` → P2; `No` → P25 (`SALIDA`). Junto con `A02` conforma la doble evidencia de `forms_consent.py`. Si `No` enviado → `NEGATIVA` (0 informes, sin resolver código). |
| `A02` | `S01b` (P2) | Consentimiento para el tratamiento de mis datos | `control_respuesta.consentimiento` | `CONTROL` · No en `X` | `CHECKBOX` (sin «Otra») → `bool` | Sí | `He leído la información del estudio y consiento que la Universidad de Málaga trate mis datos para la investigación tabular descrita.` → `True` | Descripción exacta obligatoria: `Versión de la información: <notice_version>`. Validación estricta en `forms_consent._validate_form()`. Continúa a P3. Sin marcar o alterada → `SIN_EVIDENCIA`. *(Ver `PEND-04`.)* |
| `A03` | `S02a` (P3) | ¿Tienes 18 años o más en este momento? | `Entrada.mayor_ahora` | `CONTROL` · No en `X` | `RADIO` → `bool` | Sí | `Sí` → `True` · `No` → `False` | `DEC-044`. `Sí` → P4; `No` → P25 (`SALIDA`). En `forms_hm.py` debe ser `True`. |
| `A04` | `S02b` (P4) | ¿Tenías 18 años o más cuando comenzó esta relación? | `Entrada.mayor_inicio` | `CONTROL` · No en `X` | `RADIO` → `bool` | Sí | `Sí` → `True` · `No` → `False` | `DEC-044`. `Sí` → P5; `No` → P25 (`SALIDA`). En `forms_hm.py` debe ser `True`. |
| `A05` | `S02c` (P5) | ¿Estás respondiendo desde España? | `Entrada.desde_espana` | `CONTROL` · No en `X` | `RADIO` → `bool` | Sí | `Sí` → `True` · `No` → `False` | `DEC-045`. `Sí` → P6; `No` → P25 (`SALIDA`). En `forms_hm.py` debe ser `True`. *(Reflejo de `DEC-072` parejas heterosexuales `H`/`M` en `PEND-03`.)* |
| `A06` | `S03a` (P6) | ¿Tienes tu propio código, sabes a qué etapa de la relación se refiere y es la primera vez que respondes sobre ella? | `Entrada.referencia_confirmada` | `CONTROL` · No en `X` | `RADIO` → `bool` | Sí | `Sí, puedo identificarla y es mi primera respuesta` → `True` · `Ya respondí o quiero corregir mi envío` → consulta · `Me falta el código o tengo dudas sobre la relación o la etapa` → consulta | Solo la 1.ª opción pasa a P7 y es admitida en `forms_hm.py`; las otras dos dirigen a P26 (`CONSULTA`) y si se envían pasan a `REVISION`. |
| `A07` | `S03b`–`S04a` (P7) | Código individual para esta relación (tres grupos de cuatro caracteres, separados por guiones) | Custodia → `(person_id, relationship_id, role_hm)` *(eliminado de salidas)* | `CONTROL` · Prohibido en `X`/tablas | `TEXT` (respuesta corta) → HMAC custodia | Sí | *(texto libre validado por regex)* | Regex Forms y Python: `^[A-HJ-NP-Z2-9]{4}(-[A-HJ-NP-Z2-9]{4}){2}$` (sin `0,1,I,O`). Debe existir abierto en `E1`, `emitida_utc <= creada`, no reutilizado (`REENVIO`). Nunca introducir código personal `P-...`. |
| `A08` | `S03b`–`S04a` (P7) | ¿Cuándo empezó esta relación? Escribe AAAA, AAAA-MM o AAAA-MM-DD. Si no recuerdas el año, escribe NR y elige la opción de duda. | `Entrada.inicio_declarado` + `relaciones.inicio_precision` | `CONTROL` · No en `X` | `TEXT` → `Span` (`day`/`month`/`year`) | Sí | *(texto `AAAA`, `AAAA-MM`, `AAAA-MM-DD` o `NR`)* | Regex Forms: `^(NR\|[12][0-9]{3}(-(0[1-9]\|1[0-2])(-(0[1-9]\|[12][0-9]\|3[01]))?)?)$`. `temporal.py` rechaza fechas imposibles (`2024-02-31`), `NR`, futuras o ambiguas (`REVIEW` → `REVISION`) y exige solapamiento bilateral `spans_overlap(H, M)`. |
| `A09` | `S03b`–`S04a` (P7) | ¿La relación duró al menos tres meses o, si sigue vigente, lleváis ya tres meses o más? | `Entrada.minimo_3m` | `CONTROL` · No en `X` | `RADIO` → `bool` | Sí | `Sí` → `True` · `No` → `False` · `Tengo dudas o he escrito NR` → consulta | `DEC-039`/`DEC-067`. `Sí` → P8; `No` → P25 (`SALIDA`); `Duda/NR` → P26 (`CONSULTA`). `forms_hm.py` exige `True` + comprobación de calendario `>= 3` meses. |
| `A10` | `S04b` (P8) | ¿En qué situación está hoy esa relación? | `control_respuesta.estado_declarado` + `relaciones.ruptura_observada` | `CONTROL` / `T1_VALIDATION` · No en `X` | `RADIO` → `str` | Sí | `Seguimos juntos` → `vigente` (`ruptura=0`) · `La relación ha terminado` → `finalizada` (`ruptura=1`) · `Tengo dudas sobre la situación o la etapa` → consulta | `Seguimos juntos` → P10 (`S05`); `La relación ha terminado` → P9 (`S04-F`); `Duda` → P26 (`CONSULTA`). H y M deben coincidir o `REVISION_CONCORDANCIA`. |
| `A11` | `S04-F` (P9) | ¿Cuándo terminó esta relación? Escribe AAAA, AAAA-MM o AAAA-MM-DD. Si no recuerdas el año, escribe NR y elige la opción de duda. | `Entrada.fin_declarado` + `relaciones.fin_precision` | `CONTROL` · No en `X` | `TEXT` → `Span \| None` | Cond. (Sí si `finalizada`) | *(texto `AAAA`, `AAAA-MM`, `AAAA-MM-DD` o `NR`)* | Misma regex que `A08`. Si `vigente` debe estar vacío (residuo → `REVISION`). Si `finalizada`, `temporal.py` valida calendario, `inicio <= fin`, duración `>= 3m`, recencia `<= 12m` hasta `dia_local` y solapamiento bilateral H/M. |
| `A12` | `S04-F` (P9) | ¿Han pasado doce meses o menos desde la ruptura hasta hoy? | `Entrada.maximo_12m` | `CONTROL` · No en `X` | `RADIO` → `bool \| None` | Cond. (Sí si `finalizada`) | `Sí` → `True` · `No` → `False` · `Tengo dudas o he escrito NR` → consulta | `DEC-039`/`DEC-067`. `Sí` → P10; `No` → P25 (`SALIDA`); `Duda/NR` → P26 (`CONSULTA`). Debe ser `None` si `vigente` y `True` si `finalizada`. |

### 5.2. Contexto previo T0 y distancia (`S05`–`S06`, Pantallas 10–12, `A13`–`A18`)

*(Pantalla 10 · `S05` contiene exclusivamente la instrucción común retrospectiva anterior al inicio de la relación; 0 preguntas.)*

| Cód. | Bloque (P.) | Enunciado literal en Google Forms A | Variable y tabla Python | Rol / Uso `X` | Tipo Forms / Python | Oblig. | Opciones literales → codificación Python | Regla de validación, saltos y ausencia |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `A13` | `S06a` (P11) | ¿Cuántos años cumplidos tenías al empezar la relación? Escribe solo el número o NR si no lo recuerdas. | `t0_persona.edad` | `T0_RAW` · Sí (vía `ajuste_edad`) | `TEXT` → `int (18..120) \| None` | No | *(entero `>= 18`, `NR` o blanco)* | Regex recomendada Forms: `^(NR\|1[89]\|[2-9][0-9]\|1[01][0-9]\|120)$`. `NR` y blanco → `None`. `< 18` o `> 120` → rechazado (`contract_hm.py`). Falta en H o M → `ajuste_edad = None` → `REVISION_T0` en E3. |
| `A14` | `S06a` (P11) | ¿En qué tipo de zona vivías? | `t0_persona.zona` | `T0_RAW` · No en `X` (en `t0_persona`) | `RADIO` → `str \| None` | No | `Rural (campo o pueblo pequeño)` → `rural` · `Urbana (ciudad)` → `urbana` · `Periurbana (zona de transición entre la ciudad y el campo)` → `periurbana` · `No lo recuerdo` → `None` | Categórica sin unidad (se descarta la unidad errónea `km` del Excel histórico). `No lo recuerdo` y blanco → `None`. |
| `A15` | `S06a` (P11) | ¿Cuál era el nivel de estudios más alto que ya habías terminado? | `t0_persona.estudios` | `T0_RAW` · No en `X` (en `t0_persona`) | `RADIO` → `ordered_category \| None` | No | `Sin estudios terminados o con primaria incompleta` → `sin_estudios` · `Educación primaria o equivalente` → `primaria` · `Educación Secundaria Obligatoria (ESO) o equivalente` → `secundaria_obligatoria` · `Bachillerato, FP de grado medio o superior u otros estudios no universitarios posteriores a la ESO` → `superior_no_universitaria` · `Grado universitario, diplomatura, licenciatura o equivalente` → `grado_universitario` · `Posgrado (máster o doctorado)` → `posgrado` · `No lo recuerdo` → `None` | 6 niveles ordenados (`DEC-061`). `No lo recuerdo` y blanco → `None`. |
| `A16` | `S06a` (P11) | ¿Qué distancia aproximada había entre tu vivienda habitual y la de la otra persona? | `Entrada.distancia_declarada` → `relaciones.distancia_inicial_tramo` | `T0_RAW` · Sí (vía `ajuste_distancia`) | `RADIO` → `int (0..4) \| None` | No | `Menos de 5 km (incluye vivir en la misma vivienda)` → `0` · `Desde 5 km hasta menos de 20 km` → `1` · `Desde 20 km hasta menos de 50 km` → `2` · `Desde 50 km hasta menos de 150 km` → `3` · `150 km o más` → `4` · `No lo recuerdo` → `None` | `DEC-061`: tramos ordinales `0..4` (no km literales; código `5` no existe aquí). Solo si `H == M` se consolida `distancia_inicial_tramo`; si discrepan → advertencia `DIFERENCIA_DISTANCIA` y `REVISION_CONCORDANCIA` en E3 sin promediar. |
| `A17` | `S06a` (P11) | ¿Cuál era tu situación laboral? Si estudiabas y trabajabas, elige «Estudiaba y trabajaba». | `t0_persona.situacion_laboral` | `T0_RAW` · No en `X` (en `t0_persona`) | `RADIO` → `str \| None` | Sí (salto) | `Trabajaba por cuenta ajena` → `empleo_cuenta_ajena` *(→ P12)* · `Trabajaba por cuenta propia` → `empleo_cuenta_propia` *(→ P12)* · `Estudiaba sin trabajar` → `estudiante_sin_empleo` *(→ P13)* · `Estudiaba y trabajaba` → `estudiante_con_empleo` *(→ P12)* · `No trabajaba y buscaba empleo` → `desempleo_busqueda` *(→ P13)* · `No trabajaba ni buscaba empleo` → `sin_empleo_sin_busqueda` *(→ P13)* · `Estaba en situación de jubilación` → `jubilacion` *(→ P13)* · `Otra situación` → `otra` *(→ P13)* · `No lo recuerdo` → `None` *(→ P13)* · `Prefiero no responder` → `None` *(→ P13)* | Obligatoria en Forms (`forms_hm.py` rechaza vacío). Solo las 3 opciones de empleo abren P12 (`A18`); las otras 7 saltan a P13 (`S07`). |
| `A18` | `S06b` (P12) | ¿En qué sector trabajabas? | `t0_persona.sector_profesional` | `T0_RAW` · No en `X` (en `t0_persona`) | `RADIO` → `str \| None` | No (cond.) | `Agricultura, ganadería, pesca o explotación forestal` → `primario` · `Industria` → `industria` · `Construcción` → `construccion` · `Comercio, hostelería o turismo` → `comercio_hosteleria_turismo` · `Transporte o logística` → `transporte_logistica` · `Tecnología o telecomunicaciones` → `tecnologia_telecomunicaciones` · `Finanzas o servicios profesionales` → `finanzas_servicios_profesionales` · `Educación o investigación` → `educacion_investigacion` · `Sanidad o servicios sociales` → `sanidad_servicios_sociales` · `Administración pública` → `administracion_publica` · `Arte, cultura u ocio` → `arte_cultura_ocio` · `Otros servicios` → `otros_servicios` · `Otro sector` → `otro` · `No lo recuerdo` → `None` | Solo visible si `A17` es empleo; continúa a P13. Si `A17` no es empleo y queda un valor residual en `A18` → rechazo en `forms_hm.py` y `contract_hm.py` (`REVISION`). |

### 5.3. Escalas psicométricas T0: TIPI-SPA v2 (`S07`, P13, `A19`–`A28`) y Spanish ECR-12 (`S08`, P14, `A29`–`A40`)

**Escala común de acuerdo (7 opciones literales idénticas para las 22 preguntas `A19`–`A40`, `AGREEMENT_MAP` en `forms_hm.py`):**
`1 · Totalmente en desacuerdo` (`1`) · `2 · En desacuerdo` (`2`) · `3 · Algo en desacuerdo` (`3`) · `4 · Ni de acuerdo ni en desacuerdo` (`4`) · `5 · Algo de acuerdo` (`5`) · `6 · De acuerdo` (`6`) · `7 · Totalmente de acuerdo` (`7`). Todas opcionales (`Blanco → None`, nunca `0` ni `4`). Se guardan en bruto `1..7` sin invertir en Forms.

| Cód. | Bloque (P.) | Enunciado literal en Google Forms A | Variable (`t0_persona`) | Dimensión T0 / Uso `X` | Orientación en `scoring.py` | Regla y notas |
| --- | --- | --- | --- | --- | --- | --- |
| `A19` | `S07` (P13) | 1. Extravertido/a, entusiasta. | `tipi_01` | `big_five_e` → `dif_abs_big_five_e` | Directa (`x1`) | TIPI-SPA v2 (Renau et al., 2013), referente T0 anterior al inicio (`DEC-036`/`062`/`071`). Requiere 2/2 ítems del rasgo; sin imputar. |
| `A20` | `S07` (P13) | 2. Colérico/a, discutidor/a. | `tipi_02` | `big_five_a` → `dif_abs_big_five_a` | **Inversa (`8 − x2`)** | Redacción S07 revisada (`DEC-074`), pendiente de ratificación. |
| `A21` | `S07` (P13) | 3. Fiable, autodisciplinado/a. | `tipi_03` | `big_five_c` → `dif_abs_big_five_c` | Directa (`x3`) | `big_five_c = (x3 + (8 − x8)) / 2`. |
| `A22` | `S07` (P13) | 4. Ansioso/a, fácilmente alterable. | `tipi_04` | `big_five_n` → `dif_abs_big_five_n` | Directa hacia `N` (`x4`) | `big_five_n` mide Neuroticismo (`8 − ES`), por lo que `x4` suma directo y `x9` se invierte. |
| `A23` | `S07` (P13) | 5. Abierto/a a nuevas experiencias, polifacético/a. | `tipi_05` | `big_five_o` → `dif_abs_big_five_o` | Directa (`x5`) | Redacción S07 revisada (`DEC-074`), pendiente de ratificación. |
| `A24` | `S07` (P13) | 6. Reservado/a, callado/a. | `tipi_06` | `big_five_e` → `dif_abs_big_five_e` | **Inversa (`8 − x6`)** | `big_five_e = (x1 + (8 − x6)) / 2`. |
| `A25` | `S07` (P13) | 7. Comprensivo/a, amable. | `tipi_07` | `big_five_a` → `dif_abs_big_five_a` | Directa (`x7`) | Redacción revisada `DEC-074`, pendiente de ratificación y comprobación Forms. |
| `A26` | `S07` (P13) | 8. Desorganizado/a, descuidado/a. | `tipi_08` | `big_five_c` → `dif_abs_big_five_c` | **Inversa (`8 − x8`)** | `big_five_c = (x3 + (8 − x8)) / 2`. |
| `A27` | `S07` (P13) | 9. Sereno/a, emocionalmente estable. | `tipi_09` | `big_five_n` → `dif_abs_big_five_n` | **Inversa hacia `N` (`8 − x9`)** | `big_five_n = (x4 + (8 − x9)) / 2 = 8 − ES`. |
| `A28` | `S07` (P13) | 10. Tradicional, poco imaginativo/a. | `tipi_10` | `big_five_o` → `dif_abs_big_five_o` | **Inversa (`8 − x10`)** | `big_five_o = (x5 + (8 − x10)) / 2`. |
| `A29` | `S08` (P14) | 1. Cuando mi pareja comienza a establecer mayor intimidad, me doy cuenta que tiendo a cerrarme. | `ecr12_01` | `apego_evitacion` → `dif_abs_apego_evitacion` | Directa (`x1`) | Spanish ECR-12 (Guzmán-González et al., 2020; orden 2023; pos. 5/36). Referente: parejas anteriores en general (excluye esta relación; omisible si primera relación). *(Tensión `REVISION_T0` en `PEND-02`.)* |
| `A30` | `S08` (P14) | 2. Me preocupa que mi pareja no se interese por mí tanto como yo me intereso por ella. | `ecr12_02` | `apego_ansiedad` → `dif_abs_apego_ansiedad` | Directa (`x2`) | Pos. 6/36. Ansiedad exige 6/6 ítems sin imputar. |
| `A31` | `S08` (P14) | 3. Me preocupa bastante la posibilidad de perder a mi pareja. | `ecr12_03` | `apego_ansiedad` → `dif_abs_apego_ansiedad` | Directa (`x3`) | Pos. 8/36. |
| `A32` | `S08` (P14) | 4. Me siento incómodo/a abriéndome a mi pareja. | `ecr12_04` | `apego_evitacion` → `dif_abs_apego_evitacion` | Directa (`x4`) | Pos. 9/36. Evitación exige 6/6 ítems sin imputar. |
| `A33` | `S08` (P14) | 5. Me pongo nervioso/a cuando mi pareja logra demasiada intimidad emocional conmigo. | `ecr12_05` | `apego_evitacion` → `dif_abs_apego_evitacion` | Directa (`x5`) | Pos. 13/36. |
| `A34` | `S08` (P14) | 6. Intento evitar establecer demasiada intimidad con mi pareja. | `ecr12_06` | `apego_evitacion` → `dif_abs_apego_evitacion` | Directa (`x6`) | Pos. 17/36. |
| `A35` | `S08` (P14) | 7. Necesito que mi pareja me reafirme constantemente que me ama. | `ecr12_07` | `apego_ansiedad` → `dif_abs_apego_ansiedad` | Directa (`x7`) | Pos. 18/36 (corregida errata «me pareja» → «mi pareja» de 2020 según publicación 2023). |
| `A36` | `S08` (P14) | 8. A veces siento que presiono a mi pareja para que muestre más sentimientos, más compromiso hacia nuestra relación. | `ecr12_08` | `apego_ansiedad` → `dif_abs_apego_ansiedad` | Directa (`x8`) | Pos. 20/36. |
| `A37` | `S08` (P14) | 9. Prefiero no tener demasiada intimidad emocional con mi pareja. | `ecr12_09` | `apego_evitacion` → `dif_abs_apego_evitacion` | Directa (`x9`) | Pos. 23/36. |
| `A38` | `S08` (P14) | 10. Si no logro que mi pareja muestre interés por mí, me molesto o me enojo. | `ecr12_10` | `apego_ansiedad` → `dif_abs_apego_ansiedad` | Directa (`x10`) | Pos. 24/36. |
| `A39` | `S08` (P14) | 11. Frecuentemente converso sobre mis problemas y preocupaciones con mi pareja. | `ecr12_11` | `apego_evitacion` → `dif_abs_apego_evitacion` | **Inversa (`8 − x11`)** | Pos. 27/36. Único ítem inverso de Spanish ECR-12 en orden 2023. |
| `A40` | `S08` (P14) | 12. Me siento frustrado/a cuando mi pareja no me hace tanto caso como a mí me gustaría. | `ecr12_12` | `apego_ansiedad` → `dif_abs_apego_ansiedad` | Directa (`x12`) | Pos. 30/36. |

### 5.4. Proyecto vital, cercanía/disponibilidad y valores (`S09`–`S11`, Pantallas 15–17, `A41`–`A57`)

*(Todas las preguntas `A41`–`A57` son `RADIO` opcionales T0; blanco → `None`.)*

| Cód. | Bloque (P.) | Enunciado literal en Google Forms A | Variable (`t0_persona`) | Rol / Uso `X` | Tipo Python | Opciones literales → codificación Python | Regla de validación y ausencia |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `A41` | `S09` (P15) | ¿Qué tipo de relación de pareja querías tener? | `modelo_relacion` | `T0_RAW` · Sí (`coincide_modelo_relacion`) | `str \| None` | `Monogamia (exclusividad afectiva y sexual en la pareja)` → `monogamia` · `Relación abierta (acuerdo para tener relaciones sexuales con otras personas)` → `relacion_abierta` · `Poliamor (posibilidad de tener varias relaciones amorosas con el conocimiento y el acuerdo de todas las personas implicadas)` → `poliamor` · `Otro tipo de relación` → `otro_modelo` · `Aún no lo había decidido` → `no_decidido` | Opcional; potencial categoría especial art. 9 RGPD (`PEND-04`). Si `H` o `M` responde `no_decidido`, `coincide_modelo_relacion = None` → hoy `REVISION_T0` (`PEND-02`). |
| `A42` | `S09` (P15) | ¿Querías tener hijos en el futuro? Si ya tenías hijos, piensa en si querías tener más. | `deseo_hijos` | `T0_RAW` · Sí (`acuerdo_confirmado_hijos` + `indecision_hijos`) | `str \| None` | `Sí` → `si` · `No` → `no` · `Aún no lo había decidido` → `no_decidido` | `DEC-063`: incluye tener más hijos. `no_decidido` activa `indecision_hijos = 1` y `acuerdo_confirmado_hijos = 0`; blanco (`None`) → `REVISION_T0` (nunca equiparar vacío con indecisión). |
| `A43` | `S09` (P15) | En aquel momento, ¿qué pensabas sobre casarte en el futuro? | `actitud_matrimonio` | `T0_RAW` · Sí (`acuerdo_confirmado_matrimonio` + `indecision_matrimonio`) | `str \| None` | `Quería casarme` → `desea_casarse` · `No quería casarme` → `no_desea_casarse` · `Me daba igual casarme o no` → `indiferente` · `Aún no lo había decidido` → `no_decidido` | `no_decidido` activa `indecision_matrimonio = 1` y `acuerdo_confirmado_matrimonio = 0`; `indiferente` es postura definida distinta de `no_decidido` y de blanco (`None`). |
| `A44` | `S10` (P16) | ¿A qué ritmo querías que aumentara el compromiso en una relación de pareja? | `ritmo_relacion` | `T0_RAW` · Sí (`semejanza_ritmo_relacion`) | `ordered_category \| None` | `Despacio` → `lento` · `A un ritmo moderado` → `moderado` · `Rápido` → `rapido` | Ordinal `0, 1, 2`. En pareja: `semejanza_ritmo_relacion = 1 − \|r_H − r_M\| / 2 ∈ {0, 0.5, 1}`. |
| `A45` | `S10` (P16) | ¿Con qué frecuencia te habría gustado comunicarte con tu pareja por mensajes o llamadas? | `contacto_deseado` | `T0_RAW` · No en `X` (en `t0_persona`) | `ordered_category \| None` | `Menos de una vez por semana` → `menos_semanal` · `Una vez por semana` → `semanal` · `Varias veces por semana, sin llegar a diario` → `varias_semana` · `Una vez al día` → `diario` · `Varias veces al día` → `varias_dia` | Deseo en pareja (distinto del hábito con persona cercana de `A48`). |
| `A46` | `S10` (P16) | En una semana normal, ¿cuántos días te habría gustado ver a tu pareja en persona? | `encuentros_deseados` | `T0_RAW` · No en `X` (en `t0_persona`) | `int (0..7) \| None` | `0 días` → `0` · `1 día` → `1` · `2 días` → `2` · `3 días` → `3` · `4 días` → `4` · `5 días` → `5` · `6 días` → `6` · `7 días` → `7` | Unidad días/semana (`0..7`). `0` es un valor válido, nunca confundirlo con `None`. |
| `A47` | `S10` (P16) | ¿Cuánta independencia querías mantener dentro de la pareja para hacer planes por tu cuenta? | `independencia_deseada` | `T0_RAW` · No en `X` (en `t0_persona`) | `int (1..5) \| None` | `1 · Muy poca` → `1` · `2 · Poca` → `2` · `3 · Intermedia` → `3` · `4 · Bastante` → `4` · `5 · Mucha` → `5` | Independencia deseada en pareja (distinta de `valor_independencia` `A51` y `necesidad_autonomia` `A62`). |
| `A48` | `S10` (P16) | Piensa en una persona cercana con la que tenías trato habitual, como una amistad o un familiar. ¿Con qué frecuencia os comunicabais por mensajes o llamadas? | `contacto_habitual` | `T0_RAW` · No en `X` (en `t0_persona`) | `ordered_category \| None` | Mismas 5 opciones que `A45` (`menos_semanal` .. `varias_dia`) | Referente provisional «persona cercana» (`DEC-063`) para permitir respuesta a quienes no tenían pareja previa; revisar en `PEND-07`. |
| `A49` | `S10` (P16) | Con los horarios y responsabilidades que tenías entonces, ¿cuántos días a la semana podías reservar para ver a tu pareja en persona? | `encuentros_disponibles` | `T0_RAW` · No en `X` (en `t0_persona`) | `int (0..7) \| None` | Mismas 8 opciones que `A46` (`0 días` .. `7 días` → `0..7`) | Capacidad objetiva previa; `0` es válido (no ausencia). |
| `A50` | `S11` (P17) | ¿Qué importancia tenía para ti tu familia? | `valor_familia` | `T0_RAW` · Sí (`dif_abs_valor_familia` + `ajuste_valor_familia`) | `int (1..5) \| None` | `1 · Ninguna` → `1` · `2 · Poca` → `2` · `3 · Moderada` → `3` · `4 · Bastante` → `4` · `5 · Mucha` → `5` | Escala 1–5 independiente por valor (sin total agregado). Además se cruza con `A71` en `ajuste_valor_familia`. |
| `A51` | `S11` (P17) | ¿Qué importancia tenía para ti tomar tus propias decisiones de forma independiente? | `valor_independencia` | `T0_RAW` · Sí (`dif_abs_valor_independencia`) | `int (1..5) \| None` | Mismas 5 opciones `1 · Ninguna` .. `5 · Mucha` → `1..5` | Valor personal `1..5` (independiente de los demás). |
| `A52` | `S11` (P17) | ¿Qué importancia tenía para ti vivir aventuras? | `valor_aventura` | `T0_RAW` · Sí (`dif_abs_valor_aventura`) | `int (1..5) \| None` | Mismas 5 opciones `1 · Ninguna` .. `5 · Mucha` → `1..5` | Valor personal `1..5`. |
| `A53` | `S11` (P17) | ¿Qué importancia tenía para ti crecer como persona? | `valor_crecimiento_personal` | `T0_RAW` · Sí (`dif_abs_valor_crecimiento_personal`) | `int (1..5) \| None` | Mismas 5 opciones `1 · Ninguna` .. `5 · Mucha` → `1..5` | Valor personal `1..5`. |
| `A54` | `S11` (P17) | ¿Qué importancia tenía para ti llevar una vida estable? | `valor_estabilidad` | `T0_RAW` · Sí (`dif_abs_valor_estabilidad`) | `int (1..5) \| None` | Mismas 5 opciones `1 · Ninguna` .. `5 · Mucha` → `1..5` | Valor personal `1..5`. |
| `A55` | `S11` (P17) | ¿Qué importancia tenía para ti cuidar tu salud? | `valor_salud` | `T0_RAW` · Sí (`dif_abs_valor_salud`) | `int (1..5) \| None` | Mismas 5 opciones `1 · Ninguna` .. `5 · Mucha` → `1..5` | Valor personal `1..5`. |
| `A56` | `S11` (P17) | ¿Qué importancia tenía para ti tener una buena situación económica? | `valor_situacion_economica` | `T0_RAW` · Sí (`dif_abs_valor_situacion_economica`) | `int (1..5) \| None` | Mismas 5 opciones `1 · Ninguna` .. `5 · Mucha` → `1..5` | Valor personal `1..5`. |
| `A57` | `S11` (P17) | ¿Qué importancia tenía para ti mantener una vida social activa? | `valor_vida_social` | `T0_RAW` · Sí (`dif_abs_valor_vida_social`) | `int (1..5) \| None` | Mismas 5 opciones `1 · Ninguna` .. `5 · Mucha` → `1..5` | Valor personal `1..5`. |

### 5.5. Intereses, hábitos/conflicto y preferencias sobre la pareja (`S12`–`S14`, Pantallas 18–21, `A58`–`A71`)

| Cód. | Bloque (P.) | Enunciado literal en Google Forms A | Variable y tabla Python | Rol / Uso `X` | Tipo Forms / Python | Oblig. | Opciones literales → codificación Python | Regla de validación, saltos y ausencia |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `A58` | `S12a` (P18) | ¿Te interesaba alguna de las actividades o temas de la lista? | `Entrada.ruta_intereses` | `CONTROL` · Controla `jaccard_intereses` y `ausente_jaccard` | `RADIO` → `str` | Sí (salto) | `Sí, quiero indicar cuáles` → `seleccion` *(→ P19)* · `Ninguno de la lista` → `ceros` *(→ P20)* · `No lo recuerdo` → `sin_recuerdo` *(→ P20)* · `Prefiero no responder` → `omision` *(→ P20)* | `DEC-064`. Separa 13 ceros (`ceros`) de 13 `None` (`sin_recuerdo`/`omision`). Contradicción con `A59` (0 marcas con `seleccion`, o marcas residuales sin `seleccion`) → rechazo en `forms_hm.py` (`REVISION`). |
| `A59` | `S12b` (P19) | ¿Qué actividades o temas te interesaban entonces? Marca todos los que correspondan. | `t0_persona.interes_*` (13 columnas binarias) | `T0_RAW` · Sí (`jaccard_intereses` + `ausente_jaccard`) | `CHECKBOX` → `13 × (0\|1) \| None` | Cond. (mín. 1 si `A58=Sí`) | `Actividades sociales` (`interes_actividades_sociales`), `Cine` (`interes_cine`), `Cultura (teatro o museos)` (`interes_cultura`), `Deporte` (`interes_deporte`), `Gastronomía` (`interes_gastronomia`), `Lectura` (`interes_lectura`), `Música` (`interes_musica`), `Naturaleza` (`interes_naturaleza`), `Ocio nocturno` (`interes_ocio_nocturno`), `Tecnología` (`interes_tecnologia`), `Viajes` (`interes_viajes`), `Videojuegos` (`interes_videojuegos`), `Mascotas` (`interes_mascotas`) | **13 intereses** (incl. `Mascotas`). Marcada = `1`, no marcada = `0` bajo `seleccion`. Si unión vacía (`0/0`) o falta dato → `jaccard_intereses = None` y `ausente_jaccard = 1` (única imputación por mediana en *train* dentro de `matriz_hm.py`). |
| `A60` | `S13` (P20) | Si podías elegir cuándo despertarte y acostarte, ¿qué horario se acercaba más a tu ritmo natural? Las horas son orientativas. | `t0_persona.horario_vital` | `T0_RAW` · Sí (`ajuste_rutina`, `semejanza_rutina`) | `RADIO` → `ordered_category \| None` | No | `Muy matutino · Despertar de 05:00 a 06:30 y acostarse de 21:00 a 22:30` → `matutino_extremo` · `Moderadamente matutino · Despertar de 06:30 a 07:30 y acostarse de 22:30 a 23:30` → `matutino_moderado` · `Intermedio · Despertar de 07:30 a 08:30 y acostarse de 23:00 a 00:30` → `intermedio` · `Moderadamente vespertino · Despertar de 08:30 a 10:00 y acostarse de 00:30 a 02:00` → `vespertino_moderado` · `Muy vespertino · Despertar de 10:00 a 12:00 o más tarde y acostarse de 02:00 a 04:00 o más tarde` → `vespertino_extremo` | 5 niveles ordinales (`0..4`, `DEC-064`). Blanco → `None`. |
| `A61` | `S13` (P20) | ¿Con qué frecuencia salías de noche por ocio, por ejemplo, a bares, discotecas o fiestas? | `t0_persona.frecuencia_ocio_nocturno` | `T0_RAW` · Sí (`ajuste_ocio_nocturno`, `semejanza_ocio_nocturno`) | `RADIO` → `ordered_category \| None` | No | `Nunca` → `nunca` · `Menos de una vez al mes` → `menos_una_vez_mes` · `De una a tres veces al mes` → `una_tres_veces_mes` · `Una vez por semana` → `una_vez_semana` · `Dos o más veces por semana` → `dos_o_mas_veces_semana` | 5 niveles ordinales (`0..4`). Blanco → `None`. |
| `A62` | `S13` (P20) | En tu vida diaria, ¿cuánta necesidad sentías de tomar tus propias decisiones? | `t0_persona.necesidad_autonomia` | `T0_RAW` · No en `X` (en `t0_persona`) | `RADIO` → `int (1..5) \| None` | No | `1 · Muy poca` → `1` · `2 · Poca` → `2` · `3 · Moderada` → `3` · `4 · Bastante` → `4` · `5 · Mucha` → `5` | Autonomía vital diaria (separada de `A47` y `A51`). Blanco → `None`. |
| `A63` | `S13` (P20) | Cuando no estabas de acuerdo con alguien cercano, ¿qué solías hacer primero? Elige la opción más habitual. | `t0_persona.estilo_conflicto` | `T0_RAW` · Sí (`15` indicadores `bl_*`) | `RADIO` → `str \| None` | No | `Hablar para encontrar una solución que cubriera las necesidades de ambas personas` → `colaborador` · `Buscar un punto medio en el que cada persona cediera en algo` → `comprometido` · `Ceder para mantener la armonía, aunque mis preferencias quedaran en segundo plano` → `complaciente` · `Defender mi postura hasta que se aceptara, sin ceder` → `competitivo` · `Aplazar la conversación, cambiar de tema o retirarme para evitar el desacuerdo` → `evitativo` | Nominal sin orden de calidad. En pareja produce `combinacion_estilos_conflicto` simétrica (orden alfabético, 15 categorías `bl_*` invariantes al intercambio H/M). |
| `A64` | `S14` (P21) | ¿Cuál era la edad mínima que habrías aceptado en una pareja? Escribe los años cumplidos, a partir de 18. Si no fijabas un mínimo, deja la casilla en blanco. | `t0_persona.preferencia_edad_min` | `T0_RAW` · Sí (`ajuste_edad`) | `TEXT` → `int (18..120) \| None` | No | *(entero `>= 18` o blanco; NO admite `NR`)* | Regex recomendada Forms: `^(1[89]\|[2-9][0-9]\|1[01][0-9]\|120)$`. Si constan `A64` y `A65`, `forms_hm.py` exige `A64 <= A65`. *(Ver tensión crítica `A64`/`A65` ambos vacíos → `REVISION_T0` en §7 y `PEND-02`.)* |
| `A65` | `S14` (P21) | ¿Cuál era la edad máxima que habrías aceptado en una pareja? Si indicaste un mínimo, escribe una edad igual o mayor. Si no fijabas un máximo, deja la casilla en blanco. | `t0_persona.preferencia_edad_max` | `T0_RAW` · Sí (`ajuste_edad`) | `TEXT` → `int (18..120) \| None` | No | *(entero `>= 18` o blanco; NO admite `NR`)* | Misma regex y validación que `A64`. Si `A64 > A65` → rechazo fail-closed en `forms_hm.py` (no intercambiar). |
| `A66` | `S14` (P21) | ¿Cuál era la distancia máxima que habrías aceptado entre tu vivienda y la de tu pareja al iniciar una relación? Elige el tramo en el que estaba tu límite. | `t0_persona.distancia_maxima_km` | `T0_RAW` · Sí (`ajuste_distancia`) | `RADIO` → `int (0..5) \| None` | No | `Menos de 5 km` → `0` · `Desde 5 km hasta menos de 20 km` → `1` · `Desde 20 km hasta menos de 50 km` → `2` · `Desde 50 km hasta menos de 150 km` → `3` · `150 km o más` → `4` · `No tenía un límite de distancia` → `5` | `DEC-064`. Tramos `0..4` + `5 = sin límite` (produce exceso `0` en `hm_derived.py`). El nombre histórico `*_km` se mantiene en `t0_persona` por compatibilidad contractual, pero representa tramo ordinal `0..5`. |
| `A67` | `S14` (P21) | ¿Qué posturas sobre tener hijos en el futuro habrías aceptado en una pareja? Si esa persona ya tenía hijos, piensa en si quería tener más. Marca todas las que hubieras aceptado. | `t0_persona.preferencia_hijos` | `T0_RAW` · No en `X` (en `t0_persona`) | `CHECKBOX` → `list[str] \| None` | No | `Quería tener hijos` → `si` · `No quería tener hijos` → `no` · `Aún no lo había decidido` → `no_decidido` | Multiselección (`category_set`), sin duplicados ni `;`. Vacía → `None`. Guardada en `t0_persona`; actualmente sin derivado `ajuste_hijos` en `hm_derived.py`/`X`. |
| `A68` | `S14` (P21) | ¿Con qué frecuencia preferías que tu pareja saliera de noche por ocio, por ejemplo, a bares, discotecas o fiestas? | `t0_persona.preferencia_ocio_nocturno_pareja` | `T0_RAW` · Sí (`ajuste_ocio_nocturno`) | `RADIO` → `ordered_category \| None` | No | Mismas 5 opciones que `A61` (`nunca` .. `dos_o_mas_veces_semana`) | Se cruza con `frecuencia_ocio_nocturno` de la otra persona (`hm_derived.py`). |
| `A69` | `S14` (P21) | Al imaginar una vida en pareja, ¿querías convivir con mascotas? | `t0_persona.preferencia_mascotas` | `T0_RAW` · Sí (`ajuste_mascotas`) | `RADIO` → `str \| None` | No | `Quería convivir con mascotas` → `desea_convivir` · `No quería convivir con mascotas` → `no_desea_convivir` · `Me daba igual convivir con mascotas o no` → `indiferente` · `Aún no lo había decidido` → `no_decidido` | Convivencia (distinta de interés `A59`). Si `H==M` o alguno `indiferente` (sin `no_decidido`) → `ajuste_mascotas = 1`. Si alguno `no_decidido` → `None` → hoy `REVISION_T0` (`PEND-02`). |
| `A70` | `S14` (P21) | ¿Qué horario natural preferías que tuviera tu pareja? Elige el que más se acerque a tu preferencia de entonces. Las horas son orientativas. | `t0_persona.preferencia_rutina_pareja` | `T0_RAW` · Sí (`ajuste_rutina`) | `RADIO` → `ordered_category \| None` | No | Mismas 5 opciones que `A60` (`matutino_extremo` .. `vespertino_extremo`) | `DEC-064`. Se cruza con `horario_vital` de la otra persona (`hm_derived.py`). |
| `A71` | `S14` (P21) | ¿Cuánta importancia te parecía aceptable que tu pareja diera a su propia familia? Marca todos los niveles que hubieras aceptado. | `t0_persona.preferencia_valor_familia_pareja` | `T0_RAW` · Sí (`ajuste_valor_familia`) | `CHECKBOX` → `list[int] (1..5) \| None` | No | `1 · Ninguna` → `1` · `2 · Poca` → `2` · `3 · Moderada` → `3` · `4 · Bastante` → `4` · `5 · Mucha` → `5` | Multiselección (`V01`). `hm_derived.evaluate_family_value_fit()` toma la distancia ordinal al nivel aceptado más próximo (coincide 100 % con escalar `V02` si se marca 1 nivel). |

### 5.6. Transición T1, satisfacción global RAS-7 y declaración final (`S15`–`S19`, Pantallas 22–25, `A72`–`A80`)

| Cód. | Bloque (P.) | Enunciado literal en Google Forms A | Variable y tabla Python | Rol / Uso `X` | Tipo Forms / Python | Oblig. | Opciones literales → codificación Python | Regla de validación, saltos e inversión |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `A72` | `S15` (P22) | ¿Puedes valorar esta relación en su conjunto? | `Entrada.ruta_t1` | `CONTROL` / `T1_VALIDATION` · Prohibido en `X` | `RADIO` → `str` | Sí (salto) | `Sí, puedo valorarla en su conjunto` → `valora` *(→ P23)* · `Tengo dudas sobre qué relación debo valorar` → consulta *(→ P26)* · `No la recuerdo lo suficiente para valorarla` → `sin_recuerdo` *(→ P24)* · `Prefiero no valorar la relación` → `omision` *(→ P24)* | Referente global `relacion_completa` (`DEC-067`; sin ventana de 30 días). Si `ruta_t1 != valora` y hay cualquier respuesta residual en `A73`–`A79` → rechazo en `forms_hm.py` y `scoring.py`. |
| `A73` | `S16` (P23) | ¿Qué tanto atiende/atendía tu pareja tus necesidades? | `t1_persona.ras7_01` | `T1_RAW` · Prohibido en `X` (solo T1/$Q$) | `RADIO` → `int (1..5) \| None` | No (cond.) | `1 · Mal` → `1` · `2` → `2` · `3 · Término medio` → `3` · `4` → `4` · `5 · Extremadamente bien` → `5` | RAS-7 Moral (2008) adaptada, redacción principal `DEC-071`. **Directo.** Guardar bruto `1..5`; blanco → `None`. |
| `A74` | `S16` (P23) | En general, ¿cómo de satisfecho/a te sientes/sentías con vuestra relación? | `t1_persona.ras7_02` | `T1_RAW` · Prohibido en `X` | `RADIO` → `int (1..5) \| None` | No (cond.) | `1 · Insatisfecho/a` → `1` · `2` → `2` · `3 · Término medio` → `3` · `4` → `4` · `5 · Muy satisfecho/a` → `5` | **Directo.** Sin imputación; `<7/7` ítems deja `satisfaccion_ras = None`. |
| `A75` | `S16` (P23) | ¿Qué tan buena es/era vuestra relación comparada con las demás? | `t1_persona.ras7_03` | `T1_RAW` · Prohibido en `X` | `RADIO` → `int (1..5) \| None` | No (cond.) | `1 · Mal` → `1` · `2` → `2` · `3 · Término medio` → `3` · `4` → `4` · `5 · Excelente` → `5` | **Directo.** Redacción `DEC-071` (compara la relación). |
| `A76` | `S16` (P23) | ¿Con qué frecuencia deseas/deseabas no haber empezado vuestra relación? | `t1_persona.ras7_04` | `T1_RAW` · Prohibido en `X` | `RADIO` → `int (1..5) \| None` | No (cond.) | `1 · Nunca` → `1` · `2` → `2` · `3 · Con frecuencia` → `3` · `4` → `4` · `5 · Muy frecuentemente` → `5` | **INVERSO (`6 − x` una sola vez en `scoring.py`).** En Forms y `t1_persona` se guarda el bruto `1..5`. |
| `A77` | `S16` (P23) | ¿Hasta qué punto vuestra relación cumple/cumplía tus expectativas? | `t1_persona.ras7_05` | `T1_RAW` · Prohibido en `X` | `RADIO` → `int (1..5) \| None` | No (cond.) | `1 · En absoluto` → `1` · `2` → `2` · `3 · Término medio` → `3` · `4` → `4` · `5 · Totalmente` → `5` | **Directo.** Redacción `DEC-071` (sin «que tenías al empezar»). |
| `A78` | `S16` (P23) | ¿Cuánto amas/amabas a tu pareja? | `t1_persona.ras7_06` | `T1_RAW` · Prohibido en `X` | `RADIO` → `int (1..5) \| None` | No (cond.) | `1 · Muy poco` → `1` · `2` → `2` · `3 · Término medio` → `3` · `4` → `4` · `5 · Mucho` → `5` | **Directo.** |
| `A79` | `S16` (P23) | ¿Cuántos problemas hay/había en vuestra relación? | `t1_persona.ras7_07` | `T1_RAW` · Prohibido en `X` | `RADIO` → `int (1..5) \| None` | No (cond.) | `1 · Muy pocos` → `1` · `2` → `2` · `3 · Lo normal` → `3` · `4` → `4` · `5 · Muchos` → `5` | **INVERSO (`6 − x` una sola vez en `scoring.py`).** En Forms y `t1_persona` se guarda el bruto `1..5`. |
| `A80` | `S17` (P24) | ¿Has respondido personalmente y por separado, sin acordar tus respuestas con tu pareja o expareja? | `control_respuesta.respuesta_propia` | `CONTROL` · No en `X` | `RADIO` → `bool` | Sí | `Sí, he respondido de forma individual` → `True` *(→ P27)* · `No, no he respondido de forma individual` → `False` *(→ P26)* · `Tengo dudas o necesito corregir algo` → consulta *(→ P26)* | `DEC-068`. Solo la 1.ª opción pasa a P27 (`S19`) y es admitida en `forms_hm.py`; las otras dos dirigen a P26 (`CONSULTA`) y si se envían pasan a `REVISION`. |

*(Pantalla 27 · `S19` Gracias por participar sin preguntas incluye agradecimiento, créditos y contacto de retirada; Pantallas 25 `SALIDA` y 26 `CONSULTA` carecen de preguntas y retornan a P1 si se continúa.)*

---

## 6. Reglas transversales: respuestas múltiples, escalas, fechas, «no sé» y ausentes

### 6.1. Respuestas múltiples (casillas `CHECKBOX`)
Solo existen **4 preguntas de tipo `CHECKBOX`** en todo el formulario:
- **`A02` (`consentimiento`):** 1 única casilla obligatoria sin opción «Otra».
- **`A59` (`intereses`):** 13 opciones condicionales a `A58 = Sí` (mínimo 1 marcada; se expande en 13 columnas binarias `0`/`1`).
- **`A67` (`preferencia_hijos`):** 3 opciones, opcional; se conserva como lista única (`list[str] | None`).
- **`A71` (`preferencia_valor_familia_pareja`):** 5 opciones `1..5`, opcional; se conserva como lista única (`list[int] | None`).

**Reglas técnicas unificadas (`forms_api.py` + `forms_hm.py`):**
1. **Prohibición de `;` en etiquetas:** ninguna etiqueta de opción en todo el cuestionario contiene `;` (verificado en `test_formulario_a_spec.py`), porque el CSV y `forms_api._fila()` usan `;` como separador de casillas múltiples tras ordenar alfabéticamente las respuestas (`";".join(sorted(valores))`).
2. **Unicidad e independencia de orden:** el orden en que el participante marca casillas no altera el dato ni la huella HMAC de revisión (`forms_api.py` ordena los valores).
3. **Sin casilla «Ninguno» mezclada con opciones:** en `A59` la exclusividad semántica se resuelve mediante la pantalla previa `A58`.

### 6.2. Escalas psicométricas y ordinales
| Bloque | Rango | Inversiones (solo en análisis, una sola vez) | Fórmula exacta (`scoring.py`) | Regla de incompletos vigente |
| --- | --- | --- | --- | --- |
| `TIPI-SPA v2` (`A19`–`A28`) | `1..7` | `tipi_02`, `tipi_06`, `tipi_08`, `tipi_09` (para `N`), `tipi_10`: `8 − x` | `E=(x1+(8-x6))/2`, `A=((8-x2)+x7)/2`, `C=(x3+(8-x8))/2`, `N=(x4+(8-x9))/2`, `O=(x5+(8-x10))/2` | Falta 1 de 2 ítems → ese rasgo queda `None` (sin imputar). |
| `Spanish ECR-12` (`A29`–`A40`) | `1..7` | Solo `ecr12_11`: `8 − x11` | `Ans=(x2+x3+x7+x8+x10+x12)/6`, `Evi=(x1+x4+x5+x6+x9+(8-x11))/6` | Falta 1 de 6 ítems → esa dimensión queda `None` (sin imputar). |
| Valores (`A50`–`A57`) y `A47`/`A62` | `1..5` | Ninguna | Valores individuales en `t0_persona` (sin suma total) | Blanco → `None`. |
| `RAS-7` (`A73`–`A79`) | `1..5` | Solo `ras7_04`, `ras7_07`: `6 − x` | `satisfaccion_ras = (x1+x2+x3+(6-x4)+x5+x6+(6-x7))/7` | Exige **7/7 ítems**; `<7/7` → `satisfaccion_ras = None` (`RAS_INCOMPLETA`, nunca se imputa T1). |

### 6.3. Fechas y calendario civil (`A08`, `A11`, `A00`)
- **Formatos permitidos:** `AAAA` (`year`), `AAAA-MM` (`month`), `AAAA-MM-DD` (`day`) y `NR` (solo para redirigir a duda/revisión).
- **Evaluación sin puntos medios inventados (`temporal.py`):** toda fecha parcial se representa como intervalo `[lo, hi]`. Los cortes de **3 meses** y **12 meses** se calculan en calendario civil exacto con `add_months()` (ajustando al último día de mes cuando corresponda, p. ej. `31 ene + 3m = 30 abr`) y clasifican en `PASS`, `FAIL` o `REVIEW` si el resultado depende del día concreto dentro del mes/año.
- **Contraste bilateral:** en un par H/M, `inicio_declarado` (y `fin_declarado` si `finalizada`) deben solaparse (`spans_overlap`); nunca se promedian fechas ni se completa el recuerdo de un miembro con el del otro.
- **Desfase temporal:** la diferencia de días entre el envío de H y el de M se conserva como control (`control_respuesta.fecha_respuesta` y `Entrada.dia_local`); en relaciones vigentes, cada miembro debe cumplir el mínimo de 3 meses en su propio `dia_local` y en finalizadas cada miembro debe cumplir el máximo de 12 meses en su propio `dia_local`.

### 6.4. Tabla unificada de «No sé», «No recuerdo», «Indeciso», «Cero válido» y «Ausente»

| Situación / respuesta | Preguntas afectadas | Codificación en Python | Nunca confundir con… |
| --- | --- | --- | --- |
| **Valor cero válido** | `A46`, `A49` (`0 días`), `A58 = Ninguno de la lista` → `A59` (`13` ceros), `A16`/`A66` (`0 = <5 km`) | `0` (`int`) | `None` / ausencia |
| **Sin límite explícito** | `A66` (`No tenía un límite de distancia`) | `5` (`int`, exceso = `0`) | `None` / tramo `4` (`150 km o más`) |
| **Indecisión explícita** | `A41`, `A42`, `A43`, `A69` (`Aún no lo había decidido`), `A67` | `"no_decidido"` (`str`) | `None` (blanco) ni `"indiferente"` |
| **Indiferencia explícita** | `A43` (`Me daba igual casarme o no`), `A69` (`Me daba igual convivir con mascotas o no`) | `"indiferente"` (`str`) | `"no_decidido"` ni `None` |
| **«No lo recuerdo» / `NR`** | `A13` (`NR`), `A14`, `A15`, `A16`, `A17`, `A18`, `A58` (`sin_recuerdo`), `A72` (`sin_recuerdo`), `A08`/`A11` (`NR` → `REVIEW`) | `None` en datos (conservando motivo en `Entrada.ruta_intereses` / `Entrada.ruta_t1` cuando existe filtro) | `0` ni punto medio (`3` o `4`) |
| **«Prefiero no responder»** | `A17`, `A58` (`omision`), `A72` (`omision`) | `None` en datos (motivo en `ruta_intereses` / `ruta_t1`) | `0` ni `no_decidido` |
| **«Tengo dudas…»** | `A06`, `A09`, `A10`, `A12`, `A72`, `A80` | Salto a P26 (`CONSULTA`); si se envía → `REVISION` | `False` ni inclusión automática |
| **Pregunta opcional en blanco** | `A13`–`A16`, `A18`–`A57`, `A60`–`A71`, `A73`–`A79` | `None` | `0`, punto neutro (`4` en 1–7 / `3` en 1–5) ni `no_decidido` |

---

## 7. Auditoría de discrepancias y tensiones (Forms ↔ Metodología ↔ Diccionario ↔ Python)

Esta auditoría contrasta las 80 preguntas del Formulario A con `MANUAL/Dataset/Inventario/Variables_dtype.xlsx`, las decisiones `DEC-032`–`DEC-073` y el código real en `src/tfg/`.

### 7.1. Disconformidades técnicas `DISC-01`–`DISC-07` (RESUELTAS en `v1.1`)

| ID | Elemento | Disconformidad original | Resolución implementada y verificada (`v1.1`) | Estado |
| --- | --- | --- | --- | :---: |
| `DISC-01` | **`A64`/`A65` ambos en blanco («sin límite de edad»)** | Forms indica dejar ambas casillas en blanco si no había límites, pero `evaluate_age_deviation()` devolvía `None` y causaba `REVISION_T0`. | `hm_derived.evaluate_age_deviation()` interpreta ambos límites en blanco (con `partner_age` presente) como **sin restricción de edad → desviación `0` → `ajuste_edad = 1.0`**, análogo a `distancia_maxima_km = 5`. Si falta `partner_age` sigue devolviendo `None`. | **Resuelta** |
| `DISC-02` | **`S08` (`A29`–`A40`) ECR-12 omitible en primera relación** | Forms permite omitir todo el bloque `S08` si era la primera relación, pero `matriz_hm.py` descartaba el episodio con `REVISION_T0`. | `matriz_hm.py` añade el indicador explícito `ausente_apego_bloque` (col. 49) cuando uno o ambos miembros dejan **los 12/12 ítems vacíos** (bloque completo omitido) y aprende las medianas de `dif_abs_apego_ansiedad` y `dif_abs_apego_evitacion` **exclusivamente en *train*** (`ajustar`/`transformar`). Los parciales (1..11 ítems) siguen yendo a `REVISION_T0` (`PEND-02`). | **Resuelta** |
| `DISC-03` | **`A41` (`modelo_relacion`) y `A69` (`preferencia_mascotas`) con `"no_decidido"`** | Responder `Aún no lo había decidido` en `A41` o `A69` producía `REVISION_T0`, a diferencia de hijos y matrimonio. | `matriz_hm.py` añade `indecision_modelo_relacion` (col. 47) e `indecision_mascotas` (col. 48) con exclusión mutua respecto a `coincide_modelo_relacion`/`ajuste_mascotas = 1`. Una omisión (`None`) sigue provocando `REVISION_T0` (nunca se equipara blanco con indecisión). | **Resuelta** |
| `DISC-04` | **Techo de edad (`18..120`) en `A13`, `A64`, `A65`** | La regex de `PILOT_S12_S14` y `forms_hm._parse_age()` admitían hasta `999`, mientras `contract_hm.py` fijaba `high = 120`. | Unificado el rango `18..120` en `forms_hm._parse_age()`, `tools/qa_forms_pilot.py`, `PILOT_S12_S14_20261217.json` (`^(1[89]\|[2-9][0-9]\|1[01][0-9]\|120)$`), `FORMULARIO_A_SPEC_V1.json` y los dos formularios de Google Forms en P2.02. | **Resuelta** |
| `DISC-05` | **Espacios accidentales en campos de texto (`A07`, `A08`, `A11`, `A13`, `A64`, `A65`)** | El autocorrector móvil podía añadir espacios finales y `forms_api._texto()` rechazaba la respuesta como `FORMATO`. | `forms_api._fila()` y `forms_hm.py` aplican `.strip()` controlado **solo a los 6 campos de texto libre** (`CAMPOS_TEXTO_LIBRE`), manteniendo el rechazo de cadenas vacías y de cualquier espacio extraño en etiquetas cerradas `RADIO`/`CHECKBOX`. | **Resuelta** |
| `DISC-06` | **Obligatoriedad en `demo_test.py` vs. Forms real** | `demo_test.py` marcaba las 80 preguntas con `required: True`, frente a 14 obligatorias + 3 condicionales + 63 opcionales en Forms real. | `demo_test._construir_formulario_y_manifiesto()` refleja exactamente las 17 preguntas obligatorias/condicionales (`required: True`) y las 63 opcionales (`required: False`). | **Resuelta** |
| `DISC-07` | **11 campos T0 en `t0_persona` fuera de `X.csv`** | `zona`, `estudios`, `situacion_laboral`, `sector_profesional`, `contacto_*`, `encuentros_*`, `independencia_deseada`, `necesidad_autonomia` y `preferencia_hijos` no entran en la proyección de 29 derivados. | **Cerrada por diseño:** se ingieren y validan en `t0_persona` (69 campos brutos) para descriptivos, auditoría de sesgos (`F5`) y extensiones futuras, preservando limpio el núcleo de 29 derivados → **49 columnas provisionales hasta ratificación del tutor** en `X.csv` (46 base canónicas `0..45` + 3 indicadores P2.01 `46..48`). | **Resuelta (provisional)** |

### 7.2. Discrepancias del diccionario histórico (`Variables_dtype.xlsx`) y de `PILOT_CSV_20261219.json["tablas"]` ya resueltas en `v0.2-hm`

Se mantiene `MANUAL/Dataset/Inventario/Variables_dtype.xlsx` intacto como antecedente histórico; prevalece **`contract_hm.py` (`v0.2-hm`)** sobre las siguientes incoherencias legadas:
1. `zona` con unidad `km` → corregida (categórica sin unidad).
2. `distancia_aproximada_km` (`0..5`, unidad `km`) → sustituida por `Entrada.distancia_declarada` (`0..4`) y `relaciones.distancia_inicial_tramo` (`0..4`), reservando el código `5` exclusivamente a `distancia_maxima_km` (`A66`, `DEC-064`).
3. `jaccard_intereses` con límite `12` en el dominio del Excel → corregido a **13 intereses** (incl. `interes_mascotas`).
4. `person_a_id`/`person_b_id`, `ajuste_ritmo_relación` (con tilde), fórmulas antiguas de ajustes y `par_estilo_conflicto` direccional → sustituidos en `contract_hm.py`/`hm_derived.py` por `person_h_id`/`person_m_id` (`DEC-049`/`DEC-072`), `semejanza_ritmo_relacion`, ajustes preferencia×perfil y `combinacion_estilos_conflicto` simétrica (15 categorías).
5. `PILOT_CSV_20261219.json["tablas"]` (snapshot del 19-12) omitía `ruta_intereses`/`ruta_t1` en `Entrada` y `role_hm` en `control_respuesta`; `forms_hm.py` solo lee de ese JSON `"columnas"` y `"dominios"`, mientras que la estructura de tablas vigente es `contract_hm.TABLE_COLUMNS`.
6. `ras7_*` («PENDIENTE») y `q_sem` (`0,5R_H + 0,5R_M`) en el Excel → actualizados por `DEC-066`, `DEC-067`, `DEC-071` y `DEC-073`.

---

## 8. Decisiones pendientes de ratificación (tutor, CEUMA y DPD)

Las decisiones técnicas del investigador PEND-03/05 están documentadas; ninguna ratificación institucional se da por aprobada. Todos **quedan desacoplados del ensayo técnico `TEST` de P2** (que usa exclusivamente datos ficticios y prefijos `TEST-*`), pero **bloquean la apertura del formulario original UMA y la recogida con personas reales (`F3`)**:

| ID | Decisión pendiente | Responsable | ¿Bloquea P2 (`TEST`)? | ¿Bloquea recogida real (`F3`)? | Impacto en Formulario A y Python |
| --- | --- | --- | :---: | :---: | --- |
| `PEND-01` | Ratificación de `DEC-074` (cinco enunciados TIPI revisados) y `DEC-071` (RAS). Verificación API de la edición manual pendiente. | Tutor | No | Sí | Especificación y código v1.2 preparados; congelar un nuevo manifiesto mediante forms.get y usar custodia TEST dedicada a esa versión. |
| `PEND-02` | Regla definitiva de respuestas incompletas y casos límite (`Q13`): `S08` ECR-12 en primera relación (`DISC-02`), `A64`/`A65` vacíos por «sin límite» (`DISC-01`), `no_decidido` en `A41`/`A69` (`DISC-03`), discrepancia en `A16`, parciales TIPI/ECR/RAS y definición de `ras_valid`. | Tutor | No | Sí | Determina si `matriz_hm.py` mantiene `REVISION_T0` estricto o incorpora indicadores/reglas de imputación en *train*. Nunca imputar T1. |
| `PEND-03` | Reflejo operativo de `DEC-072` (parejas heterosexuales `H`/`M`) en `S02`/invitación y valoración art. 9 RGPD. | Tutor + DPD/CEUMA | No | Sí | **Opción A elegida** (DEC-075): texto en invitación y S00–S02; 80 preguntas. Verificar texto y ratificar antes de producción. |
| `PEND-04` | Aprobación del aviso legal definitivo (`TAB-2026-12-13-DRAFT` → candidato `TAB-2027-01-V1`), armonización `A02` (1 casilla) vs. `03A` (3 autorizaciones), plazos de conservación y garantías de entorno/transferencias. | CEUMA + DPD UMA + Tutor | No | Sí | DEC-076: pospuesto; consentimientos y extracciones de A y B independientes. En TEST mantener aviso y A02; aprobación del consentimiento A sigue siendo requisito real. |
| `PEND-05` | Verificar nueva navegación de P25 (`SALIDA`), P26 (`CONSULTA`) y P27 (`S19`); supresión remota de envíos improcedentes. | Tutor + UMA/DPD | No | Sí | DEC-077: edición manual comunicada, verificar ambos formularios; procedimiento de supresión autorizado pendiente. Mantener rechazo local. |
| `PEND-06` | Ratificación formal de `DEC-073`: `M05_025` como $Q$ principal, `M01` como *baseline* y `PLS-SEM` como alternativa exploratoria. | Tutor | No | Sí | El investigador confirma mantener DEC-073 el 29-12. Mantener `q_sem = None` en ingesta y `ratified = False` hasta ratificación. |
| `PEND-07` | Revisión del referente provisional de `A48` (`contacto_habitual` = persona cercana) y validación en piloto humano (`F2.09`) de comprensión, duración real y fatiga móvil. | Tutor + Piloto autorizado | No | Sí | El investigador confirma mantener A48 sin cambios, descriptiva fuera de X. Ajustar duración de Capa 1/2 (borrador `5–15 min`) y evaluar formato vertical solo tras piloto autorizado. |

---

## 9. Experiencia en ordenador y móvil, y protocolo de prueba de duración

### 9.1. Evidencia técnica disponible a 28-12-2026
- **Vista previa de escritorio y pantalla estrecha (`390 × 844`, `PILOT_QA_20261219.md`):** sin desbordamiento horizontal en las pantallas verificadas; la presentación de TIPI (`S07`) y ECR-12 (`S08`) como preguntas individuales de opción única evita el desplazamiento lateral de las cuadrículas en móvil, pero genera alturas verticales elevadas (**~4.938 px en `S07`** y **~6.089 px en `S08`**).
- **Pendiente por ejecutar en P2.02 (sin datos de personas reales):** todavía **no se ha medido el tiempo real de cumplimentación** ni probado la ergonomía en **teléfono físico** sobre el Google Form real de pruebas (`TEST-*`).

### 9.2. Protocolo reproducible de verificación UX y cronometraje (ejecutar en P2.02 sobre el clon `TEST-*`)

Antes de conectar la descarga masiva de pruebas en P2.03, ejecutar estos **5 recorridos ficticios cronometrados** (con cronómetro por bloques y anotación de incidencias de interfaz), **al menos una pasada completa en ordenador y una pasada completa en móvil físico** (iOS/Android), usando códigos ficticios emitidos por el gestor `TEST`:

| Escenario | Dispositivo | Ruta a verificar | Comprobaciones UX y técnicas obligatorias | Tiempo a registrar |
| --- | --- | --- | --- | --- |
| `UX-01` | Ordenador | **Vigente completa con empleo e intereses:** `A01=Sí` → `A02` → `A03–A05=Sí` → `A06=Sí` → `A07` código TEST → `A08=2024-06` → `A09=Sí` → `A10=Seguimos juntos` → `A17=Estudiaba y trabajaba` → `A18` → TIPI/ECR/S09–S11 completos → `A58=Sí` → `A59` (3 marcas) → S13–S14 (incl. `A66=5`, `A67` múltiple, `A71` múltiple) → `A72=Sí` → RAS-7 7/7 → `A80=Sí` → Enviar. | Verificar claridad de anclajes cambiantes en `S16`, ausencia de salto a `S04-F`, obligatoriedad exacta (poder dejar vacías las 63 opcionales si se desea), teclado y pegado de código `A07`, recepción correcta en Google Forms API. | Total + parciales (`S00–S04`, `S05–S08`, `S09–S14`, `S15–S19`). |
| `UX-02` | Móvil físico | **Finalizada completa con omisiones legítimas:** `A10=La relación ha terminado` → `A11=2026-06-15` → `A12=Sí` → `A13=NR` → `A17=Estudiaba sin trabajar` (salta `A18`) → `S08` ECR-12 en blanco (primera relación) → `A58=Ninguno de la lista` (salta `A59`) → `A64` y `A65` con rango válido → `A72=Sí` → RAS-7 7/7 → `A80=Sí` → Enviar. | Medir fatiga de scroll en `S07` (~4.938 px) y `S08` (~6.089 px), legibilidad de los horarios en `A60`/`A70`, aparición de teclado numérico/estándar en `A13`/`A64`/`A65`, ausencia de espacios finales por autocorrector, deselección limpia de opciones. | Total + parciales por bloque + valoración de fatiga móvil. |
| `UX-03` | Móvil físico | **Retroceso y cambio de rama:** entrar en `A17=empleo` → marcar `A18` → volver atrás y cambiar `A17=Estudiaba sin trabajar`; entrar en `A58=Sí` → marcar `A59` → volver atrás y cambiar `A58=No lo recuerdo`; entrar en `A72=Sí` → marcar `A73` → volver atrás y cambiar `A72=Prefiero no valorar`. | Comprobar si Google Forms conserva respuestas residuales ocultas al enviar y verificar que `forms_hm.py` / `recepcion.py` las detecta y envía a `REVISION` (*fail-closed*). | N/A (prueba funcional). |
| `UX-04` | Ordenador o móvil | **Rutas de `CONSULTA` (P26) y `SALIDA` (P25):** probar `A01=No`, `A03=No`, `A06=duda`, `A09=duda/NR`, `A10=duda`, `A72=duda`, `A80=No`. | Verificar que ambas rutas solo ofrecen continuar a P1, que cerrar no genera respuesta y que A80 afirmativo llega directamente a P27. Probar rechazo de negativa con fixture local, no forzar un envío remoto. | N/A (prueba funcional). |
| `UX-05` | Ordenador | **Errores de entrada típicos:** código `A07` con `0`/`O`/`I`, fecha `2024-02-31`, edad `17` y `125`, `A64=36` y `A65=21`. | Verificar qué rechaza la regex nativa de Google Forms (`A07`, `17`, `125`) y qué atrapa Python (`2024-02-31`, `36 > 21`) enviando a `REVISION`. | N/A (prueba funcional). |

**Criterio de cierre de P2.01 → paso a P2.02:** con la especificación `FORM-A-P2.01-v1.0` y su contraparte estructurada [FORMULARIO_A_SPEC_V1.json](esquemas_piloto/FORMULARIO_A_SPEC_V1.json) verificadas por `pytest` (`tests/test_formulario_a_spec.py`), queda cerrado el contenido y contrato del Formulario A para crear la copia real de pruebas (`TEST-*`) y obtener su manifiesto de IDs reales en P2.02.
