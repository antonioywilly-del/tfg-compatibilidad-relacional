# Q compuesto y predicción con PLS-SEM

**28-12-2026 · DEC-073.** El investigador fija la jerarquía operativa de la variable objetivo $Q$: **`M05_025` como modelo principal** (`0,75 × media + 0,25 × mín` en escala `0–100`, 7/7 ítems RAS-7 por miembro), **`M01`** (media aritmética 50/50 en `0–100`) como **baseline** y **`PLS-SEM`** como **alternativa exploratoria**. La implementación exacta de `M05_025` y `M01` está en [target_candidates.py](../../src/tfg/data/target_candidates.py); `PLS-SEM` se evalúa como comparador/alternativa sin alterar la etiqueta `Q` principal al contrastar modelos supervisados.

12-12-2026 · Desarrollo documental de DEC-055. El investigador solicita usar un modelo compuesto de PLS-SEM para la predicción de Q. Esa dirección queda registrada; la receta, los pesos, las rutas y el software concretos que siguen son recomendaciones pendientes de elección y validación. No se estiman participantes ni se cambia el Excel por inferencia.

Resumen incorporado al [informe existente de F1.18 en Notion](https://app.notion.com/p/429512f7b51281c686dcd44abe96c22f) y a su tarea, conservando el historial y los estados.

## 1. Qué significa Q en esta vía

La propuesta de un compuesto bilateral define Q mediante las dos satisfacciones individuales, en vez de estimar el componente común de destino compartido de F1.18. Son estimandos distintos. Un peso de 0,5 por miembro produce satisfacción media bilateral, no la parte que ambos comparten ni una probabilidad de compatibilidad. La elección de PLS no resuelve por sí sola cuál de esos objetivos interesa.

El PLS estándar estima compuestos aunque las relaciones entre constructo e ítems se especifiquen reflexivamente. PLSc añade correcciones bajo supuestos de factor común; no debe confundirse con el score compuesto ni con WLSMV. Véase S1 y las referencias F110SEM-03/04 ya incorporadas.

## 2. Recomendación para el piloto: Q definido y predictor PLS separado

Una primera versión defendible conserva las dos perspectivas y fija una regla bilateral transparente antes de contrastar predictores:

`R_H = suma de los 7 ítems RAS_H orientados según la copia / 7`

`R_M = suma de los 7 ítems RAS_M orientados según la misma copia / 7`

`Q_compuesto = 0,5 * R_H + 0,5 * R_M`

Los pesos iguales son una **recomendación normativa**, no una selección empírica ni un acuerdo ya adoptado por el usuario. Cada miembro contribuye la mitad; el resultado es compensatorio. Requiere misma métrica, contenido comparable y periodo T1 compatible. Igual peso bilateral no impone igualdad de efectos predictivos H/M.

En esta versión Q puede incorporarse al modelo de rutas como resultado compuesto de pesos predefinidos, si la implementación admite congelar realmente esos pesos; alternativamente como variable observada ya calculada. En el segundo caso no se estima un segundo orden PLS para Q ni se corrige su error como si se conociera una fiabilidad perfecta. PLS se usa para la estructura predictiva y los compuestos T0 que se justifiquen. No describir esta ruta como aprendizaje de pesos Q mediante PLS.

La fórmula predictiva tiene otro significado:

`Q_pred = intercepto_train + suma(beta_k_train * C_k_T0)`

Cada `C_k_T0` procede solo de entradas T0 del caso y transformaciones entrenadas. Para puntuar una nueva pareja no se necesita su RAS T1. En evaluación, el RAS T1 reservado permite calcular la referencia Q, pero nunca entra como predictor.

## 3. Variante con pesos aprendidos por PLS

Si se quiere que PLS también aprenda el compuesto de resultado, la arquitectura candidata es jerárquica:

1. Dos bloques RAS completos, uno por miembro. El contenido tiene especificación reflexiva candidata; con PLS estándar sus puntuaciones son compuestos, no factores comunes conocidos.
2. Un compuesto bilateral superior formado por ambas puntuaciones individuales. Esta lectura sería reflexiva–formativa/emergente si la teoría define las dos perspectivas como componentes constitutivos; no se adopta solo por escoger Mode B.
3. Estimación por etapas disjuntas: obtener las puntuaciones de los bloques inferiores y usarlas en la etapa superior sin repetir simultáneamente los mismos 14 ítems. Las dos etapas se repiten dentro de cada entrenamiento; véase S2.

Representación general, haciendo explícito el preprocesamiento:

`C_s = a_s_train + suma(w_sj_train * ras_orientado_sj)`

`Q_compuesto = a_Q_train + v_H_train * C_H + v_M_train * C_M`

Las constantes y pesos efectivos deben incluir las operaciones de centrado/escala. No se presume que los pesos PLS sean positivos o sumen 1. Un Q estandarizado puede ser negativo; no tiene por defecto rango 0–100. Si se quieren pesos no negativos, suma unitaria o 50/50, son restricciones adicionales que el algoritmo elegido debe admitir y justificar. No corregir signos o truncar pesos después de ver test.

**Límite central:** los pesos del PLS convencional pueden depender del modelo estructural y sus conexiones. Estimarlos conjuntamente con los mismos T0 que se compararán puede hacer que cada modelo defina una Q diferente. Restringir todo el ajuste a train evita contaminación del test, pero no resuelve esa diferencia de estimando. El protocolo vigente exige una etiqueta T1 separada de X para comparar predictores: la variante aprendida necesita un calibrador independiente de los T0, con identificación/criterios propios, o una revisión explícita del protocolo. No basta exportar scores del modelo completo.

Con solo las dos perspectivas no se justifican pesos superiores libres por el hecho de que el algoritmo converja. No hay un criterio externo de Q bilateral ya aprobado que valide esos pesos. Contrastar Q contra la misma combinación de RAS que lo define no aporta validación independiente. Una nueva medida de validación exigiría una propuesta de contenido propia; no se añade automáticamente al formulario.

## 4. Medida y estructura: revisiones distintas

| Elemento | Revisión propuesta |
| --- | --- |
| RAS individual | Copia, orientación, contenido, comprensión, dimensionalidad, fiabilidad apropiada y comparabilidad H/M y por estado |
| Q compuesto | Definición, contribución de ambos miembros, compensación, colinealidad, estabilidad de pesos si se estiman y evidencia externa disponible |
| TIPI | Cinco puntuaciones observadas según la clave; no cinco factores de dos ítems forzados |
| ECR | Ansiedad y evitación separadas por miembro, con la clave de su copia |
| Valores, hábitos, proyectos e intereses | Representación propia justificada; no un factor reflexivo general por ser una familia del inventario |
| Estructura | Rutas T0 limitadas por teoría y muestra, parámetros por rol y pruebas directas de diferencias cuando se formulen |

AVE o alfa no validan por sí mismos un compuesto superior emergente. Para componentes formativos se evalúan criterios distintos, como colinealidad y relevancia/estabilidad de pesos; S3. Un indicador no significativo no se elimina automáticamente si representa contenido necesario. No se elimina una perspectiva personal para elevar R².

Si se conservan resultados individuales, pueden estudiarse efectos actor/pareja. Con un único Q del par, las rutas de atributos H/M son contribuciones por rol al resultado bilateral: no se denominan automáticamente APIM actor/pareja.

## 5. Evaluación predictiva sin cambiar la etiqueta

1. Resolver identidad y formar particiones por componentes de personas compartidas; una relación completa permanece en un único fold. La CV aleatoria estándar de un programa no garantiza esta separación.
2. Fijar receta T1, candidatos y complejidad antes de evaluar. Si hay selección de rutas, preguntas o hiperparámetros, realizarla dentro del entrenamiento pertinente.
3. Ajustar imputación T0, centros/escalas, pesos y rutas exclusivamente en entrenamiento. En variantes jerárquicas estimadas, repetir ambas etapas dentro de cada fold. Mantener el mismo scorer de Q para todos los predictores comparados dentro del split.
4. Generar `Q_pred` para los casos reservados usando exclusivamente T0. Calcular su Q de referencia usando sus propias respuestas T1 y la receta fijada. No imputar RAS por personalidad o respuesta del otro miembro.
5. Comparar MAE y RMSE con la media del entrenamiento, un modelo lineal regularizado y los baselines del proyecto sobre los mismos casos y la misma referencia. La evaluación por indicadores T1 aporta una referencia observable adicional si se implementa el mapeo de predicción correspondiente; no recalibrarlo con el test.
6. Usar PLSpredict como evaluación fuera de muestra cuando su implementación admita los splits y el procedimiento requeridos. `Q²_predict` es una métrica frente al benchmark de media; **no es la variable Q del proyecto**. R² o bootstrap de rutas no sustituyen rendimiento reservado. S4/S5.
7. Para pesos aprendidos, comparar versiones en unidades enlazadas; no juntar errores de scores reestandarizados por fold sin resolver anclaje y escala. El bootstrap debe respetar las componentes de personas y repetir las etapas aprendidas.

Con 100 relaciones no se justifican automáticamente el banco entero, un segundo orden estimado y numerosas interacciones. Estudiar viabilidad con N efectivo en entrenamiento y simulaciones del modelo concreto. PLS no elimina problemas de categorías ordinales, dependencia, selección bilateral o recuerdo retrospectivo.

## 6. Próximo prototipo propuesto

Preparar primero el contrato de un scorer bilateral T1 y una estructura PLS pequeña, manteniendo ECR/TIPI por miembro y sin añadir todavía el banco C completo. La definición de Q debe preceder a seleccionar rutas por rendimiento. Si el investigador desea pesos superiores aprendidos, cerrar antes qué estimando y evidencia independiente los justifican.

Ωnyx/lavaan siguen siendo útiles para AFC/APIM, pero sus prototipos actuales no ejecutan PLS estándar por cambiar la sintaxis. Se puede evaluar una implementación PLS en R como herramienta complementaria, conservando el stack y los baselines comprometidos. Esta nota no instala paquetes, elige licencia/software ni reabre la recogida.

## 7. Fuentes y trazabilidad

Recursos internos: [guía de escalas](../03_diseno_metodologico_y_datos/SCALES_AND_SCORING_GUIDE.md), [F1.18 y su componente común histórico](../08_archivo_historico/exploracion_sem_pls/F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md), [SEM H/M](../08_archivo_historico/exploracion_sem_pls/SEM_DYADIC_HM.md), [F1.10, §§20–22](../02_bibliografia_y_estado_del_arte/SEM_PLS_UPDATE_2026-12-07.md), [nivel C](../08_archivo_historico/exploracion_sem_pls/LEVEL_C_HYPOTHESES_PLSSEM.md) y [alcance](../01_gestion_y_alcance/PROJECT_SCOPE.md). Se reutilizan las referencias F110SEM-03/04/05/09, sin afirmar nuevas lecturas íntegras.

Fuentes externas consultadas focalmente el 12-12-2026:

- **S1.** SmartPLS, [Composite vs. Common Factor Models](https://smartpls.com/documentation/functionalities/composite-and-common-factor-and-mixed-models/): distinción compuesto/factor, Mode A/B y pesos predefinidos. Documentación técnica; no evidencia de validez RAS diádica.
- **S2.** SmartPLS, [Higher-Order Models](https://smartpls.com/documentation/algorithms-and-techniques/extended-relationships/higher-order/): etapas disjuntas y distinción entre pesos/cargas superiores y rutas estructurales. Lectura focal de documentación.
- **S3.** Hair et al. (2021), [Evaluation of Formative Measurement Models](https://doi.org/10.1007/978-3-030-80519-7_5): resumen editorial y material indexado sobre colinealidad, pesos y validez de contenido; no lectura íntegra del capítulo.
- **S4.** SmartPLS, [PLSpredict](https://smartpls.com/documentation/algorithms-and-techniques/prediction-and-segmentation/predict/): entrenamiento/holdout, métricas y benchmarks. Lectura focal de documentación.
- **S5.** Shmueli et al. (2019), [Predictive model assessment in PLS-SEM: guidelines for using PLSpredict](https://doi.org/10.1108/EJM-02-2019-0189): identificación y resumen institucional contrastados; no lectura íntegra o réplica.

S1–S5 se trazan como fuentes de esta nota; no se dan de alta fichas duplicadas ni se cambian estados del catálogo o tareas científicas. Las restricciones del protocolo y la propuesta 50/50 son razonamiento aplicado al TFG, no prescripciones de esas fuentes.
