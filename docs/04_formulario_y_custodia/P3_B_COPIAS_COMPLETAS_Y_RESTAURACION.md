# P3-B — Copias completas cifradas y restauración integral

> **Corrección P3-B.2:** los archivos `.tfgprot` y testigo HMAC prueban integridad, no actualidad. Si falta el diario vigente original, solo se permite inspección aislada, incluso con ambos archivos válidos. Restauración con diario vigente y transferencia controlada siguen disponibles. Véase [P3-B.2/P3-C.1](P3_B2_C1_CORRECCIONES.md).

> **Estado:** Implementado y endurecido (`P3-B` + `P3-B.1`) sobre la base consolidada de P3-A/P3-A.1 (`TEST` y `PREPRODUCCION`). El entorno `PRODUCCION` permanece **bloqueado** hasta completar P3-C, P3-D y las autorizaciones institucionales pendientes.

---

## 1. Objetivo y distinción de alcance (E1 frente a P3-B)

Hasta P3-A, el gestor disponía de la copia firmada clásica (`Custodia.copia` -> `.sqlite` + `.mac`), cuyo alcance es **estrictamente E1**: protege únicamente la base principal y no respalda ni el diario de protección ni la base privada de informes E2 ni el manifiesto congelado.

P3-B introduce el sistema de **copia completa cifrada coordinada (`.tfgbkp`)** y **restauración integral**, manteniendo plena compatibilidad con las copias E1 existentes y diferenciando explícitamente ambos tipos en el inventario, la CLI y el menú:

| Característica | Copia clásica E1 (`.sqlite` + `.mac`) | Copia completa cifrada P3-B (`.tfgbkp`) |
| --- | --- | --- |
| Base principal (`custodia_*.sqlite`) | Sí | Sí |
| Diario de protección (`diario_proteccion*.sqlite`) | No | Sí (misma revisión consistente) |
| Base de informes E2 (`informes_*.sqlite`) | No | Sí (si E2 está inicializada) |
| Configuración completa Google Forms (sin secretos) | No | Sí (`componentes/configuracion.json`) |
| Manifiesto congelado del formulario | No | Sí (`componentes/manifiesto.json`, si existe) |
| Estado e historial de sincronización | No | Sí (`componentes/estado_sincronizacion.json`) |
| Cifrado autenticado del paquete | No (solo firma HMAC contigua) | Sí (**AES-256-GCM**, NIST SP 800-38D) |
| Clave HMAC en claro / tokens OAuth | Excluidos | **Excluidos explícitamente** |
| Reconstrucción tras pérdida total del alojamiento | No autosuficiente | **Bloqueada en P3-B.2** hasta disponer de autoridad vigente antirretroceso; inspección aislada disponible |

---

## 2. Decisión criptográfica (estándar, autenticada y sin criptografía casera)

### 2.1. Paquete de copia completa (`.tfgbkp`)
- **Algoritmo:** **AES-256-GCM** (cifrado autenticado con datos asociados, estándar **NIST SP 800-38D**).
- **Implementación:** Biblioteca criptográfica estándar mantenida:
  1. PyCA `cryptography.hazmat.primitives.ciphers.aead.AESGCM` si está disponible en el entorno.
  2. En su defecto, **OpenSSL 3.x (`EVP_aes_256_gcm`)** a través de `libcrypto-3-x64.dll` / `libcrypto.so.3` distribuido con Python 3.12 (verificado en pruebas automatizadas contra el vector oficial **NIST SP 800-38D Test Case 14**).
- **Parámetros:** Clave simétrica de **256 bits** (`32` bytes CSPRNG), *nonce* aleatorio de **96 bits** (`12` bytes por paquete vía `secrets.token_bytes`), etiqueta de autenticación de **128 bits** (`16` bytes) y **AAD** cubriendo la cabecera mágica + longitud + cabecera pública JSON canónica (cualquier alteración de metadatos, cabecera o contenido invalida el descifrado).
- **Justificación:** Proporciona confidencialidad e integridad simultáneas (AEAD), evita ataques de oráculo de relleno (CBC) y manipulaciones parciales, y no introduce primitivas criptográficas propias ni dependencias externas frágiles en Windows.

