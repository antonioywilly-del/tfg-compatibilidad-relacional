# R1.2 · Arquitectura definitiva del sistema de custodia y flujo de datos

**Adenda 02-01-2027.** Las garantías sobre ausencia de correo y las tres bases se refieren a E1–E3. El ensayo [E0](E0_CAPTACION_Y_DISTRIBUCION_INVITACIONES.md) mantiene aparte dos direcciones ficticias por solicitud, en un registro administrativo al que F4 no se conecta. E1 acredita la operación mediante referencias opacas. El circuito P4 original se conserva.

**Corte técnico consolidado:** 30-12-2026 (`cccc75e`, cierre P4) · **Sustituye como referencia vigente a:** `GESTOR_CUSTODIA_TEST_ARQUITECTURA.md` (P1), `CUSTODIA_PERSISTENTE.md` (E1) y `RECEPCION_FORMS_TEST.md` (E2).  
**Estado:** verificado en entorno `TEST` con datos ficticios · **PRODUCCIÓN BLOQUEADA**.

---

## 1. Explicación sencilla: cómo funciona por dentro

El sistema de custodia es una aplicación de escritorio local en Python que actúa como **muro de separación entre quién responde y qué responde**:

- **Nunca guarda nombres, correos ni códigos en claro.** Los códigos personales y de invitación solo se ven una vez al emitirlos; dentro de las bases de datos únicamente se almacenan huellas criptográficas (`HMAC-SHA-256`) calculadas con una clave externa de 32 bytes.
- **Divide los datos en tres bases SQLite independientes** para evitar mezclar identidades, respuestas y retiradas:
  1. **Base principal de custodia (`main`):** quién participa (por ID seudónimo), qué pareja forma, qué invitaciones y consentimientos están activos y qué retiradas o incidencias existen.
  2. **Diario externo de protección (`diario`):** registro encadenado con HMAC de todas las retiradas, revocaciones y propagaciones. Vive fuera de las copias E1 y sirve como freno automático para que nadie pueda restaurar una copia vieja y «resucitar» a una persona retirada.
  3. **Base separada de informes (`recepcion`):** guarda las respuestas validadas del formulario (`entrada`, `control`, `t0`, `t1`), pero **sin códigos ni identificadores de persona o episodio**.
- **Lee Google Forms en modo estrictamente solo lectura** (OAuth de escritorio) y solo después de comprobar que el formulario remoto coincide al 100 % con el manifiesto congelado (80 preguntas, 27 secciones y huella SHA-256).
- **Separa tajantemente los entornos:** `TEST` y `PREPRODUCCION` solo admiten datos ficticios; `PRODUCCION` está bloqueada por código.

---

## 2. Arquitectura general, capas y fronteras de acceso

Todas las acciones (menú interactivo y 22 subcomandos CLI) pasan por la misma capa de servicios para evitar reglas duplicadas. Ningún módulo científico ni de exportación lee directamente las tablas de identidad sin pasar por las reglas de custodia.

