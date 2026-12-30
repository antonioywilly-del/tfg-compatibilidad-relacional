# Viabilidad y contingencias del modelo de medida SEM para Q

Fecha: 01-12-2026. Aporte documental a F1.18. Estado: propuesta razonada; no se ha adoptado un modelo ni ejecutado simulación, recogida o validación psicológica.

El objetivo de 250–400 relaciones hace razonable **estudiar** un modelo de medida parsimonioso; no permite afirmar de antemano que un SEM concreto sea estimable con precisión suficiente. El tamaño relevante es el de relaciones evaluables en cada calibración y su dependencia, junto con indicadores, restricciones, distribución, faltantes y estimador. Identificación algebraica, estabilidad numérica y validez sustantiva son condiciones distintas.

## Marco que no se modifica

DEC-035 encarga desarrollar SEM para Q; DEC-037 conserva la línea RAS bilateral y DEC-038 la investigación de reducción empírica. Cada miembro responde sobre su propia satisfacción T1 en la misma relación y referente temporal acordado. La copia RAS, sus anclajes y omisiones, T1 y la fórmula final siguen abiertos. No se adoptan por este informe factores, restricciones de igualdad, paquetes ni nuevos constructos.

[PROJECT_SCOPE](../../../01_gestion_y_alcance/PROJECT_SCOPE.md) mantiene 250–400 relaciones, 296 horas y particiones por personas disjuntas. [F1.19](../../../03_diseno_metodologico_y_datos/seleccion_items/ITEM_SELECTION_PROTOCOL_2026-11-25.json) requiere calibrar Q dentro del entrenamiento de cada partición y conservar una métrica común. No se incorporan personalidad, apego u otros T0 al cálculo de Q para luego afirmar que predicen esa etiqueta. Un APIM con covariables explicativas no reemplaza por sí mismo el modelo de medida del resultado.

A, H, G y mínimo conservan su condición documental; H es legado operativo de ingeniería. **No se adopta ninguno como fallback** si SEM falla. Las contingencias siguientes son rutas a resolver con el investigador/tutor.

## Qué respalda la bibliografía y qué no

[Wolf et al. (2013)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4334479/) variaron estructura, indicadores, cargas, efectos y faltantes, evaluando sesgo, potencia y soluciones admisibles. Sus necesidades de N cambiaron entre escenarios; una regla fija de casos por variable o parámetro no sustituye un análisis del modelo. Su estudio no examinó datos categóricos ni todas las formas de no normalidad: sus cifras no validan automáticamente ítems ordinales RAS o un modelo diádico del TFG. Reducir indicadores también puede reducir información, aunque disminuya carga de respuesta. Se reutiliza una referencia ya investigada en el proyecto, con lectura focal ampliada de criterios y discusión.