### 2.2. Sobre offline de recuperación de la clave HMAC (`.tfgkey`)
- **Derivación de clave:** **Scrypt** (RFC 7914, `hashlib.scrypt` de la biblioteca estándar sobre OpenSSL) con `N=32768`, `r=8`, `p=1`, `dklen=32` y sal aleatoria de `16` bytes.
- **Cifrado autenticado:** **AES-256-GCM** con AAD sobre la cabecera del sobre (metadatos públicos de entorno, instancia y huella SHA-256 pública de la clave HMAC, nunca la clave ni la frase).
- **Política de frase:** Mínimo 16 caracteres, introducida siempre por entrada oculta (`getpass`) o `--frase-stdin` (nunca como argumento CLI).

---

## 3. Formato documentado del respaldo

### 3.1. Envoltorio binario `.tfgbkp` (`formato_version = "2.0-P3B"`)

```text
+--------------------+--------------------+---------------------------+-------------------+------------------+
| MAGIC (8 bytes)    | HDR_LEN (4B >I)    | HEADER JSON (UTF-8 AAD)   | CIPHERTEXT (ZIP)  | GCM TAG (16 B)   |
| b"TFGBKP2\x00"     | longitud cabecera  | metadatos públicos        | AES-256-GCM       | etiqueta 128 bit |
+--------------------+--------------------+---------------------------+-------------------+------------------+
|<------------------------------ AAD autenticado por GCM ------------>|
```

- **Cabecera pública JSON (sin PII ni secretos):** `formato_version`, `tipo_copia` (`"COPIA_COMPLETA_CIFRADA_P3B"`), `algoritmo` (`"AES-256-GCM"`), `backend_cifrado`, `nonce_b64`, `huella_clave_backup_sha256`, `fecha_utc`, `entorno`, `instancia_id`, `version_contrato`.
- **Contenido descifrado (ZIP canónico con lista blanca cerrada):**
  - `inventario.json` (firmado adicionalmente con HMAC-SHA256 de la instancia bajo el dominio `"copia-completa-p3b"`): fecha UTC, versión, entorno, `instancia_id`, `version_contrato`, `uuid`, `generacion`, `revision`, `secuencia_diario`, `ultimo_hecho_hex`, `incluye_e2`, `informes_aceptados`, `incluye_manifiesto`, `excluye_clave_hmac: true`, `excluye_tokens_oauth: true`, huellas SHA-256 públicas no reversibles de ambas claves y tabla `componentes` con `{archivo, presente, tamano_bytes, sha256}` para:
    - `componentes/base.sqlite`
    - `componentes/diario.sqlite`
    - `componentes/informes.sqlite` *(si E2 está inicializada)*
    - `componentes/configuracion.json` *(conserva toda la configuración Google Forms, sin secretos)*
    - `componentes/manifiesto.json` *(si está configurado y presente)*
    - `componentes/estado_sincronizacion.json`
