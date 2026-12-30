# F1.18 — Identificación del modelo diádico de satisfacción

**1 de diciembre de 2026. Revisión matemática y de fuentes; candidato sujeto a ratificación.** Marco: [alcance](../../../01_gestion_y_alcance/PROJECT_SCOPE.md), [F1.19](../../../03_diseno_metodologico_y_datos/F1_19_ITEM_SELECTION_PROTOCOL.md) y [revisión psicométrica](../../../02_bibliografia_y_estado_del_arte/investigaciones_post_tutor/PSYCHOMETRICS_POST_TUTOR_2026-11-23.md). Se estudian siete indicadores RAS por miembro, sin adoptar copia, anclajes o ventana aún no resueltos. No se estimó un SEM con participantes ni se cambió código científico.

## 1. Hallazgo y modelo mínimo

**Dos factores correlacionados de satisfacción individual son identificables bajo condiciones de medida explícitas. Un segundo orden libre medido solo por esos dos factores no lo es.** Tener catorce ítems ayuda a medir S_A/S_B, pero no aporta automáticamente un tercer indicador independiente al bloque de segundo orden.

La propuesta mínima defendible es comenzar con **M0**, dos factores correlacionados y medición simétrica por miembros administrativamente intercambiables. Si se ratifica que la covariación debe interpretarse como satisfacción compartida, **M1** añade una descomposición common-fate con ambas cargas de segundo orden fijadas a uno y residuos específicos A/B sin covarianza. Identifica un componente común en casos admisibles, pero es una **reparametrización de M0**, no una superioridad de ajuste ni prueba de un constructo verdadero.

