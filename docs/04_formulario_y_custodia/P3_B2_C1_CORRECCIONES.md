# P3-B.2 y P3-C.1 — correcciones de seguridad y aceptación TEST/PREPRODUCCION

## Punto de partida

Revisión Git `58e95136444525271c8a5230a99f22a4ff7c9a70` más los cambios locales P3-A, P3-A.1, P3-B, P3-B.1 y P3-C recibidos el 29/12/2026. No modifica datos reales, credenciales, reglas metodológicas ni el bloqueo de PRODUCCION.

## P3-B.2 — no reactivar retiradas ante pérdida total

Una copia, un `.tfgprot` y un testigo HMAC pueden ser auténticos y anteriores a una retirada. Su coincidencia prueba integridad y relación entre archivos, **no** que no existan cambios posteriores. Por tanto:

- Con diario vigente original: se conserva la restauración nominal y la transferencia controlada; un diario externo anterior o divergente se rechaza.
- Sin el diario vigente original: se verifica integridad, pero nunca actualidad (`INTEGRIDAD_EXTERNA_OK_ACTUALIDAD_NO_ACREDITADA` si el par externo coincide). La simulación/restauración operativa se bloquea, no crea una nueva instancia ni permite exportar. La inspección aislada de solo lectura sigue disponible.
- Conservar testigo y estado cifrado es útil para auditoría. La recuperación de desastre total operativa requiere un mecanismo institucional independiente, actualizado en cada evento, que impida retroceder y otorgue exclusividad de generación. No está implementado ni sustituido por un flag, un HMAC local o una declaración del operador. Es un requisito pendiente, no una garantía otorgada por el parche. Tampoco se presupone que una copia de la configuración sea el alojamiento vigente.

## P3-C.1 — confirmación remota trazable

- El comando genérico `retirada propagar` y la opción manual de menú no pueden confirmar `RECEPCION_GOOGLE`. Los antiguos eventos genéricos se conservan como histórico; sin comprobante firmado, el estado P3-C queda BLOQUEADO/PENDIENTE y no se cierra la solicitud. Una confirmación E1 por sí sola no acredita el barrido remoto.
- Antes de actuar, se exige correspondencia completa de las respuestas aceptadas, sin duplicados y con el único formulario autorizado por la configuración. Si falta una correspondencia, no se invoca actuador ni se acepta verificación parcial. Revisar la localización y, cuando proceda, la sincronización de solo lectura antes de una eliminación autorizada. Si no se puede resolver, conservar estado abierto; no adivinar identificadores. Retiradas sin respuestas aceptadas también quedan pendientes de procedimiento específico.
- El resultado debe contener una lista de respuestas válida y completa; no se convierte un objeto sin `responses` en una lista vacía. Se comprueba también si aparecen respuestas tardías con códigos de invitación del episodio extraídos del manifiesto.
- La confirmación del formulario se sustenta en el barrido; las comprobaciones Sheets, Drive, papelera/versiones y la actuación manual son declaraciones documentadas del custodio, no comprobaciones automáticas de otros servicios. El comprobante HMAC vincula el evento, retirada, formulario y conjunto exacto de identificadores protegidos; se escribe junto al evento y reflejo E1 en una transacción. Al consultar se valida el comprobante y el conjunto de respuestas. Las confirmaciones de los demás destinos siguen requiriendo actuaciones manuales reales y evidencia; el programa no prueba por sí solo el borrado irreversible.
- Es evidencia en el momento del barrido, no garantía permanente de ausencia de futuras respuestas. Se mantiene la exclusión local y deberá repetirse comprobación tras cambios o nuevas respuestas. El gestor continúa bloqueando PRODUCCION.

### Verificación remota de solo lectura (solo TEST/PREPRODUCCION)

Después de un procedimiento de eliminación manual expresamente autorizado y comprobación real por el custodio de cada ubicación, usar el OAuth y manifiesto de la configuración activa. No introducir códigos ni datos personales en la evidencia. No utilizar esta operación para declarar acciones que no se han realizado.

```powershell
.\.venv\Scripts\python.exe -m tfg.custodia.gestor retirada google-verificar `
  --config "<config TEST o PREPRODUCCION>" --retirada "<withdrawal_id>" `
  --responsable CUSTODIO_TFG --evidencia "Actuacion manual autorizada y documentada" `
  --forms-revisado --sheets-revisado --drive-revisado --papelera-revisada --confirmar --json
```

El comando no ejecuta eliminación en Google. Consulta `forms.get` y todas las páginas de respuestas con el cliente de solo lectura. Sin checklist completo, correspondencias válidas y ausencia de respuestas objetivo, la retirada no se verifica (salida distinta de 0). Los otros destinos siguen abiertos hasta sus comprobaciones respectivas.

## Pruebas y estado

- Regresión del par de estado/testigo auténticos pero obsoletos: no activa y no crea destino.
- Regresión de confirmación genérica y registro legado: estado abierto.
- Regresión de correspondencia parcial: no invoca actuador, no verifica.
- Barrido malformado, formulario divergente y respuesta tardía: no verifica.
- Prueba del total de páginas del cliente OAuth con transporte HTTP simulado: respuestas presentes bloquean, ausencia en dos páginas permite comprobante con checklist completo.
- No se ejecutan acciones en Google real ni operaciones sobre datos personales. Aprobación institucional, autoridad de recuperación total, conexiones Windows y pruebas operativas de preproducción siguen pendientes. No autoriza producción.
