# Arquitectura SEM diádica H/M para Ωnyx y lavaan

**18-12-2026 · DEC-067.** [S15 y S16](../custodia_y_piloto_previos/PILOT_S15_S16_20261217.md). Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. Las propuestas temporales anteriores quedan como historial. [Reglas de elegibilidad](../../03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md).

Propuesta solicitada el 05-12-2026. Fuente: `MANUAL/Dataset/dataset_parejas_v0_3.csv`: 232 columnas distintas, cero observaciones. H=hombre, M=mujer, una fila por relación. Especificación metodológica y código de prototipo, sin validación psicológica ni target Q ratificado. Marco: [PROJECT_SCOPE](../../01_gestion_y_alcance/PROJECT_SCOPE.md), DEC-049/050. El script [sem_dyadic_hm.R](../../../scripts/sem_dyadic_hm.R) conserva nombres H/M. A/B solo serían alias documentados de roles; nunca se asignan por posición arbitraria.

La petición posterior prioriza AFC separado, APIM distinguible, errores homólogos correlacionados y DRSA selectiva. El [prototipo simétrico anterior](../../06_modelos_y_variable_objetivo/SEM_MODEL.md) se conserva como historial experimental. Esto no sustituye los baselines, visión, matching o Hopfield ni altera las diez fases/296 horas. No se descartan columnas del banco de recogida por excluirlas de una ecuación.

## 1. Clasificación psicométrica y uso

`{H,M}` significa ambas columnas. Las familias se desglosan columna por columna en el anexo generado al final; no quedan campos sin clasificar.

| Columnas/familia | Clase | Decisión y justificación |
| --- | --- | --- |
| `ras7_01…07_{H,M}` | Indicadores de latentes reflexivos T1 | Dos factores RAS7_H/M, siete indicadores cada uno; no un factor por ítem. Copia, orden, rango y referente temporal deben cerrarse antes de puntuar. |
| `ecr12_02,03,07,08,10,12_{H,M}` | Indicadores de latentes reflexivos T0 | ANX_H/M: seis indicadores por ansiedad, condicionados al orden español de 2023 documentado. |
| `ecr12_01,04,05,06,09,11_{H,M}` | Indicadores de latentes reflexivos T0 | AVO_H/M: seis indicadores por evitación, con 11 inverso en esa copia. No total de apego ni clases clínicas. |
| `tipi_01…10_{H,M}` | Ítems para compuestos observados | Cinco rasgos de dos ítems por miembro. No AFC reflexivo TIPI de cinco factores como modelo principal. Dos indicadores pueden identificarse con restricciones, pero no garantizan buena medida ni ajuste. |
| `big_five_{e,a,c,n,o}_{H,M}` | Compuestos observados | Usar medias según clave; N=neuroticismo, inverso de estabilidad emocional. No incluir simultáneamente ítems y puntuación determinista en la misma matriz. |
| `apego_ansiedad`, `apego_evitacion` `{H,M}` | Compuestos observados alternativos | Sensibilidad parsimoniosa al APIM latente, sin duplicar sus ítems como predictores. Ignorar el error de medida puede sesgar efectos. |
| `satisfaccion_ras_{H,M}` | Compuestos observados T1 alternativos | Solo controles descriptivos o APIM de puntuaciones separado. Nunca indicador adicional del factor junto con los siete ítems que lo calculan. |
| `edad,zona,estudios,situacion_laboral,sector_profesional_{H,M}` | Observados/contexto/control T0 | Edad continua; nominales con K−1 dummies. Educación ordinal requiere decidir contraste; no imponer distancias iguales por código entero. No introducir todos por defecto. |
| `modelo_relacion,deseo_hijos,actitud_matrimonio,ritmo_relacion_{H,M}` | Observados de proyecto T0 | No son síntomas intercambiables de un factor «proyecto vital». Nominales/ordinales según catálogo. Ajustes de preferencias son dirigidos, no similitud simétrica automática. |
| `contacto_deseado,encuentros_deseados,independencia_deseada,contacto_habitual,encuentros_disponibles_{H,M}` | Observados T0 | Mantener deseo, conducta previa y disponibilidad diferenciados. No confundir conducta durante la relación con T0. |
| `valor_{familia,independencia,aventura,crecimiento_personal,estabilidad,salud,situacion_economica,vida_social}_{H,M}` | Observados de un ítem por dominio | Ocho prioridades distintas, no una escala reflexiva de «valores». DRSA solo de dominios comparables, con hipótesis previa y escalas comunes. |
| `interes_{actividades_sociales,cine,cultura,deporte,gastronomia,lectura,musica,naturaleza,ocio_nocturno,tecnologia,viajes,videojuegos,mascotas}_{H,M}` | Observados; índices formativos opcionales | Afinidades heterogéneas; no exigir alfa alto. Un índice observado necesita dominio, pesos y manejo de faltantes fijados; no se adopta un factor formativo latente sin identificación externa. |
| `horario_vital,frecuencia_ocio_nocturno,necesidad_autonomia,estilo_conflicto_{H,M}` | Observados T0 | Ítem de autonomía no identifica por sí solo un factor libre. Conflicto/horario pueden ser categorías sin orden. No sumarlos como escala de hábitos. |
| `preferencia_edad_min,preferencia_edad_max,distancia_maxima_km,preferencia_hijos,preferencia_ocio_nocturno_pareja,preferencia_mascotas,preferencia_rutina_pareja,preferencia_valor_familia_pareja_{H,M}` | Observados T0 | Restricciones/intervalos/preferencias. No un factor latente de exigencia. Su ajuste con perfil de pareja es direccional y requiere perfil factual homólogo. |
| `distancia_t0_declarada_km` | Observado/contexto T0, pendiente reconciliación | Contiene JSON H/M: desplegar declaraciones en memoria y resolver discrepancias sin promediar por defecto. |
| `distancia_aproximada_km` | Observado diádico T0 condicionado | Solo predictor si su procedencia confirma distancia anterior al inicio. No usar simultáneamente dos codificaciones redundantes. |
| `coincide_modelo_relacion,coincide_deseo_hijos,coincide_actitud_matrimonio` | Índices observados diádicos | Igualdad categórica descriptiva/hipótesis específica, nunca reemplazo universal del APIM. Conservar efectos principales o modelo categórico suficiente. |
| `jaccard_intereses` | Índice observado formativo/algorítmico | Útil en comparadores/sensibilidad; no factor de compatibilidad. Linaje de 12 intereses excluye mascotas; unión vacía no equivale automáticamente a similitud perfecta. |
| `ajuste_{edad,distancia,hijos,ocio_nocturno,mascotas,rutina,valor_familia}_{h_m,m_h}`, `ajuste_estilo_conflicto` | Índices observados derivados | Preferencia→perfil, reglas todavía abiertas. No sumarlos ni incluirlos todos con sus fuentes como si fueran medidas independientes. Mascotas/rutina tienen perfil homólogo insuficiente. |
| `dif_abs_big_five_{o,c,e,a,n}`, `dif_abs_apego_{ansiedad,evitacion}`, `dif_abs_valor_{familia,independencia,aventura,crecimiento_personal,estabilidad,salud,situacion_economica,vida_social}` | Derivados excluidos del SEM propuesto | Se conservan por trazabilidad; no entran como X en APIM/DRSA ni como indicadores de compatibilidad. Sustituir su uso analítico por niveles actor/pareja y polinomios selectivos. |
| `duracion_observada_dias,ruptura_observada` | Resultados T1 secundarios | No controles de ajuste automáticos ni predictores T0. Ruptura y satisfacción son estimandos distintos; supervivencia necesita origen temporal y censura. |
| `q_sem,q_status` | Target derivado/control de estado | No indicadores ni causas de RAS. APIM no genera por sí mismo un Q único. Calibrador T1 independiente de X y dentro de train antes de evaluar ML. |
| `relationship_id,person_id_H,person_id_M` | Control/agrupación | Claves, episodios, dependencias y partición person-disjoint. Nunca predictores numéricos. |
| `ras_valid_{H,M},scoring_version_{H,M}` | Control | Calidad/receta; no medidas de satisfacción. No convertir inválidos en satisfacción cero. |
| `consentimiento,respuesta_propia,participacion_espana,response_id,form_version,consent_version,tipi_version,ecr12_version,ras7_version,fecha_respuesta,estado_declarado,estado_valido,inicio_declarado_precision,fin_declarado_precision` | Control/agrupación | JSON de declaraciones H/M en cada columna; inclusión bilateral y trazabilidad. Estado vigente/finalizada se estudia con medida multigrupo, no como causa T0. |
| `inicio_precision,fin_precision,feature_version` | Control | Precisión y versión, sin contenido psicométrico. Precisión de fecha no es fecha ni permite calcular duración. |

