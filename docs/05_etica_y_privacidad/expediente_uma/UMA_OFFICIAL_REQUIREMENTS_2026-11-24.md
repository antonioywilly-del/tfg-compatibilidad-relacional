# Requisitos y plantillas oficiales UMA — 24-11-2026

Verificación de fuentes públicas de la Universidad de Málaga para preparar el expediente, **sin firmar, presentar, enviar consultas o iniciar reclutamiento**. El investigador confirmó el 24-11: no ha habido invitación/reclutamiento/piloto real y la recogida prevista será en España, con personas de 18 años o más al inicio y al responder. Esta confirmación no es una resolución del órgano competente. Se conserva el [alcance del TFG](../../01_gestion_y_alcance/PROJECT_SCOPE.md).

El [JSON de evidencia](UMA_OFFICIAL_REQUIREMENTS_2026-11-24.json) contiene URLs, requisitos, páginas, campos PDF, hashes y alcance real de lectura. Se descargaron seis originales públicos y **no se modificaron**. No hay datos de participantes ni firmas nuevas en esta entrega.

## 1. Responsable, presentación y consultas

En TFG, la persona investigadora responsable que avala/firma la documentación es **el tutor**, con vinculación UMA y experiencia investigadora. Cualquier integrante del equipo puede tramitar y comunicarse mediante el Gestor. La documentación debe estar completa en la plataforma y firmada digitalmente conforme a las normas. El compromiso exige además firma del estudiante; el modelo de consentimiento contempla firmas de participante e investigador, que se cumplimentan en el circuito correspondiente, no se simulan en el expediente. [Normas generales](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/normas-generales/).

