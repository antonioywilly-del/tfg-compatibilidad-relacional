# P2.04 y P2.05 · Acceso autenticado OAuth y cliente real de Google Forms API (`TEST`)

| Campo | Valor |
| --- | --- |
| **Bloques** | `P2.04` (OAuth de escritorio y diagnóstico) · `P2.05` (Cliente real `google_forms_client.py` y sincronización manual `TEST`) |
| **Fecha** | `28-12-2026` |
| **Módulo principal** | [`src/tfg/data/google_forms_client.py`](../../src/tfg/data/google_forms_client.py) |
| **Registro de instancias `TEST`** | [`configs/forms_test_registry.json`](../../configs/forms_test_registry.json) |
| **Formulario autorizado (`TEST`)** | `1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI` (`Formulario A · TEST API`, `notice_version = "TEST-FORM-A-V1"`) |
| **Permisos OAuth mínimos** | `forms.body.readonly` y `forms.responses.readonly` *(solo lectura; sin Drive ni Gmail)* |

> [!CAUTION]
> **Nunca guardar `client_secret*.json` ni `token_*.json` dentro del repositorio Git ni en OneDrive.** Tanto `google_forms_client.py` como `.gitignore` bloquean su almacenamiento dentro del repositorio o carpetas sincronizadas. Use una carpeta local privada como `C:\CustodiaTFG_TEST\google_oauth\`.

---

## 1. Guía paso a paso en Google Cloud (`P2.04` — acción del usuario)

> [!IMPORTANT]
> **Hallazgo institucional verificado (28-12-2026):** la cuenta estudiantil `a.vera.3@uma.es` tiene **Google Cloud Platform deshabilitado** por política de Google Workspace UMA (`ServiceNotAllowed`). Por ello, para los ensayos **`TEST` con datos 100 % ficticios de P2**, el proyecto de Google Cloud se crea en una **cuenta personal de Google**. Este hallazgo queda registrado para **`F2.07`**: antes de abrir recogida real (`F3`), habrá que confirmar con el tutor/SCI UMA el acceso institucional autorizado. **El `Formulario A · candidato definitivo` (`1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q`) y el original pausado permanecen cerrados y restringidos exclusivamente en `a.vera.3@uma.es`.**

1. **Crear un proyecto dedicado en Google Cloud Console (desde tu cuenta personal):**
   - Entra en [Google Cloud Console](https://console.cloud.google.com/) con tu **cuenta personal de Google**.
   - Crea un proyecto nuevo dedicado exclusivamente a ensayos, p. ej. **`TFG-Forms-TEST`**.
2. **Habilitar la Google Forms API:**
   - Ve a **APIs y servicios → Biblioteca** (*Library*), busca **Google Forms API** y pulsa **Habilitar**.
3. **Configurar la pantalla de consentimiento y audiencia OAuth (Google Auth Platform):**
   - Ve a **Google Auth Platform → Descripción general / Público** (*Branding / Audience*).
   - Tipo de usuario: **Externo** (estado **Testing**).
   - Nombre de la aplicación: `TFG Compatibilidad TEST`; correo de asistencia y desarrollador: tu cuenta personal.
   - En **Usuarios de prueba** (*Test users*), añade **ambas cuentas**:
     1. **`a.vera.3@uma.es`** *(opción preferente: permite autorizar lectura sobre `1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI` sin compartir el formulario con la cuenta personal)*, y
     2. **Tu cuenta personal de Google** *(plan B inmediato solo para `Formulario A · TEST API` si el tenant UMA bloquease apps OAuth externas no verificadas al iniciar sesión con `a.vera.3@uma.es`)*.
   - En **Acceso a datos / Permisos** (*Data Access / Scopes*), añade únicamente estos dos scopes de solo lectura:
     - `https://www.googleapis.com/auth/forms.body.readonly`
     - `https://www.googleapis.com/auth/forms.responses.readonly`
