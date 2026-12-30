# P4 · Acta de aceptación técnica del ensayo de custodia

**Fecha de cierre técnico:** 30/12/2026, 01:58:42 UTC (02:58:42 CET).

**Resultado:** circuito de ensayo TEST superado con reservas operativas y de seguridad. **PRODUCCIÓN BLOQUEADA.**

**Versión de referencia:** `7f702ce9db838543b91211f59040d5e2dc63f9bd` (P4-A). El asistente externo P4-D comprobó esta revisión antes de operar. No se afirma que P4-D esté publicado en Git.

## 1. Alcance y fuentes de evidencia

Ensayo exclusivamente con identidades, episodios y respuestas ficticias del Formulario A v1.2. Se usaron SQLite, diario de protección, API de Google Forms con OAuth de lectura, generador separado, cifrado de copias completas y una restauración controlada de nueva generación. Las cifras de Windows proceden de las salidas comunicadas por el operador en sesión y sus comprobaciones manuales; este documento no incorpora bases de datos, claves, códigos, respuestas individuales ni tokens. La prueba aislada anterior empleó transporte Google simulado: 46 pruebas de regresión superadas (14,16 s), además del circuito integral sintético. No se atribuye firma institucional ni se certifica autorización de apertura.

## 2. Resultados P4

| Punto | Evidencia y criterio | Veredicto |
|---|---|---|
| P4.1 | Consolidación de P4-A; batería Windows comunicada de 314 pruebas y 15 subpruebas. | Superado para la revisión indicada |
| P4.2 | TEST y PREPRODUCCIÓN inicializados en D; claves HMAC independientes, bases vacías e instancias aisladas. | Superado para ensayo |
| P4.3 | NTFS fijo, 18 directorios de perfiles aptos, BitLocker activo, 100 % del espacio utilizado cifrado. CIM no verificable; C sin cifrar, desbloqueo D manual. | Apto con reservas para datos ficticios |
| P4.4 | Circuito local PREPRODUCCIÓN y TEST conectado: 13 personas, 8 episodios, revocación y reemisión. | Superado |
| P4.5 | Copia v1.2 independiente: 80 preguntas, 27 secciones, 16 envíos concordantes; 16 altas y posteriormente 16 repetidas, 0 altas; incidencias nuevas y cuarentenas: 0. Histórico v1.1 separado. | Superado |
| P4.6 | E3 inicial vigente, 16 consentimientos, 2 episodios Q14 excluidos del análisis; X 6 × 49, 5 componentes, reserva y 4 pliegues, sin fugas detectadas. Q M05_025 provisional y M01. | Superado para el escenario |
| P4.7a | Clave de copia y sobre HMAC generados; copia completa compatible con 16 informes y diario vigente; inventario 1 completa, 0 E1 limitadas; estado y testigo `01_pre` emitidos. Se bloqueó activación sin diario, aun con testigo auténtico; inspección aislada sin activar/exportar. | Superado en Windows; independencia física pendiente |
| P4.7b | Retirada limitada al episodio E1, verificada por invitación, conservando E2. Exportación inicial inválida. Dos informes ficticios eliminados individualmente en Forms por el operador; barrido OAuth verificó ausencias previstas, 6 destinos cerrados, dataset X 5 × 49 vigente, 5 componentes; estados `02_retirada` y `03_cierre`. | Superado en Windows con confirmaciones manuales |
| P4.7c | Simulación compatible sin cambios; activación de nueva generación con diario vigente. E1 siguió RETIRADA, se reabrieron y verificaron recepción Google, temporales y copias. Resincronización 14 repetidas, 0 altas; E2 conservado; X 5 × 49 vigente y 5 componentes; estado `04_restaurada`. | Superado en Windows |
| P4.8 | Estado final comprobado a las 01:58:42 UTC; los seis destinos VERIFICADO, generación restaurada. Acta técnica consolidada con reservas. | Cierre funcional de ensayo; no autorización de producción |

## 3. Evidencia local final

- TEST original: 13 personas ficticias, 8 episodios, 16 informes inicialmente aceptados y seis observaciones elegibles. Dos episodios Q14 permanecen en revisión.
- Copia previa: compatible; 16 informes; diario vigente; una copia completa; se bloqueó recuperación sin diario con y sin testigo auténtico.
- Retirada: E1 excluido; E2 conservado; exportación de seis filas invalidada. Tras eliminación manual, el barrido completo acreditó la ausencia de las dos referencias remotas previstas.
- Antes y después de restaurar: cinco filas por 49 predictores, cinco componentes y E3 vigente. Tras restaurar, 14 respuestas remotas repetidas y ninguna alta. No reapareció E1.
- Salida final del gestor (30/12/2026, 01:58:42 UTC):

```text
Generación restaurada
CUSTODIA VERIFICADO
RECEPCION_GOOGLE VERIFICADO
TEMPORALES VERIFICADO
ANALISIS VERIFICADO
EXPORTACIONES VERIFICADO
COPIAS VERIFICADO
Fase terminada estado
```

La cobertura de Google incluye el comprobante de barrido OAuth y declaraciones manuales del operador sobre hojas vinculadas, Drive, papelera y versiones. Las comprobaciones de temporales, análisis, exportaciones y copias se registraron mediante confirmaciones explícitas. No equivalen a una certificación independiente de borrado físico ni a una comprobación de todos los servicios externos por software.

