# F1.18 — Medición ordinal y calibración bilateral de RAS

**01-12-2026. Revisión dirigida y propuesta documental; no ajuste SEM, código activo, elección definitiva o decisión del tutor.** Marco: [alcance](../../../01_gestion_y_alcance/PROJECT_SCOPE.md), acuerdos posteriores y [pool F1.19](../../../03_diseno_metodologico_y_datos/seleccion_items/ATTACHMENT_SATISFACTION_POOL_2026-11-25.md). La copia española RAS7 sigue pendiente: siete slots no equivalen a siete ítems con orden, anclajes e inversiones verificados. No se asigna a esta copia la clave4/7 de otra versión.

La recomendación es estudiar primero **dos factores individuales correlacionados con indicadores ordinales**, evaluar equivalencia y dependencia, y después justificar si puede obtenerse una puntuación bilateral común. WLSMV es un candidato principal para ítems ordinales; ML robusto continuo puede ser una sensibilidad defendible bajo condiciones comprobadas. Ningún estimador, buen ajuste o puntuación factorial demuestra por sí solo calidad compartida o validez retrospectiva.

## 1. Indicadores, modelos y restricciones que faltan concretar

La matriz candidata tiene una fila por relación y dos bloques de siete respuestas propias T1: Y_A1…Y_A7 e Y_B1…Y_B7, enlazados a los slots de F1.19 cuando se consiga la copia. A/B son posiciones administrativas, no sexo o rol. No incluir personalidad, apego, hábitos, preferencias, duración o ruptura como indicadores de Q para obtener identificación o mejorar predicción.

Propuesta de modelo ordinal: cada respuesta observada procede de una respuesta latente continua, mediante umbrales ordenados, con carga en satisfacción individual y residual. Deben fijarse número/codificación de categorías, orientación, enlace, localización y escala de respuestas latentes, parametrización theta/delta y escala/orientación de los factores. No se estiman libremente a la vez todos los interceptos y umbrales sin restricciones de localización.

| Candidato | Especificación conceptual | Qué permite y qué no cierra |
| --- | --- | --- |
| M1, medición individual bilateral | Siete indicadores por factor η_A y η_B, con covarianza entre factores; cargas cruzadas inicialmente cero | Conserva las dos perspectivas y permite estudiar equivalencia. No produce automáticamente Q único |
| M2, factor común directo | Los catorce indicadores reflejan un factor diádico, con estructura residual explícita | Hipótesis más fuerte; no llamar error a toda satisfacción específica. Comparar ajuste, admisibilidad y significado, sin elegir por MAE del predictor T0 |
| M3, segundo orden/componente compartido y específico | Modelo común a partir de factores individuales o variantes con componentes específicos | Un segundo orden libre con solo dos factores de primer orden necesita restricciones adicionales. Más ítems abajo no resuelven por sí solos ese problema arriba |

M1 es una propuesta de punto de partida, no sustitución del encargo SEM para Q. Para escala factorial pueden considerarse varianza unitaria o un marcador fijo, con orientación positiva documentada. En comparaciones entre grupos, fijar referencia y anclas sin volver a imponer media0/varianza1 a todos los grupos borrando diferencias. Un factor estandarizado no es0–100, probabilidad o cero absoluto de calidad. La anterior [revisión psicométrica](../../../02_bibliografia_y_estado_del_arte/investigaciones_post_tutor/PSYCHOMETRICS_POST_TUTOR_2026-11-23.md) conserva la derivación de falta de identificación del factor libre con dos totales.

Antes de ejecutar: dibujar modelo, enumerar parámetros/restricciones, justificar anclas y revisar identificación/admisibilidad. Los modelos y restricciones concretos quedan para revisión. No se infiere suficiencia de N por una regla fija de participantes por parámetro.

## 2. Estimador ordinal frente a ML robusto

