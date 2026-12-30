# Modelo SEM propuesto para el TFG

**Desarrollo posterior solicitado — 05-12-2026:** [DEC-050 y arquitectura H/M](../08_archivo_historico/exploracion_sem_pls/SEM_DYADIC_HM.md) proponen AFC separado, errores homólogos, APIM distinguible y DRSA selectiva en R/lavaan. El modelo simétrico descrito debajo se conserva íntegro como prototipo experimental histórico; no es la nueva especificación APIM ni se trasladan sus supuestos de intercambiabilidad a H/M por defecto.

**3 de diciembre de 2026 · Especificación y prototipo ordinal experimental.** Responde a la petición del investigador de realizar el modelo con los datos propuestos. Marco: [anteproyecto](../01_gestion_y_alcance/PROJECT_SCOPE.md), [dataset MVP](../08_archivo_historico/dataset_legado/DATASET_MVP_DESIGN.md), DEC-035/047/048 y [medida diádica previa](../08_archivo_historico/exploracion_sem_pls/F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md). No existen observaciones reales disponibles para estimar resultados científicos. La copia RAS y el cierre del target siguen pendientes.

## 1. Qué se propone modelar

Una fila corresponde a una relación histórica con autorrespuesta bilateral. Se prevén 250–400 relaciones. Cada persona valora la relación en su conjunto desde el inicio hasta su respuesta si sigue vigente o hasta la ruptura si terminó. Se retiran la ventana fija y la tarjeta común. Se conserva T0 anterior al inicio. Los dos informes no son observaciones independientes.

Se distinguen dos usos del SEM, con calibraciones separadas:

1. **Medición:** dos factores individuales correlacionados de satisfacción y, cuando sea admisible, su descomposición compartida. Produce un proxy Q a partir de T1 sin consultar T0.
2. **SEM estructural asociativo:** incorpora cinco características T0 del par para estudiar su asociación con la satisfacción latente. Sus scores condicionados a T0 nunca construyen las etiquetas de evaluación de los predictores.

La primera versión es compacta y simétrica. Las demás variables del MVP se conservan para los baselines, selección dentro de train y sensibilidades; esta especificación no autoriza eliminar ítems de la recogida inicial. SEM complementa los modelos supervisados, visión, matching y Hopfield del anteproyecto. No cambia objetivos, entregables, fases o las 296 horas previstas.

## 2. Datos y variables

La vista ancha enlaza las tablas privadas propuestas mediante `relationship_id`: `t0_persona`, `t1_persona`, `relaciones`, `control_respuesta` y `derivados_par`. Identidades solo sirven para partición/control. Las plantillas existentes continúan vacías.

| Función | Fuente por persona/par | Uso concreto |
|---|---|---|
| Medición de satisfacción | `a_ras7_01…07`, `b_ras7_01…07` | 14 indicadores ordinales T1 separados; no se promedian antes del SEM |
| Ansiedad de apego | Ítems ECR-12 de cada miembro | x1 = media de las dos puntuaciones de ansiedad |
| Evitación de apego | Ítems ECR-12 de cada miembro | x2 = media de las dos puntuaciones de evitación |
| Estabilidad emocional | TIPI10 de cada miembro | x3 = media A/B; x4 = diferencia absoluta A−B |
| Intereses | Doce indicadores propios por miembro | x5 = Jaccard de intereses, intersección/unión |
| Estratificación/descripción | Estado, fechas, duración, recencia | Controles y análisis de sesgos; no X ni indicadores adicionales de Q |
| Resto de T0 | Otros rasgos TIPI, valores, deseos, preferencias, conducta, contexto y ajustes | Reservados para comparadores/sensibilidades; no se crea un factor reflectivo mezclándolos |

Con la **numeración abreviada española ECR-12 de 2023 documentada en el MVP**: ansiedad=media(2,3,7,8,10,12), evitación=media(1,4,5,6,9,11R), R=8−respuesta. TIPI: ES=(8−ítem4+ítem9)/2. No es una clave intercambiable entre copias ECR ni autorización de uso retrospectivo. El prototipo comprueba los 22 ítems T0/persona completos y en 1–7 como regla experimental conservadora; las reglas reales de omisión siguen por ratificar.