```mermaid
flowchart TD
  OP["Operador local (Windows) · Menú o CLI"] --> GEST["gestor.py (punto de entrada único)"]
  GEST --> SRV["servicios.py (casos de uso) + preflight.py (panel/preflight)"]
  GEST --> QRY["consultas.py (solo lectura sin huellas ni RAS)"]

  subgraph SEG["Frontera de configuración, entorno y seguridad"]
    CFG["config.py (aislamiento de rutas y entorno)"]
    SEGM["seguridad.py (ACL Windows, NTFS, BitLocker, PREPROD)"]
    REG["configs/entornos_forms_registry.json"]
  end

  SRV --> CFG
  SRV --> SEGM
  CFG --> REG

  subgraph EXT["Servicios externos (solo lectura autenticada)"]
    GFORMS["Google Forms API v1 (forms.get / responses.list)"]
    GCLI["google_forms_client.py + forms_manifest.py"]
    GFORMS --> GCLI
  end

  SRV --> GCLI
  GCLI --> REC["recepcion.py + forms_api.py + forms_hm.py"]

  subgraph SQL["Almacenamiento SQLite local (mismo volumen NTFS, carpetas separadas)"]
    MAIN["Base principal main (store.py + custodia_piloto.sql)"]
    DIARIO["Diario externo diario (cadena HMAC de retiradas/revocaciones)"]
    INF["Base privada recepcion (informes sin códigos ni IDs)"]
  end

  SRV --> MAIN
  MAIN <-->|"ATTACH BEGIN IMMEDIATE"| DIARIO
  REC <-->|"ATTACH + validación HMAC"| MAIN
  REC --> INF
  QRY --> MAIN

  subgraph PROT["Protección, retiradas y análisis"]
    BKP["copias_completas.py (.tfgbkp AES-256-GCM, .tfgkey, .tfgprot, testigo)"]
    VIDA["ciclo_vida.py (6 destinos de retirada, barrido Google, conservación)"]
    FLUJ["flujo_test.py + matriz_hm.py (49 cols X, y M05_025, M01, 4 pliegues + reserva)"]
  end

  SRV --> BKP
  SRV --> VIDA
  SRV --> FLUJ
  BKP --> MAIN
  BKP --> DIARIO
  BKP --> INF
  VIDA --> MAIN
  VIDA --> GCLI
  FLUJ --> MAIN
  FLUJ --> INF
```

---

## 3. Componentes y dependencias técnicas

### Dependencias del sistema

- **Runtime:** Python 3.12+ (entorno `.venv` del repositorio) y SQLite `>= 3.37` (soporte para tablas `STRICT` y columnas generadas).
- **Criptografía estándar:** `hmac`/`hashlib` (`HMAC-SHA-256`, `SHA-256`, `Scrypt` RFC 7914) y **AES-256-GCM** (NIST SP 800-38D) mediante PyCA `cryptography` o OpenSSL 3.x del propio Python (`libcrypto`). Sin criptografía casera.
- **Análisis y validación de datos:** `pandas` y `scikit-learn` (`GroupKFold` determinista sin barajar). No utiliza FastAPI ni LightGBM (fuera del alcance del anteproyecto).

### Mapa de módulos activos y qué hace cada uno

| Capa | Módulos principales | Qué responsabilidad cumple |
| --- | --- | --- |
| **Entrada y panel** | `src/tfg/custodia/gestor.py`, `preflight.py`, `consultas.py` | Menú interactivo en español, 22 subcomandos CLI, panel agregado sin datos sensibles y diagnóstico `preflight` (`APTO`, `BLOQUEADO`, `PENDIENTE`, `NO VERIFICABLE`). |
| **Servicios y configuración** | `src/tfg/custodia/servicios.py`, `config.py`, `seguridad.py` | Orquestación de operaciones, validación de entorno (`TEST`/`PREPRODUCCION`/`PRODUCCION`), aislamiento de 8 directorios y comprobación de volumen/ACL/BitLocker en Windows. |
| **Custodia núcleo (E1)** | `src/tfg/custodia/store.py`, `configs/custodia_piloto.sql` | Esquema `STRICT` inmutable, claves externas de 32 B, diario de protección HMAC, roles explícitos `H`/`M`, control `Q14`, copias E1 y restauración base. |
| **Google Forms y recepción (E2 + P2)** | `src/tfg/data/forms_manifest.py`, `google_forms_client.py`, `forms_api.py`, `forms_hm.py`, `forms_consent.py`, `src/tfg/custodia/recepcion.py` | Manifiesto congelado v2 (SHA-256), cliente OAuth de solo lectura, detección de ediciones reales (tolerando el truncamiento a ms de `createTime`), cuarentena e ingesta en `informes.sqlite`. |
| **Contrato y matriz analítica (E3 + `v0.2-hm`)** | `src/tfg/custodia/flujo_test.py`, `src/tfg/evaluation/matriz_hm.py`, `src/tfg/data/{contract_hm,scoring,temporal,target_candidates}.py`, `src/tfg/features/hm_derived.py`, `src/tfg/evaluation/splits.py` | Reglas *fail-closed*, calendario civil 3–12 meses, puntuación TIPI/ECR-12/RAS-7, 50 derivados T0, proyección a 49 columnas de `X`, cálculo de `M05_025`/`M01`, particiones por componentes y sello `vigente_test`. |
| **Copias y ciclo de vida (P3-B/C)** | `src/tfg/custodia/copias_completas.py`, `ciclo_vida.py` | Copias completas cifradas `.tfgbkp`, sobres `.tfgkey`, estado `.tfgprot`, testigo HMAC, bloqueo sin diario vigente, retirada en 6 destinos, correspondencia cifrada `responseId` y política de conservación. |

