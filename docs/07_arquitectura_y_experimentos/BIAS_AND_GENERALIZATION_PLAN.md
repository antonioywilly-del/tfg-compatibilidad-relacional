# F1.13 — Plan de sesgos, incertidumbre y generalización

**18-12-2026 · DEC-067.** [S15 y S16](../08_archivo_historico/custodia_y_piloto_previos/PILOT_S15_S16_20261217.md). Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. Las propuestas temporales anteriores quedan como historial. [Reglas de elegibilidad](../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md).

**Vigencia 23-11-2026, posterior al acta y a las aclaraciones del investigador:** TIPI-SPA10 por persona, selección estadística de ítems con datos TFG, duración mínima3 meses y ruptura máxima12 meses; T0 anterior al inicio, una observación por par y estudio SEM para Q. RAS7 se mantiene como línea. Copias, ventanaT1 y modelo exacto siguen por concretar. [Consolidación y orden de trabajo](../08_archivo_historico/cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). El prototipo v0.1 es legado de ingeniería y no habilita recogida real.

**Preparado el 23-11-2026. Estado: borrador documental para revisión.** Este plan desarrolla el [anteproyecto presentado](../01_gestion_y_alcance/PROJECT_SCOPE.md), [ETHICS](../05_etica_y_privacidad/ETHICS.md), la [matriz de constructos](../08_archivo_historico/dataset_legado/CONSTRUCT_TIME_MATRIX.md) y [F1.06](https://github.com/antonioywilly-del/tfg-compatibilidad-relacional/blob/7c6e76c9f61b6af123f40eeb72a7a85b9ed180d1/docs/08_archivo_historico/ventana_30d_sustituida/TEMPORAL_PROTOCOL_PROPOSAL.md). No incorpora acuerdos del tutor por inferencia, resultados reales, umbrales de exclusión o modelos nuevos.

El investigador ratificó el 23-11-2026 la propuesta de que **ambos miembros respondan personalmente**: evidencia de la ratificación (`BILATERAL_CONFIRMATION_2026-11-23.json`, *histórico en Git `4753e25`*). Una relación sigue siendo la unidad del estudio principal. Conforme al criterio vigente (`DEC-039`, `DEC-067`, `DEC-072`), se incluyen relaciones actuales y finalizadas de parejas heterosexuales (`H`/`M`) con **duración mínima de tres meses de calendario**, **ruptura ≤ 12 meses** en las finalizadas y valoración T1 sobre la **relación completa sin ventana de 30 días** (sustituyendo el mínimo histórico de un mes de `DEC-010`); por `DEC-073`, $Q$ principal provisional es `M05_025`, con `M01` de referencia y `PLS-SEM` exploratorio, pendientes de ratificación formal con el tutor. Las anotaciones del acta no equivalen a decisiones científicas cerradas.

## 1. Qué población y resultado se podrán describir

La muestra prevista es de conveniencia, condicionada por los canales que se acuerden, la voluntad de participar, la disponibilidad de ambos miembros, el recuerdo y la posibilidad de construir un resultado válido. Las 250–400 relaciones del anteproyecto son un objetivo de recogida, no una garantía de tamaño evaluable, equilibrio por estado o representatividad.

El análisis principal estudiará asociaciones predictivas entre características previas **reconstruidas** y satisfacción posterior declarada por ambos, bajo la operacionalización que se cierre. Una puntuación no representa una causa de éxito, un diagnóstico, una probabilidad de formar pareja o una garantía de bienestar. Permanecer juntos, durar más y tener satisfacción son resultados distintos. [R0, R1]

Solo se observan relaciones que llegaron a formarse y cuyos miembros participaron. No se observan los resultados contrafactuales de pares que nunca estuvieron juntos. El traslado a desconocidos es una hipótesis de uso experimental que este dataset histórico no valida por sí solo; la demo prevista debe explicarlo. Esta limitación no se resuelve al cambiar de algoritmo, incorporar fotos o usar Modern Hopfield. [R0, R1]

## 2. Mapa de riesgos y respuestas propuestas

Las mitigaciones de esta tabla son propuestas para protocolo/plan analítico. No son evidencia de que el sesgo haya desaparecido ni decisiones nuevas de captación.

| Riesgo | Cómo puede entrar en este diseño | Prevención o documentación propuesta | Análisis posible y límite restante |
| --- | --- | --- | --- |
| Selección por conveniencia y canales | Redes cercanas, acceso digital e interés en el tema condicionan quién conoce y acepta el estudio | Describir canales, texto de invitación, periodo de captación y restricciones efectivas; evitar prometer representatividad | Describir composición y cobertura. Sin marco muestral ni probabilidades de inclusión conocidas, no inventar pesos que conviertan la muestra en población |
| Selección por participación bilateral | Exigir dos respuestas puede favorecer relaciones con más comunicación, estabilidad o disponibilidad; puede dificultar incluir finalizadas | Mantener autorrespuesta bilateral; invitación voluntaria y privacidad; contabilizar pérdidas por falta de un miembro cuando pueda hacerse lícitamente | Informar flujo hasta Q válido y distribución por estado. No atribuir toda no participación a mala calidad ni estimar una tasa de captación de exparejas a partir de otros estudios [R2, R3] |
| Supervivencia y selección por desenlace | Las vigentes han continuado hasta la referencia; las finalizadas se identifican por haber terminado y por disponibilidad posterior | Conservar ambas poblaciones admitidas y declarar qué etapa representa T1; no usar ruptura o duración como entradas T0 | Descriptivos por estado y duración cuando haya soporte. No llamar efecto causal de romper a una diferencia entre estados; no equilibrar artificialmente una población desconocida [R1] |
| Recuerdo retrospectivo | T0 se responde después del inicio; en finalizadas también puede recordarse T1 tras un desfase largo | Anclar episodio y periodo; permitir no recuerdo y registrar precisión/desfase con datos mínimos | Describir faltantes y desfase; sensibilidades previamente definidas si N lo permite. Confianza declarada no acredita exactitud y no existe una ventana óptima verificada [R4, R5] |
| Hindsight y evaluación presente | Conocer la evolución o ruptura puede colorear la reconstrucción de rasgos, preferencias y satisfacción pasada | Instrucciones propias T0/T1; excluir de T0 procesos desarrollados en esa relación; revisar contenido en F1.09 | Discutir contaminación residual incluso en vigentes. Separar secciones o personas en folds no elimina el conocimiento del desenlace [R4, R5] |
| Respuesta conjunta, influencia y deseabilidad social | Un formulario/dispositivo compartido puede mostrar respuestas o favorecer consenso y presión | Cada miembro responde por sí mismo, en condiciones privadas verificables; sin feedback individual o rankings durante recogida; comprobar plataforma | Registrar incidencias admisibles y abandono sin revelar respuestas al otro. Una instrucción de privacidad no demuestra privacidad efectiva [R7; propuesta propia] |
| Fuente de información y método común | Evaluaciones del mismo informante pueden compartir valoración global; una descripción del otro incluye percepción e historia conjunta | Conservar quién responde sobre quién y versión temporal; no sustituir respuesta de B por A; inputs limitados al T0 acordado | Autorrespuesta de B y percepción de A sobre B no son intercambiables. Correlación predictiva no demuestra exactitud de un informante ni causalidad [R6, R8] |
| Cobertura lingüística, cultural y relacional | La evidencia de escalas y los canales pueden cubrir mejor ciertas edades, idiomas o configuraciones | Describir población alcanzable, versión y límites de cada instrumento; revisar comprensión sin inventar equivalencia; no heredar una restricción heterosexual de estudios citados | Informar grupos presentes y ausentes, sin universalizar. No se garantiza invariancia o una comparación por cada grupo [R0, R1] |
| Edad, generación y duración | Edad al inicio, edad al responder, cohorte y duración se relacionan en una reconstrucción histórica | Separar conceptos y metadatos mínimos; no convertir duración posterior en predictor | Descriptivos y errores donde haya soporte. Este diseño no identifica causalmente efectos de edad frente a cohorte o duración |
| Faltantes y exclusión | No recuerdo, negativa, ausencia de un miembro e instrumentos incompletos pueden no ser aleatorios | Preservar motivos en fuente privada; versionar reglas; no reemplazar T1 ni responder por el otro | Flujo y denominadores por causa; comparar variables disponibles solo donde sea lícito y viable. La imputación de T0 dentro del train no elimina selección ni recupera recuerdos |
| Identidad y dependencia | Una persona puede aparecer en varias relaciones; A/B no son unidades independientes | Protocolo estable de identidades F1.08; componentes persona–relación para particiones; transformaciones aprendidas en train | Informar relaciones, personas y componentes; no duplicar N al intercambiar A/B. Tokens erróneos pueden invalidar la separación aunque el código pase |
| Cobertura visual y condiciones de imagen | Rostros, fotografías, condiciones de captura y evaluadores pueden estar poco cubiertos | Protocolo visual separado; identidad disjunta y fecha/modalidad explícitas; datos consentidos | No trasladar atractivo agregado a preferencia específica ni a satisfacción. Subgrupos visuales solo si hay datos, consentimiento y precisión suficiente [R0, R1] |

Incluir finalizadas no garantiza corregir supervivencia: aquellas con ambos miembros dispuestos a responder también son una selección. A su vez, centrarse en vigentes no elimina recuerdo de T0. La ratificación bilateral se mantiene; este plan hace visible su coste de cobertura sin sustituirla por informante único. [R2–R5]

## 3. Flujo, denominadores e incertidumbre

### 3.1 Registro de captación y exclusiones

Preparar un flujo agregado: invitaciones o accesos **solo si realmente se pueden medir**, expresiones de interés, consentimientos válidos, respuestas A/B, episodios enlazables, ventanas compatibles, satisfacciones válidas y relaciones incluidas. Si un denominador es desconocido, escribir «no disponible» y no calcular una tasa aparente. No recolectar datos de personas que no consienten para completar este diagrama.

Separar causas: negativa/retirada, ausencia de un miembro, no recuerdo, instrumento incompleto, periodo no cubierto, identidad/episodio dudoso, duplicado y error técnico. No clasificar una exclusión como rechazo o baja calidad. La retención de un registro mínimo de incidencias se debe acordar en [F1.15](../05_etica_y_privacidad/DATA_MANAGEMENT_PROTOCOL_DRAFT.md), sin participantes en Git/Notion.

### 3.2 Tamaño que acompaña cada cifra

Para cada tabla o métrica indicar **N de relaciones**, personas únicas, grupos/componentes usados en evaluación, faltantes/exclusiones pertinentes y, si procede, N del estrato. Dos satisfacciones, dos orientaciones A/B, varias semillas o múltiples folds no aumentan el número de relaciones observadas. El número de componentes tampoco es por sí solo una estimación universal de tamaño muestral efectivo.

Acompañar el rendimiento fuera de muestra de dispersión/incertidumbre compatible con la dependencia y el procedimiento de evaluación acordado. Se puede estudiar remuestreo por componentes completos y comparaciones emparejadas sobre las mismas particiones; debe definirse antes de uso y no remuestrear filas como independientes. La desviación entre folds no es automáticamente un intervalo de confianza. Si hay muy pocos grupos o una componente dominante, informar la inestabilidad y revisar qué evaluación es defendible. [R0, R1; propuesta analítica propia]

### 3.3 Subgrupos y sensibilidad, condicionados a viabilidad

Preparar, sin prometer que se ejecutarán todos: estado actual/finalizada; duración y desfase de recuerdo; edad/cohorte con interpretación limitada; fuente/versiones/condiciones de respuesta; y cobertura de ventanas. La selección final de cortes, soporte mínimo y reglas de difusión se acordará antes de mirar resultados del test. No fijar aquí cuotas, edades de corte, máximo de años desde ruptura, porcentaje de error aceptable o umbral de significación.

Si no hay soporte independiente suficiente, presentar el N y la limitación, agrupar solo cuando tenga sentido sustantivo y sea seguro, o no publicar la comparación. Evitar cruces que faciliten identificación. No concluir «sin sesgo» por ausencia de significación. Tampoco escoger agrupaciones, ventanas, exclusiones o fórmula Q porque produzcan el mejor error.

Las sensibilidades de Q deben partir de las mismas respuestas/ventanas válidas y particiones conforme a [F1.05](../06_modelos_y_variable_objetivo/TARGET_AGGREGATION_COMPARISON.md). Una ventana alternativa exige datos realmente recogidos para ella: renombrar la misma puntuación no es sensibilidad temporal. Datos sintéticos solo verifican que estos análisis se ejecutan, no la magnitud o ausencia de sesgo humano.

## 4. Reglas de interpretación para memoria y demo

| Formulación defendible si los análisis la sustentan | Formulación que los datos históricos no sostienen |
| --- | --- |
| «El modelo alcanzó este rendimiento fuera de muestra entre relaciones participantes, con estas ventanas y límites» | «El modelo encuentra a la pareja adecuada para cualquier persona» |
| «La característica se asoció con satisfacción declarada» | «Esa característica causa éxito o fracaso» |
| «El error descriptivo difirió entre estos estratos y con esta incertidumbre» | «El algoritmo es justo en todos los grupos» |
| «El ranking experimental ordena candidatos con señales y referencia de evaluación especificadas» | «El orden demuestra calidad futura o aceptación mutua» |
| «No se obtuvo evidencia suficiente para una diferencia» | «Se demostró equivalencia o ausencia de sesgo» |

La demo usará sintéticos por defecto conforme a ETHICS. El apartado de limitaciones distinguirá selección de parejas formadas, participación bilateral, reconstrucción de T0/T1, ausencia de intervención y traslado no validado a desconocidos. No se incorpora un nuevo seguimiento prospectivo como requisito adicional del TFG; sería una vía futura o un cambio expresamente acordado.

## 5. Pendientes y cierre documental de F1.13

Para operacionalizar faltan población/canales y elegibilidad F1.07, identidad F1.08, auditoría de preguntas F1.09, escala/Q/ventana, condiciones de formulario/piloto, y revisión institucional F1.15. Con esos cierres se versionará el plan analítico; este documento no cambia código, contrato o corridas.

| Criterio documental cubierto | Evidencia en este documento |
| --- | --- |
| 1. Identificar selección, supervivencia, recuerdo/hindsight, respuesta conjunta y cobertura | Mapa §2, con mecanismos y límites concretos |
| 2. Proponer mitigaciones y análisis de sesgos con tamaños e incertidumbre | Flujo, denominadores, dependencia, subgrupos y sensibilidades §3 |
| 3. Delimitar generalización y conclusiones permitidas | Población/resultado §1 y reglas de memoria/demo §4 |

Cubrir estos criterios produce un plan de trabajo revisable. No demuestra control empírico del sesgo ni completa la evaluación científica; no se inventan horas, resultados o aprobación del tutor.

## 6. Fuentes y alcance real de lectura

- **R0.** Documentos del proyecto: AGENTS, PROJECT_SCOPE, ETHICS, DATASET, F1.01, F1.05, F1.06 y ratificación bilateral del 23-11. Fuentes del marco y propuestas, no evidencia empírica externa.
- **R1.** [Estado del arte F1.10](../02_bibliografia_y_estado_del_arte/STATE_OF_THE_ART.md), especialmente §§2–4, 8 y 14; contiene fuentes originales y límites de traslado ya auditados. No se declara nueva lectura íntegra de todos sus artículos.
- **R2. Park, Impett y MacDonald (2021; en línea 2020).** *Generalizability of Results From Dyadic Data*. DOI [10.1177/0146167220920167](https://doi.org/10.1177/0146167220920167); [PDF de autora](https://yoobinpark.weebly.com/uploads/1/1/8/5/118533365/participation_of_one_versus_two_members_of_a_romantic_couple_is_associated_with_breakup.pdf). Revisión directa focal de métodos/discusión/límites, pp. 233–238, realizada el 20-11. Dos paneles encontraron asociación entre coparticipación y menor ruptura posterior; no causalidad ni tasas de captación aplicables al TFG.
- **R3. Barton, Lavner, Stanley, Johnson y Rhoades (2020; en línea 2019).** *“Will you complete this survey too?” Differences between individual versus dyadic samples in relationship research*. DOI [10.1037/fam0000583](https://doi.org/10.1037/fam0000583); [resumen original PubMed](https://pubmed.ncbi.nlm.nih.gov/31380689/). Resumen consultado directamente el 23-11; no se atribuye lectura íntegra. Entre 1.294 participantes con pareja, la participación de ambos se asociaba con mayor bienestar reportado. La asignación de invitación no equivale a asignar aleatoriamente la participación efectiva.
- **R4. Smyth, Peetz y Capaldi (2020).** *Ex-appraisal bias*. [Editorial/DOI 10.1177/0265407520907150](https://doi.org/10.1177/0265407520907150). Resumen editorial consultado el 20-11, sin texto completo: estudio longitudinal N = 184 con discrepancia retrospectiva, mayor tras ruptura. No se extrapola su magnitud ni se prescribe una ventana de recuerdo.
- **R5. Peetz, Shimizu y Royle (2022).** *Projecting current feelings into the past and future*. DOI [10.1177/02654075221084280](https://doi.org/10.1177/02654075221084280); [PDF editorial](https://journals.sagepub.com/doi/pdf/10.1177/02654075221084280). Lectura directa focal del 20-11 de métodos/resultados y límites, especialmente pp. 2599–2612. Apoya influencia de evaluación presente sobre recuerdo; no determina objetivamente calidad pasada ni una ventana óptima.
- **R6. Luo y Snider (2009).** *Accuracy and Biases in Newlyweds’ Perceptions of Each Other*. DOI [10.1111/j.1467-9280.2009.02449.x](https://doi.org/10.1111/j.1467-9280.2009.02449.x); [original depositado en MIT](https://web.mit.edu/curhan/www/docs/Articles/biases/Luo_Snider_Accuracy_Bias_Newlyweds.pdf). Métodos/resultados revisados focalmente el 20-11, pp. 1334–1338: acuerdo y sesgos pueden coexistir en informes sobre la pareja. No valida reemplazar autorrespuesta de una expareja ni su satisfacción.
- **R7.** Google, [publicación y opciones de respuesta](https://support.google.com/docs/answer/2839588) y [borradores automáticos](https://support.google.com/docs/answer/10952360), documentación oficial consultada el 23-11. Fundamenta comprobar exposición, sesión y permisos; no prueba la configuración real del futuro formulario.
- **R8. Kim et al. (2026).** *Predicting relationship quality with itself?* [DOI/texto editorial 10.1371/journal.pone.0342451](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0342451). Métodos/resultados/límites revisados directamente el 20-11. El solapamiento de autoinformes relacionales alerta sobre interpretación; no demuestra que toda asociación sea espuria ni valida la Q bilateral del proyecto.

Revisión dirigida, no sistemática exhaustiva. Las ampliaciones no se suman retrospectivamente al corpus histórico de 42 ni cambian estados personales de lectura. La matriz de riesgos y sus medidas son inferencias de diseño explícitas, pendientes de operacionalización.
