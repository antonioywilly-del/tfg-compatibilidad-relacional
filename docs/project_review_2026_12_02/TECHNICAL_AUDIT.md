# Auditoría técnica local del proyecto — 2 de diciembre de 2026

## Conclusión

Existe una infraestructura tabular sintética coherente y verificable; todavía no existe un sistema multimodal terminado ni un circuito de recogida real listo. La dirección técnica conserva separación T0/T1, personas disjuntas, baselines, simetría y trazabilidad. El bloqueo principal es transformar los acuerdos metodológicos recientes en una versión de formulario, importación, medida y evaluación ejecutable. Las entregas F1.18–20 son especificaciones y verificaciones de ingeniería, no implementación del protocolo real ni validación con participantes.

La revisión se limita a este repositorio y su entorno local. Se leyeron primero README, PROJECT_SCOPE y AGENTS; después código, tests, configuración y evidencias. No se consultaron contenidos de participantes, no se reentrenó la corrida completa y no se modificaron código científico, tests, datos, decisiones o Notion. El horizonte comunicado para presentar es **febrero de 2027**, sin día concreto ni horas disponibles confirmadas. Las296 horas son presupuesto presentado, no trabajo realizado o disponibilidad futura.

## 1. Qué está implementado

| Componente | Evidencia actual | Estado y límites |
| --- | --- | --- |
| Paquete tabular instalable | `pyproject.toml`, `src/tfg/`, `.venv` | v0.1.0; Python3.12.14; entorno ejecutable. No instalador de producto completo. |
| Contrato y validación semántica | `src/tfg/data/schema.py`, `configs/relationship.schema.json` |153 campos:127 T0,14 controles,7 target,3 validaciónT1,2 visuales. Convenciones históricas, no admisión real vigente. |
| Generador artificial | `src/tfg/data/synthetic.py` |300 relaciones,400 personas,100 componentes; señal impuesta. No evidencia psicológica. |
| Features y linaje | `src/tfg/features/pairs.py`, `configs/feature_registry.json` |199 entradas:127 T0 y72 derivadas. El inventario225 suma153 observadas+72 derivadas; no son225 predictores. Todos los linajes registrados proceden de T0. |
| Modelos supervisados | `src/tfg/compatibility/models.py` |Dummy, Ridge(alpha10), RF y GradientBoosting; imputación/encoding/escalado en train; aumentoA/B con peso total1 por relación; predicción simétrica. Clip0–100 legado. XGBoost aún no implementado. |
| Separación por personas | `src/tfg/evaluation/splits.py` |Componentes conexas incluyendo roles cruzados; GroupKFold; rechazo si faltan componentes. Cincofolds corresponde al ensayo artificial, no a una decisión para reales. |
| EDA, errores y métricas | `src/tfg/evaluation/eda.py`, `metrics.py` |MAE/RMSE/R²/Pearson/Spearman, ausencias, errores por grupos y figuras. No inferencia causal o generalización real. |
| Orquestación | `src/tfg/cli.py`, `configs/baseline.json` |Solo genera sintéticos; exige `synthetic_only=true` y target histórico concreto. No acepta una ruta de datos reales. |
| Diagnóstico de identidad | `tools/audit_person_components.py` |Herramienta agregada explícita JSONL/demo, sin producir splits o decidir viabilidad por simple conteo. No se ejecutó sobre reales. |

La selección de campos T0, su envenenamiento con T1/controles/visión y la retirada de derivados afectados por ablación tienen comprobaciones. Esto reduce fugas de ingeniería, pero no verifica que una respuesta retrospectiva sea anterior en significado o esté libre de sesgo de memoria. Las distancias/coincidencias y los siete términos de ajuste direccional siguen siendo hipótesis descriptivas; su existencia no prueba utilidad ni valida pesos iguales.

## 2. Qué sigue siendo documental o reservado

