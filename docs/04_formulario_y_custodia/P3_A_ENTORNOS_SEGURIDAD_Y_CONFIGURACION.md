# P3-A · Entornos, seguridad en Windows y configuración protegida

| Campo | Valor |
| --- | --- |
| **Bloque** | `P3-A` — Separación estricta de entornos, almacenamiento protegido, gestión de secretos y diagnóstico de seguridad Windows |
| **Revisión base** | `58e9513` (cierre de P2.1 con `250` pruebas y `15` subpruebas superadas) |
| **Fecha** | `29-12-2026` |
| **Estado de producción** | **BLOQUEADA** (`0` participantes reales; no autoriza ni inicia recogida real) |
| **Frontera explícita** | No incluye copias completas (`P3-B`), retiradas en producción (`P3-C`) ni apertura controlada (`P3-D`). |

---

## 1. Arquitectura de separación estricta de entornos

El gestor de custodia (`src/tfg/custodia/`) pasa a distinguir tres perfiles de entorno completamente aislados, reutilizando `ConfigCustodia` y todos los controles consolidados en P1.2 y P2.1:

| Entorno | Operativo | Datos admitidos | Contrato exigido | Prefijo de aviso | Clave HMAC y temporales | Formularios permitidos |
| --- | --- | --- | --- | --- | --- | --- |
| **`TEST`** | Sí | 100 % ficticios | `0.2.0-hm-draft / custodia-v1-TEST` | `TEST-*` | Archivo dedicado o `TFG_CUSTODIA_HMAC_HEX` | `TEST-*` y `1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI` (`Formulario A · TEST API`) |
| **`PREPRODUCCION`** | Sí | 100 % ficticios (condiciones equivalentes a producción) | `0.2.0-hm-draft / custodia-v1-PREPRODUCCION` | `PREPROD-*` | **Obligatorios:** `instancia_id`, `archivo_clave` exclusivo (32 B) y `dir_temporales` dedicado | `PREPROD-*` o instancias explícitamente registradas en `entornos.PREPRODUCCION` (prohíbe formularios `TEST` y `PRODUCCION`) |
| **`PRODUCCION`** | **NO (BLOQUEADO)** | Ninguno (`0` reales en P3-A) | `0.2.0-hm-draft / custodia-v1-PRODUCCION-BLOQUEADA` | `PROD-*` | **Obligatorios:** `instancia_id`, `archivo_clave` exclusivo y `dir_temporales` | Solo consulta de perfil sobre `1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q` (`PRODUCCION_BLOQUEADO`); prohíbe `TEST` y `PREPRODUCCION` |

### Mecanismos anti-mezcla entre entornos

1. **Registro maestro de formularios por entorno** ([`configs/entornos_forms_registry.json`](../../configs/entornos_forms_registry.json) y `forms_manifest.validar_form_id_entorno`): impide vincular un `form_id` de `TEST` en `PREPRODUCCION`/`PRODUCCION`, un `PREPROD-*` en `TEST`/`PRODUCCION`, o el candidato definitivo/histórico pausado en entornos ficticios.
2. **Sello criptográfico de vínculo en SQLite (`gestor_vinculo_entorno`)**: al inicializar una instancia vacía (`inicializar_custodia` o `preparar_preproduccion`), se crea una tabla `STRICT` inmutable (triggers `BEFORE UPDATE/DELETE`) con el sello `HMAC(clave, "vinculo-entorno", uuid, entorno, instancia_id, version_contrato)`.
   - `abrir_custodia`, `recepcion.recibir_test`, `flujo_test.ejecutar_test` y `flujo_test.vigente_test` rechazan cualquier cruce entre `TEST` y `PREPRODUCCION`.
   - Las bases legadas `TEST` creadas antes de P3-A siguen abriendo normalmente en `TEST`, pero se rechazan en `PREPRODUCCION` y `PRODUCCION`.