---

## 4. Modelo de almacenamiento SQLite y separación de directorios

Todas las operaciones críticas usan transacciones `BEGIN IMMEDIATE` con `journal_mode=DELETE`, `synchronous=FULL`, `PRAGMA foreign_keys = ON` y triggers `BEFORE UPDATE/DELETE` que impiden borrar o alterar registros históricos desde conexiones ordinarias.

### 4.1. Las tres bases SQLite y sus tablas

| Base SQLite | Tablas y vistas creadas | Qué guarda y qué NO guarda |
| --- | --- | --- |
| **1. Base principal (`main`)** | **Núcleo E1 (`custodia_piloto.sql`):** `instancia`, `personas`, `pares`, `episodios`, `miembros`, `invitaciones`, `consentimientos`, `envios`, `incidencias`, `retiradas`, `propagaciones` + vistas `bloqueos`, `invitaciones_abiertas`, `autorizadas`, `control_episodio`.<br>**Recepción E2 (`recepcion.py`):** `forms_control`, `forms_historial`, `forms_cuarentena`.<br>**Gestor P1–P3 (`servicios.py`):** `gestor_notas_incidencia`, `gestor_sync_google`, `gestor_vinculo_entorno`.<br>**Ciclo de vida P3-C (`ciclo_vida.py`):** `gestor_correspondencia_remota`, `gestor_propagacion_p3c`, `gestor_reemplazos_exportacion`, `gestor_verificacion_google_p3c1`. | Guarda IDs internos de 32 caracteres, huellas HMAC de códigos, estados, sellos y correspondencias cifradas (`AES-256-GCM`). **Nunca** guarda respuestas del cuestionario ni códigos en claro. |
| **2. Diario externo (`diario`)** | `diario.control`, `diario.hechos` (`store.py`). | Guarda la cadena HMAC inmutable de retiradas, revocaciones, propagaciones y número de secuencia/revisión de la instancia. Sirve para reaplicar bloqueos al restaurar una copia anterior y bloquear retrocesos. |
| **3. Informes aceptados (`recepcion`)** | `recepcion.identidad`, `recepcion.informes` (`recepcion.py`). | Guarda únicamente las respuestas validadas (`entrada`, `control`, `t0`, `t1`) enlazadas por `revision` opaca y selladas individualmente con HMAC. **Nunca** contiene códigos, `person_id`, `relationship_id` ni `responseId`. |

### 4.2. Separación física de carpetas y aislamiento de entornos

`ConfigCustodia` (`src/tfg/custodia/config.py`) exige que **todas las carpetas operativas sean distintas y no anidadas entre sí**, fuera de Git, fuera de OneDrive, sin rutas UNC (`\\...`), sin enlaces simbólicos ni *junctions*:

