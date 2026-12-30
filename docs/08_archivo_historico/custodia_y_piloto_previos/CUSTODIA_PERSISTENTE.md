# Entrega 1 · Custodia persistente de ensayo

> **Aviso de vigencia (30-12-2026 · R1):** guía **histórica de instalación de la Entrega 1** (el código ya está integrado en el repositorio Git). Para la arquitectura consolidada actual (`E1–P4`), consulta [ARQUITECTURA_CUSTODIA_Y_FLUJO.md](../../04_formulario_y_custodia/ARQUITECTURA_CUSTODIA_Y_FLUJO.md).

**Objetivo**. Sustituir en pruebas las funciones de identificación y control manual de los cinco libros. Esta entrega no migra libros, descarga lotes ni habilita el estudio con participantes. La única entrada prevista para la integración posterior es Forms A del perfil GIT, `PILOT_CSV_20261219.json`. El paquete se usa desde el repositorio editable con Python 3.12 y SQLite 3.37 o superior.

## Aplicación en Windows

Guarda el parche en Descargas y abre PowerShell. No es necesario instalar otra copia de Python ni crear un entorno paralelo.

```powershell
Set-Location 'D:\TFG'
$parche = Join-Path $HOME 'Downloads\TFG_Entrega_1.patch'
git status --short
git apply --check "$parche"
```

Si falla la comprobación, detente y conserva el mensaje de Git. No fuerces el parche. Si Git termina correctamente, continúa en la misma ventana.

```powershell
git apply "$parche"
if ($LASTEXITCODE -ne 0) { throw 'No se pudo aplicar la entrega' }
.\.venv\Scripts\python.exe -m pytest -q tests/test_custodia_store.py tests/test_custodia_piloto.py
git status --short
```

La primera prueba completa es ejecutar ese comando. Los casos crean sus claves y archivos ficticios en carpetas temporales de pytest, fuera del repositorio. No configures una clave para ejecutar los tests. La suite nueva tiene 21 casos. La anterior se conserva con su esquema de prueba original. Para ampliar el cotejo, sin entrenar modelos, ejecuta también las pruebas del contrato y de entrada.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_pilot_entry.py tests/test_contract_hm.py tests/test_satisfaccion_global.py tests/test_qa_forms_pilot.py
```

| Archivo | Cambio |
| --- | --- |
| `configs/custodia_piloto.sql` | Sustituye el esquema de ensayo en memoria por el esquema persistente para bases nuevas. |
| `src/tfg/custodia/__init__.py`, `src/tfg/custodia/store.py` | Proporcionan `Custodia` y `ErrorCustodia`. |
| `tests/test_custodia_store.py` | Ensayos de integridad, privacidad, concurrencia, restitución y contrato H/M. |
| `tests/fixtures/custodia_piloto_legacy.sql` | Copia exacta del antiguo esquema del prototipo. |
| `tools/custodia_piloto.py` | Solo cambia la ruta del esquema de sus pruebas históricas. |
| `docs/04_formulario_y_custodia/CUSTODIA_PERSISTENTE.md` | Esta guía. |

El parche se preparó sobre los dos archivos existentes que F01.1 cotejó con la revisión pública `59f417b`. Los diez archivos modificados localmente quedan fuera del parche. Se conservan v043 y la CLI v0.1. La documentación local de decisiones tiene prioridad para DEC-071, DEC-072 y DEC-073.

## Arquitectura mínima

```text
persona ─┐
         ├─ par canónico ── episodios ── miembros H/M ── invitaciones
persona ─┘                                     │              │
                            retiradas y bloqueos       evidencias ── referencias de envío
                                     │
                       propagaciones y diario externo