3. **Inicialización siempre vacía**: `inicializar_custodia` y `preparar_preproduccion` exigen que `base`, `diario` e `informes` no existan y verifican explícitamente `0` filas en todas las tablas operativas. No existe ninguna función de migración de datos ficticios a producción.
4. **Aislamiento de OAuth y exportaciones**: los tokens OAuth llevan campo `entorno` verificado por `GoogleFormsClient` y `diagnostico_credenciales`; los paquetes E3 graban `"entorno"` en `control/resumen.json` y `vigente_test` rechaza paquetes de otro entorno.
5. **Comprobación cruzada entre instancias** (`validar_aislamiento_entre_configs`): detecta y bloquea cualquier archivo compartido, directorio solapado o anidado (incluidos OAuth y `temporales`), `form_id` repetido, `instancia_id` repetido o reutilización de los mismos 32 bytes de clave HMAC (comparando únicamente la huella SHA-256 truncada).

---

## 2. Almacenamiento protegido y centralización de rutas

Todos los almacenes se mantienen estrictamente separados y sin anidamiento entre sí:

```text
<RAIZ_EXTERNA_FUERA_DE_GIT_Y_ONEDRIVE>\
├── base\            # Base principal SQLite (E1) — mismo volumen local NTFS que diario e informes
├── diario\          # Diario inmutable de retiradas/revocaciones/propagaciones — mismo volumen local
├── informes\        # Base privada de informes aceptados (E2) — mismo volumen local
├── clave\           # Clave HMAC exclusiva de 32 bytes (.key)
├── copias\          # Copias firmadas .sqlite + .mac (único destino admitido por crear_copia_base)
├── lotes\           # Lotes JSON externos y temporales Google (único destino de guardar_lote)
├── exportaciones\   # Paquetes analíticos X/y/pliegues (único destino de exportar)
└── temporales\      # Carpeta dedicada para temporales protegidos (obligatoria en PREPROD/PROD)

<CARPETA_OAUTH_SEPARADA>\
├── client_secret_<entorno>.json
└── token_forms_<entorno>.json
```

### Validadores centralizados en `src/tfg/custodia/config.py`

En lugar de admitir rutas arbitrarias en el gestor o en los servicios internos, todas las operaciones de escritura pasan por validadores centralizados que rechazan rutas relativas, Git (repositorio actual o cualquier ancestro `.git`), OneDrive (`OneDrive*`), rutas UNC (`\\...`, `//...`), enlaces simbólicos o uniones de Windows (*junctions*) en cualquier ancestro, solapamientos, invasión de OAuth y sobrescritura de archivos protegidos:

- `validar_destino_lote_nuevo`: restringe `guardar_lote` a archivos `.json` nuevos dentro de `config.dir_lotes` antes de emitir peticiones HTTP.
- `validar_destino_copia_nuevo`: restringe `crear_copia_base` a archivos `.sqlite` nuevos (sin `.mac` previo) dentro de `config.dir_copias`.
- `validar_destino_exportacion_nuevo`: restringe `procesar_y_exportar_test` y `exportar_desde_google_forms_test` a directorios nuevos estrictamente dentro de `config.dir_exportaciones`.
- `validar_destino_temporal_nuevo`: restringe temporales a `config.dir_temporales`.
- `validar_destino_restauracion_nuevo`: valida el `.sqlite` nuevo mediante `config.con_base(destino)` garantizando mismo volumen local, ausencia de solape con OAuth/protegidos y **conservación íntegra de toda la configuración Google y campos P3-A** al restaurar o recuperar configuración.
- `store._ruta`: endurecido en el backend E1/E2/E3 para comprobar enlaces/uniones en todos los ancestros existentes y `.git` en toda la jerarquía.

---

## 3. Diagnóstico de seguridad para Windows (estrictamente solo lectura)

Implementado en [`src/tfg/custodia/seguridad.py`](../../src/tfg/custodia/seguridad.py), nunca modifica ACL NTFS, nunca activa BitLocker ni cambia configuraciones globales del equipo.

