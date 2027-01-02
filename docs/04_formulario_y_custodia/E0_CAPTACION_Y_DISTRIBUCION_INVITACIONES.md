# E0 · Captación y distribución de invitaciones

**02-01-2027 · Ensayo administrativo offline.** Solo TEST, cero personas reales. DEC-078 ensaya una ampliación de [DEC-059 y DEC-060](../01_gestion_y_alcance/DECISIONS.md). No consta ratificación del tutor, CEUMA ni DPD UMA. PREPRODUCCION y PRODUCCION están bloqueadas en E0. No hay opción para activarlas.

## Ensayo completo

Usa una consola PowerShell privada con la cuenta local ordinaria del ensayo, sin transcripción, en un volumen local NTFS. Cada ejecución necesita una raíz absoluta inexistente fuera de Git, OneDrive, enlaces y recursos compartidos. Usa el entorno Python del proyecto.

```powershell
Set-Location D:\TFG
$py = '.\.venv\Scripts\python.exe'
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = (Resolve-Path .\src).Path
$demo = Join-Path $env:TEMP ('e0-demo-'+[guid]::NewGuid())
& $py -m tfg.captacion demo $demo
```

La demo genera seis solicitudes independientes para que E3 disponga de componentes suficientes. Verifica los dos contactos de cada una, simula la revisión, crea doce personas, distribuye los mensajes individuales y cierra las solicitudes. El buzón en memoria suministra las invitaciones al generador de respuestas sintéticas del Formulario A. La instancia recibe las doce respuestas en E2 y publica en `custodia/exportaciones/e0_test`. F4 abre el paquete mediante `cargar_paquete_hm` con sesión de custodia y verifica su sello vigente. Se espera `solicitudes=6`, `respuestas=12`, `filas_f4=6`, `sello_verificado=true` y `reales=0`. Se prueba la carga de F4 sin entrenar modelos ni estimar efectos.

Se usa el simulador de Formulario A de `demo_test.py` y un enlace de prueba inerte por diseño del transporte. No se abre ninguna URL, no se conecta a formularios, no se consulta el manifiesto institucional y no se modifica el instrumento congelado. El lote pasa como objeto en memoria por la misma validación de páginas que el flujo de fichero. No guardar su representación.

## Arquitectura y permisos

| Zona | Contenido y límite |
| --- | --- |
| `src/tfg/captacion/` | Paquete administrativo independiente. El adaptador solo admite el contrato JSON TEST. Excel y los estados visuales quedan fuera de la decisión. |
| `administracion/perfil.json` | Copia generada del contrato fijo [E0-1](../../configs/captacion_test.json). Se comprueba al abrir. Cualquier otro perfil queda bloqueado. |
| `administracion/registro.sqlite` | Solicitudes, dos correos ficticios privados, revisión, control del episodio, estados individuales, referencias de evidencia, historial saneado y tareas. Tratarlo como identificativo. |
| `control_e0/testigo.sqlite` | Sello HMAC del esquema, registro e historial. Se confirma junto al registro en una transacción SQLite local. Carece de direcciones y códigos. Mantener fuera de las copias de custodia. |
| `custodia/` | Nueva instancia E1–E3 con configuración propia, clave y diario de protección. Solo recibe los roles, los códigos de reconocimiento privados y las referencias opacas necesarias. |
| Transporte | `Simulado.enviar(destino, tipo, cuerpo)` representa un único mensaje. El buzón admite contacto, enlace y cierre. El canal privado acepta únicamente los códigos con formato E1. Sin destinatarios conjuntos, asunto variable, red, cola persistente ni volcado del cuerpo. |

Los tres directorios son hermanos. El registro y el testigo de E0 deben estar en el mismo volumen. Se comprueban propietario, permisos NTFS e identidad física. Solo la conexión administrativa adjunta el testigo, con diario de reversión y sincronización completa. E1–E3 no adjuntan ni respaldan estas bases. No copiar la raíz común ni sincronizar SQLite. El operador local de ensayo tiene acceso a los tres directorios. El aislamiento del proceso científico bajo otra identidad, el cifrado en reposo, el alojamiento y la restauración coordinada requieren diseño aprobado. SQLite no cifra las direcciones. El ensayo conserva los archivos privados en la raíz elegida. No acredita su eliminación.

**Compatibilidad tras la revisión de seguridad.** La entrada sigue siendo E0-1. El almacenamiento requiere una instancia TEST nueva. Una demo anterior sin testigo no se abre ni se migra automáticamente. No crear un testigo para una base antigua. La clave de integridad se deriva de la clave de la instancia y de la referencia del registro con un dominio propio. Antes de cada operación se verifica el sello. Ante una alteración o restauración parcial, detener el ensayo. El testigo local no acredita actualidad si se revierten juntos ambos archivos administrativos ni protege frente a quien controla también la clave. Para uso institucional sigue pendiente un control independiente de actualidad.