Los cinco x son observados/derivados, no cinco escalas nuevas. Mayor ansiedad, evitación o discrepancia podrían asociarse negativamente con satisfacción; estabilidad y aficiones comunes podrían asociarse positivamente. **Son hipótesis exploratorias de esta propuesta, no signos impuestos a beta ni resultados del proyecto.** La selección concreta de cinco x es una decisión de diseño candidata que debe congelarse antes de evaluación; no se presenta como selección estadística ya realizada.

Todas las x son invariantes al intercambio A/B. Unión vacía de intereses implica Jaccard indefinido. No se convierte en coincidencia perfecta. Antes de ajuste se decide el tratamiento de ausencias T0 dentro de train; el prototipo rechaza incompletos sin imputar. Variables nominales como deseo de hijos no se restan ni se fuerzan dentro de este primer factor.

## 3. Modelo de medida ordinal

Para s∈{A,B}, j=1,…,7:

\[
y^*_{isj}=\lambda_j S_{is}+\epsilon_{isj},\qquad
\epsilon_{isj}\sim N(0,1),
\]

\[
y_{isj}=k\quad\Longleftrightarrow\quad
\tau_{j,k-1}<y^*_{isj}\leq\tau_{j,k}.
\]

Cargas y umbrales homólogos iguales para ambos miembros; errores condicionales independientes, sin cross-loadings. Las categorías se orientan hacia mayor satisfacción **según la copia que se cierre**. El backend usa 0…K−1 como índices técnicos, no como nuevo rango de respuesta RAS. La demo simula K=5, sin resolver la discrepancia documental de la copia española.

Distribución conjunta de los factores:

\[
\begin{pmatrix}S_{iA}\\S_{iB}\end{pmatrix}
\sim N\left[
\begin{pmatrix}\mu_i\\\mu_i\end{pmatrix},
\begin{pmatrix}v&c\\c&v\end{pmatrix}\right],\qquad v>0,\ |c|<v.
\]

Se fija λ1=1 y el primer umbral del marcador τ1,1=0, con residuo probit=1. Se estima la media, sin estandarizar Q en cada test/fold. **El marcador/corte 1 es solo la convención ficticia de la demo**; el ítem y corte semánticos reales deben elegirse al cerrar RAS. En este prototipo todas las cargas se restringen positivas tras orientación, usando exp(); una carga mal orientada exige revisar la copia, no cambiar signos tras ver test.

Con K común por ítem: 6 cargas + [7(K−1)−1] umbrales + media + v + rho = **7K+1 parámetros** en medición. Con cinco pendientes beta: **7K+6**. Para K=5 son 36 y 41 respectivamente. No son los 15 parámetros ni los 90 df del análogo continuo de covarianzas de F1.18. El conteo no demuestra identificación global, precisión ni suficiencia de N; faltan auditoría de información/Jacobiano ordinal y simulaciones de recuperación.

## 4. Componente compartido y SEM estructural

Cuando 0<c<v y se acepten los supuestos de satisfacción compartida:

\[
S_{iA}=Q_i+u_{iA},\quad S_{iB}=Q_i+u_{iB},\quad
Q_i=\mu_i+\zeta_i,
\]

\[
\operatorname{Var}(\zeta_i)=c,\quad
\operatorname{Var}(u_{iA})=\operatorname{Var}(u_{iB})=v-c,
\]

