# Arquitectura técnica · Gestor operativo de custodia (Bloque P1 · TEST)

> **Aviso de vigencia (30-12-2026 · R1):** este documento se conserva como **registro histórico del Bloque P1**. Para la arquitectura vigente y consolidada (`E1–E3` + `P1–P4`, Google Forms API, `PREPRODUCCION`, copias cifradas `.tfgbkp`, retiradas en 6 destinos y diagramas Mermaid), consulta [ARQUITECTURA_CUSTODIA_Y_FLUJO.md](../../04_formulario_y_custodia/ARQUITECTURA_CUSTODIA_Y_FLUJO.md).

**Corte vigente:** 28-12-2026 (`DEC-071`, `DEC-072`, `DEC-073`, Entregas E1–E3 y Bloque P1 / P1.1 / P1.2).  
**Entorno:** exclusivamente `TEST` con datos ficticios (`0` participantes reales, sin conexión a Google Forms API).

---

## 1. Separación de capas

El gestor se integra dentro del paquete `src/tfg/custodia/` sin crear una segunda base maestra, sin duplicar reglas científicas ni de custodia y sin sustituir la CLI sintética legada `v0.1` (`src/tfg/cli.py`). Tanto el menú interactivo como los subcomandos CLI delegan en la misma capa de servicios.

```mermaid
flowchart TD
  CMD["Lanzador Windows (INICIAR_CUSTODIA_TEST.cmd)"] --> UI["Punto de entrada único: src/tfg/custodia/gestor.py (Menú interactivo + Subcomandos CLI)"]
  UI --> SRV["Servicios operativos compartidos: src/tfg/custodia/servicios.py"]
  UI --> DEMO["Demostración ficticia reproducible: src/tfg/custodia/demo_test.py"]
  DEMO --> SRV
  SRV --> CFG["Configuración y validaciones TEST: src/tfg/custodia/config.py"]
  SRV --> QRY["Consultas seguras de solo lectura: src/tfg/custodia/consultas.py"]
  SRV --> E1["Backend E1: src/tfg/custodia/store.py + configs/custodia_piloto.sql"]
  QRY --> E1
  SRV --> E2["Backend E2: src/tfg/custodia/recepcion.py + src/tfg/data/forms_api.py"]
  SRV --> E3["Backend E3: src/tfg/custodia/flujo_test.py + src/tfg/evaluation/matriz_hm.py"]
  E2 --> ADAPT["Adaptadores v0.2-hm: forms_consent.py + forms_hm.py + temporal.py + scoring.py"]
  E3 --> CONTR["Contrato y Q provisional: contract_hm.py + hm_derived.py + target_candidates.py"]
```

---

## 2. Componentes nuevos y funciones reutilizadas

| Módulo | Responsabilidad | Reutilización del backend existente |
| --- | --- | --- |
| `src/tfg/custodia/config.py` | Validación estricta de `entorno == "TEST"`, separación de rutas externas, comprobación de volumen local, generación segura de clave externa de 32 bytes (`O_CREAT \| O_EXCL \| O_BINARY`) y persistencia JSON sin secretos. | Reutiliza `store._ROOT`, `store._ruta`, `store._exigir` y `ErrorCustodia`. |
| `src/tfg/custodia/consultas.py` | Interfaz de lectura segura sobre tablas y vistas reales de E1 y E2 (`personas`, `pares`, `episodios`, `miembros`, `invitaciones`, `consentimientos`, `envios`, `incidencias`, `retiradas`, `propagaciones`, `control_episodio`, `forms_control`, `forms_historial`, `forms_cuarentena`). Nunca lee ni devuelve huellas HMAC, códigos, respuestas brutas ni valores RAS. | Ejecuta dentro de `Custodia._transaccion()` y replica exactamente la precedencia de `Custodia.estado()` (retirada > Q14 > cuarentena/incidencia/reenvío > candidata condicional). |
| `src/tfg/custodia/servicios.py` | Casos de uso operativos 3.1–3.11: inicialización/apertura, diagnóstico, participantes, episodios H/M, invitaciones, consentimientos, inspección/recepción de lotes, panel, incidencias administrativas con anotación controlada, retiradas/propagaciones, exportación `X`/`y`, vigencia y copias/restauración. | Llama directamente a `Custodia.crear/abrir/restaurar/copia/alta/reconocer/nuevo_episodio/emitir/revocar/revocar_por_id/registrar_consentimiento/incidencia/actualizar_incidencia/retirar/confirmar_propagacion/propagaciones`, `recepcion.recibir_test`, `forms_api._contrato`, `flujo_test._leer`, `flujo_test.ejecutar_test` y `flujo_test.vigente_test`. |
| `src/tfg/custodia/store.py` *(extensión mínima)* | Añade únicamente `Custodia.revocar_por_id(invitation_id)` usando `_transaccion(eventos=True)` y `_evento("REVOCAR", ...)`, permitiendo revocar invitaciones abiertas cuando el participante perdió su código (ya que el gestor nunca guarda códigos en claro). | Conserva intactos el esquema `configs/custodia_piloto.sql`, triggers, `user_version=1` y las 28 pruebas E1. |
| `src/tfg/custodia/gestor.py` | Punto de entrada `python -m tfg.custodia.gestor` con menú interactivo de 12 opciones en español y subcomandos CLI equivalentes (`init`, `diagnostico`, `participante`, `par`, `episodio`, `invitacion`, `consentimiento`, `lote`, `panel`, `incidencia`, `retirada`, `exportar`, `vigencia`, `copia`, `demo`, `plantilla`). | No contiene SQL ni lógica de negocio duplicada; todas las acciones pasan por `servicios.py`. |
| `src/tfg/custodia/demo_test.py` | Demostración ficticia reproducible sin IDs ni claves deterministas y sin precargar tablas de Control ni Vinculación. | Construye un lote conforme a `forms_hm.load_forms_spec()` y `forms_consent`, ejecutando todas las operaciones a través de `servicios.py`. |
| `INICIAR_CUSTODIA_TEST.cmd` | Lanzador Windows en UTF-8 que usa `.venv\Scripts\python.exe` existente y muestra errores legibles sin cerrar la ventana bruscamente. | No instala dependencias ni crea otro entorno. |
| `configs/custodia_gestor_test.template.json` | Plantilla JSON de configuración TEST sin claves ni datos. | Alineada con `config.plantilla_configuracion()`. |

