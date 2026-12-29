# P2.03 · Manifiesto congelado del Formulario A y verificación estructural

**Corte histórico 28-12-2026 (v1.1):** el manifiesto auténtico previo permanece intacto y ya no es operacional bajo la especificación v1.2. Generar y comprobar el nuevo desde forms.get: [consolidación](PEND_CONSOLIDACION_20261229.md).

| Campo | Valor |
| --- | --- |
| **Bloque** | `P2.03` · Congelación del manifiesto y verificación previa a recepción |
| **Fecha** | `28-12-2026` |
| **Versión de manifiesto** | `2.0` (`src/tfg/data/forms_manifest.py`) |
| **Registro de instancias `TEST`** | [`configs/forms_test_registry.json`](../../configs/forms_test_registry.json) |
| **Especificación de referencia** | [`FORM-A-P2.01-v1.1`](FORMULARIO_A_ESPECIFICACION_V1.md) · [`FORMULARIO_A_SPEC_V1.json`](esquemas_piloto/FORMULARIO_A_SPEC_V1.json) |
| **Integración *fail-closed*** | `src/tfg/data/forms_api.py` · `src/tfg/custodia/recepcion.py` · `src/tfg/custodia/servicios.py` · `src/tfg/custodia/gestor.py` |

---

## 1. Qué resuelve P2.03

Google Forms API devuelve cada respuesta indexada por su **`questionId`** nativo (nunca por posición de columna ni por texto visible). El manifiesto congelado `v2.0` fija el contrato exacto entre una instancia concreta de Google Forms y Python:

- **Identificador verdadero (`form_id`):** conserva el `formId` auténtico asignado por Google sin alterarlo ni inventar prefijos.
- **Autorización explícita en entorno `TEST` (`configs/forms_test_registry.json`):**
  - **Autorizado:** `1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI` (`Formulario A · TEST API`), vinculado a `notice_version = "TEST-FORM-A-V1"` y `timezone = "Europe/Madrid"`.
  - **Bloqueados expresamente en `TEST`:** `1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q` (`Formulario A · candidato definitivo`) y `1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0` (`Original UMA pausado`).
  - **Retrocompatibilidad:** siguen permitidos los IDs simulados `TEST-*` de las pruebas de ingeniería `E2`/`E3`/`P1`.
- **Contenido congelado en el manifiesto `v2.0`:**
  1. `form_id`, `alias_instancia`, `modo_autorizacion`, `entorno = "TEST"`, `perfil = "GIT"`.
  2. `manifest_version = "2.0"`, `contract_version = "0.2.0-hm-draft"`, `spec_version = "FORM-A-P2.01-v1.1"`, `notice_version`, `timezone`.
  3. `decision_question_id`, `consent_question_id`, `question_ids` (`variable -> questionId`) y `question_id_to_variable` (biyección exacta 80 a 80).
  4. `questions`: definición por `questionId` con `variable`, `codigo` (`A01`–`A80`), `section_id`, `title`, `description`, `question_type`, `required`, `shuffle`, `options` (orden exacto e `is_other`) y `scale`.
  5. `sections`: secuencia de secciones (`pageBreakItem`) y lista ordenada de `questionId` por sección.
  6. `conditional_jumps`: mapa explícito de cada salto condicional `(question_id, option_value) -> {go_to_section_id, go_to_action}`.
  7. `normalized_spec_sha256`: huella SHA-256 determinista calculada sobre la representación canónica JSON de todo lo anterior.
  8. `revision`: `{fecha_congelacion, estado, revisado_por, evidencia_revision}`.

---

## 2. Bloqueo automático ante cambios de estructura