### Qué comprueba
1. **Propietario, permisos efectivos NTFS y acceso de usuarios no autorizados**: consulta el descriptor de seguridad NTFS de cada carpeta sensible (`base`, `diario`, `informes`, `clave`, `lotes`, `copias`, `exportaciones`, `temporales`, `google_credenciales`, `google_token`) y cada archivo sensible existente mediante Win32 API (`advapi32.dll`: `GetNamedSecurityInfoW`, `GetAclInformation`, `GetAce`, `ConvertSidToStringSidW`).
   - Opera sobre **SIDs canónicos** (independiente del idioma del sistema operativo y sin exponer nombres de usuario personales).
   - Detecta propietario distinto del usuario custodio, DACL nula, herencia abierta y acceso efectivo concedido a `EVERYONE`, `AUTHENTICATED_USERS`, `BUILTIN_USERS`, `BUILTIN_GUESTS`, `ANONYMOUS_LOGON`, `INTERACTIVE`, `NETWORK` u otros principales locales no autorizados.
2. **Tipo de volumen, NTFS y estado de cifrado BitLocker**: consulta `GetDriveTypeW` (rechaza unidades de red mapeadas o extraíbles), `GetVolumeInformationW` (exige `NTFS`) y el estado de BitLocker en solo lectura mediante la propiedad del Shell de Windows `System.Volume.BitLockerProtection` con respaldo en `manage-bde -status`.
3. **Diferenciación estricta de veredictos (política *fail-closed*)**:
   - **`APTO`**: verificado positivamente sin incidencias.
   - **`BLOQUEADO`**: incumplimiento confirmado (terceros en NTFS, propietario incorrecto, BitLocker desactivado/suspendido/en curso, FAT32/exFAT, unidad de red o secreto inválido).
   - **`NO_VERIFICABLE`**: no se pudo verificar (p. ej. falta de privilegios de consulta, carpeta aún inexistente o sistema no Windows). **Un resultado `NO_VERIFICABLE` nunca equivale a `APTO` y nunca habilita producción.**
4. **Salida resumida sin secretos ni PII**: las rutas bajo `C:\Users\<usuario>` se sanitizan como `C:\Users\<USUARIO>`, las claves HMAC se identifican únicamente por una huella pública SHA-256 truncada (`SHA-256("TFG-KEY-FP-V1\0" || clave)[:16]`) y nunca se emiten `access_token`, `refresh_token`, `client_secret`, correos ni códigos de invitación.

---

## 4. Gestión de secretos y procedimiento de recuperación / sustitución de claves

### Controles implementados
- **Clave HMAC exclusiva por instancia**: 32 bytes aleatorios (`secrets.token_bytes(32)`), creación atómica `O_CREAT | O_EXCL | O_BINARY`, comprobación de longitud exacta, entropía mínima, asociación criptográfica en solo lectura frente a `main.instancia`, `diario.control`, `gestor_vinculo_entorno` y `recepcion.identidad`, y comprobación de exclusividad frente a otras instancias.
- **Credenciales OAuth y tokens externos**: siempre fuera del repositorio Git, fuera de OneDrive y fuera de carpetas de custodia; se validan estructura de cliente de escritorio (`installed`), `project_id`, `entorno` del token y **scopes estrictamente mínimos de solo lectura** (`forms.body.readonly` y `forms.responses.readonly`).
- **Sin rotación automática**: `rotacion_automatica_habilitada = False`. Cambiar la clave HMAC de forma automática rompería las huellas irreversibles de `personas`, `invitaciones`, `diario.hechos`, `recepcion.informes`, copias `.mac` y paquetes E3.

