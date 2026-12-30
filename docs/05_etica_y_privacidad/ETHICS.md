# Ética y protección de participantes

**Corte vigente:** 30-12-2026 (`DEC-056`, `DEC-069`, `DEC-072`, `DEC-075`, `DEC-076`).  
**Estado institucional:** **sin dictamen CEUMA ni autorización de reclutamiento (`0` participantes reales; `PRODUCCIÓN BLOQUEADA`)**. Documento de diseño para revisión con tutor, CEUMA y DPD UMA; no sustituye un dictamen jurídico ni una resolución ética.

---

## 1. Expediente ético vigente y alineación pendiente

- **Paquete firmado más reciente (21-12-2026, local fuera de Git):** `MANUAL/Comite etica/SOLICITUD_COMITE/` (7 PDFs: `01_Cuestionario_evaluacion.pdf`, `02_Consentimiento_informado_A_signed.pdf`, `02_Consentimiento_informado_B_signed.pdf`, `03A_Informacion_calidad_relacional.pdf`, `03B_Informacion_atraccion_visual.pdf`, `04_Compromiso_confidencialidad.pdf` y `05_Instrumentos_de_recogida_ad_hoc.pdf`). Los borradores previos del 24-11 y del 3–19 dic se conservan archivados en [08_archivo_historico/expediente_uma_2026_11/](../08_archivo_historico/expediente_uma_2026_11/) y `MANUAL/archivo_historico_local/`.
- **Alerta de desfase respecto a decisiones del 28–29 dic (`DEC-072`, `DEC-074`–`077`):** el paquete firmado el 21-12 es anterior a explicitar el criterio de **parejas heterosexuales `H`/`M`** (`DEC-072`/`DEC-075`, opción A en invitación/`S00`–`S02` sin pregunta `A05b`) y a los 5 cambios editoriales TIPI / reordenación final del Formulario A v1.2 (`DEC-074`, `DEC-077`). Antes de abrir recogida real debe revisarse con tutor y **DPD UMA (`dpo@uma.es`)** la necesidad de adenda/actualización y el encaje del **art. 9 del RGPD** en la EIPD (la composición `H`/`M` permite inferir orientación sexual).
- **Separación de estudios A y B (`DEC-069`, `DEC-076`):** A (calidad relacional, 250–400 relaciones) y B (atracción visual independiente, 40–80 personas, 1 fotografía, escala 1–5, borrado al cierre) mantienen informaciones, consentimientos y extracciones separadas. El aplazamiento o recorte del Estudio B no desbloquea automáticamente el Estudio A.
- **Documentación complementaria de protección de datos:** [EIPD y análisis de riesgos](EIPD_AND_RISK_ASSESSMENT.md), [ficha RAT](RECORD_OF_PROCESSING_ACTIVITIES.md), [aviso por capas y consentimiento en Forms](LAYERED_NOTICE_AND_FORMS_CONSENT.md), [protocolo de gestión de datos](DATA_MANAGEMENT_PROTOCOL_DRAFT.md) y [checklist de apertura](../04_formulario_y_custodia/RIESGOS_Y_CHECKLIST_APERTURA.md).
- **Cauce institucional UMA:** IP formal = tutor según Normas Generales del CEUMA; contacto SIH `ceuma@uma.es` (`952134204`, gestor `https://gp.uma.es/ceuma/`; funciones en [CEUMA](https://www.uma.es/ceuma/info/11907/funciones-y-ambito-de-actuacion-del-ceuma/)); DPD `dpo@uma.es`.

---

## 2. Seudonimización, custodia y separación de bases

Un código no convierte automáticamente los datos en anónimos. Mientras exista la posibilidad de enlazar a una persona entre relaciones o resolver su código en custodia, el tratamiento es **seudonimizado** (no anónimo).

- **Sin PII en datos analíticos:** no se recogen nombres, correos, teléfonos, direcciones, fecha exacta de nacimiento ni fotografías en el dataset tabular. Se verificará la identificabilidad indirecta por combinaciones raras antes de cualquier entrega.
- **Arquitectura de custodia (`DEC-059`/`060`, `P1`–`P4`):** código personal permanente sin correo (`P-...`) y código de invitación por relación almacenados solo bajo huella `HMAC-SHA-256` con clave externa, separación estricta en tres bases SQLite (principal, diario externo de retiradas e informes sin códigos ni IDs), copias cifradas `.tfgbkp` (`AES-256-GCM`) y retirada controlada en 6 destinos ([ARQUITECTURA_CUSTODIA_Y_FLUJO.md](../04_formulario_y_custodia/ARQUITECTURA_CUSTODIA_Y_FLUJO.md)).
- **Entrega anonimizada (`ENT-01`):** el anteproyecto contempla un dataset anonimizado como entregable; su preparación, evaluación de reidentificación y condiciones de entrega se acordarán con tutor y DPD.
- **Marco legal:** revisar obligaciones, base jurídica y plazos concretos de conservación (incluidos respaldos cifrados) conforme al [RGPD (Reglamento 2016/679)](https://eur-lex.europa.eu/eli/reg/2016/679/oj) con el responsable institucional (UMA) y el DPD. No se inventan plazos sin aprobación.

---

## 3. Participación y privacidad interpersonal

- Consentimientos separados e informados, participación voluntaria y derecho a omitir o abandonar. Explicar límites prácticos de retirada tras anonimización irreversible si llegara a efectuarse.
- **Nunca** informar a un miembro de la satisfacción o respuestas del otro ni comunicar rankings personales durante la recogida.
- Evitar diseños que faciliten coerción; no invitar automáticamente a exparejas.
- Si se ejecuta el Estudio B visual: protocolo y consentimiento propios, finalidad y acceso delimitados, sin descargar datasets faciales ni inferir atributos sensibles desde rostros, y eliminación de imágenes al cierre del tratamiento.

---

## 4. Sesgos y límites que se reportarán

| Riesgo | Evaluación / mitigación prevista | Límite restante |
| --- | --- | --- |
| Generacional | Distribución por edades; error por cohortes si $N$ lo permite | Cohorte, edad y duración no se separan causalmente con este diseño |
| Selección | Describir canales, población alcanzable y exclusiones (`H`/`M`, España, 18+) | Muestra de conveniencia sin representatividad garantizada |
| Supervivencia | Proporción actual/finalizada, target y errores por estado | No ponderar para una población desconocida |
| Recuerdo | Anclaje T0, opción no recuerda, variables estables | Reconstrucción actual no es medición prospectiva |
| *Hindsight* | Separar instrucciones T0/T1 | Conocer la ruptura puede modificar recuerdos |
| Deseabilidad social | Autorrespuesta privada y ausencia de feedback individual | No desaparece por usar seudonimización |
| Respuesta conjunta | Turnos separados, no consenso; probar plataforma | Influencia del otro y abandono diferencial |
| Traslado a desconocidos | Evaluación prospectiva futura independiente | Solo se observan parejas que llegaron a formarse |
| Visual/cultural | Subgrupos cuando haya datos y consentimiento (Estudio B) | Atractivo agregado no es preferencia personal universal |

---

## 5. Repositorio y publicación

- `.gitignore` excluye datos, artefactos y credenciales por defecto (`MANUAL/`, `*.csv`, `*.jsonl`, `*.sqlite*`, `*.pdf`, `*.xlsx`, `*.tfgbkp*`, `*.tfgkey*`, fotos y modelos). Revisar siempre `git status` antes de cada commit.
- No incluir exports del formulario, predicciones individuales ni muestras sin evaluación de reidentificación en Git, Notion, notebooks o chats públicos.
- La demo futura (`app/`, Streamlit) usará datos sintéticos por defecto y explicará incertidumbre, alcance experimental y ausencia de garantía de éxito.