```

- El código personal estable permite reconocer a una persona en más de un episodio. Los códigos de invitación se generan por persona y episodio. Ambos se devuelven al emitirlos. Se persiste únicamente su HMAC-SHA-256 con separación de dominios. Los ID internos se generan de forma independiente.
- El orden canónico de los dos ID identifica al par. Los roles del Estudio A se reciben explícitamente por miembro conforme a DEC-072. El contrato reutiliza `ROLES_HM` y `INVITATION_CODE_RE`. Dos claves externas diferidas exigen H y M al confirmar. No puede cambiarse el rol de una misma persona entre episodios.
- El alta de par, episodio, miembros e invitaciones forma una única transacción. Si falla la segunda invitación, se revierte todo el alta. Un índice parcial impide dos invitaciones vigentes por miembro y episodio. Se conserva la huella al revocar. La reemisión requiere una revocación previa y evidencia nueva.
- Q14 conserva cada episodio y marca todos los del par repetido en `REVISION_Q14`. Un episodio con otra pareja se evalúa por separado. Una retirada tiene prioridad. El registro privado resuelve identidad, por lo que puede resolver miembros de episodios en revisión. El consumidor debe comprobar el estado del episodio antes de incluirlo.
- La evidencia de consentimiento contiene ámbito `ESTUDIO_A`, identificador de versión del aviso, decisión y vigencia [desde, hasta). Se usan fechas con zona convertidas a segundos UTC. Ausencia de fecha final significa vigencia abierta. Se rechazan evidencias previas a la emisión, fechas futuras de inicio y retrocesos. En empate prevalece la negativa. Una nueva aceptación no legitima un envío que apuntaba a otra evidencia.
- `envios` guarda una referencia opaca y la evidencia asociada. No acepta respuestas del cuestionario. La misma referencia se rechaza al repetirla. Dos distintas para un miembro implican revisión sin seleccionar una. La resolución de ediciones nativas corresponde a la siguiente entrega.
- `incidencia` usa el tipo controlado, una referencia de evento estable y el episodio opcional. Repetir esa combinación conserva el mismo ID y el estado, incluso si ya está resuelta. No uses número de fila ni nombre del fichero como identidad del evento.
- `CANDIDATA_CONDICIONAL` exige dos referencias, una por miembro, con evidencia válida, sin alertas vinculadas abiertas ni exclusiones detectadas aquí. Quedan pendientes los controles temporales, de elegibilidad y de calidad. Este estado nunca asigna Q.

## Uso privado con material ficticio

Para una prueba de persistencia fuera de pytest, prepara previamente directorios locales privados distintos para base, diario, copias y clave. La base y el diario deben estar en el mismo volumen para las transacciones adjuntas. Reserva para la clave un directorio diferente. Usa rutas absolutas y evita Git, medios compartidos y cualquier sincronización. El módulo rechaza rutas conocidas de OneDrive, repositorios Git y ubicaciones de red UNC. En POSIX exige directorio de propietario exclusivo y archivos privados. En Windows hay que verificar los permisos NTFS, las unidades de red asignadas y el cifrado del volumen por separado. Los filtros de ruta no certifican los permisos efectivos.

Para la aplicación, la clave se lee como 32 bytes binarios exactos en `archivo_clave` o, al omitir ese argumento, como 64 caracteres hexadecimales en `TFG_CUSTODIA_HMAC_HEX`. Nunca pegues la clave en scripts, argumentos de consola, Git, chats o informes. Debe conservarse de forma segura entre ejecuciones. HMAC no cifra la base ni autentica a la persona que presenta un código. La recuperación de la clave y la política de rotación requieren un procedimiento separado.

Ejemplo para una sesión privada con las rutas externas ya definidas. Las pruebas automatizadas contienen el ejemplo ejecutable completo.

```python
from tfg.custodia import Custodia
from tfg.data.forms_hm import resolve_invitation

with Custodia.crear(base, diario, archivo_clave=clave) as s:
    h = s.reconocer(s.alta())
    m = s.reconocer(s.alta())
    episodio, invitaciones = s.nuevo_episodio({"M": m, "H": h})
    registro = s.registro(version="TEST-1")
    for rol, codigo in invitaciones.items():
        evidencia = s.registrar_consentimiento(codigo, decision=True, version="TEST-1")
        assert resolve_invitation(codigo, registro) == ({"H": h, "M": m}[rol], episodio, rol)
        s.registrar_envio(codigo, evidencia=evidencia, referencia="ensayo-" + rol)
    assert s.estado(episodio) == "CANDIDATA_CONDICIONAL"
    s.copia(copia)

