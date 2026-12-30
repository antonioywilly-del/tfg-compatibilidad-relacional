# Información por capas y consentimiento en Google Forms

## Borrador candidato `TAB-2027-01-V1` (corte 28-12-2026 · no autorizado; pendiente de cierres institucionales y técnicos)

Este borrador incorpora las decisiones del investigador del 28-12-2026 (`DEC-071`–`DEC-073`): Estudio A enfocado en **parejas heterosexuales (`H` = hombre, `M` = mujer)**, propuesta de **consentimiento expreso en casilla única (Opción A, arts. 6.1.a y 9.2.a RGPD)**, duración estimada de **5–15 minutos** (pendiente de medir en piloto humano), canal propuesto de retirada y dudas en **`a.vera.3@uma.es`**, acceso diferenciado tutor/IP + estudiante y código candidato **`TAB-2027-01-V1`**. **Este texto es un borrador candidato; ni el consentimiento ni el despliegue en Google Forms A están autorizados.** El formulario real continúa pausado en `TAB-2026-12-13-DRAFT` con `0` respuestas y no debe modificarse ni abrirse hasta completar todos los cierres siguientes.

> **Cierres institucionales y técnicos pendientes comprobados antes de autorizar o activar la recogida:**
>
> **A. Cierres institucionales, éticos y de protección de datos:**
> 1. **Solicitud ética conjunta A+B ante el CEUMA ([ETHICS.md](ETHICS.md)):** alinear `01`, `02A` y `03A` con `DEC-072` (parejas heterosexuales `H`/`M`), completar datos administrativos, confirmar cauce/firmas, presentar la solicitud y obtener resolución favorable (actualmente no presentada ni autorizada).
> 2. **Cierre formal de EIPD y RAT ([EIPD_AND_RISK_ASSESSMENT.md](EIPD_AND_RISK_ASSESSMENT.md), [RECORD_OF_PROCESSING_ACTIVITIES.md](RECORD_OF_PROCESSING_ACTIVITIES.md)):** obtener asesoramiento y validación del tutor/IP y del DPD (`dpo@uma.es`) sobre base jurídica y excepción del **art. 9.2.a RGPD** (y art. 9 LOPDGDD si procede) por inferencia de orientación sexual (`DEC-072`) y pregunta opcional de tipo de relación, redacción exacta de la casilla de consentimiento y riesgo residual.
> 3. **Plazos concretos de conservación y supresión:** definir por bloque (claves/custodia, evidencias de consentimiento y retiradas, respuestas brutas/parciales, dataset de trabajo seudonimizado, copias y entrega anonimizada).
> 4. **Cuenta titular, encargado y transferencias internacionales:** confirmación institucional (UMA/SCI/DPD) de cuenta autorizada, condiciones del art. 28 RGPD en Google Workspace UMA, eventuales transferencias internacionales y garantías aplicables, roles/permisos y continuidad de custodia tras la baja de la cuenta estudiantil.
> 5. **Ratificación metodológica con el tutor ([QUESTIONS_TUTOR.md](../01_gestion_y_alcance/QUESTIONS_TUTOR.md)):** ratificación formal de `DEC-071`–`DEC-073` (redacción Forms A, criterio `H`/`M`, `M05_025` principal provisional / `M01` baseline / `PLS-SEM` exploratorio) y regla definitiva de respuestas incompletas.
>
> **B. Cierres técnicos y operativos ([PILOT_QA_20261219.md](../08_archivo_historico/custodia_y_piloto_previos/PILOT_QA_20261219.md), [F2_TASKS.md](../01_gestion_y_alcance/F2_TASKS.md), Entregas 1–3 en `TEST`):**
> 1. **Actualización y revisión de acceso de Google Forms A (solo tras aprobación):** sustituir `TAB-2026-12-13-DRAFT` por la versión aprobada, explicitar `DEC-072` en `S02`/invitación y revisar el ajuste de acceso del formulario original antes de reabrir.
> 2. **Gestión del botón «Enviar» en pantallas de consulta y salida:** acordar y probar en entorno controlado cómo evitar o suprimir envíos improcedentes (incluida la negativa inicial), dado que descartar en el importador no borra el registro remoto de Forms/hoja.
> 3. **Despliegue autorizado de custodia y conexión autenticada (`F2.07`):** las entregas SQLite/recepción/flujo (`CUSTODIA_PERSISTENTE.md`, `RECEPCION_FORMS_TEST.md`, `FLUJO_HM_TEST.md`) operan hoy exclusivamente en **`TEST`** con datos ficticios. Quedan pendientes la conexión autenticada real a la API de Google Forms con manifiesto de IDs reales (`form_id`, `question_ids`, `notice_version`), la verificación independiente de permisos NTFS y cifrado del volumen, el procedimiento de custodia/recuperación/rotación de claves HMAC, la propagación verificada de retiradas y la resolución operativa de ediciones y borrados remotos.
> 4. **Piloto humano autorizado y congelación (`F2.09`):** medir comprensión, duración real, fatiga móvil en TIPI/ECR, omisiones e incidencias bilaterales antes de congelar la versión de `F3`.