4. **Crear un cliente OAuth para aplicación de escritorio:**
   - Ve a **Clientes** (*Clients*) o **APIs y servicios → Credenciales → Crear credenciales → ID de cliente de OAuth**.
   - Tipo de aplicación: **Aplicación de escritorio** (*Desktop app*), nombre `TFG Gestor TEST Escritorio`.
   - Descarga el archivo JSON y guárdalo en una carpeta local protegida fuera de Git y OneDrive, por ejemplo:
     - `C:\CustodiaTFG_TEST\google_oauth\client_secret_test.json`

> [!TIP]
> **Si al autorizar con `a.vera.3@uma.es` Google Workspace UMA bloquea la app externa:** añade tu cuenta personal como editora **exclusivamente** de `Formulario A · TEST API` (`1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI`, solo datos ficticios) y autoriza `gestor google autorizar` con tu cuenta personal. **Nunca** compartas el `Formulario A · candidato definitivo` ni el original pausado.

---

## 2. Autorización, diagnóstico, congelación y sincronización manual (`P2.04` + `P2.05`)

Todos los comandos usan la biblioteca estándar de Python (OAuth 2.0 loopback `127.0.0.1` + PKCE S256, sin webhooks, sin servidores persistentes y sin imprimir respuestas, códigos ni tokens en la consola).

### Paso A · Autorizar desde el ordenador (y reautorizar cada 7 días si caduca en modo Testing)

```powershell
Set-Location -LiteralPath 'D:\TFG'
.\.venv\Scripts\python.exe -m tfg.custodia.gestor google autorizar `
  --credenciales C:\CustodiaTFG_TEST\google_oauth\client_secret_test.json `
  --token C:\CustodiaTFG_TEST\google_oauth\token_forms_test.json `
  --json
```

Se abrirá el navegador para conceder los **dos permisos de solo lectura de Google Forms** y el token se guardará en `token_forms_test.json`. Si caduca a los 7 días (`invalid_grant`), basta repetir este mismo comando: **no se pierde ningún dato de custodia ni informes previos**.

### Paso B · Diagnóstico de credenciales y prueba real de lectura

```powershell
.\.venv\Scripts\python.exe -m tfg.custodia.gestor google diagnostico `
  --credenciales C:\CustodiaTFG_TEST\google_oauth\client_secret_test.json `
  --token C:\CustodiaTFG_TEST\google_oauth\token_forms_test.json `
  --form-id 1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI `
  --probar-lectura `
  --json
```

### Paso C · Congelar el manifiesto `v2.0` real desde `forms.get` (cierre en vivo de P2.03)

```powershell
.\.venv\Scripts\python.exe -m tfg.custodia.gestor google congelar-manifiesto `
  --credenciales C:\CustodiaTFG_TEST\google_oauth\client_secret_test.json `
  --token C:\CustodiaTFG_TEST\google_oauth\token_forms_test.json `
  --form-id 1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI `
  --notice-version TEST-FORM-A-V1 `
  --timezone Europe/Madrid `
  --revisado-por "Antonio Vera" `
  --evidencia "Captura autenticada forms.get P2.04 sobre Formulario A · TEST API" `
  --guardar-form C:\CustodiaTFG_TEST\google_oauth\forms_get_test_api.json `
  --output C:\CustodiaTFG_TEST\google_oauth\manifiesto_form_a_test_api_v2.json `
  --json
```

### Paso D · Verificar estructura viva y sincronizar manualmente hacia E1 + E2