con ζ, uA y uB mutuamente incorrelacionados. Ambas cargas superiores se fijan en 1. Un segundo orden con dos cargas superiores libres y componentes específicos libres no se identifica. La descomposición restringida tiene el mismo ajuste que los dos factores correlacionados; no demuestra la existencia de una causa común. [Ledermann y Kenny, modelo common fate](https://doi.org/10.1037/a0026624), [identificación, Kenny](https://davidakenny.net/cm/identify_formal.htm).

En medición, μi=α. En el SEM estructural candidato:

\[
\boxed{\mu_i=\alpha+\beta_1z(x_{i1})+\beta_2z(x_{i2})+
\beta_3z(x_{i3})+\beta_4z(x_{i4})+\beta_5z(x_{i5})}
\]

Los centros y desviaciones de z se aprenden solo en train. Beta se estima libremente. Se usa una media estructural común para ambos miembros: es una hipótesis compacta, más restrictiva que efectos actor/partner separados. **No se implementa ni afirma un APIM completo.** Un APIM simétrico sería una extensión separada si pregunta, muestra y presupuesto lo justifican.

```mermaid
flowchart LR
  X["T0: apego, estabilidad e intereses del par"] -->|"beta: asociación propuesta"| Q["Q: satisfacción compartida candidata"]
  Z["zeta: variación común residual"] --> Q
  Q -->|"1"| A["Satisfacción A"]
  Q -->|"1"| B["Satisfacción B"]
  UA["u A"] --> A
  UB["u B"] --> B
  A --> YA["RAS A1…A7 en T1"]
  B --> YB["RAS B1…B7 en T1"]
```

El diagrama contiene hipótesis asociativas. Retrospectividad, selección y confusión impiden interpretar beta como efectos causales. Duración, ruptura, confianza o compromiso no se añaden para identificar el modelo. La covarianza puede ser negativa en el ajuste de dos factores: el backend permite detectarlo y rechaza producir Q común en ese caso. No trunca c a cero para fabricar un target.

## 5. Implementación y qué estima

[Código Python](../../src/tfg/sem/ordinal.py): máxima verosimilitud marginal **aproximada mediante cuadratura Gauss–Hermite bidimensional**, con gradiente analítico y optimización L-BFGS-B. Se integran S_A/S_B usando ejes suma/diferencia, conservando simetría A/B. Usa NumPy/SciPy ya instalados, sin cambiar dependencias o importar el pipeline H0–100. [Cuadratura oficial SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.roots_hermitenorm.html).

Es un backend experimental adicional. **No implementa WLSMV, MLR, errores estándar robustos, CFI/TLI/RMSEA, pruebas de invariancia ni inferencia por componentes.** La referencia ordinal WLSMV de F1.18 se conserva como candidata principal pendiente de backend/ratificación; esta implementación no la sustituye por inferencia. Lavaan documenta WLSMV para outcomes `ordered`, distinguiendo sus correcciones robustas de la estimación DWLS. [Documentación oficial](https://lavaan.ugent.be/tutorial/cat.html).

Los límites del optimizador son barreras numéricas explícitas, no intervalos científicos. Soluciones en límites activos se rechazan al puntuar. Convergencia significa únicamente que terminó el optimizador bajo su criterio; revisar gradiente, inicializaciones, información, óptimos alternativos, estabilidad, ajuste retenido y sensibilidad a número de nodos antes de uso real. No se calculan p-valores ni intervalos de beta con una falsa hipótesis iid.

La puntuación de medición es:

\[
\widehat Q_i=E(Q_i\mid y_{iA},y_{iB};\widehat\Theta_{train}).
\]

EAP se integra sobre la posterior ordinal; no es MAP ni promedio de RAS. La SD posterior entregada es condicional a parámetros fijos, **no** incluye incertidumbre de calibración ni de modelo. No se transforma Q a 0–100 o probabilidad de éxito.

`score_q()` solo admite un modelo ajustado **sin X**, convergido, sin límites activos y con 0<c<v. Rechaza calibraciones estructurales condicionadas a T0. `predict_t0()` calcula la media latente condicional del SEM estructural; sus parámetros de medida son propios. No se comparan directamente sus predicciones contra scores de otra calibración como si fueran exactamente el mismo target. La futura evaluación predictiva debe fijar una referencia de medición común y un procedimiento explícito de enlace/entrenamiento; esta demo no reporta MAE/R².

## 6. Ejecución reproducible y controles

Desde la raíz, sin leer participantes ni exportar filas sintéticas:

```powershell
.\.venv\Scripts\python.exe tools\run_sem_synthetic.py --nodes 41 --maxiter 220
.\.venv\Scripts\python.exe -m pytest tests\test_sem.py -q -o cache_dir=tmp/pytest_cache_sem --basetemp=tmp/pytest_sem
```

La demo genera 300 díadas ficticias con identidades artificiales distintas y separa 200 train/100 test mediante componentes de personas. Ajusta medición solo con T1 de train y SEM estructural con T0/T1 de train. Puntúa test con parámetros congelados y verifica mayor resolución de cuadratura. La generación contiene asociaciones inventadas; sus coeficientes no describen a personas reales. Se guarda únicamente metadatos/diagnóstico agregado en [evidencia sintética](estudio_sem_q/SYNTHETIC_CHECK.json), junto a hashes de datos ficticios y fuentes. Las cinco características se calculan desde el núcleo de ítems/aficiones propuesto, sin atribuirles validación psicométrica por esa generación aleatoria.

Las pruebas contrastan EAP contra una integración Monte Carlo independiente, gradiente analítico contra diferencias finitas, simetría A/B, independencia del lote de test, parámetros congelados, rechazo de T1 ausente/covarianza no positiva/calibración con T0, categorías vacías, diseño constante y ausencia de lectura de T1 por el generador de X. Esto comprueba ingeniería, no recuperación empírica o validez psicológica.

### Resultado de la ejecución del 3 de diciembre

La [corrida reproducible](estudio_sem_q/SYNTHETIC_CHECK.json) ajustó ambos modelos con 41 nodos por eje; se puntuó también con 83 nodos manteniendo parámetros fijos. Convergencia declarada por L-BFGS-B, sin límites activos: 37 iteraciones/36 parámetros para medición y 34 iteraciones/41 parámetros para estructura. Los gradientes máximos del ajuste fueron 0,000456 y 0,001429 respectivamente.

En las 100 díadas ficticias de test, la diferencia máxima A/B del EAP fue 4,44×10⁻¹⁵; el cambio máximo 41→83 nodos fue 0,000358 en EAP y 0,000389 en SD posterior. Los parámetros no cambiaron al puntuar. La variación de NLL por díada de train al aumentar nodos fue 0,0000114; el gradiente evaluado con cuadratura fina llegó a 0,01349, por lo que la convergencia aproximada no demuestra precisión arbitraria de parámetros. No se fija con esta corrida una tolerancia de aceptación científica.

La suite completa pasó **44 pruebas**, incluidas las **seis de SEM**, en 10,49 segundos, usando caché/directorio temporal bajo `tmp/`. La corrida conserva coeficientes sintéticos para diagnóstico; no se interpretan como evidencia sobre apego, personalidad o relaciones humanas. Una sola semilla, díadas artificiales independientes y generación favorable no constituyen una simulación de recuperación, análisis de potencia, validación de constructo o evaluación de utilidad real.

## 7. Antes de estimar con relaciones reales

1. Cerrar copia, orientación, categorías, condiciones de uso y omisiones de RAS; marcador/corte y compatibilidad temporal T1. Conservar respuestas originales privadas; no activar un scorer desde traducciones inferidas.
2. Ratificar el estimando compartido, restricciones de intercambio y el bloque de cinco x; distinguir calibrador del target y SEM explicativo. Mantener el pool de reducción y baselines.
3. Auditar N, pérdidas, categorías y componentes en cada innertrain, no solo el total previsto. Ejecutar simulaciones con múltiples réplicas, escenarios de covarianza negativa/casi cero, dependencia, categorías escasas y sensibilidades de cuadratura. Una corrida ficticia no prueba que 250–400 relaciones basten.
4. Resolver backend principal, robustez/inferencia por componentes, precisión y reglas de aceptación previamente. Bootstrap por componentes debe repetir la calibración, no solo remuestrear scores fijos. Conservar todos los fallos, sin seleccionar convergencias favorables.
5. Hacer splits por componentes conexas antes de imputar/seleccionar/calibrar. Recalibrar Q completo dentro de cada train interno/externo; todos los comparadores T0 usan la misma referencia por fold. T1 de test solo determina su outcome con parámetros congelados.
6. Contrastar medida, estabilidad/invariancia y generalización entre vigentes/finalizadas antes de interpretar una Q común; evaluar asociaciones y desempeño retenidos sin modificar la receta mirando test.
7. Integrar contrato privado nuevo y flujo autorizado de recogida. No poner identificadores, ítems respondidos o fotografías reales en Git/Notion. La demo no cambia la CLI ni el contrato v0.1, y no completa F2.03, el cierre de Q o la recogida.

La utilidad para recomendar desconocidos queda como cuestión de evaluación del TFG: una asociación retrospectiva entre personas que tuvieron una relación no acredita esa transferencia.
