# P2.06 y P2.07 · Integración con el gestor de custodia y circuito operativo completo (`TEST`)

| Campo | Valor |
| --- | --- |
| **Bloques** | `P2.06` (Integración con el gestor P1 sin sistema paralelo) · `P2.07` (Circuito completo de invitaciones, casos especiales y retirada) |
| **Fecha** | `29-12-2026` |
| **Módulos modificados** | [`config.py`](../../src/tfg/custodia/config.py) · [`consultas.py`](../../src/tfg/custodia/consultas.py) · [`servicios.py`](../../src/tfg/custodia/servicios.py) · [`gestor.py`](../../src/tfg/custodia/gestor.py) |
| **Pruebas automatizadas** | [`tests/test_p2_06_p2_07_operativa_google.py`](../../tests/test_p2_06_p2_07_operativa_google.py) |
| **Entorno operativo** | Exclusivamente **`TEST`** con datos 100 % ficticios (`1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI`). Producción bloqueada. |

---

## 1. Integración unificada en el gestor (`P2.06`)

Sin crear ningún sistema paralelo ni segunda base maestra, el menú único del gestor ([`gestor.py`](../../src/tfg/custodia/gestor.py)) añade la opción **`13. Google Forms · TEST`** (preservando las opciones `1`–`12` de P1) y sus subcomandos CLI equivalentes bajo `python -m tfg.custodia.gestor google ...`:

| Subopción menú `13` | Subcomando CLI equivalente | Función en `servicios.py` |
| --- | --- | --- |
| `a. Comprobar conexión y estado de autorización` | `google diagnostico` | `diagnosticar_google_forms_test` |
| `b. Verificar el formulario y su manifiesto` | `google verificar-formulario` | `verificar_formulario_google_test` |
| `c. Consultar el estado de sincronización` | `google estado` | `estado_sincronizacion_google_test` |
| `d. Recibir nuevas respuestas` | `google sincronizar` | `sincronizar_google_forms_test` |
| `e. Revisar incidencias y reconciliar respuestas` | `google reconciliar` | `reconciliar_google_forms_test` |
| `f. Consultar los resultados agregados de la importación` | `google resultados` | `resultados_agregados_google_test` |
| `g. Configurar referencias externas Google Forms TEST` | *(persistido en JSON externo)* | `configurar_google_forms_test` |
| `h. Purgar lotes temporales locales de sincronización` | `google purgar-lotes` | `purgar_lotes_temporales_google` |

### Secuencia interna garantizada al recibir (`d` / `google sincronizar`)
1. Comprueba que la sesión local es **`TEST`** y que el `form_id` coincide con el manifiesto congelado y figura como `TEST_AUTORIZADO` en [`configs/forms_test_registry.json`](../../configs/forms_test_registry.json) (rechaza instancias reservadas a producción o archivo).
2. Descarga `forms.get` y valida la estructura completa contra el manifiesto congelado `v2.0` antes de tocar `/responses`.
3. Descarga y valida **todas las páginas** de `forms.responses.list` (`pageSize=100`, detección de ciclos de `nextPageToken`).
4. Entrega el lote validado a [`recepcion.py`](../../src/tfg/custodia/recepcion.py) (`recibir_test`), aplicando las mismas reglas de invitaciones, consentimiento, identificación, deduplicación, cuarentena de ediciones y retirada ya probadas en E1/E2.
5. Guarda los informes aceptados únicamente en la base separada `informes` firmada con HMAC.
6. Ejecuta la reconciliación de ausencias **solo si la descarga ha sido completa**, aplica la regla de retención/purga de lotes temporales (`google_retencion_lote_horas`, `0..168h`), y registra el asiento inmutable en `gestor_sync_google` (sin respuestas íntimas ni códigos).

### Referencias externas y retención de lotes temporales
En `ConfigCustodia` ([`config.py`](../../src/tfg/custodia/config.py)) se admiten únicamente **referencias a rutas externas** (`google_form_id`, `google_form_url`, `google_ruta_credenciales`, `google_ruta_token`, `google_ruta_manifiesto`, `google_retencion_lote_horas`):
- **Nunca** se admiten tokens, secretos ni cadenas HMAC incrustadas en el JSON de configuración.
- `google_form_url` rechaza parámetros de prerrelleno (`entry.*`) o códigos incrustados en la URL.
- Los lotes temporales (`google_sync_tmp_*.json`) se escriben con permisos privados (`0o600` en POSIX) dentro de `dir_lotes` y se purgan automáticamente al vencer `google_retencion_lote_horas` (o no se conservan si es `0`).

---

## 2. Circuito operativo de invitaciones y 8 casos especiales (`P2.07`)

