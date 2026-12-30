# Entrega 2 · Recepción incremental de Forms A en TEST

> **Aviso de vigencia (30-12-2026 · R1):** guía **histórica de instalación de la Entrega 2** (el código ya está integrado en Git y ampliado con Google Forms API en P2 y P3). Para el flujo vigente consolidado, consulta [ARQUITECTURA_CUSTODIA_Y_FLUJO.md](../../04_formulario_y_custodia/ARQUITECTURA_CUSTODIA_Y_FLUJO.md).

**Punto de partida.** La verificación de la Entrega 1 en Windows quedó cerrada con 28 pruebas superadas. El aviso de caché se refería a permisos de pytest. La entrega se aplica encima de aquella instalación aunque sus archivos aún no estén en un commit. No hay que volver a aplicar el primer parche.

## Aplicar desde PowerShell

Guarda el parche en Descargas. Si lo guardas en otra ruta, ajusta únicamente la primera variable. Cada ejecución usa una carpeta nueva. pytest puede eliminar lo que encuentre en su directorio temporal, por lo que nunca debe dirigirse a una carpeta de trabajo existente.

```powershell
Set-Location -LiteralPath 'D:\TFG'
$parche = Join-Path $HOME 'Downloads\TFG_Entrega_2.patch'
git apply --check "$parche"
if ($LASTEXITCODE -ne 0) { throw 'El parche no encaja. Conserva los cambios locales.' }
git apply "$parche"
if ($LASTEXITCODE -ne 0) { throw 'No se ha podido aplicar el parche.' }
$temporal = Join-Path $env:LOCALAPPDATA ("TFG-pytest-E2-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp "$temporal" tests/test_recepcion_forms.py tests/test_custodia_store.py tests/test_custodia_piloto.py
git status --short -uall -- src/tfg/custodia src/tfg/data/forms_api.py tests/test_recepcion_forms.py docs/04_formulario_y_custodia/RECEPCION_FORMS_TEST.md
```

**Resultado de referencia**. Son 45 pruebas nuevas más 28 de custodia, un total de 73. Para repetir solo las pruebas, vuelve a generar `$temporal` y ejecuta la línea de pytest. No apliques de nuevo el parche. Si git muestra el directorio de custodia sin seguimiento es normal que el archivo instalado con la Entrega 1 aún aparezca como nuevo.

| Ruta | Cambio |
| --- | --- |
| `src/tfg/custodia/store.py` | Añade la transacción común y respeta la cuarentena de ediciones al consultar códigos y estados. |
| `src/tfg/data/forms_api.py` | Valida el manifiesto ficticio, recorre las páginas y resuelve las respuestas por pregunta. |
| `src/tfg/custodia/recepcion.py` | Aplica el contrato de custodia, registra novedades y guarda los informes aceptados en un archivo separado. |
| `tests/test_recepcion_forms.py` | Simula respuestas y fallos del servicio en TEST. |
| `docs/04_formulario_y_custodia/RECEPCION_FORMS_TEST.md` | Esta guía. |

El parche no cambia el esquema SQL de E1, la CLI, las decisiones metodológicas, el cuestionario, los archivos de auditoría ni v043. Reutiliza los adaptadores de consentimiento y H/M instalados en el repositorio. No usa credenciales, acceso a Google ni otro entorno de Python.

## Interfaz y contrato

```python
from tfg.custodia.recepcion import recibir_test

resumen = recibir_test(sesion, archivo_informes, formulario_test, manifiesto_test, listar)
```

El ejemplo completo es la clase `Lote` con `Fuente` en las pruebas. La función recibe una sesión abierta de E1, una ruta absoluta externa para informes, la definición ficticia, el manifiesto y una función de lectura simulada. La función `listar(**params)` entrega un diccionario con la forma de `forms.responses.list`. Todos los datos se fabrican en el ensayo. No hay cliente de red ni instalación de complementos.

- Solo se admite `entorno=TEST`, `perfil=GIT`, identificador de formulario y versión del aviso con prefijo `TEST-`. El manifiesto contiene `form_id`, `notice_version`, `decision_question_id`, `consent_question_id`, `question_ids` y `timezone`. Se congela el contrato de cada formulario en la primera confirmación. Un cambio requiere revisión.
- El mapa `question_ids` asocia cada campo de Forms A a un ID de pregunta distinto. Se cotejan las 80 preguntas, incluidas las filas de rejilla, con los títulos del esquema local. La columna 81 es la fecha, tomada de la API. El orden de las preguntas, de las páginas y de las opciones de casillas carece de significado. Los campos de selección múltiple proceden del esquema GIT.
- Las fechas originales se normalizan a UTC con nueve decimales de precisión para distinguir revisiones. La fecha civil se pasa a `forms_hm` en la zona declarada. El ensayo básico usa UTC, sin base IANA. Para Madrid o Canarias se necesita la zona IANA correspondiente en Python. La prueba del cambio de día simula un desplazamiento de una hora.
- Se admiten relaciones vigentes y finalizadas con las reglas de calendario de `forms_hm`. S15 separa la valoración global del episodio, la falta de recuerdo y la preferencia de no valorar. Los dos últimos recorridos mantienen los siete ítems vacíos. Una RAS incompleta no se imputa. Un salto incoherente o una respuesta residual se remiten a revisión. Una negativa a participar impide vincular y guardar el informe.

