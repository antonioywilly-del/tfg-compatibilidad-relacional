# P3-C — Retiradas, conservación y ciclo de vida de los datos

> **Corrección P3-C.1:** `RECEPCION_GOOGLE` no admite `VERIFICADO` manual genérico. El comando `retirada google-verificar` hace un barrido OAuth completo de solo lectura y exige el checklist remoto declarado; el comprobante firmado se vincula al evento y conjunto exacto de respuestas. Confirmaciones anteriores sin comprobante quedan pendientes de revisión. Véase [P3-B.2/P3-C.1](P3_B2_C1_CORRECCIONES.md).

> **Estado:** Implementado y verificado sobre `P3-A` + `P3-A.1` + `P3-B` + `P3-B.1` (entornos ficticios `TEST` y `PREPRODUCCION`). Las operaciones destructivas en `PRODUCCION` permanecen **bloqueadas** mientras no consten las autorizaciones institucionales (`CEUMA`, `DPD UMA`, tutor) y las reglas de conservación definitivas.

---

## 1. Integración sin mecanismos paralelos

P3-C amplía directamente el núcleo de protección existente en E1–E3 (`retiradas`, `propagaciones`, `diario.hechos`, `invitaciones`, `incidencias`, `control/elegibilidad.csv` y `vigente_test`) mediante el módulo [`src/tfg/custodia/ciclo_vida.py`](../../src/tfg/custodia/ciclo_vida.py):

- **Identificador único:** toda solicitud usa el mismo `withdrawal_id` de `retiradas` (clave foránea estricta en las tablas inmutables de trazabilidad `gestor_propagacion_p3c` y `gestor_reemplazos_exportacion`).
- **Sincronización con el diario inmutable:** al pasar a `VERIFICADO` un destino con reflejo E1 (`RECEPCION_GOOGLE` -> `RECEPCION`, `ANALISIS`, `EXPORTACIONES`), se sella automáticamente su confirmación en `propagaciones` y `diario.hechos`.
- **Preservación de `main.instancia.revision`:** las escrituras operativas de trazabilidad P3-C se ejecutan en transacciones `BEGIN IMMEDIATE` (`_transaccion(eventos=True)`) sin incrementar `main.instancia.revision`, de modo que registrar o documentar propagaciones **no rompe la restaurabilidad de copias P3-B previas ni invalida una exportación recién regenerada**.

---

## 2. Matriz de destinos y estados de propagación

Una solicitud de retirada permanece en estado **`ABIERTA`** mientras exista **cualquier** destino distinto de `VERIFICADO`; únicamente pasa a **`COMPLETA`** cuando los **6 destinos** han sido verificados con evidencia mínima sanitizada, responsable y comprobación expresa (`verificada_explicitamente=True`).

### 2.1. Estados diferenciados

| Estado | Significado operativo |
| --- | --- |
| `PENDIENTE` | Actuación aún no iniciada en este destino. |
| `BLOQUEADO` | Bloqueo lógico vigente o actuación detenida por error de red, descarga incompleta, falta de revisión de copias remotas o requisito pendiente. |
| `EJECUTADO` | Intervención realizada (p. ej. eliminación remota solicitada o dataset regenerado), pero **aún no verificada de forma independiente**. |
| `VERIFICADO` | Comprobación expresa completada y documentada con responsable, fecha UTC y evidencia mínima sanitizada (sin PII, códigos, claves ni rutas). |

### 2.2. Destinos cubiertos

| Destino P3-C | Reflejo E1 / Diario | Estado inicial | Tipo de tratamiento | Criterio de verificación |
| --- | --- | --- | --- | --- |
| `CUSTODIA` | `CUSTODIA` | `VERIFICADO` | `BLOQUEO_LOGICO` | Retirada sellada en `retiradas` + `diario.hechos`, invitaciones abiertas revocadas (`REVOCAR`) e importaciones futuras bloqueadas. |
| `RECEPCION_GOOGLE` | `RECEPCION` | `PENDIENTE` | `VERIFICACION_REMOTA` | Eliminación/bloqueo remoto ejecutado vía mecanismo separado autorizado, verificado con barrido **completo** de solo lectura y comprobación de **todas las copias remotas** (Forms, Sheets, Drive y papelera). |
| `TEMPORALES` | — | `PENDIENTE` | `ELIMINACION_FISICA` | Lotes temporales locales (`dir_lotes`/`dir_temporales`) revisados y purgados localmente. |
| `ANALISIS` | `ANALISIS` | `PENDIENTE` | `BLOQUEO_LOGICO` | Comprobación de que cuadernos, cachés y futuros artefactos de entrenamiento excluyen el episodio retirado. |
| `EXPORTACIONES` | `EXPORTACIONES` | `PENDIENTE` | `REGENERACION_DATASET` | Exportaciones afectadas detectadas por linaje (`elegibilidad.csv` + `vigente_test`), nueva matriz regenerada sin retirados y reemplazo registrado. |
| `COPIAS` | — | `BLOQUEADO` | `EXPIRACION_COPIA` | Protección garantizada al restaurar mediante el diario inmutable; cierre al verificar inventario y política de expiración de copias cifradas (sin declarar borrado físico irreversible sobre copias históricas). |