La [documentación oficial lavaan](https://lavaan.ugent.be/tutorial/cat.html) indica que declarar indicadores `ordered` activa WLSMV: parámetros mediante DWLS y corrección robusta/test ajustado por media y varianza. No es WLS completo para estimar cada parámetro. Sus supuestos de respuesta latente y estimación no desaparecen por usar una corrección robusta.

[Rhemtulla, Brosseau-Liard y Savalei2012](https://doi.org/10.1037/a0029315) comparan métodos robustos continuos y categóricos mediante simulación. Con cinco/siete categorías importan asimetría de umbrales, distribución, cargas y N; no fundamenta una regla universal «siete categorías=continuo». Se consultaron resumen, diseño y discusión, especialmente pp.370–371 del [PDF de la autora](https://psychmodels.ucdavis.edu/sites/g/files/dgvnsk12156/files/inline-files/rhemtullabrosseauliardsavalei_pm.pdf). No valida RAS bilateral o un N mínimo del TFG.

| Opción propuesta | Cuándo estudiarla | Limitaciones y documentación |
| --- | --- | --- |
| WLSMV ordinal | Candidata principal si la copia final y categorías permiten estimación estable | Examinar frecuencias por ítem/grupo, categorías vacías/escasas, umbrales y correlaciones policóricas. No hay un mínimo universal por celda adoptado |
| MLR tratando respuestas como continuas | Sensibilidad si el rango real, distribuciones y propósito justifican aproximación | Supone distancias numéricas y otra representación; no es el mismo modelo ordinal con otro nombre |
| Otras estrategias ordinales | Si la implementación o faltantes requieren otra solución | PML/ULSMV figuran en documentación; no se seleccionan ni añaden dependencias por esta revisión |

La documentación se consulta para precisar capacidades; **R/lavaan/semTools no se incorporan al stack ni se instalan** con este informe. Cualquier implementación debe verificar soporte real en la herramienta/versiones acordadas. No colapsar categorías mirando test o para mejorar índices; un colapso cambia medición y exige regla justificada y versionada.

## 3. Ítems negativos y efectos de método

Solo cuando se cierre la copia podrá identificarse qué ítems son negativos y cómo se recodifican. Invertir su puntuación orienta el número; no elimina dificultad lingüística, respuesta descuidada o covarianza de método.

[Suárez-Alvarez et al.2018](https://doi.org/10.7334/psicothema2018.33), estudio primario de autoeficacia con distintas redacciones, permite plantear cautela sobre dimensionalidad y redacción inversa. Se leyeron resumen, método y discusión del [PDF editorial, pp.149–156](https://www.psicothema.com/pdf/4463.pdf). **No demuestra un factor de método de RAS**, ni que deban eliminarse sus negativos.

Propuesta limitada: comparar M1 sin efectos añadidos con una alternativa preespecificada de dependencia residual entre ítems negativos de cada miembro, si el contenido/copia lo justifica. Un factor de método con solo dos indicadores no se deja libre por defecto: requiere restricciones/identificación y distinguir contenido de redacción. No añadir todas las correlaciones sugeridas por índices de modificación ni hacer parcelling para ocultar mal ajuste. Cualquier revisión exploratoria se etiqueta como tal y se evalúa fuera de los datos que la originaron.

## 4. Invariancia entre miembros y entre vigentes/finalizadas

A/B responden dentro del mismo par. Se propone evaluar igualdad de bloques en un modelo diádico conjunto, conservando covarianza y posibles dependencias justificadas; no apilar2N respuestas y tratarlas como grupos independientes. Si A/B son etiquetas arbitrarias, auditar además estabilidad al intercambio de miembros. Una puntuación bilateral simétrica debería conservarse al permutar A/B bajo la regla acordada; simetría no prueba invariancia.

[Wu y Estabrook2016](https://doi.org/10.1007/s11336-016-9506-0) muestran que las condiciones de identificación de CFA ordinal pueden alterar las comparaciones de invariancia; se leyó el [resumen primario](https://pubmed.ncbi.nlm.nih.gov/27402166/), no el texto completo por bloqueo de PMC. La [referencia oficial semTools, measEq.syntax](https://cran.r-project.org/web/packages/semTools/refman/semTools.html#measEq.syntax), consultada directamente, describe una secuencia que empieza por umbrales, liberando restricciones de identificación cuando dejan de ser necesarias. Por tanto, no se copia mecánicamente la receta continua de cargas/interceptos sin especificar parametrización y anidamiento.

[Putnick y Bornstein2016](https://doi.org/10.1016/j.dr.2016.06.004) aporta el marco de equivalencia configural, métrica, escalar y residual y sus límites de interpretación. Se recuperó texto indexado de [fuente primaria PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5145197/), introducción/secuencia; apertura directa con verificación y editorial403. No se declara lectura íntegra actual ni se importan umbrales de ajuste como leyes universales.

En vigentes/finalizadas se estudia equivalencia **solo si ventanas T1, copia y soporte muestral lo permiten**. Igualar cargas y umbrales sin evidencia puede imponer una misma regla a tareas de recuerdo distintas. No se resuelve creando z-scores independientes por grupo, ni ruptura=0. Si falla equivalencia: localizar restricciones afectadas, revisar contenido/temporalidad y considerar invariancia parcial con anclas justificadas o limitar comparabilidad. No liberar parámetros hasta conseguir un índice deseado. La posibilidad de comparar medias latentes, scores individuales o relaciones con otras variables debe justificarse por separado.

Registrar qué restricciones se probaron, N/categorías por grupo, resultados y decisiones. Los contrastes WLSMV requieren comparación ajustada adecuada, no resta ingenua de χ² robustos. No se adopta un corte universal de ΔCFI, RMSEA, N o diferencia sustantiva.

## 5. Faltantes y dependencia más allá de la díada

La [ayuda lavaan de estimación](https://lavaan.ugent.be/tutorial/est.html) describe eliminación completa por defecto y FIML bajo MCAR/MAR para modelos ML compatibles; la página ordinal especifica que FIML **no está soportado actualmente para esos outcomes categóricos**. No proponer `WLSMV+FIML` como combinación ya disponible. MLR/FIML continuo implica otra aproximación y MAR no es ausencia de sesgo garantizada.

Separar omisión por recuerdo, negativa, abandono o fallo técnico. No convertirlas en mínimo/neutral, imputar T1 ni inferir la satisfacción ausente de B usando A o T0. Que un modelo pueda calcular una puntuación con indicadores parciales no autoriza ese uso para el target principal: la cobertura mínima por miembro y las condiciones deben fijarse antes. La propuesta conservadora de ambas escalas completas sigue siendo propuesta; prorrateo y política definitiva no están cerrados.

Un procedimiento para calibrar parámetros con faltantes y otro para admitir una etiqueta individual/bilateral son decisiones diferentes. Documentar la muestra analítica y pérdidas. Si se estudian pairwise, imputación múltiple u otra estrategia, deben justificarse supuestos y compatibilidad real con estimador y medición, sin prometer que solucionan no recuerdo o MNAR.

Una fila por díada controla organización, pero si una persona aparece en distintos pares quedan filas dependientes. Mantener componentes de personas disjuntos en desarrollo/prueba. La corrección robusta MLR/WLSMV no resuelve automáticamente esa red de dependencia. Resampling por componentes y revisión de soporte son propuestas a ratificar; no se fija número de réplicas ni se da por implementado un sandwich ordinal multinivel.

## 6. Puntuación fuera de muestra: permitido Y_test; prohibido reajuste o T0

Sea θ_train el conjunto de ítems, clave, cargas, umbrales, escalas, reglas de faltantes y algoritmo de puntuación aprendidos/congelados en desarrollo. Para una relación de prueba, el objetivo experimental puede obtenerse como **Q_ref(test)=g(Y_T1,A,test,Y_T1,B,test; θ_train)**. Sus propias respuestas T1 son la evidencia de resultado que se evalúa; utilizarlas para puntuar no es por sí mismo fuga. T0 no interviene en g, como indicador, covariable o auxiliar de imputación de Q.

La [referencia oficial lavPredict](https://cran.r-project.org/web/packages/lavaan/refman/lavaan.html#lavPredict) admite `newdata` y distingue, para indicadores categóricos, EBM **modal** de ML. No confundir EBM con media posterior EAP ni puntuación factorial con predicción T0. La misma referencia señala que `transform=TRUE` con ordinales utiliza covarianza empírica de scores; el candidato prudente es una puntuación sin esa transformación dependiente del lote de test o una transformación aprendida y congelada en train, cuya implementación se audite. No se ejecutó esa API.

Propuesta de circuito:

1. Separar componentes personales antes de selección/calibración. Dentro de cada train externo, usar desarrollo interno para modelo de medida, reducción y decisiones que se aprendan.
2. En cada división interna, estimar θ solo con Y_T1 del inner-train; aplicar sin reajuste al inner-validation. Los predictores se seleccionan/ajustan por separado con X_T0 y el objetivo de referencia correspondiente.
3. Tras cerrar elección interna, recalibrar en outer-train, congelar y puntuar outer-test con sus propios T1. No usar test para anclas, estandarización, signos, categorías, omisiones o modificaciones.
4. Comparar todos los predictores con el mismo Q_ref y sujetos de evaluación. Un Q reducido no se elige por menor MAE contra su propia definición cambiante; estudiar además concordancia con referencia y validez de contenido/medida.
5. Si los folds producen reglas/escala latente diferentes, no apilar MAE o scores como si fueran una única unidad sin anclaje/equating defendible. Definir coordinación de signo/escala en train y reportar por fold si falta comparabilidad. Nunca igualar medias/SD con test.

Las puntuaciones factoriales son estimaciones, con indeterminación/error; su incertidumbre condicional al modelo no incluye toda la de selección/calibración. Debe distinguirse incertidumbre de medida, muestreo y predicción. Ningún intervalo o bootstrap se considera implementado con este texto.

### Anclaje ordinal candidato para conservar coordenadas entre folds

La coordinación no debe consistir en fijar media0/SD1 de nuevo en cada fold. Como **derivación propia de un CFA probit simple**, puede estudiarse: interceptos de todas las respuestas latentes fijados a0; varianza residual de cada indicador θ_i=1 para fijar su unidad de respuesta; un mismo ítem orientado positivamente con λ_anchor=1 y una frontera semántica elegida previamente τ_anchor,k*=0. La media y varianza del factor se estiman en train. ID del ancla, k*, copia y categorías siguen null: no se escoge una pregunta que aún no está cotejada.

La probabilidad acumulada depende de Φ(τ_i,c−λ_i S). Bajo S'=a+bS, la misma probabilidad se reproduce con λ'_i=λ_i/b y τ'_i,c=τ_i,c+λ_i a/b. Mantener λ_anchor=λ'_anchor=1 fuerza b=1; mantener τ_anchor,k*=τ'_anchor,k*=0 fuerza a=0. Estas restricciones eliminan la ambigüedad afín del factor en ese modelo, **si las unidades residuales y localizaciones de las respuestas ya están fijadas**. Fijar solo el residual del ancla, dejar interceptos libres o permitir todas las dependencias residuales no garantiza identificación de todo el modelo.

Es una coordenada teórica basada en la misma frontera ordinal y unidad de error, no equivalencia demostrada entre muestras. El ancla/frontera deben mantenerse en A/B, folds, grupos y reducciones comparadas; no seleccionarse mirando test. Requiere soporte de categorías, modelo global identificado, solución admisible y estabilidad del ancla; no basta para identificar un segundo orden o bifactor común/específico. La igualdad A/B o entre estados introduce hipótesis adicionales. Si no puede sostenerse el anclaje, no se declara un MAE agregado de scores heterogéneos como si tuviese unidad común.

Para puntuación se puede proponer **EAP**, definido como media posterior de Q mediante integración de p(Y_T1|Q;θ_train)p(Q;θ_train), normalizada por la probabilidad del patrón. Distribución previa/parámetros quedan aprendidos en train, en esas coordenadas; no se recentran con test. EAP es distinto del máximo posterior EBM de lavPredict y del ML de scores. La integración unidimensional o multivariada, su estabilidad y soporte en la herramienta siguen pendientes; no se presenta la API EBM como una implementación EAP ya disponible ni se ejecuta una cuadratura.

## 7. Validación y cierre documental propuestos

Antes de cualquier corrida: copia y claves verificadas; ventanas compatibles; modelo identificado y restricciones registradas; estimador/parametrización/faltantes compatibles con la herramienta; definición de Q y escala; circuito train-only; tolerancias de fallo, análisis de sensibilidad y criterio de contingencia revisados. La publicación del artículo o un alfa alto no cierran esos elementos.

Examinar convergencia, umbrales/cargas plausibles, varianzas inadmisibles, correlaciones límite, errores estándar, residuales y probabilidades de respuesta; describir ajuste con varios índices y supuestos. Añadir estabilidad de scores/signo y swap A/B, determinación/precisión y evaluación en datos reservados, sin proclamar que un buen CFI valida el constructo. Los márgenes cuantitativos y criterio de preferencia siguen **null/pendientes**.

**Recomendación para revisión:** M1 ordinal bilateral como diagnóstico inicial; WLSMV candidato y MLR continuo como sensibilidad condicionada; estructura de método limitada y justificada; invariancia con identificación ordinal explícita; cobertura T1 sin proxy; θ aprendido dentro de desarrollo y scoring de test con sus T1. M2/M3 y el paso a Q único requieren argumento e identificación adicionales. Si no son viables, documentar el fallo y llevar contingencia al tutor; no sustituir unilateralmente SEM por una fórmula previa ni ocultar desacuerdo.

El [JSON asociado](MEASUREMENT_CALIBRATION_REVIEW_2026-12-01.json) registra opciones, pendientes y alcance real de cada fuente. No se modifica catálogo bibliográfico, Notion, datos, modelos o código científico. La entrega es documental; la congelación real no se declara completada.
