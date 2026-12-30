# Diseño del formulario del Estudio A (Google Forms)

**Corte vigente: 28-12-2026 (`DEC-054`–`DEC-073`).** **Recepción pausada (`0` participantes reales).** El formulario está construido y verificado técnicamente con pareja ficticia en [PILOT_QA_20261219.md](PILOT_QA_20261219.md), y su **redacción variada vigente es la principal (`DEC-071`)**, pero **no está autorizado para abrir recogida** hasta cerrar los hallazgos de apertura y el trámite ético UMA ([ETHICS.md](../../05_etica_y_privacidad/ETHICS.md)).

- [Original UMA (pausado)](https://docs.google.com/forms/d/1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0/edit) · **[Especificación versionada P2.01 (`FORM-A-P2.01-v1.1`)](../../04_formulario_y_custodia/FORMULARIO_A_ESPECIFICACION_V1.md)** · **[Checklist dos formularios P2.02](../../04_formulario_y_custodia/P2_02_FORMULARIOS_SEPARADOS_CHECKLIST.md)** · **[Manifiesto congelado P2.03](../../04_formulario_y_custodia/P2_03_MANIFIESTO_CONGELADO.md)** · **[Acceso OAuth y cliente API P2.04/P2.05](../../04_formulario_y_custodia/P2_04_P2_05_GOOGLE_FORMS_API_TEST.md)** · [Especificación estructurada JSON](../../04_formulario_y_custodia/esquemas_piloto/FORMULARIO_A_SPEC_V1.json) · [Mapa detallado de secciones](GOOGLE_FORM_PILOT_STRUCTURE.md) · [Esquema CSV de 81 columnas](../../04_formulario_y_custodia/esquemas_piloto/PILOT_CSV_20261219.json)

---

## 1. Arquitectura operativa vigente (sustituye el borrador v0.1 de sesión compartida)

- **Un formulario individual común por envío (`DEC-054`, `DEC-058`):** cada miembro de la pareja responde **a solas y por separado**, sin compartir pantalla ni dispositivo en la misma sesión y sin ver nunca las respuestas ni la satisfacción del otro.
- **Vinculación privada sin correo (`DEC-059`, `DEC-060`):** cada persona conserva un código personal permanente (fuera de Forms) para futuras participaciones y recibe un **código de invitación individual por relación** (`XXXX-XXXX-XXXX`) que introduce en `S03`. La correspondencia con `(person_id, relationship_id, role_hm)` reside exclusivamente en custodia separada ([CUSTODIA_CODIGOS.md](CUSTODIA_CODIGOS.md)).
- **Estructura completa verificada (`19-12-2026`):** **27 pantallas**, **80 preguntas únicas** y **409 opciones** (`S00`–`S19`, omitiendo `S18` por `DEC-068`). Desactivadas la recogida de correos, edición posterior, resumen público, otro envío, orden aleatorio y autoguardado.

## 2. Bloques y contenido del cuestionario

| Bloque | Pantallas / Contenido | Campos analíticos |
| --- | --- | --- |
| `S00`–`S01` | Bienvenida, información por capas (`DEC-056`, `DEC-057`), decisión voluntaria y casilla obligatoria de consentimiento (la negativa dirige a Salida). | Control (`consentimiento`, versión) |
| `S02` | Cribado de elegibilidad (`DEC-044`/`DEC-045`/`DEC-072`): 18+ años ahora, 18+ al inicio y respuesta desde España. **Pendiente antes de abrir:** explicitar en `S02`/invitación el criterio de parejas heterosexuales (`H`/`M`). | Control (`mayor_ahora`, `mayor_inicio`, `desde_espana`) |
| `S03` | Comprobación de referencia y código individual de invitación para esa relación (`DEC-058`/`DEC-059`). | Control (`referencia_confirmada`; `codigo` retirado tras custodia) |
| `S04` | Estado actual (`vigente`/`finalizada`), fechas declaradas por separado (`AAAA`, `AAAA-MM` o `AAAA-MM-DD`), mínimo de 3 meses y máximo de 12 meses desde ruptura si finalizada (`DEC-039`). | Control temporal |
| `S05`–`S06` | Instrucción común de recuerdo T0 anterior al inicio + 5 variables de contexto (`edad`, `zona`, `estudios`, `situacion_laboral`, `sector_profesional` condicional) y `distancia_declarada` en 5 tramos 0–4 (`DEC-061`). | 5 `t0_persona` + distancia |
| `S07` | **TIPI-SPA v2** (Renau et al., 2013): 10 ítems de personalidad en escala 1–7, omisión permitida en blanco (`DEC-036`, `DEC-062`). | 10 `tipi_01`–`10` |
| `S08` | **Spanish ECR-12** (Guzmán-González et al., 2020/2023): 12 ítems de apego referidos en general a relaciones anteriores, escala 1–7, omisible si era la primera relación (`DEC-047`, `DEC-062`). | 12 `ecr12_01`–`12` |
| `S09`–`S11` | Proyecto vital (3), cercanía/contacto/disponibilidad (6) y 8 valores personales 1–5 (`DEC-063`). | 17 `t0_persona` |
| `S12`–`S14` | Filtro + 13 intereses (incl. `mascotas`), 4 hábitos/estilo de conflicto (5 estilos) y 8 preferencias de pareja (incl. tramo `5` = sin límite de distancia y 5 horarios naturales; `DEC-064`). | 25 `t0_persona` |
| `S15`–`S16` | Filtro de recuerdo/omisión y **RAS-7 de Moral (2008) adaptada** sobre la **relación completa** desde el inicio hasta hoy o hasta la ruptura (`DEC-066`, `DEC-067`), escala 1–5, opcionales, sin invertir ni puntuar en Forms. | 7 `ras7_01`–`07` (`t1_persona`) |
| `S17` y `S19` | Declaración individual de respuesta propia sin acuerdo con la pareja (`S17`) y cierre neutro con contacto de retirada (`S19`). `S18` omitida (`DEC-068`). | Control (`respuesta_propia`) |

## 3. Bloqueos obligatorios antes de abrir piloto o recogida

Extraídos del ensayo técnico [PILOT_QA_20261219.md](PILOT_QA_20261219.md) y pendientes de cierre con tutor y UMA:

1. **Aviso legal definitivo y autorización ética:** sustituir `TAB-2026-12-13-DRAFT` por el texto aprobado tras revisar el expediente conjunto A+B (`DEC-069`), la EIPD y el RAT con tutor/CEUMA/DPD (`forms_hm.py` bloquea versiones `DRAFT` por defecto).
2. **Botón «Enviar» en salidas/negativa:** Google Forms mantiene visible «Enviar» en pantallas de consulta y salida; hay que acordar y probar en entorno controlado el procedimiento para envíos improcedentes (incluida negativa inicial).
3. **Regla de incompletos y criterio de inclusión `H`/`M`:** la redacción variada de `RAS-7` y `TIPI-7` en Forms A ya quedó adoptada como principal (`DEC-071`, con revisión opcional de tilde `calido/a` → `cálido/a` en `TIPI-7`). Queda por fijar la regla definitiva de incompletos y explicitar el criterio de parejas heterosexuales (`DEC-072`) en `S02`/invitación y en el expediente ético.
4. **Entorno autorizado y piloto humano (`F2.07` → Piloto → `F2.09`):** desplegar custodia en cuenta autorizada, comprobar fatiga/legibilidad en móvil físico (TIPI y ECR superan los 4.900–6.000 px en 390×844) y medir duración real y pérdidas bilaterales antes de congelar la versión de `F3`.

*Nota histórica:* las entregas parciales de construcción (`S00`–`S14`) y las tablas del borrador `v0.1.1` se conservan archivadas en [08_archivo_historico/entregas_piloto_anteriores/](../entregas_piloto_anteriores) y [08_archivo_historico/dataset_legado/](../dataset_legado).
