# F1.07 — Población, unidad de registro e inclusión

**29-12-2026 · DEC-075 (PEND-03, opción A):** mantener 80 preguntas, sin filtro A05b. Texto a incorporar en invitación y S00–S02: «El Estudio A se centra en relaciones de pareja heterosexuales entre un hombre y una mujer que cumplan los criterios de inclusión indicados.» Verificar texto y ratificar ante tutor/DPD antes de la recogida.

**28-12-2026 · DEC-072.** El investigador establece explícitamente que el Estudio A se dirige **únicamente a parejas heterosexuales** con roles binarios distinguibles **`H` = hombre** y **`M` = mujer** (ratifica como criterio de inclusión `DEC-049`). Explicitar este filtro en la invitación/`S02` de Google Forms A, en los documentos éticos `01`/`02A`/`03A` y revisar el impacto bajo el art. 9 del RGPD en la EIPD antes de reclutar.

**18-12-2026 · DEC-067.** [S15 y S16](../04_formulario_y_custodia/PILOT_S15_S16_20261217.md). Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. Las propuestas temporales anteriores quedan como historial. [Reglas de elegibilidad](F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md).

**Histórico F1.20 del 01-12-2026. Propuesta sustituida por DEC-067.** [Calendarización y ventana](F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md). El investigador selecciona explícitamente el01-12 como propuesta de trabajo los últimos30 días comunes, hastaR0si vigente o rupturaEsi terminó. PROV-005 se precisa y conservaProvisional para el protocolo global; reglas de calendario/extremos/episodios, copia/adaptaciónRAS/Q y comparabilidad deben formalizarse. Duración alR0actual/Efinal; recencia12meses en CADArespuesta real. Fechasaproximadas por rangos y evento común reconocido; incertidumbre de límite/conflicto→revisión, sin fabricarQ.32casos/18checks de ingeniería no validan recuerdo. Resto de inclusión/captación/protocolo continúa por cerrar.

**Vigencia 23-11-2026, posterior al acta y a las aclaraciones del investigador:** TIPI-SPA10 por persona, selección estadística de ítems con datos TFG, duración mínima3 meses y ruptura máxima12 meses; T0 anterior al inicio, una observación por par y estudio SEM para Q. RAS7 se mantiene como línea. Copias, ventanaT1 y modelo exacto siguen por concretar. [Consolidación y orden de trabajo](../08_archivo_historico/cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). El prototipo v0.1 es legado de ingeniería y no habilita recogida real.

**23-11-2026. Entregable documental: reglas y propuesta para cierre, sin apertura de recogida.** Fuentes: [alcance](../01_gestion_y_alcance/PROJECT_SCOPE.md), [DECISIONS](../01_gestion_y_alcance/DECISIONS.md), [F1.06](../08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md), [contrato](DATASET.md), ratificación bilateral (`BILATERAL_CONFIRMATION_2026-11-23.json`, *histórico en Git `4753e25`*) y acta consultada. Los valores pendientes son condiciones que faltan para publicar el protocolo; no se rellenan por conveniencia.

## 1. Qué está acordado y qué debe resolverse

| Punto | Evidencia y estado | Consecuencia |
| --- | --- | --- |
| Una observación representa una relación histórica | DEC-003 y anteproyecto | Dos autorrespuestas se vinculan al mismo registro; no son dos relaciones |
| Aproximadamente 250–400 relaciones | Anteproyecto/DEC-004 | Objetivo de relaciones; 500–800 participaciones persona–relación si todas tienen dos miembros, no necesariamente personas distintas |
| Ambos miembros responden por sí mismos | DEC-006, ratificado por el investigador el 23-11 | No sustituir B por lo que A cree que respondería |
| Actuales y finalizadas | DEC-008 | La posibilidad de incluir finalizadas se conserva; la falta de colaboración no crea una etiqueta negativa |
| Mínimo histórico de un mes (`DEC-010`) | **Sustituido por `DEC-039` (23-11-2026):** duración mínima **3 meses** de calendario y máximo **12 meses** desde la ruptura en finalizadas | Aplicado en `src/tfg/data/temporal.py` y `forms_hm.py` (`DEC-067` mantiene la valoración global) |
| Adultos hoy y al inicio | **Confirmado por `DEC-044` (24-11-2026):** 18+ años al inicio y al responder | Aplicado en `S02` y `contract_hm.py`; no se autoriza incluir menores |
| Una relación por par inicialmente | Desarrollo operativo/contrato v0.1; Q14 | La definición de episodio y las reconciliaciones requieren cierre; no se suman silenciosamente |
| Población y canales concretos | Q10; acta sobre grupos y muestreo | Ámbito geográfico, marco lingüístico, captación, cuotas y criterio de parada pendientes |