| Objetivo / pieza | Estado observado |
| --- | --- |
| Formularios de recogida, autorrespuesta bilateral privada, tarjetaR0 común |Diseño y textos preparados; no implementación del flujo real en este repositorio ni comprobación completa de privacidad. |
| Importador Forms, banco crudo y scoring TIPI/apego/RAS |No implementados en código activo. El contrato contiene scores agregados. TIPI tiene especificación; ECR es candidata; la copia/clave RAS ejecutable sigue pendiente según F1.19. |
| MedidaSEM/Q |F1.18 documenta candidato, identificación, anclaje, validación y contingencias. Script aislado verifica álgebra/covarianza, no estima un SEM ordinal real ni produce labels autorizadas. |
| Selección empírica de ítems |F1.19 especifica selección dentro de train yQ aprendido en cada innertrain. No hay selector/nestedCV/calibrador ejecutables para el banco nuevo. |
| Filtros3/12 y ventana30d |F1.20 contiene verificador aislado y casos ficticios. No está integrado en schema/ingestión activa; calendario/extremos y reglas de incertidumbre siguen propuestos. |
| Visión/CNN/PyTorch |`src/tfg/vision/README.md` únicamente. Sin extractor, dataset, modelo, entrenamiento o evaluación visual implementados. |
| Ranking/reciprocidad/asignación |`src/tfg/recommender/README.md` únicamente. Sin ranking evaluado, solver o comparador genético ejecutables. |
| ModernHopfield |`src/tfg/hopfield/README.md` únicamente. Sin arquitectura, memorias o evaluación implementadas. |
| Streamlit/demo |`app/README.md` únicamente. No aplicación funcional, pantallas o servicio iniciado. |
| API/notebooks |README de reserva; no requisito FastAPI ni implementación. No hay notebooks ejecutados que completen los experimentos. |

Las carpetas reservadas preservan los compromisos de OBJ05–07; no acreditan desarrollo de esos módulos. No se eliminan por esta auditoría. El expediente ético y los esquemas de F1 son documentación útil, pero no reemplazan las piezas ejecutables ni la autorización institucional.

## 3. Comprobaciones ejecutadas y evidencia

### Suite existente

Se inspeccionó `tests/test_pipeline.py` antes de ejecutarla: genera30 relaciones artificiales por fixture, ajusta pequeños baselines en memoria y exporta un esquema a un temporal. No lee datos reales.

- Orden completa, una sola vez: `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider` con `PYTHONDONTWRITEBYTECODE=1`.
- Resultado: **37PASS y1ERROR en36,71s**. El error fue de preparación de `tmp_path`: WinError5/acceso denegado en la carpeta temporal de pytest; el test de exportación no llegó a comprobar el código.
- Se repitió **solo** `test_schema_export` con un `--basetemp` nuevo bajo `tmp/`: **1PASS en2,47s**. No se repitieron entrenamientos.
- Resultado conjunto: los38 casos existentes quedaron comprobados; no se presenta la primera orden como una ejecución íntegra verde. Para futuras ejecuciones en esta máquina, fijar un temporal escribible; no es necesario alterar la implementación científica para resolver ese error.

La suite verifica reproducibilidad, target legado y rechazos básicos, campos T0/ausencia de fugas, identidad cruzada y cobertura de folds, ablaciones, matemáticas/faltantes de features, simetría/rango de cuatro modelos, preprocesado train-only, esquema y métricas constantes. No cubre aún el protocolo real nuevo, SEM ordinal, selector anidado, Forms, visión, ranking o demo.

### Corrida sintética guardada

Se ejecutó una vez `.venv/Scripts/python.exe -B scripts/verify_run.py`, sin reentrenamiento: **PASS**,300 relaciones regeneradas idénticas,180 ajustes históricos,10.800 prediccionesOOF, particiones y hashes consistentes. El manifiesto corresponde al código actual, no a una nueva corrida del2-12.

Además se recalcularon desde las OOF guardadas las36 métricas agregadas y todas coinciden con `metrics.json` (tolerancia numérica1e−10). Hay9 variantes,4 modelos y5folds:2 representaciones principales+7ablaciones. Es validación de ingeniería sobre una señal impuesta; no una selección científica de ganador, estimación de rendimiento humano o test final reservado.

Se inspeccionaron visualmente `experiments/synthetic_baseline/eda.png` y `residuals.png`: etiquetas legibles y aviso sintético. Son figuras técnicas utilizables para describir la validación del pipeline, no resultados del estudio real. SHA y tamaños quedan en el JSON de esta auditoría.

