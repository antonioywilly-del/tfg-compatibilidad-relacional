# Entrega 3 · Del lote ficticio de Forms A a X e y

> **Aviso de vigencia (30-12-2026 · R1):** documento **histórico de la Entrega 3** (el código ya está integrado en Git sin necesidad de aplicar `.patch`, y la matriz `X` vigente tiene **49 columnas**, no 46). Para el diccionario vigente de las 49 variables, `M05_025`, `M01`, `Q14` y particiones, consulta [DICCIONARIO_DATOS_Y_49_VARIABLES.md](../../04_formulario_y_custodia/DICCIONARIO_DATOS_Y_49_VARIABLES.md).

El flujo requiere las entregas 1 y 2 instaladas en el repositorio editable, Python 3.12 y las dependencias del proyecto. La recepción sigue siendo exclusivamente TEST. No requiere acceso a Google ni descargas de respuestas. Las decisiones de la prueba son técnicas y no ratifican Q.

## 1. Aplicar el parche una sola vez

Descarga el parche en Descargas. Abre PowerShell. No necesitas confirmar en Git las entregas anteriores. La comprobación previa permite detenerse ante un conflicto sin descartar cambios locales.

```powershell
Set-Location -LiteralPath 'D:\TFG'
$parche = Join-Path $HOME 'Downloads\TFG_Entrega_3.patch'
git apply --check "$parche"
if ($LASTEXITCODE -ne 0) { throw 'Revisar el mensaje de Git antes de continuar.' }
git apply "$parche"
if ($LASTEXITCODE -ne 0) { throw 'No se pudo aplicar la entrega.' }
```

Se añaden cinco archivos.

| Ruta | Función |
| --- | --- |
| `src/tfg/custodia/flujo_test.py` | Lectura del lote externo, consulta de custodia, selección, exportación y comprobación de vigencia. |
| `src/tfg/evaluation/matriz_hm.py` | Proyección de derivados, cálculo de objetivos, grupos y preparación por pliegue. |
| `tests/fixtures/forms_a_e3_test.json` | Manifiesto, definición ficticia y dos páginas de 12 respuestas cada una. |
| `tests/test_flujo_hm.py` | Pruebas con altas nuevas, reimportación, casos límite y reapertura en otro proceso. |
| `docs/04_formulario_y_custodia/FLUJO_HM_TEST.md` | Esta guía. |

El parche no modifica el código anterior, las decisiones locales, `src/tfg/cli.py`, el formulario ni v043. No depende de Excel, Control o Vinculación precargados.

## 2. Ejecutar el ensayo completo en Windows

Este bloque se puede repetir sin volver a aplicar el parche. Siempre usa un directorio temporal nuevo. pytest puede vaciar el directorio que se le dé como base. Evita señalar una carpeta existente con archivos de trabajo.

```powershell
Set-Location -LiteralPath 'D:\TFG'
$temporal = Join-Path $env:LOCALAPPDATA ("TFG-E3-" + [guid]::NewGuid().ToString("N"))
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp "$temporal" tests/test_flujo_hm.py tests/test_recepcion_forms.py tests/test_custodia_store.py tests/test_custodia_piloto.py
if ($LASTEXITCODE -ne 0) { throw 'Revisar las pruebas fallidas.' }
$caso = Get-ChildItem -LiteralPath $temporal -Directory -Filter 'test_lote_externo*' | Where-Object { $_.Name -match '^test_lote_externo[0-9]+$' } | Select-Object -First 1
if (-not $caso) { throw 'Localiza la carpeta test_lote_externo dentro del directorio temporal.' }
$salida = Join-Path $caso.FullName 'exportar\primera'
Get-Content -Raw -LiteralPath (Join-Path $salida 'control\resumen.json') | ConvertFrom-Json | Format-List
explorer.exe "$salida"
```

Se esperan **94 pruebas** en ese comando, 21 nuevas y las 73 anteriores. Para una demostración rápida basta con ejecutar `tests/test_flujo_hm.py::test_lote_externo` como única selección de pytest en un directorio temporal nuevo. Las claves aleatorias de la prueba solo viven en el entorno aislado de cada prueba. Los CSV quedan disponibles para inspección. No se pretende reutilizar esa base temporal como custodia permanente.

La referencia ampliada incorpora además `test_contract_hm.py`, `test_pilot_entry.py`, `test_satisfaccion_global.py` y `test_qa_forms_pilot.py`, sin lanzar los experimentos de modelos. El número de pruebas adicionales puede variar según los cambios locales.

## 3. Resultado de referencia