### Indicador único y formativos

La opción principal de TIPI es rectángulo observado. Una sensibilidad de indicador único exige fijar carga=1 y error a `(1−rho)*var(compuesto)` con fiabilidad pertinente y externa o estimada sin fuga; no estimar varianza del factor y error libre desde un único indicador. Fijar error=0 equivale a suponer medida perfecta. En dos ítems TIPI el alfa bajo no invalida automáticamente el rasgo; tampoco permite inventar rho=.80. Si solo se dispone de una fiabilidad incierta, presentar sensibilidad, no «corrección» exacta.

Valores/intereses/hábitos pueden formar un índice definido por el investigador, pero el esquema no acredita un constructo formativo identificado. Conservar componentes observados es la opción por defecto. Un factor latente formativo requiere restricciones/efectos externos suficientes y una definición teórica diferente del AFC reflexivo.

## 2. Dos pasos estrictos

### Paso 1: modelo de medida

1. AFC RAS diádico: 14 indicadores y dos factores correlacionados. Siete covarianzas residuales homólogas.
2. AFC ECR diádico: 24 indicadores y cuatro factores correlacionados. Doce covarianzas residuales homólogas.
3. AFC conjunto: 38 indicadores y seis factores; 15 covarianzas interfactoriales libres y 19 covarianzas residuales homólogas. Cross-loadings y correlaciones residuales no homólogas fijadas a cero salvo teoría previa explícita.
4. Invarianza entre roles: estructura configural; para continuas, cargas, después interceptos, después errores si procede. Para ordinales, usar identificación Wu–Estabrook: umbrales, umbrales+cargas, y después interceptos subyacentes/errores según identificación. No copiar sin más la secuencia de interceptos continuos al probit ordinal. Revisar categorías vacías antes de imponer igualdad.
5. Si la invarianza completa falla, investigar contenido/método y justificar una solución parcial con anclajes suficientes. No liberar parámetros solo para conseguir un CFI deseado. Comparar pendientes requiere unidades factoriales comparables; comparar medias requiere además origen comparable. No se necesita invarianza estricta total para cualquier comparación de pendientes.