### Procedimiento documentado de custodia, recuperación y sustitución
1. **Custodia preventiva**: conservar una copia cifrada fuera de línea de la clave de 32 bytes en soporte cifrado/custodia física autorizada UMA, separada físicamente de las copias SQLite y del diario. Anotar únicamente la huella pública SHA-256 truncada en el inventario operativo.
2. **Recuperación ante pérdida del archivo local (sin compromiso)**:
   - Detener el gestor de custodia sobre la instancia afectada.
   - Restaurar el archivo de 32 bytes desde la copia cifrada fuera de línea a la carpeta `clave\` con ACL NTFS exclusiva del usuario custodio.
   - Ejecutar `python -m tfg.custodia.gestor entorno diagnosticar --config <config.json>` para comprobar coincidencia exacta con `base`, `diario` e `informes` sin alterar ningún registro.
3. **Sustitución controlada ante sospecha de compromiso**:
   - Congelar de inmediato la instancia afectada sin sobrescribir bases, diario ni firmas previas.
   - Notificar el incidente siguiendo el protocolo institucional UMA/DPD.
   - Revocar y emitir nuevas credenciales/tokens OAuth en Google Cloud.
   - Inicializar una **nueva instancia vacía independiente** con nueva clave HMAC exclusiva de 32 bytes; nunca re-firmar ni mutar el diario histórico de la instancia comprometida.

---

## 5. Operación en CLI y menú interactivo (opción `14`)

### Comandos CLI añadidos (`python -m tfg.custodia.gestor ...`)

```powershell
# 1. Ver plantillas sin secretos (TEST, PREPRODUCCION o PRODUCCION bloqueada)
.\.venv\Scripts\python.exe -m tfg.custodia.gestor plantilla --entorno PREPRODUCCION --json
.\.venv\Scripts\python.exe -m tfg.custodia.gestor plantilla --entorno PRODUCCION --json

# 2. Preparar una instancia de PREPRODUCCION vacía y aislada (comprobando aislamiento frente a TEST)
.\.venv\Scripts\python.exe -m tfg.custodia.gestor entorno preparar-preproduccion `
  --raiz "D:\CustodiaTFG_PREPROD\instancia_01" `
  --instancia-id "preprod-ensayo-01" `
  --google-form-id "PREPROD-FORM-A-SIM-01" `
  --comparar-con "D:\CustodiaTFG_TEST\sesion_01\config_custodia_test.json" `
  --json

# 3. Ejecutar diagnóstico de entorno, seguridad Windows y bloqueo de producción (solo lectura)
.\.venv\Scripts\python.exe -m tfg.custodia.gestor entorno diagnosticar `
  --config "D:\CustodiaTFG_PREPROD\instancia_01\config_custodia_preproduccion.json" `
  --comparar-con "D:\CustodiaTFG_TEST\sesion_01\config_custodia_test.json" `
  --json

# 4. Comprobar aislamiento entre dos configuraciones (código 0 si aisladas, 1 si hay conflicto)
.\.venv\Scripts\python.exe -m tfg.custodia.gestor entorno comprobar-aislamiento `
  --config-a "D:\CustodiaTFG_TEST\sesion_01\config_custodia_test.json" `
  --config-b "D:\CustodiaTFG_PREPROD\instancia_01\config_custodia_preproduccion.json" `
  --json

# 5. Consultar política documentada de recuperación y sustitución de claves HMAC
.\.venv\Scripts\python.exe -m tfg.custodia.gestor entorno politica-claves --json
```

### Menú interactivo Windows (`INICIAR_CUSTODIA_TEST.cmd` o `python -m tfg.custodia.gestor`)
Se incorpora la opción **`14. Entornos, preproducción y seguridad (P3-A)`** con cinco subacciones:
- `a`: diagnóstico de entorno, seguridad Windows y motivos de bloqueo de producción.
- `b`: asistente interactivo para preparar una instancia vacía de `PREPRODUCCION`.
- `c`: comprobación de aislamiento entre dos archivos JSON de configuración.
- `d`: consulta de plantillas sin secretos (`TEST`, `PREPRODUCCION`, `PRODUCCION`).
- `e`: consulta de la política de custodia, recuperación y sustitución de claves HMAC.

---

## 6. Base de requisitos institucionales y por qué `PRODUCCION` sigue bloqueada

