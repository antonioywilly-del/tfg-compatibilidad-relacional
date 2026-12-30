# Guía de usuario · Gestor operativo de custodia TFG (Entorno TEST)

> **Aviso de vigencia (30-12-2026 · R1):** esta guía corresponde al **Bloque P1** (46 columnas, sin Google Forms API ni comandos P3). Para la operativa diaria vigente (`TEST` y `PREPRODUCCION`, menú ampliado, `panel` y `preflight`), consulta [P3_D_MANUAL_Y_PREPARACION.md](../../04_formulario_y_custodia/P3_D_MANUAL_Y_PREPARACION.md) y [README.md](../../04_formulario_y_custodia/README.md).

> **Alcance estricto:** esta herramienta opera **exclusivamente en entorno `TEST` con datos ficticios**. Rechaza de forma automática cualquier intento de configuración `REAL` o `PRODUCCION`, no se conecta a Google Forms ni usa credenciales OAuth, no envía correos ni notificaciones y no habilita recogida con personas reales.

Esta guía explica paso a paso cómo arrancar el gestor en Windows, gestionar participantes, parejas, episodios e invitaciones, recibir lotes ficticios, revisar el seguimiento, tramitar incidencias y retiradas, exportar datasets `X`/`y`, comprobar su vigencia y realizar copias firmadas y restauraciones sin editar manualmente SQLite, hojas Excel ni scripts internos.

---

## 1. Requisitos previos en Windows

1. Repositorio del proyecto en disco local (por ejemplo `D:\TFG`) con el entorno virtual `.venv` ya preparado en **Python 3.12** y el paquete `tfg` instalado en modo editable (`pip install --no-deps --no-build-isolation -e .`).
2. Una **carpeta local externa** fuera del repositorio Git y fuera de OneDrive o carpetas de red UNC para alojar la custodia de ensayo, por ejemplo:
   `C:\CustodiaTFG_TEST\sesion_01`
3. No hace falta instalar un segundo entorno, bases de datos adicionales ni servidores web.

Comprobación rápida en PowerShell:

```powershell
Set-Location -LiteralPath 'D:\TFG'
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m tfg.custodia.gestor --help
```

---

## 2. Cómo abrir el gestor

Hay **dos vías equivalentes** (ambas invocan los mismos servicios internos):

### A. Lanzador de Windows (menú interactivo)

Haz doble clic sobre `INICIAR_CUSTODIA_TEST.cmd` en la raíz del repositorio o ejecútalo desde PowerShell:

```powershell
Set-Location -LiteralPath 'D:\TFG'
.\INICIAR_CUSTODIA_TEST.cmd
```

Si ya tienes un archivo JSON de configuración externo, puedes abrir directamente con esa sesión cargada:

```powershell
.\INICIAR_CUSTODIA_TEST.cmd --config "C:\CustodiaTFG_TEST\sesion_01\config_custodia_test.json"
```

### B. Entrada directa desde Python (menú o subcomandos CLI)

```powershell
# Menú interactivo
.\.venv\Scripts\python.exe -m tfg.custodia.gestor

# Ejemplo de subcomando CLI reproducible
.\.venv\Scripts\python.exe -m tfg.custodia.gestor panel --config "C:\CustodiaTFG_TEST\sesion_01\config_custodia_test.json"
```

---

## 3. Recorrido paso a paso desde el menú interactivo

Al arrancar verás el menú principal:

```text
GESTOR DE CUSTODIA TFG — TEST
 1. Abrir o inicializar custodia
 2. Gestión de participantes
 3. Gestión de parejas y episodios
 4. Invitaciones y consentimientos
 5. Recibir lote ficticio
 6. Panel de seguimiento
 7. Incidencias y revisiones
 8. Retiradas y propagaciones
 9. Procesar y exportar datasets
10. Copias y restauración
11. Consultar vigencia de una exportación
12. Ayuda / diagnóstico
 0. Salir
```

### Paso 1 · Inicializar una nueva custodia TEST (Opción `1` → `a`)

