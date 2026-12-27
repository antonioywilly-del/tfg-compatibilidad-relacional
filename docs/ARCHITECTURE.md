# Arquitectura experimental

**Nueva estructura de datos — 05-12-2026:** [DEC-049 y plantilla H/M](DATASET_HM_DESIGN.md) definen una fila por relación, IDs sin repetición de columnas, campos personales con sufijo y control/relación/derivados únicos. La importación y el modelado distinguible requieren adaptación posterior; el backend SEM y la CLI históricos no se han migrado. Se conserva T0/T1 y person-disjoint.

**Desarrollo SEM — 03-12-2026:** [especificación](SEM_MODEL.md). `tfg.sem` añade un backend experimental de probit ordinal con cuadratura y EAP, aislado de `data/target` y de la CLI legado. Una calibración sin X obtiene el proxy Q exclusivamente desde T1; otro SEM estima asociaciones T0→satisfacción. El segundo no puede construir el target. No hay migración de datos reales o integración de evaluación científica; WLSMV/robustez y cierre del protocolo siguen pendientes.

Marco vigente: [anteproyecto presentado V2.1](PROJECT_SCOPE.md), incorporado el 2026-10-15. El flujo conserva predictor tabular, atracción, ranking/matching, Modern Hopfield y demo. Stack pendiente: XGBoost junto a scikit-learn, PyTorch/Torchvision para visión, Streamlit para aplicación y Google Forms para recogida. FastAPI/LightGBM no son requisitos de esta propuesta.

La primera iteración termina en evaluación tabular. El siguiente flujo distingue componentes implementados de extensiones previstas:

```mermaid
flowchart TD
  G[Generador sintético implementado] --> V[Contrato y elegibilidad]
  F[Formulario real pendiente] -.-> I[Importador y scoring pendientes]
  I -.-> V
  V --> S[Componentes por identidad y folds]
  S --> X[T0 y features del par con linaje]
  X --> P[Imputación y encoding solo train]
  P --> M[Dummy Ridge RF Gradient Boosting]
  M --> E[Predicciones OOF y EDA de errores]
  M -.-> C[Compatibilidad estimada]
  A[Atracción independiente y CNN pendientes] -.-> R[Ranking y combinación pendientes]
  C -.-> R
  R -.-> H[Comparación Hopfield pendiente]
  H -.-> D[Demo pendiente]
```

`data/schema` mantiene tipos, roles y validación. `features/pairs` define transformaciones puras T0, linaje y eliminación de dependencias de bloques. `evaluation/splits` controla independencia de identidades. `compatibility/models` encapsula ajuste, preprocesado y simetría. `evaluation/eda` y `metrics` generan diagnósticos. `cli` orquesta únicamente datos sintéticos; no acepta rutas de dataset real por accidente.

En inferencia bastarán las columnas RAW T0, incluidas claves nullable; no se requerirán satisfacción, duración, consentimiento ni IDs como inputs. La validación de consentimiento/permisos de uso pertenece a ingestión/servicio, fuera del estimador. El consumidor no puede añadir T1 a la selección de features sin violar el contrato y los tests.

## Diseño de evaluación

Grafo no dirigido de personas → componentes → GroupKFold. No es un grafo de compatibilidad ni se usa para predecir. Una componente nunca se divide entre train y test. Cinco folds con semilla explícita; el número viable dependerá de la estructura real. La prueba técnica actual no reserva un test final para no fingir evaluación científica con datos artificiales. En datos reales: seleccionar hiperparámetros en CV interna disjunta y estimar fuera, o reservar un test final sin tocar, según N/componentes.

## Extensiones sin implementación actual

Visión: extractor preentrenado y baseline de valoraciones; identidad de observador y fotografiado disjuntas según tarea, no splits aleatorios de ratings. Una CNN que predice atractivo medio no estima directamente atracción A→B; requiere condicionamiento al observador o ratings personalizados y evaluación específica.

Matching: filtrar elegibilidad consensuada antes de ranking. La normalización histórica Q/100 solo correspondía al target legado; un Q SEM latente requiere definir una transformación/combinación en entrenamiento, todavía pendiente. Pesos α+β=1 elegidos en validación. Ranking por candidato y optimización global son tareas distintas. Matching bipartito solo si la partición tiene sentido en el protocolo; no imponer sexos/géneros binarios como arquitectura universal. Permitir no emparejar cuando corresponda.

Hopfield: comparar recuperación asociativa con ranking directo sobre el mismo conjunto de candidatos y etiquetas independientes. La similitud de embeddings no es automáticamente compatibilidad. La red no reemplaza sin justificación a un solver de máximo peso. Memorias entrenadas y ajuste de representación no deben contener etiquetas del test. Cerrar relevancia y evaluación antes de seleccionar arquitectura.

Aplicación: demo Streamlit después de resultados experimentales, según el entorno presentado. No hay servidor ni publicación web en esta iteración. Un servicio API independiente requeriría una necesidad justificada y un cambio de diseño documentado.