Las comparaciones F1.02–04 preparan versiones españolas; la propuesta exige comprensión de la versión finalmente acordada y capacidad de autorrespuesta. Esto no establece representatividad nacional. **Por `DEC-072` (28-12-2026), el Estudio A se limita a parejas heterosexuales con roles binarios `H` (hombre) y `M` (mujer)**, resolviendo la incoherencia previa con `contract_hm.py` y `forms_hm.py`. Este criterio debe figurar explícitamente en la invitación, `S02` y el expediente ético antes de iniciar la recogida.

## 2. Unidad, fuentes y captación propuesta

La unidad de resultado es la **relación identificada**. A/B son posiciones arbitrarias. La identidad personal debe mantenerse entre registros; el T0 puede variar entre relaciones de una misma persona. La separación de entrenamiento/prueba se hace por personas/componentes, no solo por fila. El esquema operativo no admite dos episodios del mismo par: hay que resolverlos antes de importar, con una política documentada.

Propuesta de captación para discutir: invitación neutral a experiencias de relación, con respuestas personales privadas y sin anunciar una muestra exclusivamente de parejas felices. Son canales candidatos los medios institucionales autorizados, redes/contactos voluntarios y difusión permitida por el protocolo; no se selecciona uno, no se contacta a nadie y no se abre un enlace. Registrar el canal efectivo para describir cobertura, sin convertirlo en predictor T0.

La captación de finalizadas solo procede cuando ambos quieren participar. No se requiere ni se recomienda presionar para contactar a una expareja. Una respuesta aislada puede contarse como situación de captación si el protocolo lo permite, pero no completa el target bilateral. No se crea una rama individual de entrenamiento por esta tarea.

El acta menciona muestreo estratificado. Antes de aplicarlo deben distinguirse: (a) cuotas/captación por grupos, (b) descripción de cobertura y (c) reparto de evaluación. Ninguno asegura representatividad sin marco muestral; una estratificación de evaluación nunca debe romper una componente de personas para equilibrar estados o edades. No se añaden nuevas categorías sensibles o umbrales de edad/cohorte a partir de la nota sin necesidad justificada y revisión del protocolo.

## 3. Reglas verificables y resultado de revisión

La siguiente tabla especifica decisiones operativas de revisión, no una nueva implementación de `validate()`. Usar cuatro disposiciones separadas: **candidato a inclusión**, **sin target bilateral**, **pendiente de revisión** y **no incorporar**. No confundir una respuesta estructuralmente correcta con validez científica.

| Comprobación | Disposición propuesta | Evidencia que debe conservarse |
| --- | --- | --- |
| Dos consentimientos y dos autorrespuestas personales | Si no se cumplen, no incorporar a análisis bilateral; tramitar lo ya recogido según protocolo | Estado de participación autorizado, sin datos innecesarios de quien no consiente |
| S_A y S_B válidas según la copia y clave aprobadas | Si falta una, sin target bilateral; no cero, media disponible, proxy o imputación de T1 | Motivo de ausencia y versión, cuando proceda conservarlo |
| Misma relación/episodio y referencia temporal A/B compatible | Si hay discrepancia, pendiente de revisión | Anclajes/precisión/incidencia; no forzar consenso en satisfacción |
| Inicio, duración y ventana compatibles con el criterio aprobado | Candidato si se verifica; si no se conoce, revisión | No convertir meses aproximados en días exactos; véase F1.06 |
| Edad compatible con la regla adulta aprobada | v0.1 bloquea edad T0 menor de 18; el protocolo real debe resolver además edad actual | Solo precisión necesaria; no fecha de nacimiento por defecto |
| Dos identidades distintas y estables | Identidad ausente o incierta: revisión, sin asignar a CV | Resultado de validación/gestión del código, fuera de inputs |
| Repetición de relationship_id o par | No entrenar con duplicados sin resolver | Procedencia, versiones y disposición de la revisión |
| Episodio repetido/reconciliación | Revisión conforme a Q14; no sumar episodios ni elegir el más favorable | Definición adoptada de episodio y fuente de la decisión |
| Faltantes T0 permitidos por instrumento/contrato | No excluir automáticamente por `datos_completos=false` | Distinguir recuerdo, negativa, no aplica, omisión y fallo técnico en fuente privada |
| Dato fuera de rango o clave/copia desconocida | Revisión antes del scoring/importación | No corregir silenciosamente; mantener trazabilidad |
| Satisfacción muy baja o relación finalizada | No excluir solo por el resultado | La ruptura no es Q=0 y una relación larga no garantiza calidad |
| Todas las condiciones vigentes y parámetros del protocolo aprobados | Candidato a dataset analítico, aún sujeto a auditorías de versión y dependencia | Registro de inclusión y versión del dataset |