### Capa 1 (`TAB-2027-01-V1`, borrador candidato) · Antes de pedir códigos o respuestas

> **Responsable.** Universidad de Málaga (UMA, NIF Q2918001E). Delegado de Protección de Datos (DPD): dpo@uma.es.
>
> **Quién puede participar y qué pedimos.** Estudio de investigación dirigido a personas mayores de 18 años en España que participan por separado sobre una relación de pareja heterosexual (actual o finalizada en los últimos 12 meses, con al menos 3 meses de duración). Duración aproximada: **5–15 minutos**.
>
> **Para qué se usarán tus datos.** Estudiamos cómo las características anteriores al inicio de la relación (recordadas retrospectivamente) se asocian con la satisfacción posterior, elaborando perfiles de investigación y estimaciones experimentales de compatibilidad. Si ambos miembros participan por separado, enlazamos sus respuestas mediante códigos seudónimos. Cada persona responde en privado; tu pareja o expareja nunca verá tus respuestas ni puntuaciones.
>
> **Participación, categorías especiales y base jurídica.** Tu participación es voluntaria y se basa en tu **consentimiento expreso** (arts. 6.1.a y 9.2.a del RGPD), incluido el hecho de que el enfoque en parejas heterosexuales y la pregunta opcional sobre tipo de relación pueden revelar aspectos de tu orientación o vida sexual. Puedes abandonar antes de enviar o retirar tu consentimiento después escribiendo a **a.vera.3@uma.es**, sin avisar a la otra persona y sin consecuencias.
>
> **Entorno y derechos.** El cuestionario utiliza Google Forms en entorno institucional UMA *(condiciones de cuenta y eventuales transferencias internacionales sujetas a confirmación final del CEUMA/DPD antes de la apertura)*. Puedes ejercer tus derechos RGPD en **dpo@uma.es** o reclamar ante la Agencia Española de Protección de Datos (aepd.es). Lee la información completa a continuación antes de decidir.

### Capa 2 (`TAB-2027-01-V1`, borrador candidato) · Hoja informativa ampliada