El catálogo `CATALOGO_REQUISITOS_INSTITUCIONALES` (plantilla en [`configs/requisitos_institucionales_p3a.template.json`](../../configs/requisitos_institucionales_p3a.template.json)) mantiene todos los requisitos en estado `PENDIENTE` sin inventar ni conceder autorizaciones:

1. `CEUMA_RESOLUCION_FAVORABLE` (ética UMA) — **PENDIENTE**.
2. `DPD_UMA_EIPD_RAT` (EIPD, RAT y aviso legal definitivo sin borrador DRAFT) — **PENDIENTE**.
3. `TUTOR_RATIFICACION_METODOLOGICA` (`PEND-01`–`PEND-07`, `Q14`, `EDICION`, `M05_025`/`M01`) — **PENDIENTE**.
4. `CUENTA_GOOGLE_UMA_F2_07` (cuenta/proyecto Google institucional y manifiesto `PROD-*`) — **PENDIENTE**.
5. **Seguridad Windows `APTO`** (propietario, NTFS sin terceros en todas las carpetas incluidas copias y temporales, unidad local fija NTFS y BitLocker activo y protegido) — **NO CONCEDIDO si es `BLOQUEADO` o `NO_VERIFICABLE`**.
6. `BLOQUE_P3_B_COPIAS_COMPLETAS` — **PENDIENTE (P3-B)**.
7. `BLOQUE_P3_C_RETIRADAS_PRODUCCION` — **PENDIENTE (P3-C)**.
8. `BLOQUE_P3_D_APERTURA_CONTROLADA` — **PENDIENTE (P3-D)**.

---

## 7. Plantillas creadas sin secretos

- [`configs/entornos_forms_registry.json`](../../configs/entornos_forms_registry.json)
- [`configs/custodia_gestor_preproduccion.template.json`](../../configs/custodia_gestor_preproduccion.template.json)
- [`configs/custodia_gestor_produccion.template.json`](../../configs/custodia_gestor_produccion.template.json)
- [`configs/requisitos_institucionales_p3a.template.json`](../../configs/requisitos_institucionales_p3a.template.json)

---

## 8. Endurecimiento P3-A.1 · Aislamiento de copias, restauración y correspondencia sesión–configuración

1. **Validación del vínculo HMAC en copias y dentro de la transacción de restauración:**
   - `verificar_copia_base` (`_inspeccionar_copia_interna`) y `Custodia.restaurar` (`_verificar_vinculo_entorno_en_tx`, ejecutado dentro de `BEGIN IMMEDIATE` antes de actualizar `diario.control` y confirmar `db.commit()`) validan el sello HMAC de `gestor_vinculo_entorno` frente a `entorno`, `instancia_id` y `version_contrato` de la configuración.
   - Se conserva la compatibilidad con copias `TEST` legadas (sin `gestor_vinculo_entorno`) exclusivamente cuando `entorno == "TEST"`, `instancia_id is None` y `version_contrato == "0.2.0-hm-draft / custodia-v1-TEST"`.
2. **Correspondencia centralizada entre sesión abierta y configuración (`validar_correspondencia_sesion_config`):**
   - Comprueba antes de ejecutar cualquier servicio que utilice sesión y configuración (`crear_copia_base`, `recibir_lote_test`, `sincronizar_google_forms_test`, `reconciliar_google_forms_test`, `registrar_retirada`, `procesar_y_exportar_test`, `exportar_desde_google_forms_test`, `panel_seguimiento`, `consultar_vigencia_exportacion`, `diagnostico_sesion`, `diagnosticar_entorno_y_seguridad`, etc.) que la sesión abierta coincide exactamente en rutas e identidad de archivo `(st_dev, st_ino)` de `base`/`diario`, clave HMAC activa y vínculo sellado de entorno/instancia/contrato.
   - Impide que una sesión abierta acceda a destinos de otra instancia u otro entorno, rechazando la operación sin crear archivos, cambiar la generación ni desactivar la base original.