- **Defensas de extracción:** Se rechazan miembros fuera de la lista blanca, duplicados, entradas de directorio, rutas absolutas o con `..` / `\` / `:`, enlaces simbólicos UNIX (`S_IFLNK`) y límites de tamaño descomprimido (anti *zip-bomb*). Toda extracción temporal se realiza en un subdirectorio privado `.p3b_tmp_*` dentro de `dir_temporales` (o `dir_copias`) y se elimina en un bloque `finally:`.

### 3.2. Consistencia coordinada de las tres bases SQLite
`Custodia.instantanea_completa()` ejecuta en una única transacción de lectura coordinada (`BEGIN` con `recepcion` adjunta cuando existen tablas E2):
1. Adquiere bloqueos `SHARED` simultáneos sobre `main`, `diario` y `recepcion`, impidiendo escrituras concurrentes (`SQLITE_BUSY` / bloqueo `EXCLUSIVE`) mientras se capturan las tres bases.
2. Verifica integridad criptográfica (`_comprobar`), firmas individuales de todos los informes E2 (`_verificar_informes_en_tx`) y captura el estado de sincronización.
3. Copia las tres bases mediante la API nativa de respaldo en línea de SQLite (`Connection.backup`), verifica `PRAGMA integrity_check` y `PRAGMA foreign_key_check` sobre cada copia resultante y revalida que el estado de la instancia no haya cambiado antes de liberar el bloqueo.
4. El registro operativo (`registro_copias_p3b.json` en `dir_copias`, que guarda última copia creada, última verificada y errores de recuperación pendientes) reside **fuera de SQLite** para que crear o verificar copias **no incremente `main.instancia.revision`**.

### 3.3. Sobre cifrado `.tfgkey` (`formato_version = "KEY-RECOVERY-1.0-P3B"`)

```text
+--------------------+--------------------+---------------------------+-------------------+------------------+
| MAGIC (8 bytes)    | HDR_LEN (4B >I)    | HEADER JSON (UTF-8 AAD)   | CIPHERTEXT (JSON) | GCM TAG (16 B)   |
| b"TFGKEY1\x00"     | longitud cabecera  | kdf, salt_b64, nonce_b64  | clave HMAC b64    | etiqueta 128 bit |
+--------------------+--------------------+---------------------------+-------------------+------------------+
```

### 3.4. Conservación independiente y cifrada del estado de protección (`.tfgprot`) y testigo verificable (`P3-B.1`)

Para evitar que una copia antigua o un diario externo desactualizado reactiven retiradas o revocaciones en un desastre, P3-B.1 introduce dos artefactos separados y complementarios:

1. **Paquete cifrado de estado de protección (`.tfgprot`, `MAGIC = b"TFGPROT1"`, `PROT-STATE-1.0-P3B1`):**
   - Captura el `diario.sqlite` bajo bloqueo `SHARED` coordinado sin alterar `main.instancia.revision`.
   - Empaqueta `estado_proteccion.json` (firmado con HMAC de instancia bajo `"estado-proteccion-p3b1"`) + `diario.sqlite` en ZIP canónico y los cifra con **AES-256-GCM** usando la clave independiente de copias (`.key`) y AAD sobre la cabecera pública.
   - Debe conservarse fuera de las carpetas activas de datos/claves y separado de la clave `.key`.
2. **Testigo independiente verificable (`testigo_proteccion.json`, `TESTIGO-PROT-1.0-P3B1`):**
   - Recibo JSON sin PII ni secretos, firmado con HMAC de instancia (`"testigo-proteccion-p3b1"`), que acredita de forma verificable `uuid`, `generacion`, `revision`, `secuencia_diario`, `ultimo_hecho_hex`, `sha256_diario`, `sha256_paquete_proteccion` y, opcionalmente, el encadenamiento con el testigo previo (`testigo_anterior_sha256`).
   - Debe guardarse en un **canal o soporte independiente** tanto del alojamiento original como del paquete `.tfgprot`.

#### Reglas de autoridad y actualidad (P3-B.1)
- **Autoridad del diario vigente:** si existe un `diario` vigente en el alojamiento de la instancia, **es siempre la autoridad**. Ningún diario externo (`.sqlite` o `.tfgprot`) más antiguo o divergente puede sustituirlo, aunque su HMAC sea válido; se comparan estrictamente `uuid`, `generacion`, `revision`, `secuencia` y la cadena completa (`ultimo_hecho`).
- **Sin acreditación automática en desastre:** se ha eliminado cualquier atajo para dar por bueno el diario contenido en la copia. Sin diario vigente original, la activación queda bloqueada aunque el estado externo y su testigo coincidan. La integridad del par puede comprobarse, pero su actualidad no.
- **Si falta el diario vigente, aunque el `.tfgprot` y el testigo estén presentes y sean auténticos:** el sistema **nunca afirma que un diario sea el último** si no puede verificarlo; bloquea la activación y la exportación de datasets `X/y`, y permite únicamente la **inspección aislada de solo lectura** (`inspeccionar_copia_aislada` / `copia completa-inspeccionar`).
- **Prevención de doble instancia activa (*split-brain*):** si el alojamiento original sigue disponible en disco, reconstruir un segundo alojamiento paralelo queda **bloqueado por defecto**. Para migrar a otro soporte con el original activo debe emplearse explícitamente la **transferencia controlada de generación** (`--transferir-generacion` / `transferir_desde_original=True`), que avanza antes la generación en el diario original (desactivando realmente la base original y verificándolo) antes de trasladar el diario actualizado al nuevo destino. En desastre real sin host original accesible, el resultado informa honestamente `generacion_anterior_desactivada = false` (`NO_VERIFICABLE_HOST_ORIGINAL_AUSENTE`) en lugar de afirmar una desactivación no ejecutada.

---

## 4. Política técnica de custodia de claves y credenciales

1. **Separación estricta de tres dominios de secreto:**
   - **Clave HMAC de instancia (`archivo_clave`):** exclusiva por instancia, fuera del repositorio y nunca incluida en claro en los paquetes `.tfgbkp`. Su recuperación offline se realiza únicamente mediante el sobre cifrado `.tfgkey` almacenado en un soporte independiente del alojamiento y del directorio de copias.
   - **Clave de cifrado de copias (`.key`, 256 bits):** debe ser distinta de la clave HMAC (se rechaza cualquier igualdad byte a byte) y residir en una ubicación separada de `dir_copias`, del paquete `.tfgbkp` y de las carpetas de custodia/OAuth.
   - **Credenciales y tokens OAuth de Google Forms:** los tokens OAuth **se excluyen** deliberadamente de las copias ordinarias. Tras reconstruir una instancia en un equipo nuevo, la configuración de Google Forms (`google_form_id`, `google_form_url`, `google_project_id`, manifiesto, rutas de referencia) se conserva íntegra y el operador reautoriza el acceso con:
     ```powershell
     python -m tfg.custodia.gestor google autorizar --credenciales "<client_secret.json>" --token "<token.json>"
     ```
2. **Sin rotación automática ni exposición:** el gestor nunca rota la clave HMAC automáticamente (para no romper sellos históricos ni el encadenamiento del diario) ni imprime claves, frases, tokens o códigos en consola, logs, argumentos CLI, JSON de configuración o mensajes de error.

---

## 5. Guía operativa (CLI y Menú opción 10)

### 5.1. Menú interactivo (`Opción 10`)
- `a`–`d`: operaciones clásicas E1 (alcance limitado solo base principal) y recuperación de configuración JSON.
- `e`: **Crear copia completa cifrada P3-B** (ofrece generar la clave de copias si aún no existe en la ruta externa indicada).
- `f`: **Consultar inventario y vigencia** (lista separada de paquetes P3-B y copias E1 limitadas, última copia verificada y errores de recuperación pendientes).
- `g`: **Verificar copia completa sin activarla** (AEAD, inventario HMAC, componentes, 3 bases SQLite, firmas individuales E2 y contraste con el diario vigente/referencia).
- `h`: **Simular restauración completa** (comprueba compatibilidad, destino nuevo y eventos de protección a reaplicar sin escribir ningún archivo).
- `i`: **Restaurar copia completa con confirmación explícita** (hacia carpeta nueva y vacía; reaplica retiradas y revocaciones posteriores; conserva configuración Google Forms).
- `j`: **Custodia de clave HMAC** (crear sobre `.tfgkey` o recuperar clave HMAC desde un sobre con frase oculta).
- `k`: **Exportar estado de protección cifrado (`.tfgprot`) y testigo verificable (`.json`)** para conservación independiente en desastre.
- `l`: **Inspección aislada de solo lectura** de un paquete `.tfgbkp` cuando falta acreditación de actualidad (sin activar ni exportar).

### 5.2. Comandos CLI equivalentes

```powershell
# 1. Generar clave independiente de cifrado de copias (fuera de custodia y dir_copias)
python -m tfg.custodia.gestor copia generar-clave-copia `
  --salida "E:\BovedaClaves\clave_copias_preprod.key" `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json"

