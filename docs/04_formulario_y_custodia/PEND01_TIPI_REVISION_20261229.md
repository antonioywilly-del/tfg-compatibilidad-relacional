# PEND-01 — revisión de enunciados TIPI, 29/12/2026

**Estado:** propuesta aplicada manualmente en ambos formularios según comunicación del investigador. Sin captura autenticada nueva del instrumento ni ratificación del tutor. No se autoriza producción. Se asume que se aplicaron los cinco textos de esta tabla; cotejarlos con la estructura viva de TEST antes de utilizar el cambio.

| Código | Antes | Nueva redacción esperada |
|---|---|---|
| A20 | 2. Crítico/a, discutidor/a. | 2. Colérico/a, discutidor/a. |
| A21 | 3. Fiable, auto-disciplinado/a. | 3. Fiable, autodisciplinado/a. |
| A23 | 5. Abierta a nuevas experiencias, complejo/a. | 5. Abierto/a a nuevas experiencias, polifacético/a. |
| A25 | 7. Comprensiva, calido/a. | 7. Comprensivo/a, amable. |
| A28 | 10. Tradicional, poco creativo/a. | 10. Tradicional, poco imaginativo/a. |

Referencia: Renau et al. (2013), [Translation and validation of the Ten-Item Personality Inventory into Spanish and Catalan](https://gosling.psy.utexas.edu/wp-content/uploads/2014/09/TIPI-SPA-CAT.pdf), apéndice TIPI-SPA v2. Mantener el vocabulario de referencia y la adaptación de género/retrospectiva T0 documentada. ECR y RAS no cambian. Siguen pendientes la ratificación del tutor y los demás requisitos PEND-02–07. No afirmar nueva validación de la adaptación.

Los cambios de orden y navegación se documentan también en [PEND_CONSOLIDACION_20261229.md](PEND_CONSOLIDACION_20261229.md). La captura debe pasar la comprobación adicional de orden y destinos condicionales.

## Versiones y evidencias

- La especificación activa de diseño `FORM-A-P2.01-v1.2` y el diccionario `PILOT_CSV_20261229.json` conservan exactamente 80 preguntas, 27 pantallas, 409 opciones y 49 columnas X. El nuevo JSON no es una extracción CSV: `sha256_csv` es nulo. El archivo `PILOT_CSV_20261219.json`, sus resultados y la manifestación anterior de Google permanecen inalterados como evidencia histórica.
- `configs/manifiesto_form_a_test_api_v2.json` sigue siendo el manifiesto auténtico v1.1 congelado el 28-12: no debe utilizarse para v1.2. `configs/pend01_form_a_test_estructura_esperada.json` solo describe el cambio esperado y los identificadores antiguos. **No es un manifiesto operacional ni acredita que Google guardó la edición.**
- Nuevas custodias escriben `PILOT_CSV_20261229` en los metadatos de envío e informe. SQLite anterior se conserva sin migrar, con bloqueo de nuevas recepciones y envíos bajo esta versión. Los manifiestos v2 con especificación anterior se rechazan en la verificación. Esto no autoriza a reinterpretar copias o resultados antiguos con el instrumento nuevo.
- No cambian el contrato estructural v0.2-hm, puntuaciones, fórmulas, criterios de elegibilidad, variable objetivo o separación TEST/PREPRODUCCION/PRODUCCION. No se habilita el formulario candidato ni el acceso a respuestas.

## Verificación autenticada de la estructura TEST

Con los dos formularios cerrados, instala el parche y ejecuta las pruebas. Configura la ruta de una configuración TEST que ya tenga credenciales y token autorizados. No compartas ese JSON, archivos OAuth ni claves.

```powershell
Set-Location D:\TFG
$env:PYTHONUTF8 = '1'
$py = '.\.venv\Scripts\python.exe'
$cfgPath = Read-Host 'Ruta de tu archivo config TEST con OAuth'
$cfg = Get-Content -LiteralPath $cfgPath -Raw -Encoding UTF8 | ConvertFrom-Json
if ($cfg.entorno -ne 'TEST' -or -not $cfg.google_form_id -or -not $cfg.google_ruta_credenciales -or -not $cfg.google_ruta_token) { throw 'Falta la configuración OAuth TEST' }
$salida = Join-Path $env:LOCALAPPDATA ('TFG_PEND01_verificacion_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
New-Item -ItemType Directory -Path $salida | Out-Null
& $py -m tfg.custodia.gestor google congelar-manifiesto `
  --credenciales $cfg.google_ruta_credenciales --token $cfg.google_ruta_token `
  --form-id $cfg.google_form_id --notice-version TEST-FORM-A-V1 `
  --timezone Europe/Madrid --output (Join-Path $salida 'manifiesto_form_a_test_api_v2_v1_2.json') `
  --guardar-form (Join-Path $salida 'estructura_test_forms_get.json') `
  --evidencia 'Comprobacion de estructura v1.2 PEND-01' --json
if ($LASTEXITCODE -ne 0) { throw 'La nueva estructura no se ha verificado; no sincronizar respuestas' }
Write-Host "Archivos de estructura: $salida"
```

La llamada ejecuta `forms.get`, no `forms.responses.list`. Devuelve la estructura de preguntas, sin respuestas. Enviar el manifiesto y/o estructura nueva únicamente por canal restringido para contrastar, nunca los archivos de credenciales/token ni lotes de respuestas. Si los enunciados no coinciden con la tabla, no forzar la validación. Ejecutar el verificador local y la lista de aceptación visual de PEND_CONSOLIDACION_20261229.md; cotejar los identificadores con el anterior. El candidato real permanece cerrado; no se intenta acceder con OAuth TEST.

Antes de recibir datos: usar una custodia TEST NUEVA, con un conjunto de respuestas ficticias NUEVO y trazable a la revisión v1.2. Preferir una copia TEST limpia con identificador nuevo (que deberá registrarse explícitamente) si el formulario editado conserva respuestas del ensayo anterior. No eliminar ni importar las respuestas previas en la nueva custodia. No cambiar el estado de publicación si no se ha acordado el ensayo. La captura de estructura no implica autorización para recibir datos reales.