### Comprobaciones auxiliares previas

- F1.09 registra44checks sobre inventario/linaje/CSV; el registro de features actual conserva199 entradas y todas sus fuentes sonT0.
- F1.18 registra7rangos locales de Jacobiano y11checks algebraicos; el SHA del script coincide. No se volvió a ejecutar ni se transforma esa evidencia en validación ordinal/psicológica.
- F1.20 registra32casos ficticios y18checks; el SHA del script coincide. Incluye resultados esperados PASS/FAIL/REVIEW, no32 participantes elegibles. No valida recuerdo o equivalencia entre estados.
- F1.19 declara `execution_ready=false`, `models_trained=false` y `real_items_selected=false`.

## 4. Deuda crítica para F2/F3 y trabajo real

| ID | Hallazgo verificable | Consecuencia / siguiente condición |
| --- | --- | --- |
| T01 |Schema admite duración desde1mes; no tiene inicio/ruptura/R0 ni respuesta individualA/B; `ventana_t1` deriva solo del estado. |No aplica los3meses ni ruptura≤12meses confirmados, ni la referencia30d elegida. Migrar un contrato nuevo, metadatos de precisión/episodio y reglas de revisión antes de admisión real; conservar v0.1 histórico. |
| T02 |`validate()` obliga Q armónica0–100 y `SymmetricRegressor.predict()` recorta0–100. |Un QSEM anclado, posiblemente negativo, no cabe por defecto. Implementar calibrador/scorer, versión y rango decididos; no transformar automáticamente ni escoger Q por menorMAE. |
| T03 |No banco crudo, importador, versiones de instrumento/clave/omisiones o selector nuevos activos. |Resolver copias y reglas primero, conservar respuestas crudas en custodia privada y construir transformación auditable; no rellenar huecos RAS con otra traducción. No ofrecer reducción de carga en la primera muestra que debe comparar formas completas. |
| T04 |Solo CV externa sintética simple; no calibraciónSEM por innertrain ni selección de preguntas. |Implementar dentro de entrenamiento toda transformación aprendida, selección/tuning y calibraciónQ; mismaQ/población por comparador; auditoría de derivados para evitar preguntas eliminadas. K real según componentes, sin forzar cinco. |
| T05 |Dos consentimientos/autorrespuesta son booleanos en un registro, no un flujo probado. R0 común no se entrega automáticamente. |Prototipo bilateral privado con casos ficticios, tokens/episodios, separación de consentimiento/respuestas y referencia previa aT1; revisión institucional y piloto autorizado antes de reclutar. |
| T06 |Rango18–100 y zona `extranjero` pertenecen al contrato heredado; no hay verificación operativa de España. |No inferir un techo científico100 ni usar la categoríaT0 zona como país actual de recogida. Implementar18+al inicio y respuesta/España con la mínima información y reglas acordadas. |
| T07 |Sin código de visión, ranking/asignación/GA, Hopfield o demo. |Son trabajo pendiente sustantivo, conservando objetivos. Definir etiquetas/tarea, comparadores y protocolo antes de implementar. La evaluación tabular no valida recomendaciones a desconocidos. |
| T08 |CLI escribe siempre dataset sintético fijo, esquema activo y resumen, aunque se use `--output`. |`--output` solo separa parte de los artefactos. Antes de migrar reutilización, aislar versiones y rutas; no ejecutar la CLI antigua sobre un contrato nuevo ni sobrescribir evidencia histórica. No se alteró ahora. |

Los filtros temporales limitan población, no validan memoria. La misma longitud30d no vuelve equivalentes etapa reciente y terminal; no agrupar por mera coincidencia de instrucción. La partición por componentes protege personas solo si los identificadores reales están reconciliados: no resuelve por sí sola errores/espacios/duplicados de identidad.

## 5. Git, entorno y conservación