## 4. Incidencias y medidas correctoras durante P4-D

1. La lectura del `resumen.json` de la exportación inicial falló por acceso denegado en la ruta de exportación. La ACL era privada, pero el propietario de la exportación era el grupo Administradores. Se corrigieron propiedad y acceso explícito, exclusivamente para la cuenta del operador en esa exportación ficticia; no se relajaron las ACL globales ni se concedió acceso a terceros. El asistente volvió a verificar la firma y vigencia de E3 antes de la copia.
2. La instantánea coordinada falló en `ATTACH` de SQLite (`unable to open database` de la base de informes). Se constató que el archivo de informes también pertenecía al grupo Administradores. Se corrigieron propiedad y acceso específico del operador, y se retomó el paso de copia con la clave y sobre ya existentes, sin reinicializar ni duplicar paquetes. Resultado: copia compatible de 16 informes, testigo emitido y pruebas negativas superadas.
3. Antes de producción, debe eliminarse la causa de la propiedad incorrecta en la creación de nuevos archivos y directorios Windows; verificar propietario y ACL de archivos derivados, no solo carpetas raíz, y probar el ciclo en una cuenta operativa no elevada. Añadir diagnósticos seguros de errores y reanudación tras una fase parcial; no asumir que la reparación manual constituye una solución de código.
4. La sincronización ordinaria antes de restaurar puede avanzar revisión e impedir una restauración. Se utilizó regeneración específica de P3-C antes de restaurar y resincronización ordinaria después. El cierre de propagación puede invalidar una matriz intermedia; se comprobó vigencia final. No se editaron manualmente el diario ni las bases de datos.

## 5. Alcance de las reservas y condiciones pendientes

| Materia | Estado | Acción de cierre |
|---|---|---|
| Independencia física de testigos, copias y claves | Pendiente. Operador no dispone de USB/disco externo en este ensayo. | Custodiar testigos verificables fuera del equipo, respaldos cifrados y claves por canales separados; cotejar SHA-256 sin exponer claves. Separación de carpetas en D no equivale a independencia física. |
| Desastre total sin diario vigente | Bloqueo correcto demostrado; recuperación completa no acreditada. | Resolver autoridad antirretroceso independiente y política de recuperación ante pérdida de todo el equipo, sin desactivar controles. |
| Seguridad Windows | D protegido; C sin cifrar; CIM no verificable; incidencia de propietario corregida en TEST. | Auditar rastros temporales y copias, protección efectiva de archivos nuevos, espacio previo no cifrado, recuperación y riesgos del puesto, según las condiciones aprobadas. |
| Generación activa | Restaurada TEST; configuración original fuera de servicio como generación operativa. | No volver a abrir la configuración anterior para operar; conservar dependencias del diario, claves, manifiesto y registro. Planificar nueva copia completa de generación activa con respaldo independiente. |
| PREPRODUCCIÓN y formulario definitivo | No se acredita OAuth en PREPRODUCCIÓN ni acceso/recogida real. | Resolver configuración autorizada, revisión visual del flujo del formulario y preflight de P3-D antes de apertura. |
| Metodología | Q M05_025, Q14 y reglas/instrumentos requieren ratificación aplicable. | Revisión con tutor, tratamiento de incompletos/ediciones y ratificación formal. El ensayo no mide validez psicométrica ni rendimiento predictivo. |
| Institución y privacidad | Pendiente resolución ética favorable aplicable y determinación de responsabilidades/condiciones de tratamiento. | Resolver con tutor, UMA y DPD las bases, avisos, derechos, conservación, seguridad, cuentas y prestadores; mantener A/B separados. |
| Revisión metodológica con el tutor | Pendiente documentar la resolución de PEND-01 a PEND-07. | Vincular cada decisión al acuerdo que la resuelva antes de la apertura. |
| Revisión institucional y plazos | Pendiente acreditar el dictamen del CEUMA que corresponda y las condiciones de la UMA con asesoramiento del DPD. | Documentar los plazos de conservación por tipo de dato, incluidos respaldos, y el procedimiento de supresión. |
| Producción | BLOQUEADA. | Habilitación futura explícita y controlada solo después de cerrar requisitos, nunca mediante cambio informal de JSON. |

Las seis y cinco observaciones son evidencia de funcionamiento técnico, no un dataset para evaluar rendimiento científico ni una muestra real. La exclusión analítica y el bloqueo lógico de copias no acreditan supresión física. No se ha realizado entrenamiento ni tratamiento de participantes reales.

## 6. Decisión técnica y próximos pasos

Se da por completada la validación operativa P4-C/P4-D del escenario TEST ficticio. Se admite el cierre técnico del ensayo con las reservas descritas. La aceptación institucional, respaldos físicamente independientes y producción no se dan por autorizados. No se atribuye firma al operador ni al tutor.

Conservar la generación restaurada, diario activo, claves protegidas, manifiestos, registros e inventario, sin mover ni borrar las dependencias. El formulario histórico permanece separado; la copia P4-C debe continuar cerrada con 14 respuestas. No reejecutar altas ni restauración sobre este escenario.

Próximo paso: revisión del panel y preflight P3-D sobre la nueva configuración TEST, creación controlada de respaldo de la generación activa y plan de corrección de permisos Windows; preparar la transición a producción en un bloque distinto, sin recopilar datos reales antes de las autorizaciones y condiciones técnicas aplicables.