Antes de importar cualquier lote, `forms_api._contrato()` valida:
1. Que el `form_id` esté autorizado en `configs/forms_test_registry.json` (y nunca en la lista de bloqueo).
2. Si el manifiesto es `v2.0`, ejecuta `verificar_formulario_contra_manifiesto(form, manifest)`. Cualquier cambio no autorizado detecta y notifica el código exacto de diferencia y **bloquea la recepción (`ErrorCustodia`, 0 envíos, 0 informes)**:
   - `PREGUNTA_ELIMINADA` / `PREGUNTA_ANADIDA`
   - `TITULO_MODIFICADO` / `DESCRIPCION_MODIFICADA`
   - `TIPO_MODIFICADO` / `OBLIGATORIEDAD_MODIFICADA` / `ORDEN_ALEATORIO_MODIFICADO`
   - `OPCIONES_MODIFICADAS` / `ESCALA_MODIFICADA`
   - `SECCION_MODIFICADA` / `SECCIONES_MODIFICADAS` / `SALTO_CONDICIONAL_MODIFICADO`
   - `HUELLA_MANIFIESTO_ALTERADA` / `HUELLA_DISTINTA` / `FORM_ID_NO_AUTORIZADO` / `CONSENTIMIENTO_NO_VALIDO`

---

## 3. Comandos CLI de congelación y verificación

Desde la raíz del repositorio (`D:\TFG`), tanto vía el gestor único como vía módulo directo:

```powershell
# 1. Consultar instancias TEST autorizadas y bloqueadas
.\.venv\Scripts\python.exe -m tfg.custodia.gestor formulario registro --json

# 2. Congelar el manifiesto v2.0 desde la respuesta real de forms.get (P2.04 o API Explorer oficial)
.\.venv\Scripts\python.exe -m tfg.custodia.gestor formulario congelar `
  --form C:\CustodiaTFG_TEST\forms_get_test_api.json `
  --notice-version TEST-FORM-A-V1 `
  --timezone Europe/Madrid `
  --revisado-por "Antonio Vera" `
  --evidencia "Captura oficial forms.get sobre Formulario A · TEST API" `
  --output C:\CustodiaTFG_TEST\manifiesto_form_a_test_api_v2.json `
  --json

# 3. Verificar en cualquier momento un forms.get frente al manifiesto congelado (exit 0 = íntegro, exit 1 = cambio detectado)
.\.venv\Scripts\python.exe -m tfg.custodia.gestor formulario verificar `
  --form C:\CustodiaTFG_TEST\forms_get_test_api.json `
  --manifest C:\CustodiaTFG_TEST\manifiesto_form_a_test_api_v2.json `
  --json
```

*(Equivalente directo sin pasar por el gestor: `python -m tfg.data.forms_manifest [registro|congelar|verificar] ...`.)*

> [!NOTE]
> **Manifiesto real congelado y verificado contra Google Forms API (29-12-2026):**
> - Archivo congelado: [`configs/manifiesto_form_a_test_api_v2.json`](../../configs/manifiesto_form_a_test_api_v2.json)
> - `form_id`: `1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI` (`Formulario A · TEST API`, `notice_version = "TEST-FORM-A-V1"`, `timezone = "Europe/Madrid"`)
> - Cobertura exacta: **80 preguntas** (`questionId` auténticos de Google), **27 secciones**, **12 saltos condicionales**
> - Huella canónica (`normalized_spec_sha256`): `d65f70fc812a9e992b88055e417e3d86a125098fa97c3c4385f3290dfdccf31b`
> - **Hallazgo real capturado y resuelto durante la congelación:** en la primera captura `forms.get`, el validador bloqueó por 1 única discrepancia en `A44` (`ritmo_relacion`, `questionId = 6f8bbb22`), cuyo enunciado en Google Forms usaba tiempo presente/condicional («¿A qué ritmo te gustaría que aumentara la formalización/convivencia...»). Se corrigió en ambas copias (`Formulario A · TEST API` y `Formulario A · candidato definitivo`, manteniéndolo cerrado) al enunciado retrospectivo T0 canónico («¿A qué ritmo querías que aumentara el compromiso en una relación de pareja?»), tras lo cual `gestor google congelar-manifiesto` y `gestor google verificar-formulario` pasaron con **0 diferencias**.