---

## 3. Google Forms: localización restringida, solo lectura y verificación remota

1. **Correspondencia cifrada restringida en custodia E1:** dado que `nativa = HMAC(clave, "nativa", form_id, responseId)` es irreversible, P3-C mantiene una tabla `gestor_correspondencia_remota` **exclusivamente dentro de la base de custodia E1** (`main`), con el `responseId` cifrado mediante **AES-256-GCM** con clave derivada dedicada (`clave-correspondencia-google-p3c`) y AAD vinculada a `(nativa_hmac, form_id, envio_id)`.
   - Ningún `responseId` ni código aparece en `informes.sqlite`, en análisis ni en exportaciones.
   - Para envíos anteriores a P3-C sin entrada en la tabla, `localizar_respuestas_remotas_retirada` permite también contraste directo por HMAC sobre un barrido de solo lectura sin invertir ningún hash.
2. **Separación de privilegios:** el cliente ordinario (`google_forms_client.py`) sigue estrictamente en **solo lectura** (`forms.body.readonly`, `forms.responses.readonly`). La eliminación/bloqueo remoto se canaliza a través de un procedimiento o actuador separado con permisos específicos (p. ej. interfaz de administración de Google Forms o Apps Script controlado `Form.deleteResponse(responseId)`), bloqueado en `PRODUCCION` sin autorización institucional.
3. **Reglas de verificación posterior y protección ante errores:**
   - **Fallo de red o error del actuador:** marca `RECEPCION_GOOGLE = BLOQUEADO`, mantiene la solicitud `ABIERTA` y nunca asume borrado.
   - **Descarga incompleta (`descarga_completa != True`):** bloquea la verificación; una descarga parcial nunca prueba eliminación.
   - **Ausencia aislada en sincronización ordinaria:** registra incidencia en `REVISION`, nunca autoriza borrado ni crea retiradas automáticas.
   - **Todas las copias remotas:** exige declaración explícita y documentada de las 4 comprobaciones de `COPIAS_REMOTAS_GOOGLE_CHECKLIST`: `GOOGLE_FORMS_RESPUESTAS`, `GOOGLE_SHEETS_NO_VINCULADA_O_DEPURADA`, `GOOGLE_DRIVE_EXPORTACIONES_O_COPIAS` y `GOOGLE_PAPELERA_Y_VERSIONES_REMOTAS`.

---

## 4. Política parametrizable de conservación y tratamiento local

Plantilla sin secretos ni plazos legales inventados: [`configs/politica_conservacion_p3c.template.json`](../../configs/politica_conservacion_p3c.template.json).

- Todas las categorías pendientes de aprobación institucional tienen `plazo_dias: null` y `estado_aprobacion: "PENDIENTE_APROBACION_PROTOCOLO"` (solo `lotes_temporales_google` recoge la recomendación operativa `0 h` ya fijada en P2.06/P3-A para ensayos ficticios).
- Se distinguen explícitamente tres categorías de tratamiento:
  - **`BLOQUEO_LOGICO`:** custodia E1, diario inmutable e informes E2 verificados (se conservan únicamente los registros mínimos de exclusión necesarios para impedir reactivaciones).
  - **`ELIMINACION_FISICA` (local):** purga con previsualización previa y confirmación explícita de lotes temporales y exportaciones invalidadas. El gestor declara explícitamente `acredita_borrado_irreversible_en_soporte = False` (SSD con *wear-leveling*, instantáneas del SO o copias externas).
  - **`EXPIRACION_COPIA`:** copias completas cifradas `.tfgbkp` y paquetes `.tfgprot`, protegidos ante restauración mediante el diario acreditado hasta su expiración/rotación autorizada.
