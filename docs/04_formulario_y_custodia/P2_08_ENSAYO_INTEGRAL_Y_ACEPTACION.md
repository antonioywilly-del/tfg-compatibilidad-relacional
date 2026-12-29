# P2.08 · Ensayo integral conectado y criterios de aceptación (`TEST`)

| Campo | Valor |
| --- | --- |
| **Bloque** | `P2.08` · Ensayo integral conectado de extremo a extremo (cierre del Bloque P2) |
| **Fecha de ejecución** | `29-12-2026` |
| **Instancia Google Forms `TEST`** | `1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI` (`Formulario A · TEST API`, `notice_version = "TEST-FORM-A-V1"`) |
| **Manifiesto congelado `v2.0`** | [`configs/manifiesto_form_a_test_api_v2.json`](../../configs/manifiesto_form_a_test_api_v2.json) · SHA-256 `d65f70fc812a9e992b88055e417e3d86a125098fa97c3c4385f3290dfdccf31b` |
| **Sesión local de ensayo** | `D:\TFGMANUAL\CustodiaTFG_TEST\sesion_p2_08_20261228_235725` *(fuera de Git y OneDrive; datos 100 % ficticios)* |
| **Comando de extremo a extremo** | `python -m tfg.custodia.gestor google exportar --config <config_test.json> --json` *(y menú `13 -> i`)* |
| **Veredicto global P2** | **ACEPTADO EN ENTORNO `TEST`** (`0` participantes reales; producción bloqueada hasta P3) |

---

## 1. Hallazgo real capturado gracias al ensayo conectado (`forms_api.py`)

Durante la primera sincronización en vivo con respuestas auténticas enviadas a `Formulario A · TEST API`, Google Forms API v1 devolvió en **25 de 25 envíos nuevos sin editar** una asimetría sistemática de precisión entre marcas temporales:
- `createTime` truncado a **milisegundos** (3 decimales, p. ej. `2026-12-28T23:55:04.007Z`).
- `lastSubmittedTime` serializado en **microsegundos** (6 decimales, p. ej. `2026-12-28T23:55:04.007519Z`), con diferencias de `71 µs` a `959 µs` dentro exactamente del mismo milisegundo (`creacion_ns // 1_000_000 == envio_ns // 1_000_000`).

Con la comparación estricta previa (`creacion != envio`), el motor habría clasificado el 100 % de las respuestas reales nuevas como `EDICION`. Se corrigió en [`src/tfg/data/forms_api.py`](../../src/tfg/data/forms_api.py) (`_es_edicion_por_sello`) para tolerar exclusivamente ese truncamiento a milisegundos de Google, manteniendo el aislamiento estricto ante cualquier edición real `>= 1 ms` o con cambio de contenido, y se añadió la prueba de regresión `test_truncamiento_milisegundos_google_forms_api_no_es_edicion` en [`tests/test_recepcion_forms.py`](../../tests/test_recepcion_forms.py).

---

## 2. Cohorte ficticia enviada al formulario real `Formulario A · TEST API`

Se ejecutó el circuito real completo desde `gestor` (`alta_participante` → `reconocer_participante` → `registrar_episodio` → envío real HTTP `200` a Google Forms → `GET forms.googleapis.com/v1/forms/.../responses` → `E1 + E2` → `E3`):

- **12 episodios (`21` participantes ficticios, `10` H y `11` M):**
  - **Componente C1 (persona en múltiples episodios):** `Ep01` (`H1`+`M1`) y `Ep02` (`H1`+`M2`), ambos con 2 informes válidos.
  - **Componentes C2–C7 (6 parejas independientes):** `Ep03`–`Ep08`, cada uno con 2 informes válidos (`8` episodios elegibles en `7` componentes conexas independientes).
  - **Pareja con un único informe:** `Ep09` (`H8` responde, `M9` pendiente → `FALTA_INFORME`).
  - **Pareja repetida `Q14`:** `Ep10` y `Ep11` (mismo par `H9`+`M10` → ambos `REVISION_Q14` aunque `Ep10` reciba los dos informes).
  - **Reenvío + revocación/sustitución:** `Ep12` (`H10` envía dos veces con el mismo código → ambos en `REENVIO`, episodio en `REVISION`; `M11` revoca su primer código, envía el revocado → `CODIGO_INVALIDO`, y envía el reemitido → `ACEPTADA`).
  - **Código inventado (`ZZZZ-ZZZZ-ZZZZ`) y negativa (`No, prefiero salir`):** clasificados respectivamente como `CODIGO_INVALIDO` y `NEGATIVA` sin vincularse a ningún episodio.