---

## 3. Reglas de rutas, almacenamiento y tabla de notas administrativas

1. **Separación física obligatoria sin solape ni anidamiento:** los siete directorios operativos (`base.parent`, `diario.parent`, `informes.parent`, `archivo_clave.parent`, `dir_lotes`, `dir_copias` y `dir_exportaciones`) deben ser **carpetas distintas y no anidadas** entre sí (`a != b`, `not a.is_relative_to(b)` y `not b.is_relative_to(a)`). Además, `ConfigCustodia` exige exactamente la versión vigente del contrato (`0.2.0-hm-draft / custodia-v1-TEST`), y `guardar_configuracion` exige extensión `.json` e impide escribir sobre cualquier archivo protegido o dentro de cualquier directorio protegido.
2. **Mismo volumen local para transacciones SQLite adjuntas:** `base.parent`, `diario.parent` e `informes.parent` deben residir en el mismo volumen (`st_dev`) para las operaciones `ATTACH DATABASE` con `journal_mode=DELETE` y `synchronous=FULL`.
3. **Exclusión de ubicaciones no seguras y permisos privados explícitos:** se rechazan rutas relativas, enlaces simbólicos, uniones de Windows (*junctions*), rutas UNC (`\\...`, `//...`), cualquier ruta bajo `D:\TFG` o cualquier ancestro con `.git`, y cualquier ruta bajo OneDrive (`OneDrive`, `OneDriveConsumer`, `OneDriveCommercial` o segmentos que empiecen por `onedrive`). En POSIX, `crear_directorio_privado`, `escribir_archivo_privado` y `generar_clave_archivo` aplican permisos explícitos `0o700`/`0o600` (`os.open(..., 0o600)` + `os.fchmod`/`os.chmod`) sin depender de `umask 077`, y en Windows se usa `O_BINARY` para escritura exacta; **en Windows la validación efectiva de ACL NTFS y cifrado de volumen (BitLocker) sigue pendiente de comprobación independiente**.
4. **Anotaciones administrativas controladas (`gestor_notas_incidencia`):**
   - Se crea de forma perezosa dentro de la misma base `main` como tabla `STRICT` con clave externa a `incidencias(incident_id)` y triggers `BEFORE UPDATE/DELETE` inmutables (sin crear una segunda base maestra ni estados paralelos).
   - Solo admite un catálogo cerrado `MOTIVOS_INCIDENCIA` y una nota opcional sanitizada (`<= 160` caracteres) que rechaza patrones de códigos personales, códigos de invitación, correos, DNI, teléfonos, cadenas hexadecimales de 64 caracteres y rutas Windows.
   - Las incidencias `EDICION` y `Q14` no pueden cerrarse administrativamente como `RESUELTA`; además, las vistas y triggers del backend impiden que cerrar cualquier incidencia rehabilite retiradas, cuarentenas de edición, reenvíos o bloqueos Q14.

---

## 4. Copias de seguridad, restauración y alcance real de E1

