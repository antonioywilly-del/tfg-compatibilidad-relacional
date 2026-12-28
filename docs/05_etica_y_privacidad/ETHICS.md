# Ética y protección de participantes

**28-12-2026 · DEC-072.** El investigador precisa que el Estudio A se circunscribe a **parejas heterosexuales** con roles binarios distinguibles `H` (hombre) y `M` (mujer). Antes de presentar la solicitud conjunta A+B, alinear los documentos `01`, `02A` y `03A` (y el cribado/invitación `S02` de Forms A) con este criterio de inclusión y revisar con el DPD el encaje del **art. 9 del RGPD** en la EIPD (la composición de la pareja permite inferir orientación sexual).

**19-12-2026 · DEC-069.** [Solicitud conjunta para revisión](../../MANUAL/Comite%20etica/INVENTARIO/Solicitud%20conjunta%202026-12-19/). El 01 incorpora memoria, las 80 preguntas y opciones del piloto consultado en Forms el 19 de diciembre e instrumento visual propuesto. 02A y 03A se limitan a calidad relacional. 02B y 03B tratan la atracción visual. El 04 es común. Se conservan los originales. El expediente se mantiene local, fuera de Git y Notion.

Antes de presentar, completar los datos administrativos, confirmar el cauce y las firmas y revisar con el tutor y la UMA la exposición de imágenes a otras personas en 02B, el consentimiento digital, los destinos, el visor, los plazos y las copias. Actualizar con el DPD el [registro](RECORD_OF_PROCESSING_ACTIVITIES.md) y la [evaluación de impacto](EIPD_AND_RISK_ASSESSMENT.md). La recepción de A sigue pausada. La redacción variada vigente del editor de Forms A queda adoptada como principal por `DEC-071` (28-12-2026), y `PILOT_S16_20261218.json` ya está alineado con ella. No se ha presentado la solicitud ni se ha autorizado reclutamiento.

**Actualización del 13-12-2026.** El [cribado y la matriz](EIPD_AND_RISK_ASSESSMENT.md) concluyen preliminarmente que procede una EIPD para la recogida tabular. Están disponibles la [ficha RAT para UMA](RECORD_OF_PROCESSING_ACTIVITIES.md) y las [dos capas informativas y la especificación de consentimiento en Forms](LAYERED_NOTICE_AND_FORMS_CONSENT.md). La revisión previa del expediente y sus anexos sirve de antecedente para el cierre con el IP y el DPD.

**Vigencia 23-11-2026, posterior al acta y a las aclaraciones del investigador:** TIPI-SPA10 por persona, selección estadística de ítems con datos TFG, duración mínima3 meses y ruptura máxima12 meses; T0 anterior al inicio, una observación por par y estudio SEM para Q. RAS7 se mantiene como línea. Copias, ventanaT1 y modelo exacto siguen por concretar. [Consolidación y orden de trabajo](../08_archivo_historico/cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). El prototipo v0.1 es legado de ingeniería y no habilita recogida real.

El [anteproyecto presentado](../01_gestion_y_alcance/PROJECT_SCOPE.md) contempla un dataset anonimizado como entregable y Google Forms para recogida. No determina publicación abierta ni elimina los requisitos del protocolo; la versión de trabajo enlazable por persona sigue siendo seudonimizada. Documentar y revisar la versión de entrega antes de compartirla. El PDF firmado se conserva localmente, fuera de Git y sin subir sus firmas a Notion.