Ledermann y Kenny requieren concebir una influencia compartida sobre ambos informes para justificar CFM; la igualdad de cargas no se justifica solo por convergencia. Se revisó focalmente su manuscrito del autor (planteamiento, identificación y discusión, pp.1–3 y7–8), no suplementos o ejecución. [Artículo2012](https://doi.org/10.1037/a0026624), [manuscrito](https://davidakenny.net/doc/cf.pdf). La recomendación matemática concreta del TFG se deriva a continuación; no se atribuye como decisión al tutor.

## 2. Estimando y diagrama

S_A y S_B representan satisfacciones propias sobre **la misma relación y referencia T1 acordada**. Q_shared representa solo la parte común propuesta; u_A/u_B son variaciones individuales específicas, que pueden ser sustantivas. No son automáticamente error de respuesta. Los errores epsilon pertenecen al nivel de ítem. No se incorporan confianza, compromiso, ruptura, duración o T0 para conseguir identificación o fabricar etiquetas.

```mermaid
flowchart TD
  Q["Q_shared: componente común propuesto"] -->|"1"| A["S_A: satisfacción individual"]
  Q -->|"1"| B["S_B: satisfacción individual"]
  UA["u_A: parte específica"] --> A
  UB["u_B: parte específica"] --> B
  A --> YA["RAS A1 … A7"]
  B --> YB["RAS B1 … B7"]
  EA["epsilon_Aj: error de ítem"] --> YA
  EB["epsilon_Bj: error de ítem"] --> YB
```

El diagrama es una hipótesis de medida, no un mecanismo causal demostrado. En M0 se omiten Q/u y se permite Cov(S_A,S_B). Se conservarán satisfacciones individuales, discrepancia y componente común; una Q común alta no implica ausencia de desacuerdo. El estimando se refiere a relaciones elegibles observadas bilateralmente, no a todas las parejas posibles ni a éxito futuro de desconocidos.

## 3. Ecuaciones e identificación

Para j=1,…,7, la representación continua ilustrativa es:

`y_Aj = nu_j + lambda_j S_A + epsilon_Aj`

`y_Bj = nu_j + lambda_j S_B + epsilon_Bj`.

Se orientan los ítems antes de interpretar el signo; la clave RAS exacta no se importa de otra traducción. M0 usa Var(S_A)=Var(S_B)=v, Cov(S_A,S_B)=c; cargas, interceptos y varianzas de error homólogas iguales. Una carga marcadora común se fija en1, no todas las cargas de ítems. Las primeras condiciones excluyen cross-loadings y correlaciones residuales no previstas.

M1 propone `S_A=Q+u_A`, `S_B=Q+u_B`, con Cov(Q,u_A)=Cov(Q,u_B)=Cov(u_A,u_B)=0. Entonces:

`Var(Q)=c; Var(u_A)=Var(S_A)−c; Var(u_B)=Var(S_B)−c`.

Bajo intercambio de miembros, ambas específicas son `v−c`. Se requiere `0≤c≤min(v_A,v_B)`. Una covarianza negativa o mayor que una varianza individual no admite esa interpretación positiva; no arreglarla truncando varianzas. En c=0, Q tiene varianza cero: es un límite no regular y no produce un target común informativo. Una varianza específica cero es otra frontera que exige revisión.

Con carga A fijada a1 y carga B libre g, el bloque tiene cuatro parámetros (`g, Var(Q), psi_A, psi_B`) para tres momentos de S_A/S_B. Por ejemplo, varianzas100/100 y covarianza64 se reproducen con (g=1,varQ=64,psiA=36,psiB=36) y con (g=.8,varQ=80,psiA=20,psiB=48.8). Más N o más ítems del primer orden no eligen entre ambas descomposiciones.

Fijar g=1 aporta la restricción adicional. Otra convención equivalente fija Var(Q)=1 y estima una carga común, con orientación positiva; **no imponer además Var(Q)=1 y ambas cargas1 si se quiere estimar la varianza común**. Esas fijaciones conjuntas añadirían una restricción sustantiva no necesaria.

Permitir `Cov(u_A,u_B)=kappa` da `c=Var(Q)+kappa`: ya no se separan dos fuentes de covariación. Incluso bajo simetría hay tres componentes (q,psi,kappa) para dos momentos (v,c). Cambiar `(q,psi,kappa)` a `(q+t,psi−t,kappa−t)` conserva las covarianzas. La igualdad de cargas no repara esa libertad. Fijar residuos conocidos por evidencia externa puede ayudar, pero no existe aquí tal evidencia para esta adaptación retrospectiva; añadir otro informante/constructo sería otro diseño, no un arreglo automático. [Reglas del autor sobre escala e indicadores](https://davidakenny.net/cm/identify_formal.htm).

## 4. A/B arbitrarios, restricciones y conteos continuos

A/B no son géneros ni roles clínicos. La intercambiabilidad se representa mediante igualdad poblacional de medias, cargas, interceptos/umbrales y varianzas homólogas; **no obliga a respuestas iguales dentro de cada pareja**. La asignación administrativa deberá ser ajena al resultado y auditable. No se selecciona una orientación porque ajuste mejor. No duplicar díadas para inflar N o grados de libertad.

La simetría de medición proporciona una escala comparable a S_A/S_B. Justifica tratar los dos lados de la misma manera, pero no demuestra que su covarianza provenga de una sola causa Q ni que Cov(u_A,u_B)=0. Si hay miembros distinguibles por una variable realmente justificada, sería otra especificación; no inventar una distinción desde el orden de las columnas.

**Solo covarianzas de14 variables continuas:105 momentos.** Las cargas marcadoras A/B se fijan en1; sin medias, umbrales o residuales adicionales:

| Modelo | Parámetros libres | Rango Jacobiano en caso genérico | df continuo condicional |
|---|---:|---:|---:|
| Dos factores, lados sin restricciones de igualdad | 12cargas+3momentos latentes+14errores=29 |29|76|
| M0 intercambiable |6cargas+2momentos latentes+7errores=15|15|90|
| M0 más7covarianzas residuales homólogas |22|22|83|
| Segundo orden libre con dos factores de primer orden |30|29|No interpretar: no identificado|
| M1 unitario sin simetría de primer orden |29|29|76|
| M1 intercambiable |15|15|90|
| M1 intercambiable y covarianza específica libre |16|15|No interpretar: no identificado|

Los df respecto de105 incluyen las restricciones de intercambio frente a un saturado general. En análisis indistinguibles, el saturado/nulo apropiado puede imponer también simetría; el software debe explicitar su referencia antes de interpretar ajuste/índices. Los conteos de la tabla **no son df ordinales**. Medias, umbrales y normalizaciones requieren su propia contabilidad de la sintaxis final. Un df nominal positivo tampoco identifica un modelo con Jacobiano deficiente.

Como sensibilidad predefinible, permitir un residual epsilon_Aj–epsilon_Bj para cada ítem homólogo puede representar dependencia de redacción/contenido específica del ítem. Esto no es lo mismo que liberar Cov(u_A,u_B). Mantener todas las correlaciones residuales entre todos los ítems libres impediría aislar la covariación común. No liberar residuos mirando modificaciones en el test. La documentación diádica del autor contempla errores homólogos y restricciones de miembros; no se ha usado su servidor para cargar datos. [DyadR](https://davidakenny.net/DyadR/DyadRweb.htm).

## 5. Ordinalidad, estimador, faltantes y dependencia

La RAS candidata usa categorías cuya copia exacta sigue pendiente. Para una especificación ordinal, `y_mj=k` cuando `tau_(j,k−1)<y*_mj≤tau_(j,k)` y `y*` sigue una ecuación de respuesta latente. Igualar umbrales homólogos es parte de la hipótesis de medida simétrica; no se añaden interceptos y localizaciones redundantes sin comprobar identificación.

Estudiar como candidato un estimador ordinal DWLS/WLSMV con normalización probit explícita; robustez, inferencia por componentes y tratamiento de faltantes deben verificarse en la implementación escogida. La documentación oficial de lavaan ejemplifica WLSMV para respuestas ordered y advierte que no ofrece FIML para ellas. Esta consulta ilustra una limitación real de software; **no añade R/lavaan al stack ni promete una funcionalidad equivalente en Python**. [Documentación oficial](https://lavaan.ugent.be/tutorial/cat.html).

No tratar siete respuestas ordinales como gaussianas solo para aprovechar el verificador. MLR/continuidad podría ser sensibilidad justificada según categorías/distribución, no una prueba ordinal ya ejecutada. La regla de omisiones de la copia y el protocolo deben decidir qué díadas son puntuables. No sustituir satisfacción ausente con T0, cero o respuesta de la pareja. Un modelo likelihood que gestione ítems ausentes necesita hipótesis y reglas aprobadas; no equivale por defecto al principio del proyecto de contar con ambas satisfacciones válidas.

Una fila será una díada con14indicadores. La covarianza S_A/S_B reconoce dependencia dentro de ella. Si se repiten personas en relaciones, hay dependencia adicional entre filas: mantener componentes para partición y para una inferencia/remuestreo apropiados. La separación person-disjoint no convierte por sí sola el ajuste SEM en iid ni garantiza suficientes unidades independientes.

## 6. Puntuación y coordenadas fuera de muestra

Un score de Q es una predicción de un factor bajo el modelo, no su valor verdadero observado. En el caso continuo gaussiano con parámetros fijos, `E[Q|y]=mu_Q+Cov(Q,y) Sigma_y^(-1)(y−mu_y)`. Para M1 simétrico, `Cov(Q,y)=q[lambda',lambda']`. La puntuación es invariante al intercambio A/B y viene con incertidumbre posterior. La discrepancia específica puede cancelarse en el componente común: no debe ocultarse al describir la relación.

El script verifica esa fórmula con parámetros ficticios fijados y dos vectores no usados para estimarlos. **No es una fórmula aplicada a ítems ordinales reales.** La puntuación ordinal requiere integrar/estimar el factor condicionado a categorías con parámetros ya calibrados, con comprobación numérica independiente.

Fijar media0 y varianza1 de Q por cada fold produciría coordenadas relativas diferentes. Para una alternativa ordinal a estudiar: mismo marcador/corte en todas las particiones, carga marcadora1, normalización de respuesta probit explícita, un umbral marcador fijado0 y media Q libre; las medias específicas u permanecen0. La idea fija origen/unidad en lugar de recentrar cada muestra. El ID del marcador/corte queda sin elegir hasta cotejar RAS, y debe verificarse la parametrización conjunta en software. No se afirma que cualquier combinación de estas fijaciones sea válida ni se proporcionan df ordinales sin esa verificación.

La calibración externa congelada pertinente es otra ruta. En cualquiera de ellas, especificar coordenadas, puntuación y comparabilidad antes de evaluar; un Q latente no es automáticamente0–100 ni probabilidad de éxito. No escalar por mínimo/máximo o z del test.

## 7. Calibración, validación y contingencias previas a datos

Seguir F1.19: en cada innertrain ajustar el modelo de medida completo (o usar calibración externa congelada), aplicar sin reestimar a innervalidation y mantener el mismo Q_ref para todos los candidatos X. Después reajustar en outertrain y puntuar outertest sin que T1 de test modifique parámetros, indicadores, umbrales o escala. T0 nunca construye Q. No elegir Q por el menor MAE de su propio predictor ni comparar contra un target distinto como si fuera el mismo resultado.

Comprobar convergencia/admisibilidad, rango/condicionamiento, umbrales ordenados, categorías con soporte, estabilidad de cargas/varianzas y simetría; evaluar residuales y validez de contenido/criterio disponible. M0 y M1 restringido tienen igual ajuste: no usar un mejor CFI como argumento de realidad común. Una calibración con cargas/umbrales fijados permite puntuación fuera de muestra, pero eso no valida adaptación retrospectiva o constructo.

Si la copia RAS no queda cerrada, faltan categorías, no hay suficientes componentes, aparece q≤0, Heywood, puntuación inestable, o falla el enlace entre folds, no producir etiquetas aparentemente definitivas. Conservar resultados individuales/referencia completa documentada, informar inviabilidad y elevar la alternativa al tutor. No añadir compromiso, duración o indicadores nuevos por iniciativa del análisis; no recortar RAS usando asociaciones con T0. Se mantiene la dirección de estudiar SEM sin afirmar que el candidato esté ratificado.

## 8. Qué está comprobado ahora

El [verificador aislado](../herramientas/verify_f1_18_identification.py) y su [evidencia](IDENTIFICATION_ENGINEERING_CHECK_2026-12-01.json) comprueban **7rangos locales y11checks**: contraejemplo libre, reparametrización M0/M1, falta de identificación con covarianza específica libre, intercambio A/B, admisibilidad y score gaussiano fijo fuera del ajuste. Son covarianzas/vectores ficticios y derivación propia, sin entrenamiento, participantes o imports del código legacy.

El rango genérico local no es prueba de identificación global ni validación empírica. F2/F3 y la especificación final aún deben aportar copia, ítems/ventana, datos autorizados, viabilidad y calibración/validación ordinal. El [JSON de revisión](DYADIC_SEM_IDENTIFICATION_REVIEW_2026-12-01.json) distingue estas evidencias y dependencias; ninguna tarea de recogida o decisión del tutor se cierra con la comprobación matemática.