# 2. Crear copia completa cifrada coordinada (.tfgbkp)
python -m tfg.custodia.gestor copia completa-crear `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" `
  --clave-copia "E:\BovedaClaves\clave_copias_preprod.key"

# 3. Crear sobre cifrado offline de la clave HMAC (.tfgkey; solicita frase oculta o --frase-stdin)
python -m tfg.custodia.gestor copia clave-hmac-envolver `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" `
  --sobre-salida "E:\BovedaOffline\sobre_hmac_preprod.tfgkey" --confirmar

# 4. Consultar inventario, última copia verificada y errores de recuperación pendientes
python -m tfg.custodia.gestor copia completa-inventario `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json"

# 5. Verificar una copia completa sin activarla
python -m tfg.custodia.gestor copia completa-verificar `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" `
  --paquete "D:\CustodiaPreprod\copias\copia_completa_....tfgbkp" `
  --clave-copia "E:\BovedaClaves\clave_copias_preprod.key"

# 6. Simular restauración completa en destino nuevo (sin cambios)
python -m tfg.custodia.gestor copia completa-simular `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" `
  --paquete "D:\CustodiaPreprod\copias\copia_completa_....tfgbkp" `
  --clave-copia "E:\BovedaClaves\clave_copias_preprod.key" `
  --raiz-destino "D:\CustodiaPreprod_Restaurada"