H/M están en la MISMA fila: no usar `group="rol"` como si fueran muestras independientes. El generador `semTools::measEq.syntax(longFacNames=...)` se reutiliza para igualdades dentro de la fila; H/M no se interpretan como tiempos. El código mantiene covarianzas homólogas. Comprobar la sintaxis generada y sus anclajes.

La medición se selecciona y documenta antes de probar las regresiones. En el SEM final se reestiman conjuntamente sus parámetros respetando la especificación aceptada; «dos pasos» no significa sustituir los factores por scores sin error o fijar todas las cargas a sus estimaciones puntuales. Las etiquetas ML nunca se calculan desde el SEM condicionado a T0.

### Paso 2: APIM estructural

Para cada predictor comparable X:

\[S_H=\alpha_H+a_HX_H+p_HX_M+\gamma_H'C+\zeta_H\]
\[S_M=\alpha_M+a_MX_M+p_MX_H+\gamma_M'C+\zeta_M\]

`a` es actor, `p` pareja. Núcleo: ansiedad y evitación latentes T0 → RAS T1, ocho pendientes libres. Las cuatro dimensiones de apego covarían libremente y `RAS7_H ~~ RAS7_M` es covarianza de perturbaciones, no covarianza total de resultados. No añadir flechas recíprocas RAS_H→RAS_M y RAS_M→RAS_H sin identificación instrumental/temporal adicional. Interpretación asociativa, no causal, dado T0 recordado y captación retrospectiva.

Contrastar por separado `aAH=aAM`, `pAH=pAM`, `aVH=aVM`, `pVH=pVM` y prueba conjunta. Comparar coeficientes no estandarizados en una escala común; estandarizaciones distintas pueden producir diferencias aunque las pendientes sean iguales. Significativo en H y no significativo en M NO demuestra una diferencia H−M.

Ampliaciones: un rasgo TIPI o un dominio T0 cada vez y después un conjunto pequeño preespecificado según potencia. Para cada nuevo X_H/M: cuatro rutas, covarianza H/M y covarianzas pertinentes con todos los demás predictores. Si son exógenos observados con `fixed.x=TRUE`, se condiciona en su distribución; al mezclarlos con factores aleatorios no imponer independencia por omisión. Dummies de nominales, comprobar VIF/rango. No hay un supuesto modelo único razonable que incluya simultáneamente las 232 columnas.

El APIM básico con 8 rutas libres reemplaza las 8 covarianzas entre 4 factores T0 y 2 T1 del AFC conjunto. Con igual medida, es una reparametrización de esa covarianza latente; no se espera una mejora de ajuste y el buen ajuste no valida las hipótesis. Las restricciones sobre rutas sí son contrastables. Un APIM puramente observado de dos X y dos Y puede ser saturado.

## 3. Prototipado modular en Ωnyx

| Archivo/submodelo | Nodos | Flechas dirigidas | Bidireccionales y restricciones |
| --- | --- | --- | --- |
| 01_RAS | 2 óvalos RAS7_H/M; 14 rectángulos RAS | Cada factor→sus 7 ítems; una carga marcadora=1 por factor o varianza=1, no ambos por defecto | RAS_H↔RAS_M; 7 errores homólogos H_i↔M_i; bucles de varianza de errores. |
| 02_ECR_ansiedad | 2 óvalos ANX_H/M; 12 rectángulos | Factor→sus seis ítems 2,3,7,8,10,12 | ANX_H↔ANX_M; seis errores homólogos. |
| 03_ECR_evitacion | 2 óvalos AVO_H/M; 12 rectángulos | Factor→sus seis ítems 1,4,5,6,9,11 orientado | AVO_H↔AVO_M; seis errores homólogos. |
| 04_ECR_completo | Unir 02+03, sin duplicar nodos | Mismas cargas | Las seis covarianzas entre cuatro factores; 12 errores homólogos. Valida distinción ansiedad/evitación. |
| 05_medida_conjunta | 6 óvalos; 38 rectángulos | Solo cargas | 15 covarianzas factoriales, 19 de errores; todavía ninguna regresión T0→T1. |
| 06_APIM_apego | Vista estructural de 6 óvalos; anexar medida aceptada al estimar | 8 rutas actor/pareja, etiquetas distintas por rol | Seis covarianzas de predictores; ζ_H↔ζ_M. Quitar covarianzas residuales RAS↔predictores sustituidas por regresiones. |
| 07_APIM_TIPI | 2 óvalos RAS, 2 rectángulos del rasgo seleccionado; medida RAS anexada | X_H→RAS_H actor y →RAS_M pareja; X_M simétrico con parámetros libres | X_H↔X_M; ζ_H↔ζ_M; extensión ajustada incluye covarianzas con apego. Repetir por rasgo, no cinco AFC TIPI. |
| 08_APIM_contexto/proyecto | Rectángulos observados elegidos; dos óvalos RAS | Cada covariable de control justificada→ambos resultados, sin igualdad automática | Covarianzas de X pertinentes; no óvalo «compatibilidad» definido por intereses/proyectos. |
| 09_DRSA_dominio | 5 rectángulos xH,xM,xH²,xHxM,xM²; dos óvalos RAS | Los cinco→cada RAS (10 rutas); medida RAS anexada | ζ_H↔ζ_M; exógenas tratadas condicionalmente o sus covarianzas libres; no flechas lineales que pretendan calcular cuadrados. |

Los diagramas estructurales compactos son vistas de navegación: estimar seis óvalos sin indicadores ni datos latentes observados no identifica el modelo. Mantener subdiagramas de medida anexos o un archivo integrado. En notación RAM de Ωnyx el arco entre indicadores endógenos representa covarianza residual; también puede mostrarse entre errores explícitos si la interfaz los representa así. Incluir triángulo constante para interceptos/medias y conservar convención de identificación. En la copia restringida se repiten etiquetas para igualar parámetros; la base siempre conserva etiquetas distintas.

Ωnyx sirve de prototipo visual. La estimación ordinal robusta y las pruebas documentadas se realizan en R. Exportar a lavaan es un punto de partida: auditar restricciones, umbrales, tratamiento de faltantes y parametrización; no dar por hecho que la salida reproduce WLSMV. Los polinomios observados se precalculan en R y se importan como rectángulos. La notación XRAM no implica que cualquier interacción latente sea estimable con el mismo procedimiento ordinal.

## 4. Inversión, compuestos y centrado

El script usa copias orientadas en memoria; no sobrescribe CSV ni ítems originales. Bloquea el cálculo hasta confirmar copias/rangos y filtros de inclusión. No rellena ausentes con cero ni usa `na.rm=TRUE` para crear medias de uno o dos ítems disponibles por accidente.

| Escala | Clave condicionada a la copia |
| --- | --- |
| TIPI 1–7 | Invertir 2,4,6,8,10 mediante 8−x. E=(1+6R)/2; A=(2R+7)/2; C=(3+8R)/2; O=(5+10R)/2; estabilidad=(4R+9)/2; N=8−estabilidad. |
| Spanish ECR-12 orden2023 1–7 | Invertir solo 11 mediante 8−x; ansiedad media(2,3,7,8,10,12), evitación media(1,4,5,6,9,11R). NO aplicar al ECR-S, ECR-RS, ECR-S12 de otro autor u otro orden. |
| RAS-7 | 4 y 7 inversos SI el orden confirmado coincide. Fórmula general L+U−x: 6−x en1–5, 8−x en1–7. El nombre `ras7` no confirma rango. Los slots actuales no autorizan puntuación definitiva. |

Los compuestos recalculados deben cotejarse con los preexistentes y `scoring_version`; no apilar ambos en la ecuación. Para DRSA usar la MISMA unidad y el mismo centro global en H/M: `c=mean(c(X_H,X_M))`, `xH=X_H−c`, `xM=X_M−c`. No estandarizar por rol: desplazaría la línea de igualdad sustantiva. Con faltantes, definir ponderación; aquí la media global usa observaciones disponibles, cuya composición se debe reportar. En predicción se obtiene c solo de train, y se reutiliza en test.

## 5. Sintaxis y estimadores

El script entrega `cfa_syntax`, `apim_syntax`, `drsa_syntax` y funciones de ajuste. `cat(cfa_syntax)` imprime el AFC completo. `apim_syntax` es el modelo base libre; `fit_apim()` transfiere las restricciones del modelo de medida aceptado sin congelar sus valores puntuales. Se conserva la comparabilidad entre roles que proporcionen las restricciones aceptadas. Con identificación por varianza unitaria, distinguir varianza marginal en AFC de varianza de perturbación en SEM: los valores absolutos de cargas/scores entre ambos ajustes pueden cambiar de unidad. Para una unidad numérica idéntica entre pasos, usar marcadores/anclajes explícitos compatibles con la identificación ordinal; no comparar scores de calibraciones diferentes sin enlace.

```r
source("scripts/sem_dyadic_hm.R")
cat(cfa_syntax)
cat(apim_syntax)
# Ejemplo base (solo tras verificar instrumentos/protocolo y disponer de d):
fCFA <- lavaan::cfa(cfa_syntax, data=d, ordered=ordered_items,
                   estimator="WLSMV", parameterization="theta",
                   missing="pairwise", meanstructure=TRUE)
# Paso estructural tras aceptar y transferir medida/invarianza:
fSEM <- fit_apim(d, accepted_measurement_syntax=sL, estimator="WLSMV")
lavaan::lavTestWald(fSEM, constraints=role_constraints)
```

WLSMV principal cuando se conservan ítems ordinales: `ordered=...`, parametrización theta y umbrales. Faltantes `pairwise` es una opción de ingeniería a evaluar, no FIML ni solución automática a MAR/MNAR. Revisar frecuencias, tablas bivariadas escasas, n por par y matrices policóricas. Imputación apropiada puede ser preferible si se establece un protocolo que preserve díadas, escalas y estructura.

MLR de sensibilidad si se justifica tratar los ítems como aproximadamente continuos o si el APIM usa compuestos continuos. En ese caso omitir `ordered` y usar `missing="fiml"`. MLR no convierte variables ordinales en continuas válidas por decreto; siete categorías no bastan sin examinar distribución. Nominales exógenas se codifican con dummies, no como `ordered` endógenas. En predictores observados con faltantes, revisar `fixed.x`: FIML de resultados no recupera automáticamente las X que se eliminan por defecto.

Comparaciones anidadas con `lavTestLRT()` y corrección adecuada al estimador, misma muestra, variables/codificaciones y medida; nunca restar manualmente χ² robustos. Para igualdad de rutas, Wald conjunto y específicos. No comparar AIC/BIC WLSMV con los de MLR; AIC/BIC ML requieren misma muestra y variables, así que los módulos de diferentes indicadores no se ordenan así. Reportar ajuste robusto disponible, χ²/df, CFI/TLI, RMSEA con IC, SRMR, cargas, errores/varianzas, covarianzas residuales, incertidumbre y casos no convergidos; no decidir con un único corte rígido.

## 6. DRSA: extensión selectiva

Ejemplo propuesto: importancia de familia, independencia o vida social con la misma redacción y métrica H/M. Conviene empezar por un dominio con hipótesis previa; no ejecutar ocho superficies y escoger la más favorable. Deseo de hijos nominal y modelo de relación requieren contrastes categóricos; no elevar códigos de categoría al cuadrado. Preferencia→perfil no equivale a semejanza entre preferencias.

Para cada resultado se estima `b1*xActor + b2*xPareja + b3*xActor² + b4*xActor*xPareja + b5*xPareja²`, conservando todos los términos de menor orden. El script expresa M con xM como actor para que b1M sea actor. `a1=b1+b2` y `a2=b3+b4+b5` describen pendiente/curvatura en congruencia x=y; `a3=b1−b2` y `a4=b3−b4+b5` en incongruencia x=−y.

Una interacción significativa, un `a4<0`, o que `a3` no resulte significativo NO prueban por sí solos que la semejanza beneficie. Examinar posición/orientación de cresta, curvaturas, desplazamiento, IC y región observada. Para una cresta estacionaria transversal sobre x=y: `b1=b2` y `b3=b5`; con curvatura transversal negativa se puede estudiar la hipótesis, permitiendo tendencias de nivel en la línea de congruencia. El modelo estricto plano de diferencia cuadrática añade restricciones más fuertes y no se asume por defecto. La no significación no acredita equivalencia a cero: usar márgenes/pruebas de equivalencia si la conclusión la necesita.

Los valores de un solo ítem dan DRSA observada con error no corregido. Una DRSA latente de apego/personalidad exigiría un procedimiento de productos/interacciones y potencia adicional; no es una sustitución automática por cuadrados de scores factoriales. Apego admite primero APIM de niveles: no hay justificación automática para que dos personas igualmente ansiosas tengan mejor resultado.

## 7. Auditoría crítica del esquema

1. **N efectivo desconocido.** Cero filas; 250–400 relaciones es objetivo previsto, no muestra disponible. La unidad son díadas y, con personas repetidas, componentes conectados. AFC completo continuo libre: 32 cargas+38 errores+6 varianzas+15 covarianzas+19 errores homólogos=110 parámetros de covarianza, más38 interceptos=148. Ordinal libre con24 ítems1–7 y14 RAS1–5:200 umbrales+32 cargas+6 varianzas+15 covarianzas+19 errores homólogos=272; RAS1–7 elevaría a300. Son conteos nominales de la parametrización base, no una prueba de potencia. Simular convergencia, sesgo, cobertura y potencia de diferencias de rutas con N/escasez/faltantes/correlaciones plausibles antes del modelo extenso.
2. **Identificación.** Marcador o varianza unitaria; no fijar ambos indebidamente. Cada factor RAS/ECR tiene≥6 indicadores propuestos, pero esto no garantiza un buen factor. Un segundo orden Q sobre solo dos RAS no queda libremente identificado por añadir un óvalo; requiere restricciones sustantivas y no se añade aquí. Formativos e indicador único también necesitan restricciones.
3. **Redundancia determinista.** Ítems+sus medias, estabilidad+neuroticismo, múltiples copias de distancia, min/max y amplitud, diferencias+componentes y fuentes+ajustes pueden crear singularidad/colinealidad y dificultar interpretación. Centrar no elimina la colinealidad entre predictores ni asegura rango pleno de polinomios; inspeccionar soporte y VIF/condición.
4. **ECR/RAS por versión.** La clave ECR-12 documentada es concreta, con evidencia chilena; no demuestra validez en adultos españoles, adaptación retrospectiva o nueva ventana. RAS mantiene discrepancia1–5/1–7. No adoptar una copia externa por disponibilidad de su clave ni invertir dos veces.
5. **T0 retrospectivo.** Deseos, hábitos, apego y personalidad deben referirse al periodo anterior al inicio. Satisfacción actual puede colorear el recuerdo. Separación de columnas T0/T1 no crea diseño prospectivo ni identificación causal.
6. **Vigentes/finalizadas.** *(Nota vigente `DEC-039`/`DEC-067`: se retiró la ventana de 30 días del corte del 05-12; T1 cubre ahora la relación completa desde el inicio hasta la respuesta o la ruptura, con duración mínima de tres meses y ruptura ≤ 12 meses en finalizadas.)* T1 termina hoy o en ruptura, con distinto recuerdo/selección y posible no equivalencia de medida. `estado_declarado` es bilateral, puede discrepar y no es causa previa al resultado. Analizar invarianza por estado diádico reconciliado y sensibilidades; no «solucionar» todo incluyendo ruptura como control. Duración es exposición posterior/selección y puede introducir sesgo al condicionarla. Supervivientes están censurados en duración.
7. **Autorrespuesta bilateral y repetición.** Consentimientos/respuestas individuales están en objetos JSON; lavaan no puede tratarlos como columnas numéricas sin normalizar. Participación de ambos exmiembros puede seleccionar rupturas más cooperativas. Personas repetidas en diferentes relaciones invalidan independencia de filas: grafo de personas, splits por componentes y adaptación inferencial. El script base detiene esos casos, no elimina relaciones silenciosamente.
8. **Perfiles/reglas ausentes.** Preferencia de mascotas/rutina no aporta convivencia factual de la pareja; ocio y familia requieren regla; Jaccard excluye mascotas y hay incidencia de linaje mascotas/videojuegos. `inicio_precision/fin_precision` no son fechas; no permiten duración/antigüedad de ruptura/edad actual. Implementar filtros necesita datos privados adicionales/protocolo, sin añadirlos al predictor por inferencia.
9. **Controles sociodemográficos.** Sectores/zonas con muchas categorías consumen parámetros y pueden identificar personas. No incluir IDs, consentimiento o versiones como X. No ajustar todo por «disponibilidad» de columna; justificar conjunto según estimando, temporalidad y confusión, sin condicionar mediadores/colisionadores posteriores.
10. **Transportabilidad/ML.** Muestra H/M no representa otras composiciones. Selección de escalas/ítems/modelos y centros dentro de train; splits person-disjoint y calibración T1 independiente de predictores. Evaluar ranking entre desconocidos es otro problema, no validado por APIM asociativo de parejas seleccionadas. Mantener baselines y no reportar conclusiones humanas desde sintéticos.

## 8. Fuentes verificadas y límites

- [TIPI, instrucciones del autor](https://gosling.psy.utexas.edu/scales-weve-developed/ten-item-personality-measure-tipi/): clave, dirección de estabilidad y diseño breve. No se copia el cuestionario.
- [Guzmán-González et al.2023](https://teps.cl/index.php/teps/article/download/592/404/2910): ECR-12 español, tabla1/medias y población chilena. [Selección2020](https://doi.org/10.1186/s41155-020-00145-w). Orden y clave contrastados con la documentación local previa; no licencian otra adaptación.
- [González-Rivera2020](https://revistas.upb.edu.co/index.php/informespsicologicos/article/download/132/47): ejemplo primario RAS1–5 e inversión4/7 en mujeres puertorriqueñas. NO es la copia española finalmente adoptada.
- [lavaan, ordinales](https://lavaan.ugent.be/tutorial/cat.html), [estimadores/faltantes](https://lavaan.ugent.be/tutorial/est.html): WLSMV, MLR y limitación de FIML ordinal.
- [semTools, measEq.syntax](https://simsem.r-universe.dev/semTools/doc/manual.html#measEq.syntax): identificación Wu–Estabrook, longFacNames y restricciones ordinales dentro de fila.
- [Schönbrodt, Humberg y Nestler2018](https://doi.org/10.1002/per.2169), [manuscrito institucional](https://epub.ub.uni-muenchen.de/60773/): DRSA y condiciones de similitud; no extrapolar desde a4 aislado.
- [Ωnyx, taller del autor](https://brandmaier.github.io/lip2026-onyx-workshop/basics.html), [exportación](https://brandmaier.github.io/lip2026-onyx-workshop/export.html): RAM, nodos, flechas, medias y exportación. La estimación robusta aquí se especifica en R.

## 9. Verificación técnica de esta entrega

Ver [VERIFICATION.txt](estudio_sem_q/VERIFICATION_SEM_HM.txt) para evidencia de ejecución y límites. R4.6.2/lavaan0.7-4/semTools0.5-10: AFC continuoMLR y ordinalWLSMV convergentes/admisibles; cuatro especificaciones ordinales de invarianza convergentes conDWLS sinSE/test en el ensayo; APIM conWLSMV y Wald robusto ejecutados; DRSA ordinalWLSMV, scoring/rangos/bloqueo de copias y centro común comprobados. Ensayo de250 díadas ficticias; tres categorías ordinales solo para acelerar comprobación técnica, sin redefinir escalas reales. No se ha ejecutado un contrasteLRT de la secuencia completa, un estudio de recuperación/potencia ni una validación con personas.

La tabla de columnas cubre232/232 encabezados, sin omisiones/duplicados. SHA-256 del CSV original intacto: `bf7b2cb8c4b043e36ab8c518fac55bfd104cb3d5c7fba557fd1a11690b6ea0ca`. Scripts no realizan recogida ni publican datos; las dependencias de comprobación se aíslan en `tmp/R-sem-library`. Para uso normal instalar `lavaan`, `semTools` y `jsonlite` en la biblioteca deR elegida; el script principal no instala dependencias ni modifica `.libPaths()`.

## Anexo: clasificación exhaustiva de columnas

La tabla siguiente se genera desde los 232 encabezados exactos y el diccionario existente. La categoría se refiere al uso en esta arquitectura, no a una nueva escala validada.

<!-- COLUMN_CLASSIFICATION_START -->

| Columna exacta | Clase | Bloque/factor | Justificación |
| --- | --- | --- | --- |
| `relationship_id` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `person_id_H` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `person_id_M` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `edad_H` | Observado/control contextual T0 | Contexto | Continuas/dummies/contrastes según catálogo y estimando. |
| `zona_H` | Observado/control contextual T0 | Contexto | Continuas/dummies/contrastes según catálogo y estimando. |
| `estudios_H` | Observado/control contextual T0 | Contexto | Continuas/dummies/contrastes según catálogo y estimando. |
| `situacion_laboral_H` | Observado/control contextual T0 | Contexto | Continuas/dummies/contrastes según catálogo y estimando. |
| `sector_profesional_H` | Observado/control contextual T0 | Contexto | Continuas/dummies/contrastes según catálogo y estimando. |
| `modelo_relacion_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `deseo_hijos_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `actitud_matrimonio_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `ritmo_relacion_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `contacto_deseado_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `encuentros_deseados_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `independencia_deseada_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `contacto_habitual_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `encuentros_disponibles_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `valor_familia_H` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_independencia_H` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_aventura_H` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_crecimiento_personal_H` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_estabilidad_H` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_salud_H` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_situacion_economica_H` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_vida_social_H` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `interes_actividades_sociales_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_cine_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_cultura_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_deporte_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_gastronomia_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_lectura_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_musica_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_naturaleza_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_ocio_nocturno_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_tecnologia_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_viajes_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_videojuegos_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_mascotas_H` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `horario_vital_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `frecuencia_ocio_nocturno_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `necesidad_autonomia_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `estilo_conflicto_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_edad_min_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_edad_max_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `distancia_maxima_km_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_hijos_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_ocio_nocturno_pareja_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_mascotas_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_rutina_pareja_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_valor_familia_pareja_H` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `tipi_01_H` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_02_H` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_03_H` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_04_H` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_05_H` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_06_H` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_07_H` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_08_H` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_09_H` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_10_H` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `ecr12_01_H` | Indicador reflexivo T0 | AVO_H | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_02_H` | Indicador reflexivo T0 | ANX_H | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_03_H` | Indicador reflexivo T0 | ANX_H | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_04_H` | Indicador reflexivo T0 | AVO_H | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_05_H` | Indicador reflexivo T0 | AVO_H | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_06_H` | Indicador reflexivo T0 | AVO_H | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_07_H` | Indicador reflexivo T0 | ANX_H | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_08_H` | Indicador reflexivo T0 | ANX_H | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_09_H` | Indicador reflexivo T0 | AVO_H | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_10_H` | Indicador reflexivo T0 | ANX_H | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_11_H` | Indicador reflexivo T0 | AVO_H | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_12_H` | Indicador reflexivo T0 | ANX_H | Orden2023 condicionado a copia; 11 inverso. |
| `big_five_e_H` | Compuesto observado T0 | TIPI | N es neuroticismo; evitar duplicar ítems/compuesto. |
| `big_five_a_H` | Compuesto observado T0 | TIPI | N es neuroticismo; evitar duplicar ítems/compuesto. |
| `big_five_c_H` | Compuesto observado T0 | TIPI | N es neuroticismo; evitar duplicar ítems/compuesto. |
| `big_five_n_H` | Compuesto observado T0 | TIPI | N es neuroticismo; evitar duplicar ítems/compuesto. |
| `big_five_o_H` | Compuesto observado T0 | TIPI | N es neuroticismo; evitar duplicar ítems/compuesto. |
| `apego_ansiedad_H` | Compuesto observado T0 alternativo | ECR | Solo sensibilidad al modelo latente, sin duplicar indicadores. |
| `apego_evitacion_H` | Compuesto observado T0 alternativo | ECR | Solo sensibilidad al modelo latente, sin duplicar indicadores. |
| `edad_M` | Observado/control contextual T0 | Contexto | Continuas/dummies/contrastes según catálogo y estimando. |
| `zona_M` | Observado/control contextual T0 | Contexto | Continuas/dummies/contrastes según catálogo y estimando. |
| `estudios_M` | Observado/control contextual T0 | Contexto | Continuas/dummies/contrastes según catálogo y estimando. |
| `situacion_laboral_M` | Observado/control contextual T0 | Contexto | Continuas/dummies/contrastes según catálogo y estimando. |
| `sector_profesional_M` | Observado/control contextual T0 | Contexto | Continuas/dummies/contrastes según catálogo y estimando. |
| `modelo_relacion_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `deseo_hijos_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `actitud_matrimonio_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `ritmo_relacion_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `contacto_deseado_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `encuentros_deseados_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `independencia_deseada_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `contacto_habitual_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `encuentros_disponibles_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `valor_familia_M` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_independencia_M` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_aventura_M` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_crecimiento_personal_M` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_estabilidad_M` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_salud_M` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_situacion_economica_M` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `valor_vida_social_M` | Observado de un ítem | Valores T0 | Dominio distinto; DRSA selectiva, sin factor libre de un indicador. |
| `interes_actividades_sociales_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_cine_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_cultura_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_deporte_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_gastronomia_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_lectura_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_musica_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_naturaleza_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_ocio_nocturno_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_tecnologia_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_viajes_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_videojuegos_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `interes_mascotas_M` | Observado; índice formativo opcional | Intereses T0 | Intereses heterogéneos; no AFC reflexivo común. |
| `horario_vital_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `frecuencia_ocio_nocturno_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `necesidad_autonomia_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `estilo_conflicto_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_edad_min_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_edad_max_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `distancia_maxima_km_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_hijos_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_ocio_nocturno_pareja_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_mascotas_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_rutina_pareja_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `preferencia_valor_familia_pareja_M` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `tipi_01_M` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_02_M` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_03_M` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_04_M` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_05_M` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_06_M` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_07_M` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_08_M` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_09_M` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `tipi_10_M` | Ítem para compuesto observado | TIPI | No AFC de cinco factores de dos ítems como modelo principal. |
| `ecr12_01_M` | Indicador reflexivo T0 | AVO_M | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_02_M` | Indicador reflexivo T0 | ANX_M | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_03_M` | Indicador reflexivo T0 | ANX_M | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_04_M` | Indicador reflexivo T0 | AVO_M | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_05_M` | Indicador reflexivo T0 | AVO_M | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_06_M` | Indicador reflexivo T0 | AVO_M | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_07_M` | Indicador reflexivo T0 | ANX_M | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_08_M` | Indicador reflexivo T0 | ANX_M | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_09_M` | Indicador reflexivo T0 | AVO_M | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_10_M` | Indicador reflexivo T0 | ANX_M | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_11_M` | Indicador reflexivo T0 | AVO_M | Orden2023 condicionado a copia; 11 inverso. |
| `ecr12_12_M` | Indicador reflexivo T0 | ANX_M | Orden2023 condicionado a copia; 11 inverso. |
| `big_five_e_M` | Compuesto observado T0 | TIPI | N es neuroticismo; evitar duplicar ítems/compuesto. |
| `big_five_a_M` | Compuesto observado T0 | TIPI | N es neuroticismo; evitar duplicar ítems/compuesto. |
| `big_five_c_M` | Compuesto observado T0 | TIPI | N es neuroticismo; evitar duplicar ítems/compuesto. |
| `big_five_n_M` | Compuesto observado T0 | TIPI | N es neuroticismo; evitar duplicar ítems/compuesto. |
| `big_five_o_M` | Compuesto observado T0 | TIPI | N es neuroticismo; evitar duplicar ítems/compuesto. |
| `apego_ansiedad_M` | Compuesto observado T0 alternativo | ECR | Solo sensibilidad al modelo latente, sin duplicar indicadores. |
| `apego_evitacion_M` | Compuesto observado T0 alternativo | ECR | Solo sensibilidad al modelo latente, sin duplicar indicadores. |
| `ras7_01_H` | Indicador reflexivo T1 | RAS7_H | Siete ítems; copia/rango/clave pendientes. |
| `ras7_02_H` | Indicador reflexivo T1 | RAS7_H | Siete ítems; copia/rango/clave pendientes. |
| `ras7_03_H` | Indicador reflexivo T1 | RAS7_H | Siete ítems; copia/rango/clave pendientes. |
| `ras7_04_H` | Indicador reflexivo T1 | RAS7_H | Siete ítems; copia/rango/clave pendientes. |
| `ras7_05_H` | Indicador reflexivo T1 | RAS7_H | Siete ítems; copia/rango/clave pendientes. |
| `ras7_06_H` | Indicador reflexivo T1 | RAS7_H | Siete ítems; copia/rango/clave pendientes. |
| `ras7_07_H` | Indicador reflexivo T1 | RAS7_H | Siete ítems; copia/rango/clave pendientes. |
| `satisfaccion_ras_H` | Compuesto observado T1 alternativo | RAS | No predictor T0 ni octavo indicador. |
| `ras_valid_H` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `scoring_version_H` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `ras7_01_M` | Indicador reflexivo T1 | RAS7_M | Siete ítems; copia/rango/clave pendientes. |
| `ras7_02_M` | Indicador reflexivo T1 | RAS7_M | Siete ítems; copia/rango/clave pendientes. |
| `ras7_03_M` | Indicador reflexivo T1 | RAS7_M | Siete ítems; copia/rango/clave pendientes. |
| `ras7_04_M` | Indicador reflexivo T1 | RAS7_M | Siete ítems; copia/rango/clave pendientes. |
| `ras7_05_M` | Indicador reflexivo T1 | RAS7_M | Siete ítems; copia/rango/clave pendientes. |
| `ras7_06_M` | Indicador reflexivo T1 | RAS7_M | Siete ítems; copia/rango/clave pendientes. |
| `ras7_07_M` | Indicador reflexivo T1 | RAS7_M | Siete ítems; copia/rango/clave pendientes. |
| `satisfaccion_ras_M` | Compuesto observado T1 alternativo | RAS | No predictor T0 ni octavo indicador. |
| `ras_valid_M` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `scoring_version_M` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `consentimiento` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `respuesta_propia` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `participacion_espana` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `response_id` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `form_version` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `consent_version` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `tipi_version` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `ecr12_version` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `ras7_version` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `fecha_respuesta` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `estado_declarado` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `estado_valido` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `inicio_declarado_precision` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `fin_declarado_precision` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `distancia_t0_declarada_km` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `inicio_precision` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `fin_precision` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `distancia_aproximada_km` | Observado T0 | Proyecto/hábitos/preferencias | No factor reflexivo sin escala; revisar tipo y temporalidad. |
| `duracion_observada_dias` | Resultado observado secundario | T1 | No control/predictor T0 automático. |
| `ruptura_observada` | Resultado observado secundario | T1 | No control/predictor T0 automático. |
| `q_sem` | Target derivado pendiente | T1 | No usar como indicador/causa de RAS; calibración T1 separada. |
| `q_status` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `feature_version` | Control/agrupación | Metadatos | Excluir de X; trazabilidad, calidad, versiones e inclusión. |
| `dif_abs_big_five_o` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_big_five_c` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_big_five_e` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_big_five_a` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_big_five_n` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_apego_ansiedad` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_apego_evitacion` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_valor_familia` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_valor_independencia` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_valor_aventura` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_valor_crecimiento_personal` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_valor_estabilidad` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_valor_salud` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_valor_situacion_economica` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `dif_abs_valor_vida_social` | Derivado observado excluido | Histórico | No entra en APIM/DRSA; conservar trazabilidad. |
| `coincide_modelo_relacion` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `coincide_deseo_hijos` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `coincide_actitud_matrimonio` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `jaccard_intereses` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_edad_h_m` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_distancia_h_m` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_hijos_h_m` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_ocio_nocturno_h_m` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_mascotas_h_m` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_rutina_h_m` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_valor_familia_h_m` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_edad_m_h` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_distancia_m_h` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_hijos_m_h` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_ocio_nocturno_m_h` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_mascotas_m_h` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_rutina_m_h` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_valor_familia_m_h` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
| `ajuste_estilo_conflicto` | Índice observado derivado | T0 condicionado | Reglas/linaje antes del cálculo; no factor de compatibilidad. |
