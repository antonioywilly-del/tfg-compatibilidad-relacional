# P2.02 · Dos formularios separados en Google Forms y lista de comprobación

**Corte histórico 28-12-2026 (v1.1):** los resultados de esta lista no acreditan las modificaciones manuales posteriores del 29-12. Para v1.2, repetir comprobación según [consolidación](PEND_CONSOLIDACION_20261229.md).

| Campo | Valor |
| --- | --- |
| **Bloque** | `P2.02` · Separación de instancias reales en Google Forms (Estudio A) |
| **Fecha de verificación** | `28-12-2026` |
| **Cuenta propietaria** | `a.vera.3@uma.es` (Google Workspace UMA) |
| **Especificación aplicada** | [`FORM-A-P2.01-v1.1`](FORMULARIO_A_ESPECIFICACION_V1.md) (80 preguntas, 27 pantallas, 409 opciones, `DISC-01`–`DISC-07` resueltas) |
| **Participantes reales** | **`0`** (solo `Formulario A · TEST API` queda publicado para ensayos controlados con datos ficticios) |

---

## 1. Inventario de instancias diferenciadas

El formulario original del piloto del 19 de diciembre permanece **intacto y cerrado** como respaldo histórico. A partir de él se han creado **dos copias independientes**:

| Instancia | Form ID (Google Forms) | Estado de publicación y recepción | Uso permitido | Enlaces |
| --- | --- | --- | --- | --- |
| **Formulario A · TEST API** *(copia 1)* | `1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI` | **Publicado · Se aceptan respuestas** (`0` respuestas a cierre de P2.02) | **Solo ensayos técnicos y pruebas API con respuestas 100 % ficticias** (ordenador, móvil y P2.03–P2.05) | [Editor](https://docs.google.com/forms/d/1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI/edit) · [Enlace de respuesta](https://docs.google.com/forms/d/e/1FAIpQLSfKGAkOnVXsyvoUdFND6XfhOAPLDDZKYcs0ZtsdvgMKiFP3AA/viewform?usp=header) |
| **Formulario A · candidato definitivo** *(copia 2)* | `1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q` | **SIN PUBLICAR · CERRADO** (`0` respuestas, sin invitaciones distribuidas) | **Reservado para el estudio real** solo tras cerrar `PEND-01`–`PEND-07`, aprobar CEUMA/DPD y sustituir `TAB-2026-12-13-DRAFT` por la versión autorizada | [Editor](https://docs.google.com/forms/d/1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q/edit) *(sin enlace público activo)* |
| *Original UMA (respaldo histórico)* | `1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0` | **No admite respuestas · Intacto** (`0` respuestas) | Respaldo histórico del piloto del 19-12; no editar ni abrir | [Editor](https://docs.google.com/forms/d/1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0/edit) |

---

## 2. Lista de comprobación de configuración, publicación y permisos

Google Forms separa el **estado de publicación/recepción** (`isPublished` / `isAcceptingResponses`) de los **permisos de acceso** (*Vista de editor* y *Vista de encuestado/a*; referencia oficial: [Publish forms and manage responders](https://developers.google.com/workspace/forms/api/guides/publish-form)). Ambos planos han sido verificados en las dos instancias:

| # | Punto de comprobación | `Formulario A · TEST API` | `Formulario A · candidato definitivo` | Resultado |
| ---: | --- | --- | --- | :---: |
| 1 | **Recopilar direcciones de correo electrónico** | `No recoger` | `No recoger` | OK |
| 2 | **Enviar a los encuestados una copia de su respuesta** | `No` (desactivado) | `No` (desactivado) | OK |
| 3 | **Permitir modificar las respuestas tras enviar** | Desactivado | Desactivado | OK |
| 4 | **Limitar a 1 respuesta (por cuenta Google)** | Desactivado *(la unicidad por episodio la gestiona custodia mediante invitaciones)* | Desactivado | OK |
| 5 | **Ver resumen de resultados (Presentación)** | Desactivado | Desactivado | OK |
| 6 | **Mostrar enlace para enviar otra respuesta (Presentación)** | Desactivado | Desactivado | OK |
| 7 | **Orden de preguntas aleatorio (Presentación)** | Desactivado | Desactivado | OK |
| 8 | **Inhabilitar autoguardado para todos los encuestados** | Activado *(autoguardado desactivado)* | Activado *(autoguardado desactivado)* | OK |
| 9 | **Hoja de cálculo vinculada (Google Sheets)** | Ninguna *(muestra «Vincular con Hojas de cálculo»)* | Ninguna *(muestra «Vincular con Hojas de cálculo»)* | OK |
| 10 | **Recuento inicial de respuestas** | `0` respuestas | `0` respuestas | OK |
| 11 | **Mensaje de confirmación neutro** | Ver §3 *(sin puntuaciones ni compatibilidad; incluye canal de retirada)* | Ver §3 *(idéntico)* | OK |
| 12 | **Permisos de edición (`Vista de editor`)** | **Restringido** — solo `Antonio Vera Berman (a.vera.3@uma.es)` como Propietario | **Restringido** — solo `Antonio Vera Berman (a.vera.3@uma.es)` como Propietario | OK |
| 13 | **Publicación y aceptación de respuestas** | **Publicado** y **Se aceptan respuestas** *(solo para pruebas controladas con datos ficticios)* | **SIN PUBLICAR / CERRADO** *(«Publica el formulario para empezar a aceptar respuestas»)* | OK |
| 14 | **Permisos para responder (`Vista de encuestado/a`)** | `Cualquier persona con el enlace` *(permite pruebas en ordenador y móvil sin exigir sesión Google)* | `Cualquier persona con el enlace` *(inactivo al estar sin publicar; revisar con UMA/DPD antes de abrir en F3)* | OK |
| 15 | **Descripción de `A02` (`Consentimiento`)** | `Versión de la información: TEST-FORM-A-V1` *(prefijo `TEST-` obligatorio para P2)* | `Versión de la información: TAB-2026-12-13-DRAFT` *(provisional; sustituir por versión aprobada tras CEUMA/DPD)* | OK |
| 16 | **Validación regex `DISC-04` en `A13` (`edad`)** | `^(NR\|1[89]\|[2-9][0-9]\|1[01][0-9]\|120)$` | `^(NR\|1[89]\|[2-9][0-9]\|1[01][0-9]\|120)$` | OK |
| 17 | **Validación regex `DISC-04` en `A64` y `A65` (`preferencia_edad_min`/`max`)** | `^(1[89]\|[2-9][0-9]\|1[01][0-9]\|120)$` | `^(1[89]\|[2-9][0-9]\|1[01][0-9]\|120)$` | OK |

---

## 3. Mensaje de confirmación verificado (ambas instancias)

> `Gracias. Se ha registrado tu respuesta. Para consultas o para solicitar la retirada de tus respuestas, escribe a a.vera.3@uma.es sin incluir datos de la otra persona.`

Confirmado: es completamente neutro, no revela puntuaciones, no indica compatibilidad, no ofrece resumen público y facilita el canal de consultas y retirada sin exponer datos de la pareja.

---

## 4. Salvaguardas para P2.03 (integración Google Forms API) y apertura futura

1. **Aislamiento estricto del conector `TEST` en P2.03:**
   - El manifiesto de pruebas conectadas a Google en P2.03 debe apuntar **exclusivamente** al Form ID `1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI` con `notice_version = "TEST-FORM-A-V1"` y `timezone = "Europe/Madrid"`.
   - El conector `TEST` debe rechazar de forma explícita tanto el Form ID del candidato definitivo (`1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q`) como el del original histórico (`1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0`).
   - *Nota técnica para P2.03:* en el lector simulado de E2 (`src/tfg/data/forms_api.py`), `form_id` exigía prefijo literal `TEST-*`. Al conectar con la API auténtica de Google en P2.03, Google asigna IDs opacos (`1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI`), por lo que la guardia de entorno `TEST` deberá validar conjuntamente `entorno == "TEST"`, `notice_version` con prefijo `TEST-` y coincidencia exacta con el `form_id` congelado en el manifiesto `TEST` (más la lista de exclusión del candidato definitivo).
2. **Pruebas UX de móvil y ordenador pendientes sobre `TEST API`:**
   - Con `Formulario A · TEST API` ya publicado, se pueden ejecutar los 5 recorridos ficticios cronometrados `UX-01`–`UX-05` definidos en [FORMULARIO_A_ESPECIFICACION_V1.md §9](FORMULARIO_A_ESPECIFICACION_V1.md#9-experiencia-en-ordenador-y-móvil-y-protocolo-de-prueba-de-duración) (ordenador y móvil físico) una vez emitidos los códigos ficticios desde el gestor `TEST`.
3. **Condición de cierre del candidato definitivo:**
   - `Formulario A · candidato definitivo` (`1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q`) **no debe publicarse ni recibir invitaciones** hasta completar los cierres pendientes `PEND-01`–`PEND-07` (ratificación del tutor, resolución CEUMA/DPD, sustitución de `TAB-2026-12-13-DRAFT` y despliegue en entorno autorizado `F2.07`).
4. **Alineación posterior `A44` (`ritmo_relacion`, 29-12-2026):**
   - Durante la congelación del manifiesto P2.03 sobre la descarga real `forms.get`, el validador detectó que `A44` (`questionId = 6f8bbb22`) conservaba un enunciado en presente/condicional («¿A qué ritmo te gustaría que aumentara la formalización/convivencia...»). Se actualizó en **ambas copias** (`TEST API` y `candidato definitivo`, sin publicar este último) al texto retrospectivo T0 canónico (`¿A qué ritmo querías que aumentara el compromiso en una relación de pareja?`), verificado con 0 diferencias en [`configs/manifiesto_form_a_test_api_v2.json`](../../configs/manifiesto_form_a_test_api_v2.json).
