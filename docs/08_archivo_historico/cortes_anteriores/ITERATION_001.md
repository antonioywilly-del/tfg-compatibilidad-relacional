# Informe de la primera iteración

Fecha: 2026-09-27. Alcance: organización científica e infraestructura tabular sintética solicitadas en el apartado 47 del encargo.

## ESTADO ACTUAL

Primera iteración funcional, documentada y verificada. Entorno Python 3.12.14 instalado en `.venv`; Git inicializado en rama main, sin commits ni remoto. No hay datos de participantes reales. CNN, Hopfield, matching y aplicación quedan para hitos posteriores; sus carpetas están reservadas sin implementación.

## TRABAJO REALIZADO

Inventario del material previo y lectura del documento de contexto; resúmenes iniciales de ocho artículos. Estructura modular bajo `src/tfg`. Contrato cerrado de 153 campos; 127 inputs T0 RAW y 72 derivados (199 en RAW + PAIR). Tipos, categorías, límites, nulos y linaje exportados. Borrador de formulario por pareja y matriz de 63 variables por persona, con autorrespuesta y preguntas propias separadas de instrumentos pendientes.

Generador de 300 relaciones actuales/finalizadas, targets mínimos provisionales, features del par, ajustes recíprocos, validación de T1 excluido, particiones por componentes de identidades y modelos simétricos A/B. EDA y diagnósticos de errores por edad, duración y estado. Ablaciones que eliminan también derivados dependientes.

## DECISIONES INCORPORADAS

DEC-001 a DEC-027 registradas como confirmadas. El encargo actual prevalece sobre el DOCX histórico: relaciones como unidad, Q observada en T1, atracción independiente y sin restricción heterosexual heredada. Decisiones técnicas TEC-001 a TEC-005: componentes, simetría, contrato positivo T0, preprocesado solo train y artefactos privados fuera de Git.

## DECISIONES PENDIENTES

PROV-001 a PROV-009 registran recomendaciones y alternativas: target de satisfacción bilateral, Big Five, apego, satisfacción, ventana T1, adultos al inicio/medida, longitud, tokens estables y reglas descriptivas de features. Faltan selección/versionado de ítems, adaptación española, scoring, importador real, validación institucional y protocolo independiente de ranking. Esto no impide usar la infraestructura sintética.

## ARCHIVOS CREADOS/MODIFICADOS

- Raíz: README.md, pyproject.toml, requirements.txt, .gitignore; `.git` y `.venv` locales.
- Configuración: configs/baseline.json, relationship.schema.json y feature_registry.json.
- Código: src/tfg/data/{schema,target,synthetic}.py; features/pairs.py; compatibility/models.py; evaluation/{splits,metrics,eda}.py; cli.py e inicializadores de paquete.
- Pruebas y herramientas: tests/test_pipeline.py; scripts/build_design_tables.py; scripts/verify_run.py.
- Documentación: docs/ROADMAP.md, DECISIONS.md, QUESTIONS_TUTOR.md, DATASET.md, FORM_DESIGN.md, ETHICS.md, ARCHITECTURE.md, EXPERIMENTS.md, INVENTORY.md, REFERENCES.md, DATA_DICTIONARY.md, FORM_ITEMS.md e ITERATION_001.md.
- Estructura y guías: README de data, synthetic, experiments, notebooks, app, vision, recommender, hopfield y api; carpetas locales raw/interim/processed.
- Resultados: docs/08_archivo_historico/cortes_anteriores/synthetic_summary.md; JSONL sintético; EDA, gráficos, métricas, predicciones, linaje, splits y manifiesto bajo experiments/synthetic_baseline, excluidos de Git.

Los nueve documentos preexistentes se conservaron sin cambios. No se ha enviado, publicado ni compartido información externa.

## EXPERIMENTOS EJECUTADOS

Corrida final: `python -m tfg.cli --ablations`, semilla 20260927, cinco folds, cuatro modelos × nueve variantes = 180 ajustes. EXP-001, EXP-002 y EXP-003 verificados artificialmente; EXP-004/005/006 tienen diagnósticos descriptivos sintéticos. EXP-007/008/009 no ejecutados.

`python -m pytest -q`: **38 pruebas aprobadas**. `python scripts/verify_run.py`: regeneración idéntica, hashes consistentes, 180 ajustes, 10.800 predicciones OOF, cada relación exactamente una vez por variante/modelo, rangos válidos y ausencia de solapamiento de personas. `uv pip check`: dependencias compatibles. Reinstalación editable sin red y sin aislamiento de build comprobada. No se afirma haber probado la instalación en otro sistema operativo o un entorno totalmente nuevo.

Git check-ignore confirma exclusión de raw, processed, JSONL sintético, predicciones individuales, entorno y bibliografía. No se cambió configuración global de Git. El usuario del sandbox difiere del propietario del directorio: la inspección se hizo con una excepción `safe.directory` solo en el comando. Las figuras EDA/residuos fueron revisadas visualmente.

## RESULTADOS

300 relaciones, 400 personas artificiales, 100 componentes de tres relaciones. 239 actuales y 61 finalizadas. Cinco folds de 240 relaciones de entrenamiento y 60 de evaluación. No existen identidades compartidas entre train y test.

| Modelo | MAE RAW | MAE RAW + PAIR |
|---|---:|---:|
| Dummy | 12.254 | 12.254 |
| Ridge | 12.064 | 13.112 |
| Random Forest | 9.658 | 9.394 |
| Gradient Boosting | 9.171 | 9.090 |

**Son resultados de ingeniería, no evidencia científica sobre compatibilidad.** El generador impone una relación entre amabilidad, diferencia del valor familia y satisfacción; el rendimiento depende de esa construcción. No se selecciona un modelo ganador. RAW + PAIR no mejora todos los modelos en esta simulación. Las métricas completas y ablaciones están en docs/08_archivo_historico/cortes_anteriores/synthetic_summary.md.

## RIESGOS DETECTADOS

Generalización desde parejas ya formadas a desconocidos no demostrada; selección/supervivencia; retrospectividad y hindsight; deseabilidad/respuesta conjunta; número elevado de features frente a 250–400 relaciones; longitud potencial del formulario; ventana T1 no comparable entre estados; scoring español pendiente; identificación consistente entre relaciones; seudonimización no equivale a anonimato; falta de etiquetas independientes para ranking. Se han documentado sin proponer correcciones automáticas sin evidencia.

## SIGUIENTES 3 PASOS

1. Cerrar con el tutor instrumentos, target, ventana T1 y trámites institucionales.
2. Preparar el formulario privado y su scoring versionado; realizar piloto tras resolver el protocolo y medir carga/recuerdo.
3. Implementar importación real, auditoría de identidades y exclusiones; congelar plan experimental y comenzar la recogida autorizada.

## PREGUNTAS PARA EL TUTOR

Prioritarias: ¿qué versiones españolas de Big Five, apego y satisfacción? ¿Solo satisfacción o compuesto? ¿Qué ventana comparable para actuales/finalizadas? ¿Qué duración máxima de formulario y qué requisitos UMA? ¿Cómo evaluar relevancia de candidatos desconocidos de manera independiente? Las quince cuestiones completas y sus dependencias están en QUESTIONS_TUTOR.md.
