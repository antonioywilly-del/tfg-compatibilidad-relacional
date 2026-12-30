# F1.18 — Modelo de medida SEM y viabilidad de Q

**18-12-2026 · DEC-067.** [S15 y S16](../custodia_y_piloto_previos/PILOT_S15_S16_20261217.md). Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. Las propuestas temporales anteriores quedan como historial. [Reglas de elegibilidad](../../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md).

**Desarrollo posterior — 03-12-2026:** por petición explícita del investigador, [modelo del MVP y backend ordinal experimental](../../06_modelos_y_variable_objetivo/SEM_MODEL.md). Se implementan medición probit y SEM estructural compacto con cinco T0, con cuadratura/EAP y comprobación exclusivamente sintética. Es una ruta experimental de máxima verosimilitud marginal, no implementación de WLSMV ni cierre de la copia/target. Las afirmaciones de «sin implementación» del informe fechado debajo describen el estado del 1 de diciembre; se conserva como historial.

**1 de diciembre de 2026 · Especificación documental y comprobación estructural con ejemplos ficticios.** Desarrolla DEC-035 y [F1.19](../../03_diseno_metodologico_y_datos/F1_19_ITEM_SELECTION_PROTOCOL.md) bajo el [anteproyecto presentado](../../01_gestion_y_alcance/PROJECT_SCOPE.md). No hay SEM ajustado a participantes, target aprobado ni sustitución del contrato legado. La viabilidad matemática se puede comprobar ahora; la viabilidad empírica y la interpretación psicológica necesitan banco, ventana T1 y datos adecuados.

## 1. Resultado: qué modelo conviene estudiar

Se recomienda una secuencia acotada: **medir primero satisfacción individual A/B mediante dos factores correlacionados y estudiar después una descomposición compartida con restricciones explícitas**. La segunda etapa conserva la parte específica de cada miembro. No se recomienda un factor superior libre construido con solo dos factores individuales: no está identificado en el modelo aislado.

El Q candidato será **satisfacción compartida referida al conjunto de la relación (DEC-067)**, no una medida exhaustiva de calidad relacional, éxito futuro o interés recíproco. El encargo SEM del tutor autoriza desarrollar esta propuesta; no acredita que el tutor haya elegido sus restricciones, estimador o fórmula. La satisfacción media bilateral es otro estimando y permanece como referencia de F1.05, sin adoptarse automáticamente como alternativa si falla SEM.