### Circuito operativo estándar
1. Dar de alta un participante (`participante alta`) o reconocerlo por su código personal (`participante reconocer`).
2. Crear el episodio relacional asociando `H` y `M` (`episodio crear`), que genera **dos invitaciones distintas** sin segunda generación de códigos ni uso de correo electrónico como identificador.
3. Entregar a cada participante **por separado** el enlace limpio del formulario (sin código en la URL) y su código individual (`preparar_entrega_invitacion_test`).
4. Recibir las respuestas desde Google Forms (`google sincronizar`).
5. Vinculación automática al episodio en `E1 + E2` y determinación de elegibilidad final para el dataset (`X.csv` de 49 columnas, `y.csv`, `M01.csv` y particiones) mediante `exportar` / `flujo_test.ejecutar_test`.

### Matriz de resolución de casos especiales

| Caso especial | Comportamiento verificado en el gestor (`E1 + E2 + E3`) |
| --- | --- |
| **1. Una persona en varios episodios** | `reconocer` reutiliza su `person_id` y rol fijado; cada episodio emite invitaciones independientes sin mezclar códigos. |
| **2. El segundo miembro tarda en responder** | Sync #1 deja el episodio en `FALTA_INFORME`; Sync #2 (lectura completa) cuenta la primera respuesta como `repetidas`, da de alta la segunda y promociona el episodio a `CANDIDATA_CONDICIONAL` (`pares_concordantes += 1`). |
| **3. Invitación usada, revocada, sustituida o código erróneo** | Forms no consulta SQLite; E2 valida al importar. Ya usada → `REENVIO` (+ incidencia `REENVIO`, sin sobrescribir). Revocada, sustituida o errónea → `CODIGO_INVALIDO` (+ incidencia `CODIGO_INVALIDO`, no incorporada). |
| **4. Pareja repetida (`Q14`)** | Ambos episodios pasan a `REVISION_Q14` con incidencia `Q14`; el gestor bloquea el cierre administrativo sin regla metodológica aprobada y E3 los excluye del dataset. |
| **5. Participante no consiente** | Salida voluntaria (`No, prefiero salir`) → `NEGATIVA` no vinculada por código. Evidencia ausente/incompatible → `SIN_EVIDENCIA` o `CONSENTIMIENTO` (+ incidencia `CONSENTIMIENTO`). |
| **6. Edición de una respuesta ya importada** | Nunca sobrescribe el informe aceptado en `informes`. Se registra como `EDICION`, entra en `forms_cuarentena`, pasa el episodio a `REVISION` y bloquea el cierre administrativo sin regla aprobada. |
| **7. Solicitud de retirada** | Bloqueo lógico irreversible en E1 + diario inmutable, invalidación inmediata de exportaciones previas (`vigente_test == False`) y procedimiento de propagación en 4 destinos (`retirada plan-google`). |
| **8. Respuesta desaparecida de Google Forms** | **En descarga fallida/incompleta (`ERROR_RED`):** NO se infiere borrado ni se abre incidencia de ausencia. **En descarga completa:** si hay retirada registrada, se contabiliza como `ausentes_retiradas` (coherente); si no hay retirada previa, se contabiliza en `ausentes_inesperadas`, abre incidencia `VINCULACION`, conserva el registro histórico local y E3 excluye el episodio como `AUSENTE_EN_BARRIDO`. |

---

## 3. Procedimiento de retirada completa con Google Forms (`TEST` en P2 / política en P3)

La Google Forms REST API integrada en el gestor es **estrictamente de solo lectura** (`forms.body.readonly`, `forms.responses.readonly`) y no borra respuestas en Google. Al registrar una retirada (`retirada registrar` + `retirada plan-google`):

1. **`CUSTODIA` (automático):** bloqueo lógico irreversible en E1 y asiento firmado en el diario inmutable.
2. **`RECEPCION` (ensayo manual verificado en P2):**
   - Eliminar la respuesta ficticia en `Formulario A · TEST API` (vía interfaz web de Google Forms o procedimiento controlado de Apps Script [`Form.deleteResponse(responseId)`](https://developers.google.com/apps-script/reference/forms/form)).
   - **Advertencia crítica:** eliminar una respuesta en Google Forms **no** borra filas de ninguna hoja de cálculo vinculada (por eso en P2.02 no hay hoja vinculada en ninguna copia).
   - Purgar los lotes temporales retenidos en `dir_lotes` (`google purgar-lotes --todos`) y lanzar una nueva sincronización completa verificando que figura como ausencia coherente tras retirada (`ausentes_retiradas >= 1`, `ausentes_inesperadas == 0`).
   - Solo tras esa verificación se ejecuta `retirada confirmar-propagacion --destino RECEPCION --verificada`.
3. **`ANALISIS` y `EXPORTACIONES`:** comprobar con `vigente_test` que los paquetes previos quedan invalidados, retirar los paquetes afectados y regenerar una exportación limpia sin el episodio bloqueado.
4. **Copias firmadas y frontera P3:** las copias firmadas de E1 están ligadas al diario inmutable (al restaurar una copia previa se reaplica automáticamente la retirada). El **borrado físico irreversible en producción pertenece a P3** y requiere política formal aprobada por tutor y DPD.