| Comprobación | Resultado |
| --- | --- |
| Páginas y respuestas | 2 páginas, 24 respuestas con la misma marca temporal y distintos ID |
| Custodia inicial | 20 personas, 12 episodios, 24 invitaciones, 0 envíos y 0 evidencias previas |
| Tras la recepción | 24 informes, 12 pares concordantes, 1 episodio sin recuerdo suficiente |
| Matriz completa | 11 filas por 46 predictores, 11 valores de M05_025 y 11 de M01 |
| Agrupación | 8 componentes elegibles, con tamaños 3, 2 y seis de 1 |
| Desarrollo | 9 filas distribuidas en 4 bloques. Cada fila se usa en 3 ajustes y 1 validación |
| Reserva final | 2 filas de 11, aproximadamente el 18,2 %. Ninguna participa en los cuatro ajustes o validaciones |
| Reimportación íntegra | 24 repeticiones, 0 altas nuevas, mismo contenido de los archivos con la misma custodia |
| Variables objetivo | M05_025 principal provisional, M01 de referencia, `q_sem=null`, `ratified=false` |

Los datos de prueba están guardados como un lote JSON externo y fijo. Se crearon con el esquema de referencia de Git. La prueba reproduce las invitaciones ficticias de ese archivo mediante la API de E1, con una fecha simulada anterior al envío. El emisor determinista solo se usa en pytest. El flujo ordinario mantiene el generador privado de E1. La prueba comprueba que no existen envíos ni consentimientos precargados. No certifica una conexión a Google, una validación con personas ni la disponibilidad de todos los campos de un estudio real.

## 4. Qué abrir

| Salida | Cómo interpretarla |
| --- | --- |
| `matriz/X.csv` | Maestro de 46 columnas T0. Puede contener Jaccard vacío antes del ajuste. |
| `matriz/y.csv` y `matriz/M01.csv` | Maestros de una columna. Se alinean con X por posición y nunca entran en X. |
| `desarrollo/pliegue_1` a `pliegue_4` | X e y de ajuste y validación de cada pliegue. Se excluye la reserva. |
| `control/elegibilidad.csv` | Referencia HMAC restringida, motivo y posición para cada episodio con informe aceptado en el formulario. |
| `control/particiones.csv` | Posición, componente y bloque. El bloque 0 es la reserva. |
| `control/ajuste_N.json` | Posiciones utilizadas, mediana de Jaccard, medias y escalas del entrenamiento del pliegue N. |
| `control/linaje.json` | Origen T0 permitido de cada columna de X. |
| `control/resumen.json` y `control/sello` | Recuentos, estado y comprobación de integridad y vigencia. |

Las posiciones empiezan en 0 y excluyen la cabecera. No ordenar un CSV por separado. Los maestros incluyen la reserva. Para un eventual desarrollo posterior solo se utilizarían los archivos de `desarrollo`. No explorar la reserva para elegir variables, reglas o hiperparámetros. No compartir la carpeta de control. Los permisos del directorio y el cifrado en Windows requieren verificación independiente.

## 5. Decisiones del ensayo y contraste histórico

| Decisión | Criterio propuesto |
| --- | --- |
| 50 derivados del contrato H/M | Conservar el cálculo de Git. Usar en la matriz las 29 variables de pareja que ya estaban en el patrón de T12.12. Quedan 21 disponibles fuera de X. |
| Vista de 46 columnas | 28 predictores numéricos, 15 indicadores de combinación nominal de conflictos y 3 indicadores de indecisión o ausencia. Las semejanzas de ocio, rutina y ritmo ya existen. |
| Indecisión | Solo marcar la respuesta explícita de indecisión. Una omisión genérica queda en revisión. La codificación histórica de una muestra con motivos exclusivos no permite equiparar cualquier vacío con indecisión. |
| Familia y mascotas | En BT se conserva GIT. Con una preferencia coinciden las fórmulas de v043. Con varias se respeta la distancia al nivel aceptado más próximo de Git. Jaccard usa los 13 intereses, incluidas mascotas. |
| Cuatro pliegues más reserva | Mantener la estructura de T12.13–T12.17 para conservar una evaluación final independiente. Cinco pliegues sin reserva aprovecharían más casos en validación cruzada y dejarían pendiente otra muestra de evaluación final. |
| Q | RAS completa 7/7 de ambos, con orientación única de ítems 4 y 7. Se usa la interfaz común `target_candidates.evaluate_descriptive_candidates` con peso 0,25. No se cambian los módulos más recientes de DEC-073 instalados en Windows. |