## Operación manual

Desde el gestor sin sesión activa elige `E0`, o usa una segunda raíz para practicar por separado.

```powershell
$raiz = Join-Path $env:TEMP ('e0-manual-'+[guid]::NewGuid())
& $py -m tfg.captacion nueva $raiz
# En otra sesión, tras salir
& $py -m tfg.captacion abrir $raiz
```

1. **Importar.** Escribe `ejemplo` y el número 1. Los buzones de práctica tienen partes locales `prueba11` y `prueba12`, seguidas de la arroba y el dominio `example.invalid`. Para otro número N se usa `prueba` + N + posición 1 o 2. `importar` acepta una solicitud JSON por entrada oculta. `panel` muestra recuento, referencias, estados y tareas. `historial` muestra operaciones, fecha y resultado por posición.
2. **Confirmar.** Para la posición 1 usa `solicitar`, indica su dirección y después `verificar`. Comprueba en el buzón simulado la respuesta de esa persona, su dirección propia y privada y la referencia individual. Registra `CONFIRMADA`, `RECHAZADA` o `REVISION`. Repite por separado para la posición 2. La consola conserva los retos en memoria y el operador declara la comprobación. El servicio también admite la referencia del mensaje individual como entrada privada. La declaración conjunta por sí sola deja ambas posiciones pendientes.
3. **Revisar.** Usa `revisar` e indica `HM` o `MH` según el orden de los contactos. Declara `NUEVA` o `EXISTENTE` para cada persona sin inferir identidad ni rol del correo. Comprueba [inclusión](../03_diseno_metodologico_y_datos/INCLUSION_AND_RECRUITMENT_PROPOSAL.md), participación independiente y continuidad seudónima. Revisa adultos al inicio y hoy, España, pareja heterosexual H/M, mínimo tres meses y, si finalizada, ruptura hace doce meses como máximo. Ante incertidumbre deja el caso en revisión. Confirmar contacto no acredita identidad física, elegibilidad ni consentimiento científico.
4. **Emitir.** Usa `emitir` e introduce en privado el código personal de cada participante existente. E1 valida los códigos, los roles y que sean dos identidades distintas dentro de la transacción de alta. Revisa el episodio con `panel`. Ante Q14, retirada, incidencia o cuarentena detén las entregas. No selecciones un episodio entre varios.
5. **Distribuir.** Para cada destinatario usa `preparar` y después `enviar` para cada mensaje. Introduce su dirección y la referencia completa del episodio después de revisar TEST y vigencia. Empieza por `personal` para altas nuevas. La consola solo permite mostrarlo una vez tras autorización individual en terminal privado. Continúa con `enlace` y luego `invitacion`. Cada tipo sigue un envío distinto. El enlace no tiene parámetros ni códigos. La invitación solo llega al buzón simulado en memoria. Completa estas operaciones antes de salir. La demo automática es la que alimenta E2 sin guardar códigos.
6. **Cerrar.** Usa `cerrar` tras comprobar las dos distribuciones. `neutral` permite un cierre individual antes de recibir respuestas, sin revelar el estado de la otra persona. `cancelar` bloquea una solicitud y revoca las invitaciones pendientes cuando corresponda. Si se interrumpió la revocación, revisa y usa `anular`. Usa `salir` para cerrar las conexiones.

### Contrato de entrada

`contrato.ficticia(n)` produce un ejemplo ejecutable. El objeto JSON admite exactamente los campos de la tabla, sin claves duplicadas y con un máximo de 4096 caracteres.

| Campo | Regla |
| --- | --- |
| `version`, `formulario`, `aviso` | Literales `E0-1`, `F0-TEST`, `TEST-E0-1` |
| `respuesta` | Cadena decimal positiva de hasta 18 dígitos, sin ceros iniciales |
| `recibida` | Fecha UTC válida, hasta segundos, terminada en Z y sin adelanto |
| `conjunta` | Booleano verdadero |
| `correos` | Dos cadenas diferentes al normalizar a minúsculas. Dominio exacto reservado. Parte local ASCII de 1–64 caracteres, primero alfanumérico y luego alfanuméricos, guion, guion bajo o signo más. Es un subconjunto deliberado para TEST. |