# 7. Restaurar con confirmación explícita (sobre diario vigente)
python -m tfg.custodia.gestor copia completa-restaurar `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" `
  --paquete "D:\CustodiaPreprod\copias\copia_completa_....tfgbkp" `
  --clave-copia "E:\BovedaClaves\clave_copias_preprod.key" `
  --raiz-destino "D:\CustodiaPreprod_Restaurada" --confirmar

# 8. Exportar estado de protección cifrado (.tfgprot) + testigo independiente (.json) tras retiradas/revocaciones
python -m tfg.custodia.gestor copia estado-proteccion-exportar `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" `
  --clave-copia "E:\BovedaClaves\clave_copias_preprod.key" `
  --salida "E:\BovedaProteccion\ultimo_estado.tfgprot" `
  --testigo-salida "F:\CanalTestigos\testigo_proteccion.json"

# 9. Transferencia controlada a un nuevo alojamiento cuando el original sigue disponible (desactiva el original)
python -m tfg.custodia.gestor copia completa-restaurar `
  --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" `
  --paquete "D:\CustodiaPreprod\copias\copia_completa_....tfgbkp" `
  --clave-copia "E:\BovedaClaves\clave_copias_preprod.key" `
  --raiz-destino "D:\NuevoAlojamiento" --reconstruir-alojamiento --transferir-generacion --confirmar

# 10. Inspección aislada de solo lectura sin evidencia de actualidad (nunca activa ni exporta)
python -m tfg.custodia.gestor copia completa-inspeccionar `
  --paquete "E:\BovedaCopias\copia_completa_....tfgbkp" `
  --clave-copia "E:\BovedaClaves\clave_copias_preprod.key" `
  --clave-hmac "E:\ClavesRecuperadas\hmac_recuperada.key"
```