```powershell
# Verificación estructural aislada (exit 0 = íntegro, exit 1 = cambio detectado)
.\.venv\Scripts\python.exe -m tfg.custodia.gestor google verificar-formulario `
  --credenciales C:\CustodiaTFG_TEST\google_oauth\client_secret_test.json `
  --token C:\CustodiaTFG_TEST\google_oauth\token_forms_test.json `
  --manifest C:\CustodiaTFG_TEST\google_oauth\manifiesto_form_a_test_api_v2.json `
  --json

# Sincronización manual completa (verifica manifiesto -> descarga todas las páginas -> recibir_test)
.\.venv\Scripts\python.exe -m tfg.custodia.gestor google sincronizar `
  --config C:\CustodiaTFG_TEST\sesion_01\config_custodia_test.json `
  --credenciales C:\CustodiaTFG_TEST\google_oauth\client_secret_test.json `
  --token C:\CustodiaTFG_TEST\google_oauth\token_forms_test.json `
  --manifest C:\CustodiaTFG_TEST\google_oauth\manifiesto_form_a_test_api_v2.json `
  --guardar-lote C:\CustodiaTFG_TEST\sesion_01\lotes\ultimo_lote_google_TEST.json `
  --json
```

---

## 3. Garantías de diseño del cliente `google_forms_client.py` (`P2.05`)

1. **Lista blanca de formularios antes de tocar la red:** toda llamada valida `formId` contra `configs/forms_test_registry.json` antes de abrir conexión HTTPS; el candidato definitivo (`1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q`) y el original pausado (`1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0`) son rechazados con 0 peticiones de red.
2. **Lectura completa auditable e idempotente:** recorre todas las páginas de `forms.responses.list` (`pageSize=100`, con detección de ciclos de `nextPageToken`), preserva `responseId`, `createTime`, `lastSubmittedTime` y `answers` por `questionId`, y delega deduplicación, ediciones, reenvíos y negativas al motor probado de E2 (`recepcion.recibir_test`).
3. **Verificación del manifiesto antes de descargar respuestas:** `descargar_lote_validable_e2()` ejecuta `forms.get` y `verificar_formulario_contra_manifiesto()` antes de llamar a `/responses`; si una escala, opción, obligatoriedad o salto cambió sin autorización, la sincronización se bloquea sin tocar custodia.
4. **Resiliencia de red y renovación controlada:** reintentos con espera exponencial y jitter ante HTTP `429` (respetando `Retry-After`), `500`/`502`/`503`/`504` y desconexiones transitorias; renovación automática ante `401` una vez y aviso explícito de reautorización ante `invalid_grant` (7 días).
5. **Privacidad en consola y registros:** ninguna función imprime respuestas, códigos de invitación, `client_secret`, `access_token` ni `refresh_token`.

---

## 4. Evidencia de verificación en vivo (`29-12-2026`, entorno `TEST`)

| Comprobación | Resultado | Evidencia técnica |
| --- | --- | --- |
| Proyecto GCP dedicado (`TEST`) | **Completado** | Proyecto `tfg-forms-test` en cuenta personal (por bloqueo institucional `ServiceNotAllowed` de GCP en `a.vera.3@uma.es`), Google Forms API habilitada, usuario de prueba registrado. |
| Custodia de credenciales y token | **Completado** | Carpeta externa fuera de Git y OneDrive (`D:\TFGMANUAL\CustodiaTFG_TEST\google_oauth\`), `client_id_sha256 = 1ac3f2eb9d811535`, `tiene_refresh_token = true`. |
| Permisos OAuth mínimos | **Verificado** | Exclusivamente `forms.body.readonly` y `forms.responses.readonly` (0 permisos Drive/Gmail). |
| Diagnóstico de lectura real (`TEST API`) | **OK (`conexion_ok: true`)** | `1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI` → 80 preguntas, 27 secciones, 0 respuestas. |
| Bloqueo local del candidato definitivo | **OK (rechazado sin red)** | `gestor google diagnostico --form-id 1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q --probar-lectura` devuelve código `1` y bloquea antes de contactar con Google. |
| Congelación y verificación del manifiesto v2.0 | **OK (`0` diferencias)** | [`configs/manifiesto_form_a_test_api_v2.json`](../../configs/manifiesto_form_a_test_api_v2.json) · `normalized_spec_sha256 = d65f70fc812a9e992b88055e417e3d86a125098fa97c3c4385f3290dfdccf31b`. |