El par formulario/respuesta determina la referencia de origen y se compara la huella del contenido canónico. Repetirlo devuelve el mismo caso. Una edición identificable congela la solicitud abierta como `MODIFICADA` sin sustituir sus datos. Un par ya visto en cualquier orden deja la nueva solicitud en `DUPLICADO`. No se fusiona ni se deduce identidad por una coincidencia parcial. Las incidencias bloqueadas requieren examen humano y permiten cancelación. No hay desbloqueo automático.

### Incidencias y recuperación

- **Contacto.** `reenviar` invalida el reto pendiente previo. El reto aleatorio de 192 bits se guarda como huella, se consume una vez y queda vinculado al caso y destinatario. El servicio permite comprobar una caducidad Unix explícita para ensayos, sin plazo predeterminado. `error` invalida el reto y `sustituir` exige otra dirección y nueva confirmación antes del alta. Se repite la revisión. Rechazo o duda bloquean el caso. No contactar a la otra persona para explicar el motivo.
- **Interrupción E0–E1.** E0 serializa las operaciones con `BEGIN IMMEDIATE`. La extensión aditiva de [E1](../../src/tfg/custodia/operacion_test.py) se instala solo al crear la instancia vacía. `registro_test_v1` asocia el registro opaco a la generación activa. La referencia de operación se deriva por HMAC del origen y la clave privada de E0, sin correos. `operaciones_test_v1` vincula la operación con un episodio único y autentica la revisión humana, los miembros y sus roles. Altas, invitaciones y comprobante se confirman juntos mediante la transacción de lote existente. Antes del commit se revierte todo. Después, `panel` o `emitir` consultan el comprobante y recuperan referencias sin regenerar secretos. Una restauración con otra generación bloquea la reapertura administrativa. No migrar ni reemplazar bases existentes a mano.
- **Operaciones simultáneas.** El panel muestra una referencia opaca por intento. La consola la pasa al servicio al reenviar una solicitud de confirmación (`anterior`) o conciliar un mensaje (`intento`). Si cambia, vuelve a consultar el panel y el historial antes de decidir. La referencia del intento no sirve para confirmar el contacto. La corrección de un contacto con error de envío o resultado incierto exige conciliación previa.
- **Entrega parcial.** Los mensajes de distribución pasan de `PENDIENTE` a `PREPARADA`. Antes del intento se confirma en disco `INCIERTO`. El transporte local devuelve `SIMULADO` o, en ensayos de fallo, `ERROR` o `INCIERTO`. Un fallo tras el intento deja la reserva incierta. `conciliar` exige comprobar el resultado del mensaje concreto. Solo `NO_ENVIADO` permite volver a preparar. Un enlace simulado permanece registrado aunque falle el código. Nunca equiparar una simulación o aceptación con entrega efectiva.
- **Pérdida.** Al cerrar la sesión se pierde el acceso local al texto de los códigos. La invitación sigue vigente en E1 hasta revocarla. Si se pierde antes de la entrega o la persona comunica la pérdida después del envío simulado, verifica su estado y que aún no haya consentimiento ni respuesta. Usa `revocar` y después `reemitir` para esa posición. Revisa el diario y el panel tras cada interrupción. Una revocación externa no habilita esta vía. Una entrega incierta requiere conciliación previa. Si se pierde un código personal, no hay recuperación ni alta sustitutiva. Detén el caso para revisión de identidad y cancela si no se puede acreditar continuidad.
- **Retirada.** La cancelación administrativa no sustituye la retirada científica. Para datos ya incorporados sigue [P3-D](P3_D_MANUAL_Y_PREPARACION.md) con la configuración de custodia de esta instancia. E1 bloquea la vigencia inmediatamente. E0 consulta el estado antes de entregar y materializa las tareas al reconciliar en el panel. P3-C mantiene abiertos los destinos afectados de E0 sin consultar sus direcciones.

En altas nuevas se exige `personal=SIMULADO` para distribuir el enlace, entregar la invitación o reemitirla. Ante una caída después del alta y antes de la entrega personal, revisa la evidencia. Si no se acredita la entrega y se ha perdido el código personal, cancela sin crear otra identidad. E1 verifica la ausencia de consentimientos y envíos dentro de la transacción de revocación por pérdida. `perdidas_test_v1` acredita la causa y `reemisiones_test_v1` acredita la sustitución concreta. Si falla la escritura posterior en E0, la sincronización reconoce el cambio autorizado. Un cambio ajeno al proceso queda bloqueado para revisión.

Al cancelar, cerrar o detectar retirada se registran tareas pendientes para Formulario 0, registro, correo, versiones, papelera, temporales y copias. Revisar cada destino conforme a la [política](../../configs/politica_conservacion_p3c.template.json). Sin plazo aprobado, borrado automático ni certificación de supresión. La conservación del historial y los procedimientos de verificación quedan pendientes.

## Conexión futura y condiciones de apertura