Documento de diseño para revisión con tutor y órganos competentes, no dictamen jurídico ni autorización institucional. Antes de reclutar: concretar con UMA el cauce aplicable a este TFG, responsable del tratamiento, proveedor, permisos, conservación, retirada y eventuales datos especialmente sensibles. El CEUMA describe su ámbito de revisión de investigación; no se ha obtenido ningún informe para este proyecto. Fuente institucional: [funciones del CEUMA](https://www.uma.es/ceuma/info/11907/funciones-y-ambito-de-actuacion-del-ceuma/).

## Seudonimización y separación

Un código no convierte automáticamente los datos en anónimos. Si se puede enlazar una persona entre relaciones o existe tabla de contacto/códigos, hablar de **seudonimización**. No introducir nombres, correo, teléfono, dirección, fecha exacta de nacimiento ni fotos en el dataset tabular. Verificar identificabilidad indirecta por combinaciones raras de edad/zona/profesión.

Propuesta: asignar tokens aleatorios personales reutilizables bajo custodia controlada. Registro de contacto/retirada fuera del repositorio y del directorio ML, acceso restringido y almacenamiento institucional protegido. No derivar tokens de email sin un protocolo revisado. Si se pierde un token o no se puede resolver identidad, no afirmar person-disjoint real solo porque pasen los tests.

La definición y obligaciones aplicables deben revisarse en el [RGPD, Reglamento 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj). El sitio de EUR-Lex bloqueó la lectura automática de la versión consultada; no se da por realizada una auditoría jurídica. Retención y base jurídica concretas siguen pendientes del responsable institucional, no se inventa un plazo.

## Participación y privacidad interpersonal

Consentimientos separados e informados. Participación voluntaria, omisión y abandono posibles; explicar límites prácticos de retirada tras anonimización irreversible si llegara a hacerse. Nunca informar a A de la satisfacción/confianza de B ni de supuestas incompatibilidades. Evitar instrumentos o interfaz que faciliten coerción. No invitar automáticamente a exparejas. No comunicar rankings personales durante recogida.

Fotos y valoraciones visuales requieren protocolo/consentimiento independiente, finalidad y acceso delimitados; no reutilizar el consentimiento tabular. No se descargan datasets faciales ni se recogen fotografías en esta fase. Embeddings también pueden conservar información identificable. No inferir atributos sensibles desde rostros. Verificar licencia y condiciones de SCUT-FBP5500 antes de cualquier uso futuro.

## Sesgos y límites que se reportarán

| Riesgo | Evaluación / mitigación prevista | Límite restante |
|---|---|---|
| Generacional | Distribución por edades; error por cohortes si N lo permite | Cohorte, edad y duración no se separan causalmente con este diseño |
| Selección | Describir canales, población alcanzable y exclusiones | Muestra de conveniencia sin representatividad garantizada |
| Supervivencia | Proporción actual/finalizada, target y errores por estado | No ponderar para una población desconocida |
| Recuerdo | Anclaje T0, opción no recuerda, variables estables | Reconstrucción actual no es medición prospectiva |
| Hindsight | Separar instrucciones T0/T1 | Conocer la ruptura puede modificar recuerdos |
| Deseabilidad social | Autorrespuesta privada y ausencia de feedback individual | No desaparece por usar anonimato |
| Respuesta conjunta | Turnos separados, no consenso; probar plataforma | Influencia del otro y abandono diferencial |
| Traslado a desconocidos | Evaluación prospectiva futura independiente | Solo se observan parejas que llegaron a formarse |
| Visual/cultural | Subgrupos cuando haya datos y consentimiento | Atractivo agregado no es preferencia personal universal |

## Repositorio y publicación

`.gitignore` excluye datos y artefactos por defecto, incluidos CSV, JSONL, fotos y modelos. Es una barrera práctica, no un control de acceso ni una garantía contra `git add -f`. Revisar cambios preparados antes de cada commit. No incluir exports del formulario en notebooks ni logs, issues o chats públicos. PDFs originales se conservan localmente sin asumir derecho de redistribución.

Los informes públicos tendrán agregados revisados; suprimir grupos muy pequeños conforme al protocolo. No subir predicciones individuales ni muestras «anonimizadas» sin evaluación de reidentificación. La demo futura deberá usar datos sintéticos por defecto y explicar incertidumbre, alcance experimental y ausencia de garantía de éxito.

## Protocolo y consulta preparados — 23-11-2026

[F1.15](DATA_MANAGEMENT_PROTOCOL_DRAFT.md) desarrolla finalidad/datos, información y participación bilateral, acceso/custodia, conservación/retirada, entrega anonimizada y 12 comprobaciones pendientes de Google Forms. Incluye un texto propio de consulta institucional (§11), con destinatario específico sin confirmar y **sin envío**. La lectura focal actual de UMA/CEUMA, BOE/UE y Google se registra en su evidencia (`F1_15_EVIDENCE_2026-11-23.json`, *histórico en Git `4753e25`*); la apertura EUR-Lex requirió verificación y se utilizó el texto oficial BOE. El enlace CEUMA a proyecto con humanos devolvió 404. No se determina de ello el trámite aplicable ni una autorización para este TFG.

Responsable, base jurídica, cuenta/proveedor, accesos, plazos, retirada y destinatarios concretos continúan pendientes. Las dos respuestas propias ratificadas por el investigador no autorizan exposición entre miembros o contacto automático con exparejas. [F1.13](../07_arquitectura_y_experimentos/BIAS_AND_GENERALIZATION_PLAN.md) hace explícito el sesgo de selección bilateral y la incertidumbre de actuales/finalizadas. [F1.08](../03_diseno_metodologico_y_datos/IDENTITY_AND_SPLIT_PROTOCOL.md) propone separación de códigos/contactos sin afirmar que el circuito de recuperación esté implantado.

Se conserva la diferencia entre trabajo seudonimizado y entrega anonimizada por revisar. Sin participantes/fotos/identificadores reales en Git/Notion; la rama visual necesita protocolo propio. Las entregas documentales y el [traspaso F2](../08_archivo_historico/cortes_anteriores/F2_HANDOFF_DRAFT.md) no sustituyen requisitos institucionales ni inician recogida/piloto.


## Encargo institucional del acta — 23-11-2026

R11/R22encargan preparar consultaUMA y condiciones de entrega/publicación. La investigación posterior verifica el cauce específico del Subcomité de Investigación Humana; véase [informe de recogida e integridad](../02_bibliografia_y_estado_del_arte/investigaciones_post_tutor/COLLECTION_INTEGRITY_POST_TUTOR_2026-11-23.md) y sus enlaces oficiales actuales. Preparación no equivale a solicitud presentada/aprobación. No reclutar antes de comprobar el cauce aplicable. Datos íntimos/grupos sensibles requieren necesidad y proporcionalidad; el ejemplo «razas» del acta no crea una variable ni consentimiento suficiente. No se envían mensajes con esta actualización.



## Expediente concreto preparado — 24-11-2026

[Preparación del expediente](expediente_uma/UMA_APPLICATION_PREPARATION_2026-11-24.md) y [modelos oficiales](../../output/ethics_uma/2026-11-24/plantillas_oficiales/). IPformal=tutor segúnNormasGenerales; cuenta/datos/custodia y plazos siguen por validar. ContactoSIHceuma@uma.es,952134204,Gestorhttps://gp.uma.es/ceuma/; DPDdpo@uma.es. Verificar competencia y formalización(Gestorweb frente sedeart23), sin afirmar equivalencia no comprobada. El investigador confirma ausencia de reclutamiento y piloto; no se envía nada. Cuatro PDF editables,68campos, resumen302palabras, seis anexos y consulta lista para revisar. LosPDFconposibleDNI/firma se excluyen deGit; no hay consentimientos reales enNotion.