### 5.3. Recuperación ante fallo post-commit (`RESTAURADA_CONFIG_PENDIENTE`)
Si falla la escritura del JSON de configuración **después** de que SQLite haya confirmado la nueva generación:
- La CLI devuelve código de salida `3` e informa explícitamente `estado_restauracion = "RESTAURADA_CONFIG_PENDIENTE"`, la ruta exacta de `base_activa` y `diario_activo`, y registra la incidencia en `registro_copias_p3b.json` (visible en `completa-inventario` y Menú `10 -> f`).
- La recuperación verificada se ejecuta sin volver a restaurar SQLite:
  ```powershell
  python -m tfg.custodia.gestor copia recuperar-config `
    --config "D:\CustodiaPreprod\config_custodia_preproduccion.json" `
    --base-activa "D:\CustodiaPreprod_Restaurada\base\custodia_preprod.sqlite" `
    --raiz-restaurada "D:\CustodiaPreprod_Restaurada" `
    --diario-activo "D:\CustodiaPreprod\diario\diario_proteccion_preprod.sqlite" `
    --config-salida "D:\CustodiaPreprod_Restaurada\config_recuperada.json" --confirmar
  ```
  Este comando verifica que `base_activa` corresponde a la generación activa del diario, escribe el JSON, reabre la sesión para comprobar integridad y marca automáticamente como `RESUELTO` el error pendiente.

---

## 6. Supuestos no recuperables o bloqueados explícitamente

El diseño adopta un comportamiento **fail-closed** ante cualquier situación en la que no puedan garantizarse integridad criptográfica o respeto a retiradas/bloqueos:

| Supuesto | Comportamiento del sistema | Motivo |
| --- | --- | --- |
| Pérdida definitiva de la clave HMAC sin sobre `.tfgkey` válido | **No recuperable (bloqueado)** | Sin la clave HMAC no se pueden verificar los sellos de `base`, la cadena del `diario`, el inventario ni las firmas individuales de `informes.sqlite`. |
| Pérdida de la clave de cifrado de copias (`.key`) | **No recuperable (bloqueado)** | AES-256-GCM no admite puertas traseras; el paquete `.tfgbkp` no puede descifrarse. |
| Avance ordinario de `revision` posterior a la copia (p. ej. altas o recepciones posteriores) | **Bloqueado** (`Incompatibilidad de revisión`) | El diario protege retiradas, propagaciones y revocaciones, no operaciones ordinarias posteriores; restaurar una revisión antigua causaría pérdida silenciosa de datos. Debe utilizarse una copia de la revisión vigente. |
| Falta del diario más reciente (pérdida del host sin `.tfgprot` y testigo independiente verificable) | **Bloqueado sin atajos** (`NO_ACREDITADO_SIN_TESTIGO_INDEPENDIENTE`) | Nunca se restaura a ciegas con el diario antiguo incluido en el paquete ni se afirma que un diario es el último sin verificación. Únicamente se permite **inspección aislada de solo lectura** (`completa-inspeccionar`), prohibiendo activar la instancia o exportar datasets `X/y`. |
| Diario externo o `.tfgprot` obsoleto (con HMAC válido) frente al diario vigente o al testigo independiente | **Bloqueado** | Si existe diario vigente, siempre prevalece como autoridad; si hay testigo independiente, el estado externo no puede quedar atrás en revisión, secuencia, generación ni cadena. |
| Reconstrucción en alojamiento nuevo mientras el original sigue activo en disco | **Bloqueado por defecto** | Impide dejar dos instancias operativas paralelas (*split-brain*). Exige restauración sobre el diario vigente o `--transferir-generacion` explícito que desactiva primero la generación original. |
| Diario incompleto (`secuencia < secuencia_copia`) o corrupto | **Bloqueado** | Imposible garantizar la continuidad criptográfica de la cadena de bloqueos. |
| Manipulación de un informe E2 individual, cabecera, componente o *path traversal* | **Rechazado** | Fallan la etiqueta AEAD, el inventario HMAC, las huellas SHA-256 o la firma HMAC individual de cada fila de `informes`. |
| Destino sobre custodia activa, carpeta OAuth, directorio no vacío, Git o OneDrive no autorizado | **Rechazado antes de escribir** | Nunca se sobrescriben archivos originales ni se extraen datos fuera de una raíz nueva y autorizada. |

---

## 7. Demostración reproducible de recuperación completa (datos ficticios)

El procedimiento completo de pérdida total del alojamiento original y reconstrucción íntegra en un soporte nuevo autorizado está automatizado y verificado en [`tests/test_p3b_copias_completas.py`](../../tests/test_p3b_copias_completas.py) (`test_demostracion_perdida_total_alojamiento_y_reconstruccion_completa_cli`):

1. Se inicializa una instancia `PREPRODUCCION` vacía con datos ficticios, 3 episodios, 4 informes E2 firmados, manifiesto congelado y configuración completa de Google Forms P2.
2. Mediante CLI se genera la clave independiente de copias, se crea el paquete cifrado `.tfgbkp` y se genera el sobre offline `.tfgkey` de la clave HMAC.
3. **Después** de crear la copia, se registra la retirada de un participante (que bloquea su episodio) y se exporta de forma independiente y cifrada el último estado de protección (`.tfgprot`) junto con su testigo verificable (`.json`) en un canal separado (`copia estado-proteccion-exportar`).
4. Se **elimina por completo** el directorio original de custodia (`shutil.rmtree`), simulando la pérdida irreversible del alojamiento.
5. En un soporte nuevo y sin disponer del `config.json` original:
   - Se recupera la clave HMAC original desde `.tfgkey` (`copia clave-hmac-recuperar --frase-stdin --huella-esperada ... --confirmar`).
   - Se comprueba que intentar verificar `.tfgprot` **sin** `--testigo-proteccion` queda bloqueado (código `2`).
   - Se comprueba que los archivos auténticos con `--estado-proteccion` + `--testigo-proteccion` tampoco permiten activar: `INTEGRIDAD_EXTERNA_OK_ACTUALIDAD_NO_ACREDITADA`. La simulación y la restauración operativa se bloquean sin crear destino.
6. Se permite únicamente inspección aislada de la copia cifrada, comprobando firmas E2 sin activación ni exportación. La prueba de restauración con el diario vigente, incluida la exclusión del episodio retirado de X/y, permanece en las pruebas de restauración nominal y transferencia controlada.
