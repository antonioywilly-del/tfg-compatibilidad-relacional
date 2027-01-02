# P3-D · Manual diario y revisión previa a la apertura

Para ensayar la solicitud conjunta utiliza [E0](E0_CAPTACION_Y_DISTRIBUCION_INVITACIONES.md) desde el gestor sin sesión abierta. Su registro adicional es independiente del diagnóstico P3-D. El resultado técnico de P3-D no habilita captación.

**Solo TEST y PREPRODUCCION con personas ficticias. PRODUCCION permanece bloqueada.**
El menú 6 y los comandos `panel` y `preflight` del gestor comparten el diagnóstico. No se necesita una base adicional. La simulación integral se ejecuta con pytest. Nunca la apuntes a una instalación existente.

## Abrir la jornada

1. Usa la cuenta local y el equipo previstos para el ensayo. Comprueba que las carpetas de la instancia están fuera de Git, de OneDrive y de otros directorios compartidos. Arranca el gestor habitual. Para un perfil existente, abre su configuración en la opción 1. Antes de trabajar consulta el panel 6.
2. Para comparar entornos, indica dos configuraciones externas distintas. En PowerShell desde la raíz del proyecto, sustituye las rutas de ejemplo por las de prueba. Los ficheros de estado cifrado y testigo son opcionales y se conservan en canales separados.

```powershell
$py = '.\.venv\Scripts\python.exe'
$env:PYTHONUTF8 = '1'
$cfg = 'D:\ENSAYOS\A\config.json'
$otra = 'D:\ENSAYOS\B\config.json'
& $py -m tfg.custodia.gestor panel --config $cfg
& $py -m tfg.custodia.gestor preflight --config $cfg --comparar-con $otra --json
& $py -m tfg.custodia.gestor preflight --config $cfg --comparar-con $otra `
    --estado-proteccion 'E:\Estados\vigente.tfgprot' --testigo 'F:\Testigos\ultimo.json'