- Rama local `main` sin commits. `git log` informa que aún no existen commits; `git ls-files` está vacío y `git remote` no devuelve remotos. Por tanto **hay una carpeta Git inicializada, no un historial versionado ni publicación GitHub verificada**. No se hizo commit, push, configuración global o restauración de archivos.
- Todos los contenidos de proyecto aparecen sin seguimiento. Eso no es evidencia de cambios recientes o pérdida; es ausencia de una primera instantánea versionada. No hay una base commit para calcular un diff histórico fiable.
- `.gitignore` excluye datos, predicciones, modelos, fotos, secretos, temporales, expediente ético y anteproyecto firmado. Se comprobó `check-ignore` con rutas ficticias. Estas exclusiones no bastan como revisión de privacidad previa a un primer commit ni como copia de seguridad.
- `data/raw`, `data/interim` y `data/processed` tienen0archivos en esta revisión de metadatos. No se abrieron registros privados. Esto no demuestra ausencia de datos fuera del repositorio o en servicios externos.
- El entorno `.venv` coincide con `requirements.txt` y el manifiesto: NumPy2.5.3, Pandas3.0.6, SciPy1.18.1, scikit-learn1.9.1, Matplotlib3.11.2 y pytest9.1.1. No se modificaron dependencias ni se verificó una instalación limpia oCI.
- El manifiesto captura también metadatos `egg-info`; sirve para reproducir esta instantánea local, pero no sustituye un commit de código y puede variar con reinstalación. Conviene conservar código/configuración y lock de entorno revisados antes del primer experimento real.

## 6. Documentación técnica que debe reconciliarse

README describe correctamente el límite sintético y los módulos reservados, pero su entrada bibliográfica y sus recomendaciones de instrumentos/reunión son anteriores a F1.18–20. Debe enlazar el estado vigente y distinguir contrato sintético cerrado de protocolo real pendiente. PROJECT_SCOPE mantiene el alcance y las adendas23/24nov; las decisiones específicas del1dic viven en F1.18–20 y DECISIONS. No se debe sobrescribir el historial para presentar recomendaciones antiguas como acuerdos nuevos.

La ruta del firmado en AGENTS es una referencia antigua de nivel superior; PROJECT_SCOPE registra la copia real bajo `Entregables/Anteproyecto/`. Esta auditoría no cambia instrucciones o el PDF. La dirección presentada, las diez fases y296horas permanecen; no se convierten entregas documentales en fases científicas terminadas.

## 7. Secuencia técnica recomendada hasta el hito comunicado

1. **Puerta de preparación:** cerrar copias/clave/instrucciones y resultado candidato con tutor/IP, revisar expediente/privacidad y definir criterios de viabilidad. El mes de presentación no justifica saltar estos cierres.
2. **F2 comprobable:** implementar autorrespuesta/tarjeta temporal con casos ficticios y contrato real versionado; pruebas de 3/12meses, cronología/precisión, banco/scoring, datos ausentes y rechazo/revisión. Sin reclutamiento por la mera existencia del prototipo.
3. **F3 controlada:** piloto permitido, importación y control de captación/retención; medir relaciones/personas/componentes, admisibilidad y faltantes. Decidir con el tutor contingencias si muestra o calibración no son viables; no presentar sintéticos como sustituto.
4. **F4/F5 reproducibles:** pipeline anidado si hay selección oQ aprendido, comparadores completos/reducidos, ablaciones y sesgos; registrar fallos y resultados nulos. Mantener el desarrollo de memoria en paralelo.
5. **F6–F9 acotadas:** protocolos visual/ranking/asignación/GA/Hopfield comparables y demo sintética por defecto, sin prometer mejora. Son compromisos pendientes que requieren priorización con el tutor dentro del alcance y tiempo reales; no se cancelan aquí.
6. **F10 y presentación:** congelación de artefactos, ejecución reproducible, memoria, limitaciones, demo y ensayo de defensa. Febrero2027 sigue siendo un mes objetivo comunicado; no consta día ni margen institucional de entrega.

El camino crítico pasa por instrumentos/medida, autorización, flujo bilateral, captación y viabilidad de evaluación. Un calendario cerrado sin esos datos no es verificable. Este informe aporta el estado técnico para que el plan global y Notion registren dependencias y evidencias, sin declarar una fecha o esfuerzo disponible que el usuario no ha indicado.
