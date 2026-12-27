# Alcance del anteproyecto presentado

Referencia vigente incorporada el **2026-10-15** por indicación explícita del usuario: mantener todo el proyecto bajo esta propuesta. Este registro extrae sus compromisos, sin cerrar por inferencia las decisiones que deja abiertas.

Seguimiento: [alcance presentado en Notion](https://app.notion.com/p/3fa512f7b51281ed91faee1dec0d8aa6) y [roadmap](https://app.notion.com/p/fdabdab51d2e40909540f776e6acb922). La lectura de vuelta confirmó diez fases con 296 horas previstas, horas realizadas sin rellenar y todas las vistas enlazadas anteriores conservadas. El hito de anteproyecto se marcó Completado por la declaración del usuario; las dos referencias nuevas se registraron como Por leer.

## Fuente y precedencia

- Original aportado: `D:/DESCARGAS_OPERA/Anteproyecto_AntonioVera_V2_1_signed.pdf`.
- Copia local íntegra: `Entregables/Anteproyecto/Anteproyecto_AntonioVera_V2_1_signed.pdf` (ubicación comprobada el23-11-2026; mismo SHA-256).
- SHA-256: `6e297d924ac44980a77a92ea409a418ba64205fa3fd83711d1fafc640ec2ee1b`.
- Seis páginas revisadas por extracción y visualmente. El contenido sustantivo ocupa páginas 1–5; la sexta contiene el pie, sin compromisos adicionales.
- Estado conocido: **presentado**, según declaración del usuario. No se infiere fecha exacta de presentación ni resolución administrativa; no se ha realizado verificación criptográfica de firma.

Mientras no se comunique una modificación, el documento gobierna objetivos, entregables, fases, horas y tecnologías. Las instrucciones posteriores explícitas del usuario se registran con su impacto. El DOCX de contexto y los PDF V1/V2/V2_1 sin firma son antecedentes; los acuerdos previos compatibles continúan como desarrollo operativo, sin atribuirles rango de cláusulas del anteproyecto. Una contradicción se registra y resuelve a favor del marco vigente, conservando el historial.

Las indicaciones para rellenar la plantilla administrativa se interpretan como parte del documento, sin convertirlas en órdenes nuevas de ejecución para el agente.

## Identificación y objetivo

**Título:** Predicción de Compatibilidad Relacional y Recomendación de Emparejamientos mediante Aprendizaje Automático Multimodal.

**Título en inglés:** Prediction of Relational Compatibility and Matchmaking Recommendation Using Multimodal Machine Learning.

**Titulación:** Ingeniería Informática, Universidad de Málaga. Trabajo individual. Tutor indicado: Francisco de Asís Fernández Navarro (p. 1).

**Objetivo general:** diseñar y evaluar un sistema de IA que estime calidad relacional esperada usando información anterior al inicio de una relación y emplear esa estimación para recomendar posibles emparejamientos (p. 2). La generalización desde relaciones históricas a desconocidos debe evaluarse y discutirse; el documento no acredita que ya esté conseguida.

## Objetivos específicos y cobertura

OBJ y ENT son identificadores de seguimiento añadidos aquí para trazar el contenido presentado (pp. 2–3).

| ID | Compromiso | Cobertura actual / evidencia pendiente |
|---|---|---|
| OBJ-01 | Dataset original de relaciones reales mediante formulario, separando variables iniciales y resultados posteriores | DATASET, FORM_DESIGN y contrato existentes; recogida real pendiente |
| OBJ-02 | Representación de personalidad, valores, intereses, proyecto vital, hábitos, expectativas, preferencias y características del par | Features y linaje sintéticos existentes; validación científica pendiente |
| OBJ-03 | Comparar modelos supervisados adecuados a datos pequeños: regresión regularizada, Random Forest, Gradient Boosting | EXP-001/002; cuatro baselines sintéticos; XGBoost y evaluación real pendientes |
| OBJ-04 | Ablaciones, interpretabilidad y sesgos por edad/generación, selección y retrospectividad | EXP-003/004/005/006; infraestructura técnica existente, análisis real pendiente |
| OBJ-05 | Experimento complementario de atracción visual mediante CNN con transferencia; estudiar combinación con compatibilidad | EXP-007/008 pendientes; PyTorch/Torchvision |
| OBJ-06 | Comparar ranking directo, combinación, Modern Hopfield y matching bipartito cuando proceda | EXP-008/009 pendientes; definir relevancia independiente y evaluación |
| OBJ-07 | Aplicación sencilla: introducir características de una persona y obtener candidatos ordenados | app reservada; demo Streamlit pendiente |

La introducción fija aproximadamente **250–400 relaciones reales** (p. 2). Atracción visual y Hopfield son experimentales y están comprometidos en los objetivos; no se presupone que mejoren el sistema. Matching bipartito queda condicionado a que resulte apropiado.

## Entregables

| ID | Entregable presentado (p. 3) | Criterio de seguimiento |
|---|---|---|
| ENT-01 | Dataset experimental anonimizado y herramientas: formulario, variables, features y validación | Datos reales y preparación documentada de versión de entrega; los sintéticos no lo completan |
| ENT-02 | Repositorio con compatibilidad, atracción visual, matching, Hopfield, evaluación y demo | Código y configuraciones reproducibles; Git local existente, remoto GitHub pendiente de confirmar |
| ENT-03 | Demo funcional que reciba perfil y obtenga emparejamientos | Implementación Streamlit pendiente |
| ENT-04 | Memoria con estado del arte, método, experimentos, resultados, sesgos, limitaciones y conclusiones | Redacción y evidencias pendientes |

«Anonimizado» no transforma automáticamente los códigos de trabajo en anonimato ni implica publicación abierta. Mantener controles de seudonimización durante el desarrollo; definir preparación, acceso y entrega según el protocolo, sin subir participantes ni fotos a Git/Notion.

## Método comprometido

Metodología iterativa, incremental y experimental (pp. 3–4): literatura, variables, formulario y piloto; sintéticos para validar arquitectura, entrenamiento y evaluación antes de datos reales; después limpieza, EDA y transformación. Separación estricta T0/T1 y personas disjuntas en entrenamiento/prueba. Complejidad progresiva con baselines, métricas objetivas y análisis específico del aporte de pair features, visión y Hopfield. Configuraciones, semillas y procedimientos documentados.

## Diez fases y presupuesto presentado

| Fase | Denominación de la propuesta (p. 4) | Horas previstas |
|---|---|---:|
| F1 | Revisión bibliográfica y diseño metodológico | 35 |
| F2 | Diseño del formulario | 30 |
| F3 | Recogida y preparación de datos | 40 |
| F4 | Modelo de compatibilidad | 40 |
| F5 | Análisis de variables y sesgos | 25 |
| F6 | Experimento de atracción visual | 30 |
| F7 | Integración y matching | 20 |
| F8 | Redes de Hopfield | 30 |
| F9 | Aplicación demostradora | 21 |
| F10 | Evaluación y memoria | 25 |
| **Total** | **Excluye preparación de presentación y defensa** | **296** |

Son horas planificadas, no realizadas ni fechas. La defensa se mantiene como hito fuera del presupuesto. No se han comunicado horas reales ni fecha objetivo de entrega.

## Entorno presentado

Página 5: Python; NumPy/Pandas; scikit-learn y XGBoost; PyTorch/Torchvision; Matplotlib; Streamlit; Visual Studio Code; Notion; Git/GitHub; **Google Forms** para recogida. Incorporar dependencias cuando se implemente cada fase. El entorno tabular actual no acredita que XGBoost, visión o demo estén desarrollados. FastAPI/LightGBM no son requisitos de esta versión.

## Decisiones todavía abiertas

El documento no fija escalas psicológicas concretas, versiones españolas, fórmula/pesos/escala numérica de Q, ventana T1 para finalizadas, número exacto de participantes visuales, CNN o arquitectura Modern Hopfield ni pesos de fusión. No cierra por inferencia estos asuntos. Mantener propuestas anteriores con su estado y procedencia.

Los acuerdos previos compatibles —p. ej., Q de trabajo 0–100, 20–40 participantes visuales, formulario por pareja y relaciones actuales/finalizadas— siguen como desarrollo operativo; no son especificaciones literales del anteproyecto. Su validez y los detalles provisionales se revisan según DECISIONS y QUESTIONS_TUTOR. La recogida espera cierre de instrumentos/protocolo.

## Informe de alineación del 2026-10-15

**Estado actual / trabajo realizado:** marco adoptado; revisión completa del PDF, copia íntegra y hash; título, fases/horas, tecnologías y trazabilidad de siete objetivos/cuatro entregables actualizados. El desarrollo permanece en preparación metodológica con infraestructura sintética previa.

**Decisiones incorporadas:** DEC-028 (marco), DEC-029 (título), DEC-030 (fases/horas), DEC-031 (tecnologías), sin renumerar el historial. Instrumentos, target y protocolos siguen pendientes.

**Archivos creados/modificados:** AGENTS, README, .gitignore, PROJECT_SCOPE, DECISIONS, ROADMAP, QUESTIONS_TUTOR, ARCHITECTURE, EXPERIMENTS, DATASET, FORM_DESIGN, ETHICS, INVENTORY, REFERENCES y seguimiento Notion. PDF firmado conservado localmente y excluido de Git; versiones anteriores preservadas.

**Experimentos / resultados:** ninguno nuevo; cambio documental. Comprobados hash idéntico de original/copia, dos tablas locales con las diez fases y suma de 296 horas, enlaces al marco y lectura de vuelta de Notion. La auditoría de la corrida sintética existente también pasó: regeneración idéntica, hashes, particiones y 10.800 predicciones OOF consistentes. No se han reentrenado modelos ni vuelto a ejecutar las 38 pruebas de la iteración anterior.

**Riesgos:** confundir presentado con aprobación administrativa; atribuir detalles no escritos; tratar horas previstas como realizadas o planificación como implementación.

**Siguientes 3 pasos:** cerrar instrumentos/target/ventana T1; concretar y pilotar Google Forms conforme al protocolo; preparar importación y recogida real reproducible.

**Preguntas para el tutor:** las de QUESTIONS_TUTOR; título, fases/horas y tecnologías presentadas ya no son alternativas abiertas sin un motivo de cambio posterior.


## Desarrollo posterior explícito — 23-11-2026

El usuario pide incorporar el acta completada y aclara TIPI10porpersona, selección empírica de ítems, duración mínima3meses y máximo12meses desde ruptura. [DEC-032–043](DECISIONS.md) registran T0 anterior, una observación por par, identidad, vía SEM, RAS, consulta UMA y aplazamiento de complementarios. Estos detalles son acuerdos posteriores, **no cláusulas del PDF**. Se mantiene título, siete objetivos, cuatro entregables, diez fases, stack y296horas previstas. La selección/SEM incrementa el trabajo de medida y debe acotarse dentro del presupuesto; no autoriza publicar datos ni sustituir el piloto por inferencia. El contrato v0.1 sigue como evidencia de ingeniería histórica; antes de datos reales se exige migración coherente con el protocolo.



## Confirmaciones de población y preparación ética — 24-11-2026

Por respuesta explícita del investigador:18+al inicio y al responder, recogida soloEspaña y todavía sin invitación/reclutamiento/piloto real. Se registranDEC-044/045; son desarrollo posterior del protocolo, no requisitos literales del PDF. La tarea institucional permaneceEn progreso con cuatro modelosPDF oficiales cumplimentados en68campos, guía/consulta y memoria/anexos. No se ha firmado o presentado y no consta aprobación. [Preparación del expediente](ethics/UMA_APPLICATION_PREPARATION_2026-11-24.md). Se mantienen los siete objetivos y296horas.