## Recorrido y confirmación

1. Leer todas las páginas del mismo formulario, incluidas las vacías con token. La API puede omitir `formId` en cada respuesta y se usa el de la petición. Toda discrepancia explícita, ciclo de tokens, error o página mal formada detiene el recorrido. Las llamadas se completan antes de tomar el bloqueo de escritura.
2. Usar `(formId, responseId)` como identidad nativa. Persistir sus referencias HMAC, las marcas temporales y el estado de cada revisión. El identificador interno producido por el adaptador H/M no sirve para deduplicar. Para las revisiones con evidencia válida se incluye en la huella el contenido normalizado. Las negativas y los casos sin evidencia no guardan respuestas de estudio ni se resuelven contra el registro de participantes.
3. Validar consentimiento y aviso con `forms_consent`, comprobar invitación, retirada y vigencia en E1, y transformar con `forms_hm`. Verificar los pares por episodio después de aplicar Q14 y las exclusiones. Una discordancia en un par deja procesar a los demás.
4. Confirmar en una transacción las novedades, incidencias, informes y punto de control por formulario. El punto de control registra el máximo temporal observado y el número de revisiones. Un fallo tras escribirlo, pero antes del commit, revierte también los informes. Una relectura exacta no avanza el punto de control ni la revisión de custodia.

| Situación | Conducta |
| --- | --- |
| Dos ID distintos con la misma marca | Conservar ambos. No cortar la lectura por fecha. |
| Mismo ID y misma revisión | Contar repetición sin duplicar altas, evidencias ni incidencias. |
| Mismo ID con fecha de edición posterior o contenido distinto al mismo instante | Registrar edición y dejar en revisión. No sustituir la respuesta anterior ni heredar el consentimiento. Se bloquea el uso del código anterior y del episodio mediante la API de custodia. |
| Primera lectura ya editada o dos versiones inicialmente incompatibles | Conservar referencias para revisión sin seleccionar una versión. |
| Otro ID con la misma invitación | Marcar reenvío. Si llegan simultáneamente, no seleccionar por orden de llegada. |
| Negativa o consentimiento insuficiente | Cero informes y cero altas de consentimiento. En caso de evidencia insuficiente registrar incidencia sin asociar participante. |
| Código revocado, desconocido o bloqueado | Cero altas. Mantener la exclusión sin publicar el código. |
| Par repetido entre episodios | Mantener los episodios en revisión Q14. Otro par de la misma persona sigue su propia evaluación. |

## Almacenamiento y límites

El primer lote crea de forma transaccional dos tablas en la base de E1, `forms_control` y `forms_historial`, y una vista de cuarentena. El registro de incidencias de E1 sigue siendo único. La aplicación debe consultar `Custodia.estado()` y `Custodia.registro()`. La vista SQL histórica de E1 por sí sola no evalúa la cuarentena de E2. Cerrar administrativamente una incidencia no rehabilita un informe editado.

La base privada de informes está en un cuarto directorio distinto de los de custodia, diario y clave. Se exige el mismo volumen local que la custodia para confirmar las bases adjuntas juntas. `informes` contiene por separado controles, T0 y T1 del contrato, una referencia opaca y una firma. No se guardan códigos, IDs de Forms en claro, IDs de participante o de episodio ni el rol en esos informes. El fichero sigue siendo confidencial y enlazable bajo control de custodia. HMAC no cifra los archivos.

Una copia de E1 no incluye los informes externos. Para este ensayo se conserva el archivo de informes compatible, se restaura la base principal con el diario vigente y se verifican las firmas y correspondencias al reabrir la recepción. Una falta o divergencia de informes bloquea la importación. No hay restauración automática tras pérdida del archivo de informes ni borrado de respuestas de Google. Las confirmaciones de propagación a recepción y otros destinos siguen requiriendo comprobación expresa.

**Límite de la prueba**. El recorrido completo es deliberado. La referencia de Google admite filtros de marca temporal pero no especifica qué marca compara para cada edición ni garantiza un orden global o una instantánea entre páginas. En este piloto pequeño se recorre todo y se escribe solo lo nuevo. Las páginas se reúnen en memoria. No se infieren retiradas de una desaparición. Para comprobar un par recién completado se exigen ambos informes en el barrido. Una fuente parcial lo deja en revisión. La resolución definitiva de ediciones y el tratamiento de borrados remotos siguen sin automatizar. No se calculan Q, derivados de pareja, particiones ni modelos.

Referencias oficiales de Google consultadas para el contrato de la API

- [Listado de respuestas, filtros y paginación](https://developers.google.com/workspace/forms/api/reference/rest/v1/forms.responses/list)
- [Identidad de una respuesta dentro de un formulario](https://developers.google.com/workspace/forms/api/reference/rest/v1/forms.responses/get)
- [FormResponse, marcas temporales y respuestas por pregunta](https://developers.google.com/workspace/forms/api/reference/rest/v1/forms.responses)