with Custodia.abrir(base, diario, archivo_clave=clave) as s:
    retirada = s.retirar(h, episodio=episodio)
    assert s.propagaciones(retirada) == {"CUSTODIA"}

with Custodia.restaurar(copia, destino_nuevo, diario, archivo_clave=clave) as s:
    assert s.estado(episodio) == "RETIRADA"
    assert invitaciones["M"] not in s.registro()
```

La llamada a `registrar_consentimiento` es un límite de confianza. Solo registra decisiones ya verificadas. La entrega 2 aportará la vinculación a la revisión nativa de Forms. El código de ejemplo simula ambas decisiones. `registro(version=...)` comprueba la versión del aviso que corresponda al lote. Sin versión, resuelve cualquier evidencia del estudio actualmente vigente. La interfaz permite pertenencia y consulta puntual. El registro deja de funcionar al cerrar la sesión. No es una lista para entregar a analistas ni una frontera de seguridad frente a procesos con acceso al mismo intérprete.

## Retirada y recuperación

1. Tras verificar la solicitud, usa `retirar(persona, episodio=...)` o `retirar(persona)` para alcance global. Se bloquea el enlace de los dos miembros de cada episodio afectado. Una retirada global impide altas nuevas de esa persona. El resto de registros independientes del otro miembro queda intacto.
2. El sistema anota únicamente `CUSTODIA` de forma automática. Una vez comprobado el efecto en cada destino, usa `confirmar_propagacion(retirada, destino)` con `RECEPCION`, `ANALISIS` o `EXPORTACIONES`. Consultar `propagaciones(retirada)` permite identificar destinos pendientes. Marcar una confirmación no borra archivos ni ejecuta operaciones externas.
3. `copia(ruta_nueva)` genera la base principal y su firma contigua `.mac`. Mantén el diario actual fuera del ciclo de restauración y protegido ante pérdida. Renueva la copia después de cambios ordinarios. No copies una base abierta con el explorador.
4. Detén el trabajo sobre la base de origen. Usa `restaurar(copia, destino_nuevo, diario_actual, ...)`. Se comprueban firma, instancia, integridad, claves externas y secuencia autenticada. Se reaplican las retiradas, revocaciones y propagaciones posteriores dentro de la transacción. Al confirmar, la generación anterior queda desactivada, incluidas las sesiones abiertas. En adelante usa el nuevo destino.
5. Si faltan el diario, la clave o la firma, hay divergencias o la copia es anterior a cambios que el diario no reconstruye, se rechaza la recuperación. Por ejemplo, una negativa, un alta o una incidencia posterior exige una copia más reciente o una conciliación independiente. No regeneres un diario vacío para sortear el bloqueo.

La base y el diario usan transacciones SQLite con `BEGIN IMMEDIATE`, `journal_mode=DELETE` y `synchronous=FULL`. El diario se adjunta y solo replica eventos de protección. No es otro sistema de gestión. La reversión conjunta de base y diario a una versión antigua coherente requiere un control de vigencia independiente para poder detectarse. Esta entrega no protege por sí sola frente a la pérdida de todo el volumen ni frente a un administrador que pueda sustituir los archivos y acceder a la clave.

## Límites de la entrega

La entrega 2 conectará `forms_consent.py` y `forms_hm.py` con `responseId` y `lastSubmittedTime`, resolverá reenvíos, ediciones, estados y rutas S15, y filtrará Q14 antes de procesar un lote. Los mensajes de los adaptadores anteriores requieren sanitización en ese límite. La entrega 3 comprobará el flujo con un lote ficticio externo, T0/T1, derivados, objetivos y particiones por componentes. Se mantienen M05_025 principal provisional, M01 de referencia, PLS-SEM exploratorio y `q_sem=None` en la ingesta. Aquí no se altera ninguna regla de puntuación ni se entrena ningún modelo.

Este ensayo no acredita autorización, validación con personas, ni idoneidad institucional de almacenamiento, plazos o intervención de custodios. Esas decisiones y los controles efectivos de acceso siguen sujetos a revisión.