---

## 3. Verificación de los criterios de aceptación de P2.08

| Criterio de aceptación | Resultado | Evidencia verificada en vivo (`sesion_p2_08_20261228_235725`) |
| --- | --- | --- |
| **1. Primera recepción** (solo informes correctos) | **OK** | `50` respuestas leídas de Google Forms API (incluyendo lote previo de prueba), **`20` altas válidas**, `0` falsas ediciones, `2` reenvíos aislados, `2` negativas no vinculadas, `26` códigos inválidos/revocados/ajenos rechazados y **`8` pares concordantes** (`Ep01`–`Ep08` en `CANDIDATA_CONDICIONAL`, `Ep09` en `FALTA_INFORME`, `Ep10`/`Ep11` en `REVISION_Q14`, `Ep12` en `REVISION`). |
| **2. Segunda recepción** (cero duplicados) | **OK** | `altas = 0`, `repetidas = 50`, `incidencias_nuevas = 0`. |
| **3. Interrupción durante descarga** (sin importación parcial ni pérdida) | **OK** | Corte simulado en `/responses` (`ErrorRedGoogle`) → bloqueado con `ErrorCustodia`, registrado `ERROR_RED` en `gestor_sync_google`, **`0` borrados falsos**, **`0` importaciones parciales** y recuperación limpia posterior. |
| **4. Caducidad de credenciales** (`invalid_grant`) | **OK** | Token caducado (`400 invalid_grant`) → bloqueado con `ERROR_AUTH` y aviso de reautorización sin alterar custodia ni informes; la resincronización posterior con el token válido devuelve `altas = 0`, `repetidas = 50`. |
| **5. Respuestas editadas (`EDICION` → cuarentena)** | **OK** | Edición posterior (`+5 s` y edad modificada) sobre un `responseId` auténtico descargado de Google (`Ep07`) → `ediciones = 1`, `forms_cuarentena` activado, episodio pasado a `REVISION`, cierre administrativo bloqueado sin regla aprobada y excluido de la exportación `exp_p2_08_post_edicion` (`6` elegibles, `5` componentes, `PREPARADA_TEST`). |
| **6. Cambio deliberado en la estructura del formulario** | **OK** | Alteración deliberada de una opción en `ras7_01` (`1afdc867`) contrastada contra `GET /v1/forms/1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI` en vivo → `gestor google verificar-formulario` y `gestor google sincronizar` salen con código `1` (`OPCIONES_MODIFICADAS`, `HUELLA_DISTINTA`), bloqueando antes de descargar `/responses`. Con el manifiesto congelado real: `valido = true`, `0` diferencias. |
| **7. Exportación y contrato de características/objetivos** | **OK** | Exportación directa sin intervención manual (`gestor google exportar`) → `exp_p2_08_inicial` (`estado = PREPARADA_TEST`, `vigente = true`, `8` elegibles, `7` componentes). `X.csv` conserva intactas las **46 características canónicas (`0..45`)** derivadas de las **29 variables T0** más los **3 indicadores P2.01 (`DISC-02`/`DISC-03`)** (`indecision_modelo_relacion`, `indecision_mascotas`, `ausente_apego_bloque`), conformando **49 características provisionales hasta ratificación del tutor**; `y.csv` = `M05_025` (provisional principal), `M01.csv` = `M01` (comparación), `q_sem = None`, `ratified = False`, `entrenamiento_modelos = False`. |
| **8. Particiones y cero fuga de personas** | **OK** | En las 3 exportaciones (`7`, `6` y `5` componentes): presentes el bloque de **reserva (`0`)** y los **4 pliegues de desarrollo (`pliegue_1`–`pliegue_4`)**, todos finitos (sin `NaN`/`inf`), **`0` personas compartidas entre bloques distintos**, y `Ep01`+`Ep02` (persona `H1` en dos episodios) siempre asignados al **mismo componente y mismo bloque**. |
| **9. Retirada y pérdida de vigencia** | **OK** | Retirada de `M8` en `Ep08` → `exp_p2_08_inicial` pasa inmediatamente a **`vigente_test = False`**; re-exportación directa (`exp_p2_08_post_retirada`) vuelve a **`vigente = True`** con `7` elegibles, `6` componentes, reserva + 4 pliegues y `Ep08` excluido (`RETIRADA`). |
| **10. Aislamiento `TEST` vs producción** | **OK** | `Formulario A · candidato definitivo` (`1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q`) permanece cerrado, sin publicar, con `0` respuestas y **bloqueado localmente con código `1`** antes de emitir peticiones de red. Credenciales OAuth, token, clave HMAC, bases SQLite y exportaciones residen fuera de Git y OneDrive. |