No existe implementación de transporte institucional seleccionable. Cualquier adaptación requiere una nueva versión revisada. Evaluar el [conector Microsoft Forms](https://learn.microsoft.com/en-us/connectors/microsoftforms/) con *When a new response is submitted* y *Get response details*, seguido de una frontera de validación y revisión. Para correo estudiar [Office 365 Outlook](https://learn.microsoft.com/en-us/connectors/office365/) o un adaptador autorizado para [Microsoft Graph sendMail](https://learn.microsoft.com/en-us/graph/api/user-sendmail?view=graph-rest-1.0). Un 202 solo acredita aceptación. No se presupone una API Graph pública para respuestas de Forms.

Antes de habilitar cualquier canal, aplicar la [lista de riesgos](RIESGOS_Y_CHECKLIST_APERTURA.md). Validar permisos mínimos, protección de entradas y salidas, reintentos, trazas, elementos enviados, retención y acceso al historial de ejecución. Si el canal conserva códigos en claro o expone datos a terceros, no usarlo. No ampliar OAuth de Google. No se han utilizado buzones, Excel, plantillas privadas ni servicios institucionales en el ensayo.

## Verificación reproducible

```powershell
& $py -X utf8 -m pytest -q -p no:cacheprovider --tb=short --basetemp (Join-Path $env:TEMP ('e0-'+[guid]::NewGuid())) tests/test_captacion.py
& $py -X utf8 -m pytest -q -p no:cacheprovider --tb=line --basetemp (Join-Path $env:TEMP ('e0-'+[guid]::NewGuid()))
```

Conserva `$env:PYTHONUTF8 = '1'` durante toda la suite para que los subprocesos hereden la codificación. Usa siempre una ruta nueva para `--basetemp`, ya que pytest elimina su contenido previo. Los ensayos de recuperación y de fallo se ejecutan con datos ficticios. El perfil TEST de captación no sustituye la aceptación institucional.


### Ensayo inicial del 02-01-2027, previo a la revisión

Windows, NTFS, Python 3.12.14 y temporales independientes. La ejecución restringida inicial no pudo validar las ACL. Se usó la cuenta local sin modificar permisos de instalaciones existentes.

| Ensayo inicial | Resultado |
| --- | --- |
| `tests/test_captacion.py` | 14 superadas en 38,71 s. Incluye interrupciones, conciliación, Q14, canales, protección de datos e invalidación en F4 tras retirada. |
| Suite completa con UTF-8 heredado | 356 pruebas y 15 subpruebas superadas en 455,94 s. Sin fallos pendientes. |
| Demo por CLI | 6 solicitudes, 12 respuestas simuladas, 6 filas F4, sello verificado, 0 reales. |
| Reapertura desde el gestor | 6 casos cerrados. El panel no mostró ninguna dirección ni código. |

Durante el desarrollo se corrigió el orden inestable del panel. En dos ejecuciones generales previas, con menos casos E0, la codificación predeterminada de Windows produjo un fallo de lectura del menú (351 superadas) y el uso de `-X utf8` solo en el proceso principal produjo tres fallos de lectura de subprocesos de copias y retirada (351 superadas). La variable de entorno indicada arriba resolvió ambos casos. No se modificaron los ensayos existentes. Quedan fuera de esta verificación la entrega real, los permisos institucionales y el borrado en proveedores.


### Verificación tras la revisión de seguridad del 02-01-2027

En Windows y directorios privados nuevos, con UTF-8 heredado por los subprocesos, pasaron **25 pruebas específicas en 40,07 s** y **367 pruebas de la suite completa más 15 subpruebas en 285,02 s**. Sin fallos pendientes. Se usaron los comandos de verificación indicados arriba.

- Dos conexiones simultáneas obtuvieron un solo episodio con dos participantes y dos invitaciones.
- Se interrumpió un subproceso después del transporte y antes de confirmar el resultado. Al reabrir, el enlace continuaba simulado y la invitación incierta exigía conciliación.
- Se bloquearon cambios del registro o del historial, restauración parcial, intentos obsoletos, corrección con contacto incierto, reemisión externa y revocación con consentimiento concurrente.
- Se recuperaron la reemisión autorizada y la cancelación parcial. Se comprobó que la pérdida del código personal impide seguir distribuyendo a esa persona.
- La demo independiente procesó seis solicitudes y doce respuestas ficticias. F4 abrió seis filas con sello verificado. La reapertura en el gestor mostró seis casos cerrados sin direcciones ni códigos en el panel.

Estos ensayos cubren fallos de proceso y transacción en TEST. No se ensayaron cortes físicos de energía, recuperación institucional ni entrega por un proveedor.