- **Mismo volumen local NTFS (requerido para `ATTACH DATABASE` transaccional):** `base/`, `diario/`, `informes/`.
- **Carpetas independientes (mismo equipo o canal separado):** `clave/` (clave HMAC de 32 B), `copias/` (`.tfgbkp`, `.sqlite`+`.mac`), `lotes/` (descargas temporales JSON), `exportaciones/` (paquetes `X`/`y`/pliegues), `temporales/` (obligatoria en `PREPRODUCCION` y `PRODUCCION`) y carpeta OAuth separada para credenciales y token de Google.
- **Separación de entornos (`P3-A`):**
  - **`TEST`:** operativo, datos ficticios, prefijo `TEST-*`, contrato `0.2.0-hm-draft / custodia-v1-TEST`.
  - **`PREPRODUCCION`:** operativo, datos ficticios con requisitos equivalentes a producción (`instancia_id`, clave exclusiva y `dir_temporales` obligatorios), prefijo `PREPROD-*`.
  - **`PRODUCCION`:** **bloqueada por código** (`0.2.0-hm-draft / custodia-v1-PRODUCCION-BLOQUEADA`). Ningún ajuste informal del JSON habilita producción.
  - Al inicializar una base vacía se graba un sello inmutable `gestor_vinculo_entorno`; `validar_aislamiento_entre_configs` verifica además que dos entornos no compartan carpetas, `form_id`, `instancia_id` ni clave HMAC.

---

## 5. Flujo de recepción desde Google Forms, vinculación y exportación

El diagrama siguiente muestra el recorrido completo desde la lectura autenticada hasta la generación del paquete analítico sellado (`X.csv`, `y.csv`, `M01.csv` y pliegues).

```mermaid
sequenceDiagram
  autonumber
  participant Op as Operador (gestor.py)
  participant Man as forms_manifest.py
  participant GAPI as Google Forms API (OAuth solo lectura)
  participant Rec as recepcion.py + forms_hm.py
  participant Cust as SQLite main + diario
  participant Inf as SQLite informes (sin IDs)
  participant Fluj as flujo_test.py + matriz_hm.py

  Op->>Man: Comprobar entorno, registro y manifiesto congelado (SHA-256)
  Man->>GAPI: GET forms.get (solo estructura)
  GAPI-->>Man: 80 preguntas, 27 secciones, saltos por opción
  Man-->>Op: Si hay cualquier cambio estructural -> BLOQUEAR antes de leer respuestas
  Op->>GAPI: GET responses.list (todas las páginas, solo lectura)
  GAPI-->>Rec: Lote completo de respuestas con responseId y marcas temporales
  Rec->>Cust: Resolver huella HMAC del código de invitación y verificar consentimiento
  Note over Rec,Cust: Negativas y códigos inválidos se cuentan sin enlazar persona.<br/>Ediciones reales (>= 1 ms o cambio) y reenvíos van a forms_cuarentena.
  Rec->>Inf: Guardar solo respuestas aceptadas (entrada, control, t0, t1 + firma HMAC)
  Rec->>Cust: Confirmar envío, revisión y correspondencia cifrada AES-256-GCM
  Op->>Fluj: Exportar paquete analítico en carpeta nueva
  Fluj->>Cust: Consultar episodios CANDIDATA_CONDICIONAL (excluye RETIRADA, Q14 y REVISION)
  Fluj->>Fluj: Calcular componentes conexas (antes del filtro Q) y reglas T0/T1
  Fluj->>Inf: Leer informes autorizados de los episodios elegibles
  Fluj->>Fluj: Proyectar 49 columnas X, calcular M05_025 y M01, crear reserva + 4 pliegues
  Fluj-->>Op: Publicar matriz/, desarrollo/ y control/ con sello HMAC (vigente_test)
```

**Protecciones clave del flujo:**
- **Idempotencia:** repetir un barrido completo reconoce las respuestas ya procesadas (`repetidas`, `0 altas nuevas`) sin duplicar registros.
- **Corte de red o token caducado:** un fallo en mitad de la paginación aborta sin guardar importaciones parciales ni declarar ausencias falsas.
- **Vigencia automática:** `vigente_test(sesion, directorio)` recalcula la firma del paquete vinculada al estado del diario; cualquier retirada posterior o cambio de entorno invalida las exportaciones anteriores.