---

## 4. Frontera explícita con P3 (recogida real)

El bloque **P2** queda cerrado al demostrar la integración real de punta a punta con la infraestructura auténtica de Google Forms usando exclusivamente **participantes y respuestas ficticias**. Quedan explícitamente pendientes antes de abrir recogida real en **P3**:
- Ratificación del tutor sobre `PEND-01`–`PEND-07` (incluidas las reglas metodológicas para `Q14` y `EDICION`).
- Resolución CEUMA / DPD UMA y sustitución del aviso `TAB-2026-12-13-DRAFT` en `Formulario A · candidato definitivo`.
- Autorización institucional de cuenta/proyecto Google Cloud UMA (`F2.07`) y política formal de borrado irreversible en producción.

---

## 5. Cierre de regresiones de integración (`P2.1`)

Tras la auditoría de integración posterior a P2.08 se cerraron y probaron las dos regresiones de endurecimiento detectadas:

1. **Preservación íntegra de campos Google y aislamiento OAuth en restauración/recuperación:**
   - [`ConfigCustodia.con_base()`](../../src/tfg/custodia/config.py) sustituye únicamente `base` en `restaurar_copia_base()` y `recuperar_configuracion_restaurada()`, conservando intactos `google_form_id`, `google_form_url`, `google_ruta_credenciales`, `google_ruta_token`, `google_ruta_manifiesto` y `google_retencion_lote_horas`.
   - Se reforzó el aislamiento bidireccional entre los directorios operativos de custodia (incluida una `base` restaurada o el archivo de configuración JSON) y los directorios/archivos OAuth y manifiesto.
2. **Restricción estricta de guardado de lotes, exportación y purga previa a descarga:**
   - [`validar_destino_lote_nuevo()`](../../src/tfg/custodia/config.py) exige que todo `guardar_lote` o lote temporal sea un archivo `.json` **nuevo** (sin sobrescritura, escritura atómica `sobrescribir=False`) estrictamente dentro de `config.dir_lotes`, bloqueando bases, diario, informes, claves, credenciales, tokens, manifiestos, copias y exportaciones **antes de realizar ninguna petición HTTP o escritura**.
   - Se aplicó la misma protección previa a descarga en `exportar_desde_google_forms_test()` (`_resolver_destino_exportacion_nuevo()`) y endurecimiento de `purgar_lotes_temporales_google()`.
3. **Pruebas de regresión añadidas:** `test_p2_1_restaurar_y_recuperar_conservan_campos_google_y_protegen_oauth` y `test_p2_1_guardar_lote_restringido_a_dir_lotes_nuevo_pre_descarga_y_reapertura` en [`tests/test_p2_06_p2_07_operativa_google.py`](../../tests/test_p2_06_p2_07_operativa_google.py), verificando además la reapertura íntegra posterior de la custodia.
4. **Higiene operativa recomendada:** mantener el repositorio GitHub en estado **privado** (contiene identificadores/enlaces de formularios y el correo institucional en documentación/pruebas, sin credenciales ni bases SQLite) y mantener `Formulario A · TEST API` **cerrado (sin aceptar respuestas)** cuando no se estén ejecutando ensayos conectados.