La revisión primaria de [Ledermann y Kenny (2012)](https://doi.org/10.1037/a0026624) aporta el concepto de componente diádico y su diferencia frente a APIM. La arquitectura concreta de este informe es una propuesta del TFG; no una receta de ese artículo para RAS ni evidencia de que toda diferencia entre miembros sea error.

## 2. Diagrama, unidad e indicadores

![Diagrama del modelo candidato](estudio_sem_q/SEM_Q_DIAGRAM_2026-12-01.png)

Las flechas son relaciones de medición hipotéticas, no efectos causales demostrados. Se conservan:

- `S_A`, `S_B`: satisfacción latente individual, cada una medida por siete respuestas RAS T1 propias.
- `Q_c`: componente latente compartido propuesto, distinto de su estimación `q_hat`.
- `u_A`, `u_B`: componentes individuales específicos. No se declaran irrelevantes.
- `D=S_A−S_B`: discrepancia T1 descriptiva; no entra en X ni se resta de Q sin otro acuerdo.
- Respuestas originales, puntuaciones individuales válidas de la copia y versión/ventana: se conservan en custodia privada.

Cada par no ordenado es una observación; A/B son etiquetas técnicas intercambiables, no sexo, género o quien responde primero como rol psicológico. Mantener una fila ancha con14 respuestas respeta la dependencia dentro de la díada. No duplicar como2N independientes.

Los indicadores son las siete posiciones candidatas `RAS7_ES_LINE_SLOT_01…07` para cada miembro. **Todavía no son una copia administrable o puntuable:** F1.19 documentó diferencias entre Molero2016, Moral2008 y Bretaña2019. Hasta fijar texto, orden, anclajes y clave españoles, no se asignan inversos4/7 de otra versión ni se da por hecho que todas las preguntas comparten anclajes de acuerdo. La orientación final será mayor respuesta orientada=mayor satisfacción.

Solo satisfacción T1 mide el resultado. TIPI, apego, duración, estado actual/finalizada, ruptura y features del par no se convierten en indicadores para identificar Q. T0 se reservará al predictor supervisado posterior. El límite de ruptura de12 meses no define el periodo que se valora: eso sigue en F1.20.

## 3. Modelo de medida individual y restricciones A/B

### M1 — Referencia de dos factores correlacionados

En una representación continua ilustrativa:

`y_sj = ν_sj + λ_sj S_s + ε_sj`, con `s∈{A,B}`, `j=1…7`.

Cada ítem carga solo sobre su satisfacción individual. Fijar una carga marcador por factor en1 da escala; estimar varianzas individuales y covarianza. Comenzar sin covarianzas residuales o cargas cruzadas añadidas por índices de modificación.

Con14 variables continuas, sin medias:105 momentos,12 cargas libres+14 varianzas residuales+3 momentos factoriales=29 parámetros, **76 grados de libertad**. Este recuento no prueba identificación por sí solo ni se traslada a ordinales.

### M2 — Candidato principal intercambiable

Mismas cargas por ítem A/B, mismos interceptos o umbrales según estimador, mismas distribuciones individuales y varianzas residuales cuando sean parámetros libres. En el análogo continuo de covarianzas:

`λ_Aj=λ_Bj=λ_j`, `θ_Aj=θ_Bj=θ_j`, `Var(S_A)=Var(S_B)=v`, `Cov(S_A,S_B)=c`.

Con marcador común1:6 cargas+7 residuos+v+c=15 parámetros; **90 grados de libertad de covarianzas**. Estas igualdades hacen el modelo invariante al intercambio A/B. Una discrepancia puede revelar problemas de administración, orden o especificación: no demuestra que haya que inventar roles. No exigir respuestas iguales ni promediar ítems antes de modelar.

Una sensibilidad predefinida podría permitir residuos correlacionados entre el mismo ítem A/B, si existe justificación por contenido/procedimiento. En el análogo continuo añade siete parámetros:22, con83 grados de libertad. No adoptarlos todos por mejorar ajuste; tampoco permitir libremente todas las covarianzas, que podrían absorber el componente común. Residuos asociados a redacción negativa se estudiarán solo después de verificar la copia. Crear un factor de método de dos indicadores sin restricciones tampoco resuelve identificación.

Los cálculos y el rango local del Jacobiano están comprobados en [la evidencia de ingeniería](estudio_sem_q/IDENTIFICATION_ENGINEERING_CHECK_2026-12-01.json); no se ha contrastado la estructura de RAS en personas reales. [Revisión algebraica](estudio_sem_q/DYADIC_SEM_IDENTIFICATION_REVIEW_2026-12-01.md).

## 4. Q compartido: solución identificada bajo supuestos fuertes

El candidato común queda definido por:

`S_A = Q_c + u_A`
`S_B = Q_c + u_B`

Ambas cargas superiores se fijan en1; `Cov(Q_c,u_s)=0`, `Cov(u_A,u_B)=0`, `E(u_A)=E(u_B)=0`. La media de Q se ancla como se explica abajo, sin fijarla a cero en cada fold.

En el caso general, `Var(Q_c)=c`, `Var(u_A)=v_A−c`, `Var(u_B)=v_B−c`. Con intercambiabilidad, las dos varianzas específicas son `ψ=v−c`. Se requiere una solución admisible, `c≥0` y `c≤min(v_A,v_B)`; para un Q común no degenerado y estable, c debe poder estimarse positivamente con precisión suficiente.

Con estas restricciones, el bloque superior es una **reparametrización** de los momentos de los dos factores correlacionados: no aporta grados de libertad adicionales para validar el significado de Q. Un buen ajuste no prueba que exista una esencia compartida de la relación. Si c=0, no hay varianza común que puntuar; si es negativo o produce residuos negativos, no se fuerza Q truncando parámetros.

Si se fija solo una carga y se libera la otra, hay cuatro incógnitas superiores para tres momentos. Añadir una covarianza libre entre u_A/u_B deja otra indeterminación incluso fijando ambas cargas. Más ítems de primer orden o más participantes no corrigen esa falta algebraica. [Kenny, identificación](https://davidakenny.net/cm/identify_formal.htm).

La media `(S_A+S_B)/2 = Q_c+(u_A+u_B)/2` incluye componente específico. Por eso Q común, satisfacción media y mínimo bilateral expresan prioridades distintas. En un ejemplo gaussiano simétrico, el score de Q puede ser una contracción de la media, sin ventaja conceptual o predictiva automática. La elección de Q no se hará por el menor MAE del modelo T0.

## 5. Estimador ordinal, escala y puntuación reproducible

### Estimación candidata

Al ser respuestas ordinales, la referencia metodológica principal será **CFA probit ordinal con WLSMV**, si categorías, tamaños y software permiten estimarlo de forma estable. La [documentación oficial de lavaan](https://lavaan.ugent.be/tutorial/cat.html) distingue DWLS para parámetros y correcciones robustas para inferencia/test; no ofrece FIML para esos outcomes ordinales.

El modelo de respuesta latente candidato es `y*_sj=λ_j S_s+ε_sj`; la categoría k se observa entre umbrales ordenados `τ_j,k−1 < y*_sj ≤ τ_j,k`. La parametrización theta propuesta fija interceptos de respuesta latente en0 y varianzas residuales probit en1; incorpora explícitamente el marcador y el anclaje de localización. El número de categorías/umbrales se obtiene de la copia, no de un supuesto1–7 inventado.

ML robusto tratando los ítems como continuos sería **sensibilidad**, condicionada a la distribución y al rango real, no sustitución silenciosa si WLSMV falla. Su FIML continuo no equivale a FIML ordinal. Las comparaciones ordinales de invariancia requieren restricciones/identificación apropiadas; no aplicar mecánicamente el procedimiento de interceptos continuos ni restar χ² robustos ordinarios. [Wu y Estabrook, 2016](https://doi.org/10.1007/s11336-016-9506-0).

El stack del anteproyecto sigue siendo Python. Las herramientas R citadas son referencias técnicas, no una dependencia instalada ni una implementación acordada. F2.03 debe demostrar capacidad del backend elegido: umbrales, restricciones, faltantes, dependencia, puntuación de casos nuevos y reproducción del resultado. No hay un estimador ordinal completo desarrollado por esta entrega.

### Anclaje entre folds

No normalizar Q a media0/SD1 de cada fold ni usar mínimo/máximo del test. Eso cambia origen/unidad y puede volver engañosa la comparación agregada.

Propuesta: elegir **antes de datos** el mismo ítem marcador no invertido y una frontera ordinal semánticamente identificada. Fijar `λ_m=1`, `τ_m,k*=0`, mantener las normalizaciones probit de todos los indicadores y estimar la media `μ_Q` y las varianzas. A/B comparten ese anclaje. No fijar simultáneamente `Var(Q)=1` si se pretende estimar la parte compartida con ambas cargas superiores1.

Es una convención de coordenadas, no prueba de invariancia psicológica. ID marcador y frontera permanecen pendientes de la copia RAS; el software debe reproducir esta parametrización en F2.03. La misma pregunta/ancla debe permanecer en cualquier versión reducida; comparar ejes distintos como si fueran el mismo Q queda prohibido. Si no puede establecerse anclaje y comparabilidad defendibles, no se ejecuta la comparación predictiva agrupada prevista en F1.19.

### Score, no valor latente conocido

El candidato de puntuación ordinal es `q_hat=E(Q_c | y_A1…y_A7,y_B1…y_B7; Θ_train)`, **media posterior EAP** bajo el modelo normal/probit definido. Debe implementarse y verificar integración/precisión; no se atribuye a un comando que devuelve otra cantidad. La función oficial lavPredict permite newdata y scoring modal EBM; **EBM/MAP no es EAP**. Además, una transformación de scores que use la covarianza empírica del test no es un mapa entrenado fijo. [Manual oficial, lavPredict](https://cran.r-project.org/web/packages/lavaan/refman/lavaan.html#lavPredict).

En el análogo continuo gaussiano se puede comprobar ahora:
`q_hat = μ_Q + Cov(Q,y) Σ_y^−1 (y−μ_y)`.
Se conserva el score en unidades ancladas; no se convierte automáticamente a0–100, se recorta o interpreta como probabilidad. El contrato anterior0–100/H no sirve para introducir un score latente posiblemente negativo.

Los scores son estimaciones, con error y contracción. Registrar precisión/determinación cuando sea evaluable, incertidumbre condicionada a parámetros y estabilidad al recalibrar componentes. El desempeño posterior mide predicción de un **proxy estimado de satisfacción compartida**, no de un Q verdadero observado. [Grice, 2001](https://doi.org/10.1037/1082-989X.6.4.430).

## 6. Faltantes y dependencia: política principal propuesta

Para mantener una primera ruta evaluable y coherente con no fabricar T1: **análisis principal con las14 respuestas válidas, autorrespuesta y ventanas compatibles**. Ni una persona ausente ni un ítem omitido se sustituyen por cero, media, respuesta de la pareja o predicción T0. Mantener denominadores y motivos de pérdida. La regla es una propuesta conservadora del TFG, no regla validada del instrumento.

Completar casos puede reducir muestra e introducir sesgo si omisión depende de satisfacción/conflicto; describirlo no lo corrige. Una ampliación a incompletos necesitaría regla específica, simulación y revisión del estimador. No activar eliminación pareada por defecto para producir covarianzas con N diferentes, ni tratar una integración probabilística sobre faltantes como autorización para incluir informante único.

Una fila diádica resuelve la dependencia A/B en la estructura de medición, **no la dependencia entre relaciones que comparten una persona**. Los splits se hacen por componentes conexas. Dentro del train, inferencia/calibración y simulación deben contemplar esas componentes, por ejemplo remuestreándolas completas; un resultado i.i.d. no se presenta como robusto a toda repetición de personas. Pocas componentes o una componente dominante pueden impedir inferencia y CV útiles. No romper componentes para aumentar N ni eliminar relaciones repetidas sin registrar una regla acordada.

## 7. Calibración y validación fuera de muestra

1. Cerrar copia, orientación, T1, elegibilidad, autorrespuesta y permisos; escoger ancla/modelos/ruta principal antes de resultados. La validación no soluciona ventanas incomparables.
2. Fijar separación por componentes, K y presupuesto tras auditar viabilidad. Reservar test externo; ni estructura de Q, ítems o índices de modificación se eligen con ese test.
3. En cada train externo, la selección T0 de F1.19 usa folds internos. **Calibrar el modelo de medida completo dentro de cada innertrain** y compartirlo entre todas las máscaras predictivas.
4. Puntuar innertrain/innervalidation usando las respuestas T1 propias y los mismos parámetros/ancla del innertrain. Usar T1 del caso para construir su resultado es necesario; usarlo para recalibrar parámetros de test o meter T0 en el score produciría otra operación.
5. Tras la selección, recalibrar Q completo solo en outertrain, ajustar el predictor T0 con sus etiquetas y puntuar outertest con parámetros fijos de outertrain. Las ramas full/reduced T0 comparten exactamente Q y población.
6. Evaluar medición: convergencia, soluciones admisibles, cargas/umbrales/residuos, suelo/techo, estructura A/B, estabilidad de c y del score, precisión y ajuste retenido. El ajuste sobre test se usa para evaluar la receta, no para modificarla; cambios posteriores pasan a desarrollo de una versión nueva.
7. Analizar comparabilidad actual/finalizada con modelos ordinales pertinentes y soporte por grupo, conservando dependencia. No interpretar p>0,05 como equivalencia ni agrupar por conveniencia si no puede verificarse significado común.
8. Una reducción de indicadores T1 es otro desarrollo de medida, limitado a train/calibración; preservar ancla y comparar contra referencia completa. No elegir RAS reducida por facilidad de predicción desde T0 ni comparar full/reduced con sus propias etiquetas y llamarlo mejora del predictor.

La evaluación OOF estima el procedimiento que recalibra Q y predice el score según la receta. No valida por sí sola una única forma fija final ni garantiza utilidad de recomendaciones entre desconocidos. La incertidumbre del proxy y de su calibración debe declararse. No se añade por defecto otro nivel de CV o una cohorte fuera del alcance: el diseño se adapta a componentes y presupuesto antes de ejecutarse.

## 8. Viabilidad: qué se ha comprobado y qué falta

**Comprobado ahora:** falta de identificación del segundo orden libre; identificación local numérica de las parametrizaciones continuas en puntos ficticios admisibles; equivalencia de covarianzas de la descomposición restringida; simetría A/B y puntuación gaussiana con parámetros fijos. El [script reproducible](herramientas/verify_f1_18_identification.py) y [resultado JSON](estudio_sem_q/IDENTIFICATION_ENGINEERING_CHECK_2026-12-01.json) no entrenan el pipeline ni usan personas.

**Pendiente de implementar/verificar:** CFA ordinal con copia real, scoring EAP, capacidad del backend, simulación de recuperación con estimador elegido, categorías escasas, faltantes, dependencia por componentes e invariancia. Una prueba algebraica no equivale a ajustar WLSMV ni valida la escala psicológicamente.

250–400 relaciones es el objetivo de captación, no el tamaño de cada calibración. Descontar incompatibilidades/omisiones y calcular N y componentes de cada innertrain; no contar500–800 informantes como díadas independientes. [Wolf et al., 2013](https://doi.org/10.1177/0013164413495237) y [Muthén y Muthén, 2002](https://doi.org/10.1207/S15328007SEM0904_8) fundamentan estudiar recuperación, sesgo, precisión y soluciones admisibles para el modelo concreto, sin una regla universal N/parámetro.

El [plan de simulación](estudio_sem_q/SEM_FEASIBILITY_AND_CONTINGENCIES_2026-12-01.md) separa comprobación estructural, recuperación gaussiana y validación ordinal/dependiente posterior. Registrar todas las réplicas y fallos, escenarios, semillas, tamaño train y coste. Los criterios numéricos de tolerancia/precisión se justifican y congelan antes de resultados; los valores de planificación no son umbrales validados ni simulaciones ejecutadas.

## 9. Contingencia predefinida

| Problema | Respuesta prevista, sin escoger por resultados favorables |
| --- | --- |
| Copia/ancla/T1 sin fijar | No construir etiqueta real; completar cierre de instrumentos y F1.20 |
| Modelo libre no identificado | Usar solo candidato restringido justificado o reformular; no aumentar N como arreglo |
| Cargas/covarianza común inadmisibles, c≈0 o score inestable | No forzar Q; conservar S_A/S_B y documentar inviabilidad del componente común |
| Categorías/innertrain insuficientes o backend incapaz | Revisar diseño antes de evaluación; no convertir a continuo o agrupar categorías tras mirar el test |
| Invariancia/ventanas sin soporte | Limitar el estimando/población o separar análisis mediante decisión explícita; no afirmar comparación común |
| Dependencia/componentes impiden inferencia o splits | Replantear alcance evaluable con el tutor; no fragmentar personas ni publicar errores i.i.d. como corregidos |
| SEM no viable dentro del presupuesto | Elevar recomendación documentada de alternativa bilateral simple o resultados separados; no activar A/H ni nueva recogida automáticamente |

Una falta de evidencia no demuestra ausencia de calidad relacional. Se informa qué parte del encargo no resulta estimable y por qué. Mantener un resultado negativo defendible es preferible a redefinir Q después del test.

## 10. Criterios de entrega, trazabilidad y siguiente paso

| Criterio F1.18 | Evidencia |
| --- | --- |
| Diagrama/estimando distingue A/B, compartido y Q sin T0 | Secciones1–4, diagrama exportable, anexo algebraico |
| Indicadores/identificación/escala/estimador/faltantes/dependencia con fuentes | Secciones2–6, especificación JSON y revisiones primarias |
| Calibración/validación/contingencia previa | Secciones7–9, plan de viabilidad y comprobación estructural ejecutada |

La entrega completa los tres criterios **documentales** y añade una comprobación matemática reproducible. No aprueba el target, valida una RAS reducida, inicia recogida o cierra F1. El [protocolo estructurado](estudio_sem_q/SEM_MEASUREMENT_SPEC_2026-12-01.json) y el checklist conservan `execution_ready=false`.

Siguiente paso: **F1.20**, concretar ventana T1 compatible y aplicación de3/12 meses; en paralelo, resolver copia RAS/ancla y referente/copia de apego con el tutor. Después F2.03 implementará contrato, calibrador/scorer y verificaciones sobre versión autorizada, junto a privacidad de F2.01 y revisión institucional. Se mantienen siete objetivos, diez fases y296 horas, sin fechas u horas reales nuevas.

La [ficha breve para el tutor](estudio_sem_q/TUTOR_BRIEF_2026-12-01.md) resume las restricciones, decisiones pendientes y alcance de la evidencia. La bibliografía del proyecto y las referencias metodológicas focales están trazadas en los anexos, indicando lectura real y límites; no se declara lectura íntegra por citar una obra.