## 4. Parámetros que impiden congelar el protocolo real

> **Actualización de criterios vigentes (`DEC-039`, `DEC-044`, `DEC-045`, `DEC-067`, `DEC-071`–`DEC-073`):** quedan ya fijados la residencia en España, mayoría de edad `18+` al inicio y al responder, parejas heterosexuales `H`/`M`, **duración mínima de 3 meses de calendario**, **ruptura ≤ 12 meses** en relaciones finalizadas, valoración T1 sobre la **relación completa sin ventana de 30 días**, redacción principal de Forms A y jerarquía provisional de $Q$ (`M05_025` principal provisional, `M01` de referencia, `PLS-SEM` exploratorio, pendientes de ratificación del tutor). Siguen pendientes para congelar el protocolo real: canales de captación y criterio de parada, regla definitiva de respuestas incompletas, tolerancia/resolución de discordancias bilaterales y circuito ético-institucional autorizado (`F2.07`/CEUMA/DPD).

*Registro histórico de pendientes del 23-11-2026 (conservado para trazabilidad):* Faltan población/canales/criterio de parada; regla adulta definitiva; duración mínima revisada; definición de inicio/episodio; referencia T1 y tolerancia A/B; instrumento/omisiones; gestión de identidad incierta y circuito institucional. Su ausencia no se oculta con valores del prototipo. El plan puede quedar documentado; el formulario final y la importación real no pueden declararse cerrados.

No se establece un máximo universal de años desde la ruptura ni un nuevo mínimo de meses. F1.06 ya muestra que una ruptura reciente puede tener T0 remoto y que un mes natural puede tener 28/29 días. El acta contiene una frase temporal incompleta: precisa respuesta antes de usarla como filtro.

## 5. Registro de flujo y denominadores

Proponer un registro de captación autorizado por el protocolo, separado del archivo ML. Contar: invitaciones/contactos únicamente cuando sea lícito/viable conocerlos; personas interesadas/elegibles; relaciones iniciadas en formulario; participación bilateral completada; targets válidos/compatibles; casos en revisión; relaciones incluidas; personas únicas; componentes independientes. Una invitación pública puede no permitir conocer el total expuesto: declarar denominador desconocido.

Para cada exclusión conservar un motivo principal con orden documentado, y flags secundarios si procede; informar ambos sin sumar flags como si fueran personas distintas. Distinguir motivo de no participación de un miembro de su satisfacción no observada: no inferir la segunda del primero. Conservar versiones y una disposición final de revisión; si un caso se corrige, no contarlo dos veces.

| Salida de seguimiento | Regla de interpretación |
| --- | --- |
| Relaciones con dos informes | No equivalen a dos veces ese número de casos independientes |
| Personas únicas y participaciones | Una persona puede participar en más de una relación; informar ambos |
| Exclusiones por estado/canal/desfase | Descriptivas, con N y límites de celdas pequeñas |
| Porcentaje completado | Denominador declarado; no generalizar una tasa externa al TFG |
| Datos abandonados o sin consentimiento | Conservación/conteo dependen del protocolo; no se retienen contenidos por defecto |

## 6. Entrega y criterios

Se cubren los tres criterios de F1.07: separación acuerdos/propuestas; propuesta de adultos/captación/incompletos/duplicados/episodios; reglas auditables y denominadores. Los criterios evalúan la **propuesta documental**. Las decisiones abiertas se trasladan a los cierres existentes de instrumentos/target/protocolo y a F1.16. F1.08 puede desarrollar el diseño técnico sobre esta unidad sin afirmar que una población o cuota haya sido aprobada.

Fuentes: [anteproyecto](../01_gestion_y_alcance/PROJECT_SCOPE.md); [F1.01](CONSTRUCT_TIME_MATRIX.md); [F1.06](../08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md); [F1.05](../06_modelos_y_variable_objetivo/TARGET_AGGREGATION_COMPARISON.md); [DECISIONS](../01_gestion_y_alcance/DECISIONS.md); [plan experimental](../07_arquitectura_y_experimentos/EXPERIMENTS.md); acta del tutor. La documentación de sesgos de F1.13 completa el fundamento empírico de selección, supervivencia y recuerdo.