- **Futuros artefactos de entrenamiento:** `evaluar_artefactos_modelos_afectados` inspecciona `manifiesto_entrenamiento.json` (sin entrenar modelos en P3-C) y marca automáticamente como `INVALIDADO_REENTRENAMIENTO_REQUERIDO` cualquier artefacto vinculado a una exportación invalidada o reemplazada.

---

## 5. Guía operativa (Menú opción 8 y CLI)

### 5.1. Menú interactivo (`Opción 8`)
- `a`–`e`: operaciones clásicas E1 y plan P2.07.
- `f`: verificar solicitante por código personal (`P-...`) o código de invitación (sin pedir PII) y previsualizar impacto completo (sin exponer respuestas íntimas de terceros).
- `g`: registrar solicitud trazable P3-C (invalida invitaciones abiertas, sella E1/diario y abre los 6 destinos).
- `h`: panel P3-C de solicitudes (`ABIERTA` / `COMPLETA`, matriz de los 6 destinos, evidencias).
- `i`: registrar estado/evidencia de propagación por destino (Google requiere el comando especializado `retirada google-verificar`, nunca la confirmación genérica).
- `j`: localizar `responseId` remotos de una retirada (uso restringido a custodia) y consultar checklist de copias remotas.
- `k`: inventario de ciclo de vida, exportaciones afectadas/invalidadas y limpieza local previsualizada con confirmación.

### 5.2. Comandos CLI equivalentes

```powershell
# 1. Verificar solicitante por código personal o invitación (entrada por stdin, nunca argumento CLI)
echo "P-XXXX-XXXX-XXXX-XXXX" | python -m tfg.custodia.gestor retirada verificar-codigo `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" --codigo-stdin --json

# 2. Registrar solicitud de retirada P3-C (global omitiendo --episodio, o de un episodio concreto)
python -m tfg.custodia.gestor retirada registrar-p3c `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" `
  --persona "<person_id>" --episodio "<relationship_id>" --responsable "CUSTODIO_TFG" --confirmar --json

# 3. Consultar panel o estado detallado (ABIERTA / COMPLETA y destinos pendientes)
python -m tfg.custodia.gestor retirada estado `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" --retirada "<withdrawal_id>" --json

# 4. Localizar responseId remotos desde custodia cifrada
python -m tfg.custodia.gestor retirada google-localizar `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" --retirada "<withdrawal_id>" --json

# 5. Detectar exportaciones afectadas por linaje y regenerar dataset limpio
python -m tfg.custodia.gestor retirada exportaciones-afectadas `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" --retirada "<withdrawal_id>" --json

python -m tfg.custodia.gestor retirada regenerar-exportacion `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" `
  --retirada "<withdrawal_id>" --lote "<lote.json>" --responsable "CUSTODIO_TFG" --confirmar --json

# 6. Registrar evidencia y verificar cada destino de propagación
python -m tfg.custodia.gestor retirada propagar `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" `
  --retirada "<withdrawal_id>" --destino EXPORTACIONES --estado VERIFICADO `
  --responsable "CUSTODIO_TFG" --evidencia "Exportacion regenerada vigente y previa reemplazada" --verificada --json

# 7. Inventario y limpieza local controlada (previsualización obligatoria + confirmación)
python -m tfg.custodia.gestor ciclo-vida inventario --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" --json
python -m tfg.custodia.gestor ciclo-vida previsualizar-limpieza --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" --json
python -m tfg.custodia.gestor ciclo-vida ejecutar-limpieza --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" --confirmar --json
```

### 5.3. Rectificaciones
- La arquitectura de custodia mantiene inmutables los envíos aceptados (`forms_no_cambiar`/`forms_no_borrar`): una edición posterior en Google Forms queda automáticamente en cuarentena (`EDICION`) sin sobrescribir datos aceptados.
- Si una persona desea rectificar o retirar un envío ya registrado mientras no exista regla metodológica aprobada de reemplazo, el procedimiento autorizado consiste en registrar la retirada del episodio (invalidando invitaciones y exportaciones previas) y, solo si el protocolo institucional lo autoriza, emitir un nuevo episodio con invitaciones nuevas.

---

## 6. Evidencia del ensayo completo reproducible

El circuito completo con participantes ficticios (incluyendo participante en múltiples relaciones, copia completa P3-B previa a la retirada, restauración desde copia previa, reimportación posterior sin reactivación, regeneración limpia de `X`/`y`/particiones y cierre 6/6 de propagación con comprobación remota simulada por servicio, CLI y Menú 8) está automatizado y verificado en [`tests/test_p3c_retiradas_ciclo_vida.py`](../../tests/test_p3c_retiradas_ciclo_vida.py).