Canal operativo publicado: [Gestor CEUMA](https://gp.uma.es/ceuma/), **Evaluación de proyectos → Subcomité de Investigación Humana → Trabajo Fin de Grado**; indicar tutor y correo. El portal distingue **Consulta general → Subcomité de Investigación Humana**. Contacto específico publicado en cabeceras de los cuatro modelos: **ceuma@uma.es**, **952 13 42 04**, Pabellón de Gobierno y Paraninfo, Campus de Teatinos, Boulevard Louis Pasteur 43. Se verifica el contacto; no se afirma que el correo sustituya la presentación del expediente. [Funcionamiento](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/funcionamiento/), [portal de trámites](https://gp.uma.es/).

## 2. Competencia y calendario

Antes de presentar, comprobar que no hay contenido sanitario clínico, datos clínicos/diagnósticos, pacientes o intervención terapéutica que determine otro cauce. Las instrucciones también excluyen solicitudes tras comenzar reclutamiento, proyectos ya terminados y obtención de datos fuera de España. El uso de escalas psicológicas no permite resolver automáticamente la competencia: revisar contenido/finalidad concretos y consultar lo dudoso. Las preguntas íntimas requieren necesidad y protección justificadas. [Instrucciones](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/instrucciones-y-documentacion/instrucciones/), [FAQ](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/preguntas-frecuentes/).

La web sitúa evaluación entre el día 15 y fin de mes para solicitudes de primera quincena o pendientes; tramitación/envío de informes entre el 1 y 15. Vacaciones/festivos pueden modificarlo. Una urgencia debe justificarse, sin convertirla en fecha garantizada. Dos meses sin responder en «Pendiente de Usuario» pueden cerrar la petición. [Funcionamiento](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/funcionamiento/), [Normas generales](https://www.uma.es/subcomite-de-investigacion-humana/cms/menu/normas-generales/).

## 3. Archivos obligatorios y originales descargados

La página distingue cuatro modelos obligatorios, protocolo complementario y anexos según proceda. Para este TFG deben adjuntarse también sus formularios/preguntas propios o no validados. Autorizaciones de entidades/canales externos y otros informes se aportan cuando correspondan. No añadir por defecto documentación de menores a una población 18+. [Documentación vigente](https://www.uma.es/subcomite-de-investigacion-humana/info/164366/documentacion/).

| Original oficial | Páginas / campos AcroForm | Descarga exacta |
|---|---:|---|
| Cuestionario de evaluación | 9 / 101 | [03_CUESTIONARIO_SIH_UMA.pdf](https://www.uma.es/media/files/03_CUESTIONARIO_SIH_UMA.pdf) |
| Consentimiento informado | 2 / 3 | [04_MODELO_CONSENTIMIENTO_INFORMADO_SIH_UMA.pdf](https://www.uma.es/media/files/04_MODELO_CONSENTIMIENTO_INFORMADO_SIH_UMA.pdf) |
| Hoja informativa | 5 / 22 | [05_MODELO_DE_HOJA_INFORMATIVA_SIH_UMA.pdf](https://www.uma.es/media/files/05_MODELO_DE_HOJA_INFORMATIVA_SIH_UMA.pdf) |
| Compromiso de confidencialidad/buenas prácticas | 3 / 9 | [06_MODELO_COMPROMISO_CONFIDENCIALIDAD_Y_BUENAS_PRACTICAS_SIH_UMA.pdf](https://www.uma.es/media/files/06_MODELO_COMPROMISO_CONFIDENCIALIDAD_Y_BUENAS_PRACTICAS_SIH_UMA.pdf) |
| Modificación de proyecto previamente aprobado — no solicitud inicial | 4 / 37 | [08_MODIFICACION_SIH_UMA.pdf](https://www.uma.es/media/files/08_MODIFICACION_SIH_UMA.pdf) |
| Reglamento 2/2026 | 35 / 0 | [01_Reglamento.pdf](https://www.uma.es/media/files/01_Reglamento.pdf) |

Directorio local: [plantillas oficiales](../../../output/ethics_uma/2026-11-24/plantillas_oficiales/). Los modelos contienen campos interactivos; las firmas impresas y varias casillas no son necesariamente campos rellenables. Los conteos proceden de `pypdf.get_fields()`, no certifican por sí solos una copia correctamente rellenada. Trabajar sobre copias y comprobar campos canónicos/widgets y renderizado al completarlas.

## 4. Mapa de apartados de los modelos

### Cuestionario, archivo 03

Páginas 1–2: responsable y equipo; p.3: título y descripción, **máximo 350 palabras**, con N/captación/método/bibliografía y documentación complementaria; p.4: preguntas 1–5; p.5: continuación 5 y 6–8; p.6: 9–12; p.7: 12.1–12.5; p.8: 13 y checklist; p.9: compromiso/firma del responsable.

Correspondencia: 1 voluntariedad; 2 edades/2.1 menores; 3 apoyos; 4 certificados; 5 incentivos; 6 centros/6.1 autorización; 7 otros dictámenes; 8 recogida; 9 intimidad; 10 vulnerabilidad; 11 riesgos; 12 protección de datos; 12.1 minimización; 12.2 accesos; 12.3 identificación; 12.4 custodia; 12.5 cesiones; 13 IA/herramientas, nombres y cuenta/plan.

**Incidencia visual:** Q2 ofrece una casilla literal «>18». El acuerdo del estudio es **18 o más**; aclararlo en texto/anexo, sin fingir que esa casilla expresa exactamente ≥18 ni cambiar silenciosamente el original. No afirmar inexistencia de riesgos en Q11 por tratarse de encuesta. [Cuestionario oficial](https://www.uma.es/media/files/03_CUESTIONARIO_SIH_UMA.pdf).

### Consentimiento, archivo 04

P.1: título/responsable/contacto, identidad del participante, información recibida y decisiones separadas de participación/tratamiento. P.2: decisiones de audio/vídeo, citas y divulgación; firmas/fecha; revocación. Conservar decisiones individuales y distinguir lo aplicable al estudio tabular. La plantilla menciona atención médica: es texto genérico, no acredita carácter clínico del TFG. Los consentimientos identificados se custodian separadamente de ML; no introducir identidades o firmas en Notion/Git. [Modelo oficial](https://www.uma.es/media/files/04_MODELO_CONSENTIMIENTO_INFORMADO_SIH_UMA.pdf).

### Hoja informativa, archivo 05

P.1: identidad institucional, investigador, estudiante/director, contacto y grado/centro. P.2: apartados 1–3, introducción, voluntariedad y descripción; p.3: 4 riesgos/beneficios y comienzo de 5 tratamiento; p.4: continuación de 5 y cesiones; p.5: transferencia internacional.

El modelo identifica UMA como responsable organizativo e IP como responsable interno, y presenta consentimiento como base. Cumplimentarlo conforme al tratamiento real con supervisión institucional. No elegir una adecuación o cláusulas contractuales sin conocer proveedor/destinatario. La nota de p.5 usa **fuera del EEE**; la instrucción web habla de transferencia fuera de España. No confundir ambas referencias ni deducir ausencia de transferencia porque participantes respondan en España. [Modelo oficial](https://www.uma.es/media/files/05_MODELO_DE_HOJA_INFORMATIVA_SIH_UMA.pdf).

### Compromiso, archivo 06; modificaciones, archivo 08

06: identidad y estudio; sección 1 confidencialidad (p.1), 2 buenas prácticas (pp.1–2), 3 responsabilidad (pp.2–3); p.3 incluye firmas/nombres de responsable y estudiante, lugar/fecha. Incluye restricciones sobre servicios externos/IA no autorizados. 08: identificación e informe previo (p.1), tipo/motivo/impacto (p.2), cambios/documentos (p.3), compromiso/firma (p.4). El 08 se conserva como referencia para cambios futuros; no consta informe previo del TFG. [06](https://www.uma.es/media/files/06_MODELO_COMPROMISO_CONFIDENCIALIDAD_Y_BUENAS_PRACTICAS_SIH_UMA.pdf), [08](https://www.uma.es/media/files/08_MODIFICACION_SIH_UMA.pdf).

## 5. Reglamento oficial 2026: lectura y cautelas concretas

Se leyó focalmente el original firmado: art.19, pp.13–14 (competencia humana no clínica); art.23, pp.17–18 (solicitud, informe y recurso); art.25, p.19 (consultas); disposición final, p.23; estructura del código/anexo. No se declara auditoría jurídica íntegra de los 35 folios ni validación criptográfica de la firma.

**Cauce:** art.23.2 dispone sede electrónica dirigida al Vicerrectorado; la web actual del Subcomité indica Gestor. No se ha comprobado si el Gestor integra ese registro: documentar ambos y confirmar la formalización al tramitar. Art.23 prevé hasta tres meses, con excepción para TFG que permita defensa; no se inventa plazo individual, silencio favorable o convocatoria del usuario. Art.25 usa procedimiento electrónico para consultas.

**Fechas:** la denominación oficial dice «2/2026, de 22 de abril»; el preámbulo y [registro de Secretaría General](https://www.uma.es/secretaria-general-uma/info/161890/nor1-reglamento-22026-de-22-de-abril-de-etica-e-integridad-en-la-investigacion-de-la-universidad-de-malaga/) señalan aprobación el 27-05-2026. La copia BOUMA lleva publicación 05-06-2026 y CSV `IVVH3SAPOFO3YRGKABH4GBCBL4`; la disposición final establece vigencia al día siguiente. Se conserva esta diferencia de fechas sin corregir el original. [Descarga alternativa oficial del Consejo de Gobierno](https://www.uma.es/consejo-de-gobierno/navegador_de_ficheros/SesionesConsejoGobierno/descargar/CG2026/20260527/04.pdf).

## 6. Resultado verificable y límites de preparación

Las cuatro plantillas, el formulario de modificación y el Reglamento se recuperaron con HTTP 200; sus SHA-256 y estructura constan en el JSON. Se extrajo texto y se verificaron visualmente Q2, la página de transferencias y las dos firmas del compromiso. La descarga directa inicial no resolvió DNS en sandbox; la descarga autorizada posterior obtuvo los originales íntegros.

El expediente requiere todavía datos administrativos verificados del tutor/equipo y las elecciones reales de cuenta, custodios, plazos, instrumentos/ventana/pool/SEM y flujo de autorrespuesta. Marcar lo pendiente con claridad; no firmar declaraciones sobre hechos o configuraciones no comprobados. La preparación no acredita autorización, recogida empezada o metodología científica cerrada. No se envió correo, abrió petición, accedió a una cuenta autenticada ni modificó ningún original.