El cotejo de las 29 columnas ha utilizado `patron_serie_q.py`, `preparacion_t0.py` y la referencia independiente de `auditoria_fugas.py` de T12.14. Se contrastaron 100 pares sintéticos en los dos órdenes H/M, con 9.200 comparaciones de campos coincidentes en el dominio común y tolerancia absoluta de 1e-12. En el parche queda además una prueba con resultados conocidos, entre ellos Jaccard de 0,25, semejanza de ritmo de 0,5 y familia con BT simple y múltiple. No se afirma equivalencia de los importadores antiguos ni de BT múltiple con v043.

En T1 se comprueban los 841 pares ordenados de sumas RAS de 7 a 35 contra la expresión exacta de v043 T12.9.12. Con las sumas orientadas menor y mayor se obtiene `25 × (5 × (menor − 7) + 3 × (mayor − 7)) / 56`. El ensayo compara con tolerancia de 1e-12. Para 100 y 25, M05_025 da 53,125 y M01 da 62,5. Invertir H y M mantiene ambos resultados. PLS-SEM sigue como alternativa exploratoria.

## 6. Reglas de exclusión y controles

- La recepción E2 usa todas las páginas, conserva las identidades nativas bajo HMAC y resuelve por pregunta. Negativas y falta de evidencia se cuentan en recepción sin buscar al participante. Si ningún informe puede enlazarse, no se inventa una correspondencia en elegibilidad.
- Q14 conserva en revisión los episodios del mismo par. La exclusión no se extiende a otras parejas independientes. Una retirada o una edición en cuarentena bloquean el episodio correspondiente. Ante ausencia en un nuevo barrido, el informe histórico no basta para exportar el episodio.
- Se forman componentes con enlaces autorizados del formulario antes del filtro por Q. Un episodio sin puntuación puede conectar dos filas elegibles. No se usan retiradas para reconstruir enlaces. Los bloques se equilibran por número de filas con GroupKFold, sin barajar. El bloque más próximo al 20 % se reserva sin consultar y. Si hay menos de cinco componentes elegibles se registra `COMPONENTES_INSUFICIENTES`, sin dividir componentes para forzar la evaluación.
- Las 25 continuas se estandarizan con media y desviación poblacional de entrenamiento. La escala efectiva es 1 para las constantes. Los 21 indicadores permanecen binarios. Jaccard ausente se imputa con la mediana del entrenamiento. Si falta por completo en algún ajuste se registra `JACCARD_SIN_AJUSTE` y no se publican pliegues preparados. Otras carencias necesarias para X quedan como `REVISION_T0`. Esta última es una regla conservadora del ensayo, pendiente de revisión metodológica.
- Se verifica el linaje exacto, la separación de personas y componentes, el efecto de modificar únicamente T1, el de alterar únicamente validación o reserva y la correspondencia de cada CSV con sus posiciones. No se entrenan modelos.
- La recepción confirmada y la publicación son pasos explícitos. Un fallo al exportar permite repetir el lote sin duplicar altas. Solo se publica el directorio completo y en un destino nuevo. Una retirada posterior invalida el sello anterior al consultarlo con `vigente_test(sesion, directorio)`. No borra copias previas ni confirma propagaciones externas. La firma no detecta por sí sola cambios en un servicio remoto o la reversión simultánea de todo el almacenamiento.

## 7. Uso con otro escenario ficticio ya preparado

La entrada única programática es `ejecutar_test(sesion, informes, lote, destino)`. También se incluye el comando siguiente para una sesión de ensayo con participantes e invitaciones ya emitidos por E1. Usa exclusivamente archivos ficticios. Las variables deben ser rutas absolutas a la base, el diario, el archivo de informes de E2, el lote completo, un destino nuevo y el archivo de clave externa ya configurado. El primer ensayo de la sección 2 es autosuficiente.

```powershell
.\.venv\Scripts\python.exe -m tfg.custodia.flujo_test --base "$base" --diario "$diario" --informes "$informes" --lote "$lote" --destino "$destino" --archivo-clave "$archivoClave"
```

El JSON contiene `manifiesto`, `formulario` y `paginas` en orden de lectura. Las preguntas se vinculan por su ID. La única excepción de lectura dentro de Git es la muestra fija de pruebas. El resto de los lotes debe estar en una ruta privada externa. El destino se separa de las carpetas de clave, base, diario e informes. La salida de consola son recuentos y estado. No pegar claves en la consola o en chats.

Quedan fuera del alcance la recepción en vivo, la validación institucional, la ratificación de Q, las tareas T12.18–T12.21, las ampliaciones individual e híbrida y el entrenamiento de modelos.