```

3. Si el menú no puede abrir una instancia dañada, usa `preflight` desde PowerShell. Si falta el diario o falla un sello, detén el flujo. No improvises otra configuración ni sustituyas el diario con uno procedente de una copia.
4. Añade `--politica` para evaluar la política P3-C externa y `--requisitos` para contar referencias declaradas. Revisa sus originales por separado. Un JSON marcado como acreditado nunca concede autorización. Sin `--comparar-con` no se acredita aislamiento. Se contrastan los perfiles indicados, sin buscar perfiles privados en el equipo.

### Interpretación

| Estado | Criterio y actuación |
|---|---|
| APTO | Se superó el control técnico indicado, dentro del ensayo. Mantén sus condiciones y revalida antes del uso. |
| BLOQUEADO | Hay un conflicto o se ha perdido una garantía. Detén la operación afectada, conserva evidencias y revisa la acción indicada. |
| PENDIENTE | Falta un elemento, una actuación o una revisión. Puede ser normal antes de la primera recepción. |
| NO VERIFICABLE | No se obtuvo evidencia. En Linux, Windows/NTFS y BitLocker quedan aquí. Una conexión que no se probó también. |

El resultado técnico toma el estado más restrictivo de las filas de evidencia en el orden BLOQUEADO, NO VERIFICABLE, PENDIENTE y APTO. Separa el estado de cada control de las comprobaciones manuales, institucionales y científicas. Un resultado no apto puede coexistir con un ensayo funcional superado. El panel es una fotografía local, no un permiso ni un bloqueo global nuevo. Las operaciones mantienen las validaciones del gestor.

- `panel` devuelve 0 si pudo consultar la custodia, 1 si no. `preflight` devuelve 0 para APTO técnico, 1 para bloqueo y 3 para falta de evidencia o tareas abiertas. Los errores de sintaxis de argparse devuelven 2. La producción sigue bloqueada en todos ellos.
- El JSON de `panel` mantiene los principales contadores en raíz. Los estados detallados pasan a `evidencia`. Los nombres y directorios de exportación, los detalles de sincronización y las referencias privadas no aparecen. Para conocer un expediente concreto, abre la vista restringida correspondiente. No compartas salidas detalladas del gestor.
- El diagnóstico local comprueba la identidad HMAC de la instancia, la cadena de hechos y la coherencia E1/E2. Los informes se adjuntan en modo de lectura. Los vínculos legados sin sello se identifican como no verificables. Evita sesiones concurrentes y repite si cambia la revisión. En Windows el gestor consulta al sistema sobre ACL, propietario, unidad y protección del volumen. HMAC protege integridad. SQLite sigue necesitando cifrado real del almacenamiento.
- La configuración OAuth local acredita únicamente formato, proyecto cuando está especificado, cliente, permisos y vigencia. El registro y el manifiesto comprueban la instancia, aviso, zona, versión, correspondencia de preguntas y huella. Confirma manualmente la cuenta autorizada. La última sincronización no prueba conectividad actual.
- La opción completa `--probar-lectura-autorizada` solicita una consulta de estructura `forms.get`. **Omitirla en este ensayo**. Para una consulta real se requieren permiso expreso previo, una instancia de ensayo inscrita, cuenta y proyecto configurados, vínculo, controles de protección e aislamiento aptos. El cliente OAuth puede renovar el token ante un rechazo. No descarga respuestas en esta prueba. Los identificadores simulados solo se prueban con transporte inyectado. No hay envíos de invitaciones por el panel.

## Recepción y revisión

1. En las opciones 2–4 da de alta o reconoce a la persona por código personal. Registra un episodio con dos personas distintas. Entrega individualmente el enlace limpio y el código de cada invitación. No comuniques las respuestas del otro miembro. Para la prueba reproducible todo se simula.
2. Opción 5 para el lote local ficticio. Reserva la opción 13 para un entorno y una sincronización expresamente autorizados. Si falla una página, conserva el último estado confirmado y repite el barrido completo. No infieras ausencias a partir de una descarga parcial. Contrasta totales aceptados, repetidos, incidencias, incompletos y cuarentena.
3. En la opción 7 revisa alertas. Un par con episodios repetidos queda en Q14. Conserva ambos sin fusionarlos ni elegir uno automáticamente. Distingue de dos relaciones distintas con una persona común. Un envío parcial no crea una observación completa. Requiere dos informes y RAS 7/7 en ambos para estudiar Q. La satisfacción T1 es global del episodio.
4. Opción 9 para una salida nueva. Antes de cualquier uso, opción 11 o `vigencia --config $cfg --directorio <salida>`. Revisa el sello, la caducidad, el entorno y la retirada. El panel comprueba matriz X de 49 columnas canónicas T0, y M05_025 provisional, M01, elegibilidad y posiciones por componente. T1, códigos e identificadores quedan fuera de X. M05_025 combina el 75 % de la media con el 25 % del mínimo. M01 es la media. PLS-SEM sigue exploratorio.
5. Un paquete puede seguir íntegro y carecer de pliegues preparados por falta de cinco componentes o Jaccard sin ajuste. Ninguna persona puede cruzar particiones. Se reserva el bloque cero y cada ajuste se hace en entrenamiento. Con varias versiones vigentes, el panel evita sumar filas repetidas. Los recuentos de elegibles se muestran si solo una versión es válida. Un paquete obsoleto o alterado se separa, nunca se reutiliza. No hay entrenamiento.

## Retiradas, copias y cierre

- Opción 8. Verifica identidad, previsualiza el alcance, registra y comprueba el bloqueo por episodio o persona. Revisa los seis destinos. El informe de Google necesita correspondencia completa y comprobante autenticado del barrido de lectura. Una nota o una confirmación E1 no cierran ese destino. Conserva pendientes ante respuestas tardías, actuación no contrastada o comprobante ausente. Una verificación documenta el instante del barrido. Repite si hay cambios. Sheets, Drive, versiones, papelera y actuaciones manuales exigen control humano.
- Tras la retirada, comprueba la invalidez de cada exportación antigua. Usa `retirada regenerar-exportacion` solo tras verificar alcance, lote y confirmación. Revisa la elegibilidad de la versión nueva y comprueba de nuevo su vigencia tras más eventos. Toda consulta de detalles permanece en el equipo restringido.
- Usa `ciclo-vida inventario` y `ciclo-vida previsualizar-limpieza` para preparar la revisión de plazos. No deduzcas plazos legales de la plantilla. El panel no elimina archivos ni garantiza borrado irreversible, incluidas copias y soportes SSD.
- Opción 10. Crea copia completa y verifícala con P3-B. Mantén separadas la clave de respaldo, la clave HMAC, la copia y la evidencia independiente. La cabecera inventariada no acredita descifrado. La fila de verificación registrada coteja la huella del archivo con el registro local y la revisión del diario. No confíes solo en ese registro. Repite la verificación criptográfica antes de restaurar. La copia E1 aislada es insuficiente para E2.
- Exporta el estado de protección vigente y un testigo separado. El panel coteja firma del testigo, identidad, última secuencia y huella del archivo cifrado con el diario activo. No demuestra independencia física ni sustituye al verificador completo. Prueba la restauración únicamente en un destino de prueba nuevo y bajo control, con la instancia detenida. La transferencia de generación puede desactivar la anterior. Comprueba la supervivencia de las retiradas.
- **Pérdida total del diario vigente**. Detener la activación incluso con copia auténtica, estado cifrado y testigo válido. Usar únicamente inspección aislada. Una autoridad independiente de actualización por evento, exclusividad de generación y prevención de retrocesos sigue pendiente.
- Al cerrar, anota únicamente fecha, versión, estados agregados y pendientes en el registro protegido. Cierra sesión y controla las copias. No guardes claves, lotes, SQLite, testigos, registros ni exportaciones en Git o Notion.

## Checklist previo a cualquier propuesta de apertura

Estos puntos requieren evaluación externa y constancia documental. No atribuyen responsabilidades legales ni autorizaciones ya concedidas.

- [ ] Identificar responsable del tratamiento, custodios, operadores y suplencia. Obtener las autorizaciones de la UMA y del comité ético competente, la revisión del DPD y la conformidad del tutor en sus ámbitos. Revisar el protocolo y los riesgos.
- [ ] Acordar información, consentimiento, derechos, incidentes, conservación, retirada, cierre y traspaso. Revisar ubicaciones remotas, proveedores y permisos. Aprobar textos y versiones.
- [ ] Separar TEST, PREPRODUCCION y cualquier futuro entorno real. Verificar en Windows almacenamiento cifrado, ACL, claves independientes, recuperación, permisos efectivos y ausencia de acceso cruzado. Ensayar fallo de disco y la autoridad antirretroceso antes de considerar recuperación total.
- [ ] Ratificar y registrar las siete cuestiones del contrato de Formulario A.

| Pendiente | Resolución que se debe documentar |
|---|---|
| PEND-01 | Redacción Forms A de DEC-071 y tilde en A25. Sincronizar contrato y manifiesto si cambia. |
| PEND-02 | Incompletos, casos límite T0/T1 y RAS. Incluir Q13, revisión Q14 y tratamiento de ediciones en el protocolo. |
| PEND-03 | Opción A decidida (DEC-075); verificar texto H/M en invitación/S00–S02 y revisión art. 9. |
| PEND-04 | DEC-076: pospuesto, A/B independientes; autorización del aviso A sigue bloqueando producción. |
| PEND-05 | DEC-077: edición manual comunicada; verificar P25/P26 → P1 y A80 afirmativo → P27; supresión remota autorizada pendiente. |
| PEND-06 | Investigador confirma DEC-073; ratificación del tutor de M05_025, M01, PLS-SEM exploratorio. |
| PEND-07 | Investigador mantiene A48 descriptiva sin cambios; ratificación y prueba de comprensión/duración en piloto humano autorizado. |

- [ ] Revisión independiente de resultados y decisión de apertura separada. Ningún campo de configuración permite activar producción en esta versión.

## Reproducir la aceptación sin instalar una custodia

Ejecuta `python -m pytest -q tests/test_p3d_preflight.py` con Python 3.12 o superior compatible y temporales privados fuera del repositorio. El caso integral se parametriza en ambos entornos con navegador y red innecesarios. Genera 14 personas ficticias, 7 episodios, 13 respuestas y 2 páginas. Comprueba interrupción y reintento, 13 repeticiones, 6 elegibles y 5 tras retirada. Ensaya corrupción, restauración y reimportación de un lote anterior. No valida cuestionarios con personas ni el funcionamiento de servicios reales.

Referencias internas · [R1 · Riesgos y checklist único de apertura](RIESGOS_Y_CHECKLIST_APERTURA.md) · [R1 · Arquitectura consolidada](ARQUITECTURA_CUSTODIA_Y_FLUJO.md) · [P4 · Acta de aceptación](P4_ACTA_ACEPTACION_TECNICA.md) · [P3-A](P3_A_ENTORNOS_SEGURIDAD_Y_CONFIGURACION.md) · [P3-B](P3_B_COPIAS_COMPLETAS_Y_RESTAURACION.md) · [P3-C](P3_C_RETIRADAS_CONSERVACION_Y_CICLO_DE_VIDA.md) · [P3-B.2/C.1](P3_B2_C1_CORRECCIONES.md)