> **El estudio y sus responsables.** El TFG *«Predicción de Compatibilidad Relacional y Recomendación de Emparejamientos mediante Aprendizaje Automático Multimodal»* (ETSI Informática, UMA) estudia la relación entre características previas al inicio de la pareja y la satisfacción global posterior. El responsable del tratamiento es la **Universidad de Málaga** (NIF Q2918001E, Avenida de Cervantes 2, 29016 Málaga, tel. 952 131 000). Investigador responsable (IP/tutor): **Francisco de Asís Fernández Navarro** (`fafernandez@uma.es`). Estudiante investigador: **Antonio Vera Bermán** (`a.vera.3@uma.es`). Delegado de Protección de Datos (DPD): **dpo@uma.es**.
>
> **Quién puede participar y qué pedimos.** Pueden participar personas de **18 años o más** (al inicio de la relación y al responder) residentes en España, respecto a una relación de **pareja heterosexual** de al menos 3 meses de duración (vigente o finalizada hace 12 meses o menos). Tiempo estimado: **5–15 minutos**. Cada miembro responde a solas, introduciendo un código individual de invitación y contestando preguntas sobre contexto previo, personalidad, apego, valores, intereses, hábitos, preferencias y satisfacción global con la relación. Las preguntas opcionales pueden dejarse en blanco. No escribas nombres, correos ni datos identificativos tuyos ni de tu pareja. El sistema registra el identificador técnico de envío, la fecha y la versión de este aviso (`TAB-2027-01-V1`).
>
> **Cómo se usan los datos.** Comprobamos la elegibilidad y enlazamos las dos respuestas mediante códigos seudónimos cuando ambos miembros consienten y sus referencias coinciden. Aplicamos métodos estadísticos y de aprendizaje automático para investigar factores asociados a la satisfacción y evaluar estimaciones experimentales de compatibilidad. No se adoptan decisiones automatizadas con efectos jurídicos ni similares, ni se entregan puntuaciones, recomendaciones ni diagnósticos individuales a los participantes. Los resultados publicados serán agregados y revisados; la versión de entrega del dataset se preparará mediante anonimización irreversible verificada antes de su difusión o archivo.
>
> **Base jurídica y categorías especiales.** El tratamiento se basa en tu **consentimiento libre, informado y expreso** (**art. 6.1.a** y **art. 9.2.a del RGPD**). Al circunscribirse el Estudio A a parejas heterosexuales (roles hombre/mujer) e incluir una pregunta opcional sobre exclusividad/tipo de relación, tu participación puede revelar información sobre tu orientación o vida sexual. Puedes omitir la pregunta opcional sin abandonar el estudio. Si no das tu consentimiento, el cuestionario finaliza de inmediato sin pedir códigos ni respuestas.
>
> **Quién accede, dónde se alojan y conservación.** Solo acceden el estudiante investigador y el tutor/IP de la UMA con permisos diferenciados según función y bajo compromiso de confidencialidad, manteniendo la custodia de códigos y claves HMAC separada de las respuestas analíticas y sin subir datos reales a repositorios públicos ni a herramientas externas. La otra persona nunca recibe aviso de tu participación ni acceso a tus respuestas.
> - *Entorno y transferencias internacionales (pendiente de ratificación CEUMA/DPD):* cuestionario alojado en Google Forms bajo entorno institucional UMA; antes de abrir la recogida se confirmarán formalmente la cuenta titular y, si existieran transferencias internacionales fuera del EEE, sus garantías aplicables (Decisión de Adecuación o Cláusulas Contractuales Tipo).
> - *Plazos de conservación (pendiente de ratificación CEUMA/DPD):* las claves de custodia y respuestas brutas se conservarán únicamente durante el desarrollo, verificación y defensa del TFG, procediéndose después a su supresión o anonimización irreversible; las evidencias de consentimiento y retiradas se conservarán aparte durante el plazo de acreditación que establezca la UMA.
>
> **Retirada, derechos y dudas.** Puedes abandonar antes de enviar cerrando la pestaña sin pulsar «Enviar». Una vez enviado, puedes retirar tu consentimiento o plantear dudas en cualquier momento escribiendo a **a.vera.3@uma.es** indicando «Estudio A» y si afecta a una relación o a todas tus participaciones (sin incluir datos de la otra persona). No necesitas autorización de tu pareja ni se le comunicará tu retirada. Al recibir tu solicitud bloquearemos el enlace del par afectado y aplicaremos la supresión correspondiente; la retirada no afecta a la licitud del tratamiento previo y, una vez anonimizados los datos de forma irreversible, ya no será posible localizar tu aportación. Puedes ejercer tus derechos de acceso, rectificación, supresión, limitación, oposición y portabilidad ante **dpo@uma.es**, y reclamar ante la Agencia Española de Protección de Datos (**aepd.es**).

### Configuración propuesta en Google Forms A (`TAB-2027-01-V1`, Opción A — borrador candidato no desplegado)

- **Pregunta de decisión (`S01`, opción única obligatoria):** `¿Quieres participar voluntariamente en este estudio?` → `Sí, quiero participar` / `No, prefiero salir`.
- **Casilla única obligatoria (`S01`, tipo Casillas, sin «Otra»):**
  - **Título:** `Consentimiento para el tratamiento de mis datos`
  - **Descripción propuesta:** `Versión de la información: TAB-2027-01-V1`
  - **Texto de la opción (compatible sin cambios con `forms_consent.py` y `forms_hm.py`):** `He leído la información del estudio y consiento que la Universidad de Málaga trate mis datos para la investigación tabular descrita.` *(Si el DPD solicita añadir «expresamente» y citar el art. 9.2.a dentro de la propia casilla, actualizar al unísono la constante `CONSENT_TEXT` en `src/tfg/data/forms_consent.py` y los tests asociados antes de aprobar el texto final.)*