---

## 6. Retiradas, copias cifradas y recuperación (reglas P3-B.2 y P3-C.1)

El sistema contempla dos circuitos críticos de protección: cómo propagar una retirada en los **seis destinos** y cómo respaldar/restaurar sin romper nunca el bloqueo de retiradas.

```mermaid
flowchart TD
  subgraph RET["Circuito de retirada en 6 destinos (ciclo_vida.py)"]
    R0["Solicitud verificada por código personal o invitación"] --> R1["Registrar retirada en main + diario.hechos (bloqueo inmediato)"]
    R1 --> R2["Exportaciones antiguas quedan INVÁLIDAS ante vigente_test"]
    R1 --> R3["Localizar responseId desde correspondencia cifrada AES-256-GCM"]
    R3 --> R4["Eliminación individual manual en Google Forms (autorizada)"]
    R4 --> R5["Barrido OAuth de solo lectura (retirada google-verificar)"]
    R5 --> R6["Comprobante HMAC firmado + checklist manual (Sheets/Drive/papelera)"]
    R6 --> R7["Cierre trazable de los 6 destinos: CUSTODIA, RECEPCION_GOOGLE, TEMPORALES, ANALISIS, EXPORTACIONES, COPIAS"]
    R7 --> R8["Regenerar exportación limpia (X sin el episodio retirado)"]
  end

  subgraph BKP["Copias completas cifradas y restauración (copias_completas.py)"]
    B0["Instantánea coordinada de main + diario + informes + config + manifiesto"] --> B1["Paquete .tfgbkp cifrado con AES-256-GCM (sin clave HMAC ni tokens OAuth)"]
    B0 --> B2["Sobre .tfgkey (Scrypt + AES-256-GCM) + estado .tfgprot + testigo HMAC"]
    B1 --> B3{"¿Existe el diario vigente original?"}
    B3 -->|"Sí (diario vigente y consistente)"| B4["Restauración / transferencia controlada: nueva generación, reaplica retiradas y revocaciones"]
    B3 -->|"No (pérdida total del equipo/diario)"| B5["BLOQUEADO (P3-B.2): incluso con .tfgprot y testigo válidos; solo inspección aislada de solo lectura"]
  end
```

### Por qué se bloquea la restauración si falta el diario vigente (P3-B.2)

Un paquete `.tfgbkp`, un estado `.tfgprot` y un testigo HMAC pueden ser completamente auténticos y coherentes entre sí y, aun así, ser **anteriores a una retirada posterior**. Si se permitiera reactivar el sistema solo con ellos, se podrían reactivar datos de una persona que pidió retirarse. Por eso:
- **Con el diario vigente original:** se permite restaurar y transferir a una nueva generación (como se verificó en `P4.7c`), manteniendo `RETIRADA` intacta y sin que reaparezca ningún episodio excluido.
- **Sin el diario vigente original:** el gestor bloquea la activación operativa y las exportaciones (`INTEGRIDAD_EXTERNA_OK_ACTUALIDAD_NO_ACREDITADA`) y solo permite inspección aislada de solo lectura hasta que exista una autoridad externa antirretroceso aprobada.

---

## 7. Frontera con el prototipo legado `v0.1` y los módulos futuros

- **Aislamiento de `v0.1`:** `src/tfg/cli.py` y los módulos sintéticos iniciales (`schema.py`, `synthetic.py`, `pairs.py`) están completamente desconectados de `tfg.custodia` y rechazan datos reales.
- **Fases siguientes (`F4`–`F9`):** el sistema de custodia termina en la entrega verificada del paquete `matriz/` + `desarrollo/` + `control/`. El entrenamiento de modelos (`F4`–`F5`), el Estudio B visual (`F6`), el matching (`F7`), Modern Hopfield (`F8`) y la aplicación Streamlit (`F9`) consumen ese paquete sin acceder a la custodia de identidades.