1. Elige `1` y después `a` (*asistente desde carpeta raíz externa*).
2. Confirma entorno `TEST` (cualquier otro valor como `PRODUCCION` o `REAL` será rechazado).
3. Introduce una carpeta absoluta externa a Git y a OneDrive (p. ej. `C:\CustodiaTFG_TEST\sesion_01`).
4. El asistente propone automáticamente carpetas separadas dentro del mismo volumen local para:
   - `base\custodia_test.sqlite` (base principal E1),
   - `diario\diario_proteccion.sqlite` (diario externo de retiradas, revocaciones y propagaciones),
   - `informes\informes_test.sqlite` (base privada de informes aceptados E2),
   - `clave\custodia_test.key` (clave aleatoria externa de 32 bytes; nunca se guarda dentro del JSON ni en logs),
   - `copias\`, `lotes\` y `exportaciones\`.
5. Confirma generar la clave de 32 bytes y crear la custodia. Se guardará `config_custodia_test.json` (sin secretos) y la sesión quedará abierta.

> **Plantilla de referencia:** puedes consultar `configs/custodia_gestor_test.template.json` o elegir `1` → `e` para ver la estructura sin datos ni claves.

### Paso 2 · Dar de alta y reconocer participantes (Opción `2`)

- **`2` → `a` (Alta nueva):** genera un identificador seudónimo interno (`person_id`) y muestra **una sola vez** el código personal estable (`P-XXXX-XXXX-XXXX-XXXX`).
  - No se solicitan ni almacenan nombres, DNI, correos, teléfonos ni género.
  - **Importante:** presentar un código personal permite enlazar episodios sucesivos, pero **no verifica por sí solo la identidad física** de quien lo presenta.
- **`2` → `b` (Reconocer existente):** introduce un código personal ya emitido (**entrada oculta** en consola interactiva, sin eco en pantalla) para recuperar el mismo `person_id` y consultar sus episodios sin crear una segunda identidad.
- **`2` → `c` (Listar):** muestra solo referencias seudónimas internas, rol fijado (si ya participó) y estado (`ACTIVA` / `RETIRADA_GLOBAL`).

### Paso 3 · Registrar parejas y episodios H/M (Opción `3`)

- **`3` → `a` (Nuevo episodio):** selecciona por número de lista o ID al participante en posición **`H`** y al participante en posición **`M`** (`DEC-072`).
  - Se distinguen **persona**, **par no ordenado** y **episodio de relación**.
  - Una persona puede participar en varios episodios con parejas distintas conservando su rol.
  - Si el mismo par ya tiene otro episodio registrado, **se conservan todos** y pasan automáticamente a estado **`REVISION_Q14`** sin elegir por satisfacción ni por orden de llegada.
  - Al confirmar se emiten **dos invitaciones individuales** (`XXXX-XXXX-XXXX`), que se muestran **una única vez** en pantalla junto con las instrucciones de entrega privada. No se guardan en claro ni se envían correos.
- **`3` → `b` / `c` / `d`:** consulta pares canónicos (marcando `Q14`), listado de episodios y detalle seguro de un episodio concreto.

### Paso 4 · Gestionar invitaciones y consentimientos (Opción `4`)

- **`4` → `a`:** lista invitaciones y estados (`VIGENTE`, `REVOCADA`, `BLOQUEADA_RETIRADA`, `CUARENTENA`) sin revelar jamás el código en claro.
- **`4` → `b` (Revocar):** revoca una invitación abierta por su `invitation_id` (útil si el participante perdió el código) con confirmación explícita. Los códigos perdidos nunca se recuperan ni reconstruyen.
- **`4` → `c` (Reemitir):** tras revocar la anterior, emite una invitación nueva con trazabilidad, que requiere nueva evidencia de consentimiento.
- **`4` → `d` (Consultar consentimientos):** muestra existencia, versión, ámbito, vigencia `[desde, hasta)` y estado (`NO_RECIBIDO`, `VALIDO`, `NEGATIVO`, `CADUCADO`, `RETIRADO`, `EN_CUARENTENA`), además del resumen de negativas e insuficientes (`SIN_EVIDENCIA`) registradas en recepción.
- **`4` → `e` (Simulación `SOLO_SIMULACION_TEST`):** disponible únicamente para demostraciones de ensayo con versiones `TEST-*` y confirmación expresa; nunca sustituye la evidencia procedente del formulario.

### Paso 5 · Recibir un lote JSON ficticio (Opción `5`)

1. Copia el archivo JSON ficticio (con estructura `{manifiesto, formulario, paginas}` conforme al contrato Forms TEST) dentro de tu carpeta externa `lotes\` o indica su ruta absoluta externa.
2. El gestor valida primero el manifiesto (`entorno=TEST`, `perfil=GIT`, prefijos `TEST-*`, 80 preguntas por ID) y muestra cuántas páginas y respuestas contiene antes de ejecutar.
3. Al confirmar, ejecuta `recibir_test` de forma transaccional y muestra el resumen: leídas, altas, repetidas, ediciones en cuarentena, reenvíos, negativas, sin evidencia, códigos inválidos/revocados, incidencias nuevas y episodios afectados.
4. Repetir el mismo lote dos veces produce **0 altas nuevas** y contabiliza todas las respuestas como repetidas.

### Paso 6 · Panel de seguimiento (Opción `6`)

Muestra cifras agregadas directamente desde las tablas reales del backend (participantes, pares, Q14, episodios por estado, invitaciones válidas/revocadas/cuarentena, respuestas recibidas, pendientes estimadas, incidencias, retiradas y vigencia de exportaciones conocidas). Permite abrir el detalle seguro de un episodio concreto sin exponer códigos, respuestas sensibles ni puntuaciones RAS.

Recuerda distinguir siempre:
- **`CANDIDATA_CONDICIONAL`:** dos envíos válidos sin bloqueos en custodia.
- **Episodio elegible (`ELEGIBLE_TEST`):** supera concordancia H/M, RAS 7/7, T0 y filtros de exportación.
- **Dataset exportable vigente:** paquete completo cuyo sello pasa `vigente_test`.

### Paso 7 · Incidencias y revisiones (Opción `7`)

- **`7` → `a`:** lista incidencias con filtro opcional por episodio y estado (`ACTIVA`, `EN_REVISION`, `RESUELTA`) y motivo sanitizado.
- **`7` → `b`:** registra una incidencia administrativa con confirmación, código de motivo controlado y anotación breve sanitizada (rechaza automáticamente códigos, correos, DNI, teléfonos, claves o rutas). Repetir el mismo evento conserva la idempotencia sin duplicar registros.
- **`7` → `c`:** actualiza o resuelve incidencias administrativas. **Límites protegidos:**
  - Las incidencias `EDICION` (cuarentena) y `Q14` no pueden cerrarse como `RESUELTA` sin una regla aprobada (solo admiten `EN_REVISION`).
  - Cerrar administrativamente una incidencia **nunca rehabilita** una respuesta en cuarentena, una retirada ni un bloqueo Q14.

### Paso 8 · Retiradas y propagaciones (Opción `8`)

1. Elige `8` → `a` (retirada de un episodio concreto) o `8` → `b` (retirada global de una persona).
2. Revisa la previsualización de episodios que quedarán bloqueados y confirma solo tras comprobar la solicitud simulada.
3. El registro aplica un **bloqueo lógico** en base y diario (no borra archivos, formularios ni copias históricas automáticamente) y confirma solo `CUSTODIA`. Los destinos `RECEPCION`, `ANALISIS` y `EXPORTACIONES` quedan pendientes.
4. Cualquier exportación anterior queda **invalidada** automáticamente ante `vigente_test`.
5. Solo después de verificar el efecto real en otro destino, registra su confirmación mediante `8` → `d`.

### Paso 9 · Procesar y exportar datasets `X`/`y` y comprobar vigencia (Opciones `9` y `11`)

1. En la opción `9`, elige el lote TEST completo y un nombre de carpeta nuevo dentro de `exportaciones\`.
2. El gestor ejecuta `ejecutar_test` (reutilizando `matriz_hm.py` y `target_candidates.py`: 29 predictores relacionales T0 → 46 columnas en `matriz/X.csv`, `matriz/y.csv` con `M05_025` provisional, `matriz/M01.csv`, `desarrollo/pliegue_1`–`4` y `control/` con elegibilidad, particiones, ajustes, linaje, resumen y sello).
3. Comprueba inmediatamente la vigencia mediante `vigente_test`.
4. En cualquier momento posterior puedes comprobar si una exportación sigue vigente con la **opción `11`** (si hubo una retirada o modificación posterior, marcará `INVALIDADA_O_NO_VIGENTE` para impedir su reutilización).

### Paso 10 · Copias firmadas y restauración (Opción `10`)

- **`10` → `a` (Crear copia):** usa `Custodia.copia` para generar una copia firmada (`.sqlite` + `.sqlite.mac`) de la **base principal E1 únicamente** (nunca copies una base abierta con el Explorador de Windows).
  - **Importante:** una copia E1 **no incluye** el diario de protección ni la base de informes E2.
- **`10` → `b` (Verificar copia):** comprueba firma `.mac`, integridad SQLite, cadena HMAC del diario y correspondencia exacta de revisiones y firmas HMAC de todos los informes de `informes`.
- **`10` → `c` (Restaurar hacia destino nuevo):** exige confirmación explícita, destino nuevo inexistente en una carpeta separada (no anidada) y coherencia criptográfica previa y transaccional con diario e informes. Reaplica todas las retiradas, propagaciones y revocaciones posteriores del diario, desactiva la generación anterior y **bloquea la restauración antes de activar nada** si falta o se ha alterado algún informe (manteniendo activa la base original).

### Paso 11 · Cerrar y volver a abrir la misma custodia

1. Sal con la opción `0` (cierra limpiamente las conexiones SQLite).
2. Al volver a abrir el gestor más tarde, usa `1` → `c` e indica tu archivo `config_custodia_test.json` (o arranca con `.\INICIAR_CUSTODIA_TEST.cmd --config "C:\CustodiaTFG_TEST\sesion_01\config_custodia_test.json"`). Todos los participantes, episodios, incidencias, retiradas y controles persistirán exactamente donde los dejaste.

---

## 4. Ejecutar la demostración ficticia autosuficiente

Puedes comprobar todo el recorrido completo de extremo a extremo (sin datos ni claves deterministas) en una carpeta temporal externa nueva:

```powershell
Set-Location -LiteralPath 'D:\TFG'
$demo = Join-Path $env:LOCALAPPDATA ("Temp\TFG-demo-P1-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m tfg.custodia.gestor demo --raiz "$demo" --json
```

---

## 5. Subcomandos CLI equivalentes (resumen)

Todos los comandos aceptan `--json` para salida estructurada reproducible:

```powershell
# Inicializar custodia TEST nueva
.\.venv\Scripts\python.exe -m tfg.custodia.gestor init --raiz "C:\CustodiaTFG_TEST\s1" --generar-clave --json

# Alta y reconocimiento (código por stdin, nunca en argumentos)
.\.venv\Scripts\python.exe -m tfg.custodia.gestor participante alta --config "$cfg" --json
"P-XXXX-XXXX-XXXX-XXXX" | .\.venv\Scripts\python.exe -m tfg.custodia.gestor participante reconocer --config "$cfg" --codigo-stdin --json

# Episodio H/M, panel y detalle
.\.venv\Scripts\python.exe -m tfg.custodia.gestor episodio crear --config "$cfg" --h "<id_h>" --m "<id_m>" --json
.\.venv\Scripts\python.exe -m tfg.custodia.gestor panel --config "$cfg" --json

# Inspección y recepción de lote ficticio
.\.venv\Scripts\python.exe -m tfg.custodia.gestor lote inspeccionar --lote "C:\CustodiaTFG_TEST\s1\lotes\lote.json" --json
.\.venv\Scripts\python.exe -m tfg.custodia.gestor lote recibir --config "$cfg" --lote "C:\CustodiaTFG_TEST\s1\lotes\lote.json" --json

# Exportación X/y y consulta de vigencia
.\.venv\Scripts\python.exe -m tfg.custodia.gestor exportar --config "$cfg" --lote "C:\CustodiaTFG_TEST\s1\lotes\lote.json" --nombre "export_01" --json
.\.venv\Scripts\python.exe -m tfg.custodia.gestor vigencia --config "$cfg" --directorio "C:\CustodiaTFG_TEST\s1\exportaciones\export_01" --json

# Retirada, copia y restauración
.\.venv\Scripts\python.exe -m tfg.custodia.gestor retirada registrar --config "$cfg" --persona "<id>" --episodio "<ep>" --confirmar --json
.\.venv\Scripts\python.exe -m tfg.custodia.gestor copia crear --config "$cfg" --nombre "copia_01.sqlite" --json
.\.venv\Scripts\python.exe -m tfg.custodia.gestor copia restaurar --config "$cfg" --copia "C:\CustodiaTFG_TEST\s1\copias\copia_01.sqlite" --destino-nuevo "C:\CustodiaTFG_TEST\s1\base_rest\base.sqlite" --confirmar --actualizar-config --json
```