- **Manifiesto candidato de despliegue (no activo ni autorizado):** `"notice_version": "TAB-2027-01-V1"` *(requiere aprobación previa de los cierres institucionales y técnicos anteriores y asignación de `form_id`/`question_ids` reales en el entorno autorizado).*

---

## Histórico del borrador previo (`TAB-2026-12-13-DRAFT` · conservado para trazabilidad)

**19-12-2026 · DEC-069.** El [expediente de revisión](ETHICS.md) separa 02A/03A de 02B/03B. La casilla vigente de Forms cubre la propuesta tabular previa. Antes de activar la recogida, adaptar y versionar la información y las decisiones separadas de 03A, incluida la autorización opcional sobre el tipo de relación. Verificar los efectos del rechazo o retirada sin enviar datos de terceros. En B se requerirá un proceso independiente antes de la carga. No se ha modificado el formulario.

**Comprobación del 14-12-2026.** [DEC-058 y entrega 1](../08_archivo_historico/entregas_piloto_anteriores/PILOT_ENTRY_20261214.md). El original se encontró publicado con recepción activa. Se pausó con autorización y se comprobó que hay cero respuestas. Forms ofrece vincular una hoja y muestra desactivada la opción de desvincular. No se cambió el destino. Verificar la hoja privada, las columnas de la fórmula y el adaptador antes de recoger datos. Se conserva la versión de la casilla. La bienvenida refuerza la instrucción de responder por separado.

**Borrador `TAB-2026-12-13-DRAFT` para revisión del IP/DPD.** Completar los campos entre corchetes, armonizar con los modelos y firmas que exija la UMA y asignar una versión aprobada antes de recabar datos. La cuenta solicitada para configurar el borrador es `a.vera.3@uma.es`.

**Configurado el 13-12-2026.** El borrador S00–S01 está en Google Forms bajo la cuenta UMA indicada, con acceso de editor restringido. Su vista previa muestra «Sin publicar» y el panel de respuestas muestra cero envíos. La hoja vinculada es privada y tiene una pestaña `control_respuesta` con la marca temporal, `version_consentimiento` y `consentimiento`.

**Entrada unificada · DEC-057.** «Estudio sobre relaciones de pareja» es el título visible del formulario de trabajo «Piloto TFG · Compatibilidad relacional». La primera pantalla presenta una bienvenida breve, la autorrespuesta privada, la duración por medir y la información ampliada antes de la decisión. Los apartados de abajo conservan el material de revisión del IP/DPD. La versión limpia agrupa los cierres pendientes en una nota antes de decidir. La casilla conserva la misma pregunta, opción y versión para el mapeo existente.

## Capa 1 · Antes de pedir códigos o respuestas

> **Responsable.** Universidad de Málaga (UMA). Delegado de Protección de Datos (DPD): dpo@uma.es.
>
> **Para qué se usarán tus datos.** Estudiamos cómo las características que recuerdas de antes de iniciar una relación se relacionan con tu satisfacción posterior. Elaboraremos perfiles de investigación a partir de tus respuestas y estimaciones experimentales de compatibilidad. Si ambas personas deciden participar por separado, enlazaremos sus respuestas mediante códigos. Cada persona responde por sí misma. Solo el equipo autorizado tratará las respuestas según su función y cada miembro mantendrá privadas sus respuestas y puntuaciones.
>
> **Participación y base jurídica.** Tú decides si participas. Trataremos los datos del estudio con tu consentimiento. Puedes parar antes de enviar o retirarlo después sin consecuencias por dejar de participar. El cuestionario usa Google Forms en el entorno institucional. [Completar información breve sobre destinatarios o transferencias si procede tras verificar el entorno.]
>
> **Tus derechos.** Contacta con el DPD en dpo@uma.es para ejercer tus derechos. La información completa explica cómo retirar el consentimiento y cómo se conservarán tus datos. Puedes presentar una reclamación ante la Agencia Española de Protección de Datos.
>
> **Información completa.** [Leer la hoja informativa versionada antes de decidir; mostrarla en el formulario o enlazarla sin inicio de sesión.]

## Capa 2 · Hoja informativa ampliada