- `Custodia.copia` genera una copia firmada (`.sqlite` + `.sqlite.mac`) **exclusivamente de la base principal E1**. No incluye `diario` ni `informes`.
- Antes de restaurar hacia un destino nuevo (`restaurar_copia_base`), el gestor verifica en solo lectura:
  1. Firma HMAC `.mac` y clave configurada.
  2. `PRAGMA integrity_check` y `foreign_key_check` sobre copia y diario, toda la cadena HMAC de `diario.hechos` y los sellos internos de `diario.control` e `instancia`.
  3. Compatibilidad de instancia (`uuid`), `revision` igual y `secuencia_copia <= secuencia_diario`.
  4. **Consistencia criptográfica completa de E2:** si la copia contiene `forms_control`, exige que el archivo externo `informes` exista en el mismo volumen, supere `integrity_check` y `foreign_key_check`, coincida en identidad HMAC, contenga el **conjunto exacto de revisiones** de `forms_historial WHERE envio_id IS NOT NULL` y supere la **verificación HMAC individual de cada informe (`entrada`, `control`, `t0`, `t1`)** antes de activar una nueva generación. Si cualquier fila fue alterada (aunque conserve el recuento y la identidad), `verificar_copia_base` devuelve `compatible_restauracion=False` y bloquea la restauración sin desactivar la base original ni dejar un destino nuevo creado.
- Además, como defensa transaccional en profundidad, `Custodia.restaurar` exige obligatoriamente `archivo_informes` siempre que la copia contenga el esquema de recepción E2 (`forms_control`, `forms_historial` o `forms_cuarentena`) —manteniendo plena compatibilidad con copias E1 puras— y revalida las revisiones y firmas HMAC de `recepcion.informes` **dentro de la misma transacción `BEGIN IMMEDIATE` antes de confirmar `db.commit()`**, ejecutando `rollback()` antes de `DETACH DATABASE recepcion` ante cualquier fallo.
- `restaurar_copia_base` valida anticipadamente `ruta_config_actualizar` (`validar_destino_configuracion`) antes del commit SQLite. Si aun así la escritura del JSON falla después del commit, devuelve explícitamente `estado_restauracion="RESTAURADA_CONFIG_PENDIENTE"` con `base_activa` y el mecanismo verificable `recuperar_configuracion_restaurada` (menú `10 -> d` y CLI `copia recuperar-config`), sin presentar jamás una activación confirmada como cancelada.
- En consola interactiva, la entrada de códigos personales e invitaciones usa lectura oculta (`getpass.getpass`) para no dejarlos visibles en pantalla, y las interrupciones no prometen ausencia de cambios si ya hubo pasos confirmados antes del fallo.

---

## 5. Controles de seguridad y límites estrictos `TEST` vs. producción

| Control implementado en P1 (`TEST`) | Límite explícito (qué NO garantiza P1) |
| --- | --- |
| Bloqueo por código de cualquier entorno distinto de `TEST` (`PRODUCCION`, `REAL`, etc.). | No habilita recogida real ni sustituye la autorización institucional. |
| Rechazo de claves en configuración JSON o como argumentos CLI; los códigos sensibles se leen por `stdin`/prompt y solo se muestran una vez al emitirlos. | No protege frente a procesos con acceso al mismo intérprete o a la memoria de la sesión local. |
| Huellas HMAC-SHA-256 con clave externa de 32 bytes (`archivo_clave` o `TFG_CUSTODIA_HMAC_HEX`). | **HMAC no cifra las bases SQLite** ni autentica físicamente a la persona que presenta un código. |
| Filtros de rutas fuera de Git, OneDrive, UNC y enlaces/uniones. | **No certifican permisos NTFS, unidades de red mapeadas ni cifrado de volumen (BitLocker)** en Windows. |
| Bloqueo lógico de retiradas, invalidación de exportaciones mediante `vigente_test` y seguimiento de propagaciones pendientes. | No borra automáticamente archivos locales, copias históricas ni respuestas remotas en Google Forms. |
| Conservación intacta de `DEC-071`/`DEC-072`/`DEC-073`, `29 → 46` columnas T0, `M05_025`/`M01`, `q_sem=None`, `ratified=False` y particiones por componentes previas a $Q$. | No entrena modelos, no ratifica $Q$ ni avanza `T12.18`–`T12.21`. |

### Pendientes obligatorios para producción (fuera de Bloque P1)

1. **Conexión autenticada real a Google Forms API** (gestión segura de credenciales OAuth/cuenta de servicio institucional, alcance mínimo de lectura y auditoría de acceso).
2. **Entorno institucional autorizado UMA (`F2.07`)** con verificación independiente de permisos NTFS/POSIX, cifrado de volumen completo y custodia física/organizativa aprobada.
3. **Política independiente de copias de seguridad completas, cifrado en reposo y rotación/recuperación de claves** que cubra conjuntamente `base`, `diario`, `informes` y copia cifrada de la clave, además de controles externos frente a reversión simultánea de base y diario.
4. **Reglas aprobadas de resolución operativa** para ediciones remotas en cuarentena (`EDICION`), borrados remotos en Google Forms y criterios de resolución de pares repetidos (`Q14`), actualmente bloqueados de forma conservadora.
5. **Cierre del expediente ético A+B y ratificación metodológica del tutor** antes de habilitar cualquier recogida humana.