[Muthén y Muthén (2002)](https://www.statmodel.com/bmuthen/ED231e/RelatedArticles/Article_097.pdf) proponen generar muestras desde parámetros justificados y evaluar estimaciones, errores estándar, cobertura y potencia. Sus ejemplos emplean criterios numéricos concretos, distintos de algunos utilizados por Wolf; no constituyen una ley universal. El TFG necesita fijar por adelantado qué parámetros/puntuaciones importan y qué error sería aceptable. Una simulación que ajusta exactamente su generador solo comprueba ese escenario supuesto, no la verdad del constructo.

[Morris, White y Crowther (2019)](https://doi.org/10.1002/sim.8086) organizan simulaciones mediante objetivos, generador, estimandos, métodos y medidas de desempeño —ADEMP— y piden informar incertidumbre Monte Carlo. Se adopta aquí esa organización como propuesta documental; no se atribuyen al artículo las cifras de presupuesto sugeridas más abajo.

## Cuántos casos estarán disponibles

Registrar por separado: personas únicas, relaciones candidatas, díadas completas, relaciones evaluables para cada regla, componentes de personas conectadas y tamaños de cada entrenamiento. Veinte o catorce respuestas de una díada no son veinte o catorce unidades independientes. Tampoco 500–800 informantes equivalen a 500–800 relaciones independientes.

| Relaciones totales ilustrativas | Entrenamiento externo si 5 folds equilibrados | Entrenamiento interno dentro de ese train si otros 5 folds |
|---:|---:|---:|
| 250 | 200 | 160 |
| 325 | 260 | 208 |
| 400 | 320 | 256 |

Es aritmética ilustrativa: 0,8N y 0,64N, sin pérdidas. **No elige cinco folds**; F1.19 deja K abierto. Los componentes pueden impedir equilibrio, y faltantes o análisis separados de vigentes/finalizadas reducen N. La simulación debe usar el menor entrenamiento pertinente, además del total, y no certificar todos los folds usando solo N=400. No se promete potencia para subgrupos, invariancia o modelos complejos con el total agregado.

Si una persona aparece en varias relaciones, un modelo que solo representa dependencia A/B dentro de cada díada deja otra dependencia sin resolver. El [trabajo original de Snijders y Kenny (1999)](https://doi.org/10.1111/j.1475-6811.1999.tb00204.x) trata relaciones entre múltiples personas mediante estructuras multinivel; sustenta tomar en serio esa dependencia, no adoptar automáticamente su modelo familiar para este estudio.

La auditoría local debe contar componentes y concentración de relaciones antes de elegir inferencia o remuestreo. Person-disjoint impide compartir personas entre train/test; **no hace independientes las filas dentro de train**. Un bootstrap de componentes solo es defendible si hay suficientes componentes plausiblemente independientes; un componente gigante no se arregla llamándolo un único clúster. Tampoco una corrección robusta recupera identificación o elimina sesgo de medida. Modelar efectos cruzados, restringir a relaciones sin personas repetidas mediante una regla previa, o limitar el alcance inferencial son alternativas con consecuencias distintas. Ninguna se adopta aquí ni se elimina una relación mirando su satisfacción.

## Plan de verificación propuesto, escalonado y acotado

No se ha programado ni ejecutado este plan. La implementación debe coordinarse con el informe de identificación de F1.18. NumPy/SciPy podrían servir para álgebra, generación y optimización continuas, sin instalar dependencias; esa posibilidad no acredita disponer de un estimador ordinal completo o de inferencia robusta. No se modifica ni reentrena el legado.

| Etapa | Pregunta y trabajo | Qué permite concluir |
|---|---|---|
| 0. Estructura | Para cada candidato explícito: lista de parámetros libres/fijos, grados de libertad pertinentes, rango del Jacobiano en varios puntos interiores, simetrías, covarianza admisible y regla de score congelada | Detectar errores o falta local de identificación en puntos examinados. Un rango numérico favorable no prueba identificación global o validez |
| 1. Recuperación controlada | Generador continuo correctamente especificado, N del total y de calibraciones, varias semillas e inicios; recuperar parámetros y scores de casos nuevos | Comportamiento numérico bajo supuestos conocidos; no suficiencia real de N |
| 2. Estrés pertinente | Escenarios predefinidos de componente compartido débil, asimetría, residuos de método, correlaciones problemáticas y faltantes; añadir ordinalidad y repetición de personas con método capaz de analizarlas | Fragilidad frente a desviaciones concretas; no prueba de ausencia de sesgo en población |
| 3. Datos reales | Tras protocolo/copia/cauce ético: distribuciones, categorías escasas, admisibilidad, contenido, residuales, estabilidad, puntuación fuera de muestra y dependencia | Evidencia empírica necesaria para valorar la medida; no validación automática por superar software |

No cruzar todas las variantes indiscriminadamente. Presupuesto candidato: empezar por **hasta 12 celdas preespecificadas**, repartidas entre modelos identificados y tamaños de entrenamiento; 200 réplicas por celda para depurar y detectar fallos grandes. Después, hasta 6 escenarios principales/limítrofes definidos por una regla previa, con 1000 réplicas nuevas por escenario. Esta segunda fase no será una confirmación independiente si se eligen solo los escenarios favorables vistos en la primera: conservar todos los resultados y la regla de selección. Son topes organizativos propuestos, no aprobación del coste ni números exigidos por la literatura. Medir primero tiempo por ajuste; detener el desarrollo si no cabe en el presupuesto y revisar con el tutor.

Para una proporción estimada p con R réplicas, MCSE ≈ sqrt[p(1−p)/R]. En el peor caso, R=200 da 0,0354 y R=1000 da 0,0158; para p=0,95 son 0,0154 y 0,0069. Si la incertidumbre impide distinguir aceptación y rechazo, aumentar réplicas dentro del presupuesto o declarar resultado inconcluso. Mil réplicas no demuestran una tasa de fallos despreciable: con cero fallos, el límite superior aproximado del 95% es 3/R.

### Contenido de los generadores

Fijar matrices y parámetros completos por candidato. Las cargas/dificultades/faltantes simulados son supuestos etiquetados con procedencia o escenarios de sensibilidad, no estimaciones de participantes inexistentes. Para escenarios ordinales hacen falta categorías y umbrales coherentes con la copia congelada; discretizar un generador no convierte ML continuo en estimador ordinal. Para repetición, generar personas y relaciones con una topología explícita; un único efecto por díada no simula dependencia entre relaciones de la misma persona. El generador no requiere usar T0 para fabricar el resultado.

Incluir un control con modelo generador correcto y desviaciones seleccionadas antes del análisis. La recuperación de Q se evalúa frente al factor sintético conocido con orientación/escala ancladas, no mediante la capacidad de T0 de predecirlo. Puede estudiarse estabilidad del score y error de calibración en casos nuevos sin afirmar que el factor simulado sea calidad relacional humana.

## Criterios de aceptación que debe congelar F1.18

No basta convergencia, p<0,05, un CFI alto o un RMSEA bajo; un modelo justo identificado puede ajustar por construcción. Tampoco se selecciona una definición de Q porque tenga el menor MAE de su propio predictor T0.

| Dimensión | Evidencia que debe registrarse | Decisión pendiente |
|---|---|---|
| Identificación | Restricciones justificadas, conteo/rango y análisis de simetrías; ausencia de alternativas observacionalmente equivalentes relevantes | Modelo concreto y demostración suficiente |
| Admisibilidad | Convergencia real y residuales/varianzas/covarianzas admisibles; frecuencia de soluciones impropias y sensibilidad a inicios | Tolerancias numéricas y tasa máxima de fallo del proyecto |
| Recuperación | Sesgo, RMSE y dispersión por parámetro de interés; absoluto cuando el verdadero valor sea cero o muy pequeño | Error tolerable en unidades de cada parámetro |
| Incertidumbre | Errores estándar frente a dispersión empírica y cobertura con su MCSE; potencia/tipo I solo para contrastes predefinidos | Nivel de intervalos, margen de cobertura, efecto mínimo y potencia objetivo |
| Puntuación Q | Orientación, origen y escala comunes; determinación/estabilidad y error de scores nuevos; cobertura bilateral | Método de score, ancla y precisión mínima sustantiva |
| Robustez | Resultados por N/escenario/faltantes/dependencia y cambios A↔B | Qué escenarios delimitan la aplicación defendible |
| Datos reales | Coherencia de contenido, funcionamiento de categorías, comparación temporal cuando sea viable y discrepancia A/B visible | Evidencia necesaria para uso principal y límites de generalización |

Se dejan **sin valor numérico adoptado** estas tolerancias. Es preferible una lista explícita de pendientes a convertir los criterios de una simulación publicada en estándares universales. Si se propone un umbral del TFG, registrar quién lo acuerda, por qué importa en unidades de Q y cómo se considera el MCSE; fijarlo antes de ver resultados reales de evaluación.

Contar fallos sobre todas las réplicas intentadas; los sesgos calculados solo entre soluciones válidas deben identificarse como condicionales y acompañarse de su proporción de éxito. No ocultar fallos excluyéndolos del denominador ni truncar varianzas/score para que el resultado parezca admisible. Registrar tiempo, iteraciones, semillas, configuración y diagnóstico por réplica, conservando solo datos sintéticos en artefactos públicos.

## Contingencias sin sustitución automática de Q

| Situación | Actuación propuesta | Qué no autoriza |
|---|---|---|
| No identificado o score sin regla única/estable | Volver al modelo/constructo y restricciones; mantener resultados separados de ambos miembros. Documentar la imposibilidad | Añadir T0 para identificar y llamarlo ground truth independiente |
| Identificado pero recuperación inestable en Ntrain | Revisar complejidad con fundamento, calibración externa pertinente si existe, o alcance; nueva comprobación antes de adoptar | Ajustar con todo T1 y presentar una evaluación externa intacta |
| Dependencia/faltantes/ordinalidad fuera de capacidad disponible | Revisar método y presupuesto, protocolo o muestra analítica con autorización; declarar límites | Duplicar A/B, borrar relaciones por su Q o sustituir faltantes por satisfacción neutral |
| No emerge componente compartido interpretable | Informar que el constructo diádico propuesto no queda sostenido; conservar satisfacción individual bilateral y discrepancia para examen descriptivo | Promediar por defecto o cambiar a calidad unilateral sin acuerdo |
| SEM viable solo descriptivamente en toda la muestra | Etiquetar análisis global exploratorio; separar cualquier predicción que pretenda generalizar | Usar calibración global como etiqueta externa sin declarar su uso del test |
| No se logra Q defendible dentro del TFG | Elevar una decisión explícita al tutor sobre comparadores observados u otro alcance de evaluación, con impacto y trazabilidad | Activar A, H, G, mínimo, una nueva escala o reclutamiento como fallback ya aprobado |

La dirección SEM continúa vigente aunque se documente inviabilidad de un candidato. Mantener el banco bilateral íntegro permite analizar esa limitación sin inventar puntuaciones. No se amplía aquí la muestra comprometida, se inicia recogida, se añade seguimiento o se promete una validación independiente que no está disponible.

## Encaje con reducción y evaluación

El procedimiento Q_ref íntegro debe ser común a comparaciones de X completo y reducido. Calibrar medición y elegir indicadores de resultado solo en el entrenamiento pertinente —o mediante calibración externa ya fijada—; congelar antes de puntuar T1 del test. Es legítimo que el test aporte respuestas T1 para medir su resultado; no que determine cargas, indicadores, cortes, escala o fórmula del calibrador.

No concatenar factores estandarizados por fold sin enlace: signo, origen, escala y hasta significado pueden variar. El protocolo debe conservar anclas y una regla explícita de comparación, o reconocer que no hay una métrica conjunta. Si se reduce RAS, el solapamiento con la referencia completa limita las pruebas de equivalencia; un error menor frente a Q_red no demuestra que esa etiqueta sea mejor. La comparación principal debe preservar referencia y población evaluable.

## Fuentes y alcance de lectura

- Wolf, E. J., Harrington, K. M., Clark, S. L., y Miller, M. W. (2013). *Sample Size Requirements for Structural Equation Models: An Evaluation of Power, Bias, and Solution Propriety*. [DOI](https://doi.org/10.1177/0013164413495237). Lectura focal de resumen, criterios, discusión y límites; no se atribuye una simulación diádica ordinal al artículo.
- Muthén, L. K., y Muthén, B. O. (2002). *How to Use a Monte Carlo Study to Decide on Sample Size and Determine Power*. [DOI](https://doi.org/10.1207/S15328007SEM0904_8), [manuscrito de los autores](https://www.statmodel.com/bmuthen/ED231e/RelatedArticles/Article_097.pdf). Lectura focal de planteamiento, método y criterios; no se declara lectura exhaustiva de cada salida/tablas.
- Morris, T. P., White, I. R., y Crowther, M. J. (2019). *Using simulation studies to evaluate statistical methods*. [DOI](https://doi.org/10.1002/sim.8086). Lectura focal de ADEMP, desempeño, MCSE y réplicas.
- Snijders, T. A. B., y Kenny, D. A. (1999). *The social relations model for family data: A multilevel approach*. [DOI](https://doi.org/10.1111/j.1475-6811.1999.tb00204.x), [copia del autor](https://www.stats.ox.ac.uk/~snijders/SnijdersKenny.pdf). Resumen original y metadatos editoriales consultados; el PDF no devolvió texto navegable y la extracción local remota no estuvo disponible. Se usa solo para fundamentar estructura relacional multinivel; no como prueba de viabilidad del SEM concreto.

Se contrastaron los documentos locales de alcance, decisiones, investigación psicométrica del 23-11 y F1.19. Esta entrega no añade fichas bibliográficas ni modifica seguimiento. [Registro estructurado](SEM_FEASIBILITY_AND_CONTINGENCIES_2026-12-01.json).