> **El estudio y sus responsables.** El TFG «Predicción de Compatibilidad Relacional y Recomendación de Emparejamientos mediante Aprendizaje Automático Multimodal» estudia la relación entre características previas y satisfacción posterior. La Universidad de Málaga (NIF Q2918001E, Avenida de Cervantes 2, 29016 Málaga, teléfono 952 131 000) es responsable del tratamiento. El investigador responsable es Francisco de Asís Fernández Navarro (fafernandez@uma.es) y el estudiante es Antonio Vera Bermán (a.vera.3@uma.es). Puedes contactar con el DPD en dpo@uma.es.
>
> **Qué pedimos.** Puedes participar si tienes 18 años o más al responder y los tenías cuando empezó la relación, participas desde España y cumples los criterios explicados al inicio. Cada persona responde en privado sobre su propia experiencia, indicando códigos, datos generales sobre sí misma, fechas o referencias de la relación, rasgos, hábitos, preferencias, apego y satisfacción. El sistema registra el identificador de envío, la fecha y la versión de la aceptación. [Precisar duración, preguntas opcionales y uso de contacto, si se recoge.] Evita incluir nombres, datos de contacto o información identificativa de la otra persona. El estudio descrito se realiza mediante cuestionario y análisis tabular.
>
> **Cómo se usan los datos.** Comprobamos la elegibilidad y enlazamos las dos respuestas si ambas personas aceptan y sus referencias coinciden. El equipo investigador usa procedimientos estadísticos y de aprendizaje automático para estudiar los datos y obtener estimaciones experimentales. El equipo revisa los resultados como parte de la investigación. Tu participación no está sujeta a una decisión automatizada con efectos jurídicos o efectos similares. Las respuestas y puntuaciones individuales son privadas. La memoria y las comunicaciones del estudio usarán resultados revisados. La entrega de datos prevista en el proyecto se preparará para impedir razonablemente que se pueda identificar a personas, con acceso y destino revisados por la UMA.
>
> **Por qué podemos tratarlos.** La base prevista para el tratamiento de investigación es tu consentimiento (art. 6.1.a del RGPD). [Si hay categorías especiales tras revisar los ítems, indicar cuáles, para qué y qué supuesto del art. 9 se aplica. Añadir, cuando proceda, una declaración explícita y específica.] Dar tu consentimiento es voluntario. Las respuestas requeridas sirven para comprobar la participación o realizar el estudio. Si decides no prestarlo, tu cuestionario termina antes de pedir tus códigos o respuestas del estudio.
>
> **Quién accede y dónde.** Los datos se manejan con códigos. La correspondencia necesaria para localizar tus datos se mantiene separada y su acceso se restringe. [Precisar funciones autorizadas, custodio, encargado de Forms, destinos y destinatarios aplicables.] [Identificar transferencias internacionales, garantías y cómo obtener copia si procede, o confirmar expresamente su ausencia.] La otra persona no recibe aviso sobre tu decisión ni acceso a tu cuestionario. Los datos se conservan según [plazo o criterio por conjunto, incluidas evidencias, copias, solicitudes y datos de trabajo].
>
> **Retirada y derechos.** Puedes abandonar antes del envío. Después, escribe a [canal operativo de retirada] con el mínimo de información necesario para localizar tus respuestas. No necesitas la autorización de la otra persona. Retirar tu consentimiento no afecta a la licitud del tratamiento anterior a la retirada. El equipo revisará el efecto sobre los datos vinculados de la relación y los resultados derivados. [Describir plazos, efectos y límites por fase antes de aceptar.] Una vez que existan resultados irreversiblemente anónimos, no será posible localizar en ellos tu aportación. Puedes solicitar acceso, rectificación, supresión, limitación, oposición o portabilidad cuando procedan, mediante dpo@uma.es. También puedes reclamar ante la Agencia Española de Protección de Datos (aepd.es).
>
> **Malestar o dudas.** Algunas preguntas pueden hacerte recordar experiencias incómodas. Puedes parar, dejar sin responder las preguntas que permitan omisión o contactar con [canal de dudas e incidencias]. Decidir libremente si quieres participar no afecta a tu relación con la Universidad ni a tus estudios.

[Información UMA y DPD](https://www.uma.es/secretaria-general-uma/info/133115/informacion-basica-sobre-proteccion-de-datos/) · [AEPD, información por capas](https://www.aepd.es/preguntas-frecuentes/2-tus-obligaciones-como-responsable-del-tratamiento/6-el-deber-de-informacion/FAQ-0217-que-informacion-debe-facilitarse-cuando-los-datos-se-obtengan-directamente-del-afectado) · [RGPD, arts. 7 y 13](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · [Anexos UMA A2/A3](../08_archivo_historico/expediente_uma_2026_11/UMA_PARTICIPANT_AND_PROTOCOL_DRAFTS_2026-11-24.md).

## S01 · Decisión individual y casilla

| Orden | Elemento y configuración |
| --- | --- |
| 1 | Mostrar la capa 1 y ofrecer la capa 2 completa antes de decidir. La capa 2 se facilita en la misma sección o mediante un enlace accesible con la versión congelada. |
| 2 | Pregunta de opción única obligatoria «¿Quieres participar voluntariamente en este estudio?» con «Sí, quiero participar» y «No, prefiero salir». Sí lleva a la sección separada que contiene la casilla. No lleva a una sección de salida sin preguntas ni códigos. La salida indica que puede cerrar la pestaña sin pulsar Enviar. Si pulsa Enviar, Forms puede guardar una negativa mínima con hora. Su tratamiento y eliminación se confirman con UMA. |
| 3 | Pregunta de tipo **Casillas**, obligatoria, sin «Otra», titulada «Consentimiento para el tratamiento de mis datos». Única opción, sin preseleccionar: «He leído la información del estudio y consiento que la Universidad de Málaga trate mis datos para la investigación tabular descrita.» Escribir `Versión de la información: <versión>` en la descripción de la pregunta. |
| 4 | Al pasar la sección de la casilla, continuar a S02. El borrador técnico puede terminar en una pantalla de ensayo sin datos personales. En la ruta de recogida, tras S02 se mantienen los controles de código y elegibilidad. |

Google Forms permite saltos según respuesta en opción única y desplegable. La aceptación del tratamiento se acredita con la casilla. La pregunta previa permite rechazar sin ver las preguntas del estudio. Evitar navegación desde la rama de salida hacia la batería. [Navegación por respuestas](https://support.google.com/docs/answer/141062?hl=es).

## Traducción a `control_respuesta.consentimiento`

Registrar las dos preguntas por **ID de pregunta de la API de Forms** y la versión por **ID de formulario** en un manifiesto de despliegue. Mantener una copia de la configuración aprobada y del texto mostrado, incluyendo una copia de la hoja externa si la hay. Cada cambio sustantivo de información usa una copia nueva del formulario con su propio ID y su propia versión. Las declaraciones de consentimiento correspondientes a una versión anterior se conservan con su procedencia. [API de Forms](https://developers.google.com/workspace/forms/api/reference/rest/v1/forms) · [Respuestas de Forms](https://developers.google.com/workspace/forms/api/reference/rest/v1/forms.responses).

| Entrada de Forms | Valor individual | Acción |
| --- | --- | --- |
| Sí y exactamente la opción afirmativa de la casilla aprobada, con ID y fecha de envío | `true` | Exportar control de la respuesta con versión y hora. La inclusión analítica requiere además elegibilidad, autorrespuesta, vínculo y consentimiento vigente. |
| No y casilla ausente | `false` | Mantener solo para el control restringido del circuito, conforme al plazo acordado. Excluir del dataset de investigación. |
| Vacío, variante desconocida, valores múltiples, contradicción o versión no acreditada | `null` o lote inválido | Excluir del dataset. Resolver con el custodio sin inferir aceptación. |

El [adaptador de consentimiento](../../src/tfg/data/forms_consent.py) lee la metadata del formulario y un lote de respuestas, valida el mapeo y exporta solo los controles afirmativos de ese lote. Se ejecuta localmente dentro de custodia. El ID de Forms se conserva en staging restringido y se sustituye por la correspondencia operativa necesaria antes de la exportación analítica. El registro de retirada se concilia antes de reutilizar datos o generar pares. Una retirada posterior deja intacta la evidencia histórica, pero bloquea nuevos usos afectados hasta resolver el tratamiento de originales, derivados y copias. Para el fichero H/M, se enlaza cada aceptación por separado mediante la correspondencia privada. El objeto `{"H": true, "M": true}` exige dos respuestas distintas, aprobadas y vigentes. El campo queda como control, fuera de X y Q.

### Hoja de control conectada al borrador

La fórmula de `control_respuesta!A2` comprueba las tres cabeceras de la hoja de respuestas y utiliza coincidencias exactas de la decisión y de la casilla. Devuelve `VERDADERO` para la aceptación completa, `FALSO` para una negativa sin casilla y vacío para valores indeterminados. La versión `TAB-2026-12-13-DRAFT` identifica el material de prueba. Cada cambio aprobado de la información requiere un nuevo formulario y un destino revisado para esa versión. Conservar acceso privado a la hoja de control. La marca temporal permite comprobar visualmente el flujo; la unión analítica y la trazabilidad por ID de respuesta corresponden a la importación estructurada y a la custodia.

**Pruebas realizadas.** En la vista previa, «No» condujo a Salida sin preguntas y «Sí» mostró la casilla vacía, obligatoria y con la versión indicada. En Sheets, cinco filas ficticias dieron un verdadero, un falso y tres vacíos. Los ejemplos se retiraron tras comprobar el cálculo y la pestaña quedó vacía salvo sus cabeceras y fórmula. Se comprobó el destino vinculado desde Forms. La recepción de un envío completo por la conexión Forms–Sheets se probará en un entorno autorizado de ensayo.

### Configuración y comprobación en cuenta UMA

1. Abrir el borrador sin publicar en Google Forms con `a.vera.3@uma.es`. Se verificó el servicio activo en DUMA y se accedió a la sesión Google desde el enlace institucional de Docs. Confirmar con UMA condiciones, proveedores, custodia y continuidad antes de recibir respuestas. [Google Apps en DUMA](https://duma.uma.es/duma/directorio/googleapps/) · [Workspace UMA](https://www.uma.es/servicio-central-de-informatica/info/147769/google-apps/).
2. Dejar desactivadas recogida de correos, edición tras envío, resumen de respuestas y autoguardado para encuestados. Evitar forzar el inicio de sesión por limitar a una respuesta si el protocolo permite varias relaciones por persona. Confirmar qué límites de acceso autoriza el tenant y probar desde las vistas de distintos roles antes de usarlo con participantes. [Configuración de Forms](https://support.google.com/docs/answer/2839737?hl=es) · [Publicación y acceso](https://support.google.com/docs/answer/2839588?hl=es).
3. Forms y la hoja vinculada tienen almacenes distintos. Para usar esta topología con datos reales hay que validar propietario, permisos, conservación y borrado en ambos destinos. El adaptador usa la respuesta estructurada del Form para obtener los IDs de envío y preguntas. [Respuestas de Forms](https://support.google.com/docs/answer/139706?hl=es) · [Destino de respuestas](https://support.google.com/docs/answer/2917686?hl=es).
4. Ensayar con datos ficticios: negativa y salida, Sí sin marcar, Sí marcado, vuelta atrás y cambio de decisión, versión desconocida, versiones antiguas, duplicado, emparejado, visibilidad desde ambas perspectivas, retirada y borrado de copias. Registrar resultados y conservar la prueba de que una negativa o un valor ausente jamás habilitan un registro analítico.

### Importación local de un lote de prueba

Guardar en un directorio autorizado las respuestas de `forms.get` y `forms.responses.list` **del mismo formulario**. Si hay varias páginas, completar la paginación y concatenarlas bajo la clave `responses` antes de importar. El manifiesto de versión contiene los campos `form_id`, `notice_version`, `decision_question_id` y `consent_question_id`. Para ensayos etiquetar el lote y la versión como ficticios. El operador selecciona la versión a partir del manifiesto aprobado y verifica los ficheros de origen y su trazabilidad.

```powershell
python -m tfg.data.forms_consent --form formulario.json --responses respuestas.json --manifest version.json --output controles.csv
```

La salida contiene `response_id`, `fecha_respuesta`, `version_consentimiento` y `consentimiento` (`true` en texto CSV), y un recuento en consola sin IDs ni respuestas. El importador posterior debe leer ese valor como booleano, vincular las personas y conciliar retiradas. Guardar originales, manifiesto operativo y salida fuera de Git y Notion.

**Comprobación local del 13-12-2026.** Diez envíos ficticios produjeron un control afirmativo, una negativa y ocho casos indeterminados. Se comprobó el rechazo de formulario, versión o configuración incorrectos y de un lote con páginas pendientes. También se verificó la escritura del CSV y la protección frente a sobrescritura. Queda pendiente aplicar el manifiesto con IDs reales de la API y enlazar los controles al dataset H/M tras los cierres de F2.
