# Alcance del anteproyecto presentado

**Adenda 02-01-2027 · DEC-078.** Se incorpora por petición del investigador el [manual E0](../04_formulario_y_custodia/E0_CAPTACION_Y_DISTRIBUCION_INVITACIONES.md) de ensayo administrativo offline. La ampliación propuesta de DEC-059 queda pendiente de ratificación. Se mantienen los objetivos, fases, horas y tecnologías del anteproyecto.

**Referencia vigente incorporada el 15-10-2026** por indicación explícita del usuario: todo el trabajo se mantiene bajo el anteproyecto presentado V2.1. Este documento recoge sus compromisos originales sin alterar el alcance por iniciativa propia y resume las decisiones operativas posteriores registradas en [DECISIONS.md](DECISIONS.md) (hasta `DEC-077`, corte 30-12-2026).

Seguimiento en Notion: [alcance presentado](https://app.notion.com/p/3fa512f7b51281ed91faee1dec0d8aa6) y [roadmap](https://app.notion.com/p/fdabdab51d2e40909540f776e6acb922).

---

## 1. Fuente y precedencia

- **Copia local íntegra (excluida de Git):** `MANUAL/Entregables/Anteproyecto/Anteproyecto_AntonioVera_V2_1_signed.pdf` (mismo SHA-256 que el original `D:/DESCARGAS_OPERA/Anteproyecto_AntonioVera_V2_1_signed.pdf`).
- **SHA-256 verificado:** `6e297d924ac44980a77a92ea409a418ba64205fa3fd83711d1fafc640ec2ee1b`.
- **Contenido:** 6 páginas revisadas por extracción y visualmente (contenido sustantivo en pp. 1–5; pie en p. 6).
- **Estado conocido:** **presentado**, según declaración del usuario (no implica aprobación administrativa ni verificación criptográfica de firma).
- **Precedencia:** mientras el usuario y el tutor no comuniquen una modificación explícita, este PDF gobierna objetivos, entregables, fases, presupuesto horario y tecnologías. Los borradores previos (`Contexto_y_Plan_TFG_IA_Compatibilidad.docx`, `Anteproyecto_AntonioVera_V1.docx`) son antecedentes archivados en `MANUAL/Entregables/Anteproyecto/historico/`. Las indicaciones administrativas de la plantilla no son órdenes operativas para el agente.

---

## 2. Identificación y objetivo general

- **Título:** Predicción de Compatibilidad Relacional y Recomendación de Emparejamientos mediante Aprendizaje Automático Multimodal.
- **Título en inglés:** Prediction of Relational Compatibility and Matchmaking Recommendation Using Multimodal Machine Learning.
- **Titulación:** Grado en Ingeniería Informática, Universidad de Málaga. Trabajo individual.
- **Tutor:** Francisco de Asís Fernández Navarro (p. 1).
- **Objetivo general:** diseñar y evaluar un sistema de IA que estime calidad relacional esperada usando información anterior al inicio de una relación y emplear esa estimación para recomendar posibles emparejamientos (p. 2). La generalización desde relaciones históricas a desconocidos debe evaluarse y discutirse; no se da por acreditada.

---

## 3. Objetivos específicos (`OBJ-01`–`OBJ-07`)

| ID | Compromiso del anteproyecto (pp. 2–3) | Cobertura actual / evidencia pendiente (30-12-2026) |
| --- | --- | --- |
| `OBJ-01` | Dataset original de relaciones reales mediante formulario, separando variables iniciales y resultados posteriores | Formulario A v1.2, custodia SQLite y contrato `v0.2-hm` validados en `TEST` (`P4`/`R1`); **recogida real pendiente** (`0` reales). |
| `OBJ-02` | Representación de personalidad, valores, intereses, proyecto vital, hábitos, expectativas, preferencias y características del par | 50 derivados T0 → **49 columnas** (`matriz_hm.py`) y linaje auditado; validación científica con reales pendiente. |
| `OBJ-03` | Comparar modelos supervisados adecuados a datos pequeños: regresión regularizada, Random Forest, Gradient Boosting | Implementado `F4` sobre `v0.2-hm` (`Dummy`, `Ridge`, `RF`, `GB`, **`XGBoost`** + `PLS` exploratorio) con datos sintéticos; evaluación real pendiente. |
| `OBJ-04` | Ablaciones, interpretabilidad y sesgos por edad/generación, selección y retrospectividad | Ablaciones por 10 bloques T0 e importancia OOF implementadas en `f4_hm.py`; análisis de sesgos `F5` y evaluación real pendientes. |
| `OBJ-05` | Experimento complementario de atracción visual mediante CNN con transferencia; estudiar combinación con compatibilidad | Concretado en Estudio B (`DEC-069`: 40–80 personas, 1 foto); `src/tfg/vision/` pendiente (sujeto a revisión de alcance con tutor). |
| `OBJ-06` | Comparar ranking directo, combinación, Modern Hopfield y matching bipartito cuando proceda | `src/tfg/recommender/` y `src/tfg/hopfield/` pendientes (sujetos a revisión de alcance y relevancia externa). |
| `OBJ-07` | Aplicación sencilla: introducir características de una persona y obtener candidatos ordenados | `app/` reservada; demo **Streamlit** pendiente. |

La introducción fija aproximadamente **250–400 relaciones reales** (p. 2). Atracción visual y Hopfield son experimentales y no se presupone que mejoren el sistema; matching bipartito queda condicionado a que resulte apropiado.

---

## 4. Entregables (`ENT-01`–`ENT-04`)

| ID | Entregable presentado (p. 3) | Criterio de seguimiento |
| --- | --- | --- |
| `ENT-01` | Dataset experimental anonimizado y herramientas: formulario, variables, features y validación | Herramientas y custodia listas en `TEST`; faltan datos reales y preparación de entrega anonimizada conforme a protocolo. |
| `ENT-02` | Repositorio con compatibilidad, atracción visual, matching, Hopfield, evaluación y demo | Repositorio privado activo (`antonioywilly-del/tfg-compatibilidad-relacional`); custodia, contrato `v0.2-hm` y `F4` sintético implementados; `F5`–`F9` pendientes. |
| `ENT-03` | Demo funcional que reciba perfil y obtenga emparejamientos | Implementación en Streamlit (`app/`) pendiente. |
| `ENT-04` | Memoria con estado del arte, método, experimentos, resultados, sesgos, limitaciones y conclusiones | Borradores parciales y documentación `R1` lista para volcar; redacción final y resultados empíricos pendientes. |

«Anonimizado» no convierte automáticamente los códigos de trabajo en anonimato ni implica publicación abierta. Durante el desarrollo rige seudonimización estricta sin subir participantes ni fotos a Git o Notion.

---

## 5. Método, fases, presupuesto y entorno presentado

- **Metodología (pp. 3–4):** iterativa, incremental y experimental; sintéticos para validar arquitectura antes de reales; separación estricta T0/T1 y splits *person-disjoint*; baselines, métricas objetivas y reproducibilidad documentada.
- **Entorno tecnológico (p. 5):** Python, NumPy/Pandas, scikit-learn y **XGBoost**, PyTorch/Torchvision, Matplotlib, Streamlit, VS Code, Notion, Git/GitHub y **Google Forms**. FastAPI y LightGBM no son requisitos de la propuesta presentada.
- **Diez fases y 296 horas previstas (p. 4, excluyendo presentación y defensa):**

| Fase | Denominación | Horas previstas |
| --- | --- | ---: |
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
| **Total** | **Planificadas (no equivalen a horas realizadas)** | **296** |

---

## 6. Evolución operativa posterior al anteproyecto (`DEC-028`–`DEC-077`)

Todas las decisiones siguientes son desarrollos operativos explícitos del investigador posteriores al PDF (sin modificar los 7 objetivos, 4 entregables, 10 fases ni 296 horas mientras no se acuerde un cambio formal con el tutor):

| Periodo | Decisiones | Resumen del desarrollo operativo (fuera del texto literal del PDF) |
| --- | --- | --- |
| 15-10-2026 | `DEC-028`–`031` | Adopción formal del anteproyecto V2.1, título, 10 fases/296 horas y stack tecnológico. |
| 23–24 nov | `DEC-032`–`045` | Acta con tutor: T0 anterior, una observación por par (`Q14`), `TIPI-SPA` 10 ítems, duración mínima **3 meses**, ruptura **≤ 12 meses**, vía SEM/RAS-7, población adulta **18+** al inicio y al responder, recogida solo en **España**, preparación expediente UMA. |
| 02–05 dic | `DEC-046`–`050` | Calendario oficial confirmado (entrega **8–19 feb 2027**, informe tutor 23 feb, defensa **8–18 mar 2027**); incorporación de **Spanish ECR-12** (`DEC-047`); prototipo SEM ordinal (`DEC-048`); representación distinguible `H`/`M` (`DEC-049`) y especificación SEM diádica (`DEC-050`). |
| 06–13 dic | `DEC-051`–`057` | Marco teórico y plan exploratorio **PLS-SEM** (`DEC-051`–`053`, `DEC-055`); estructura de Google Forms A (`DEC-054`, `DEC-057`); cribado EIPD, ficha RAT y consentimiento por capas (`DEC-056`). |
| 14–19 dic | `DEC-058`–`069` | Código personal permanente sin correo y custodia separada (`DEC-059`/`060`); construcción completa de Forms A `S00`–`S19` sin `S18` (`DEC-068`); **RAS-7 de Moral (2008)** (`DEC-066`) valorando la **relación completa** sin ventana fija de 30 días (`DEC-067`); concreción de `OBJ-05` en Estudio B independiente de **40–80 personas**, 1 foto, escala 1–5 y borrado al cierre (`DEC-069`). |
| 27–28 dic | `DEC-070`–`073` | Repositorio Git limpio, aislamiento de CLI `v0.1` e integración del contrato `v0.2-hm` (`DEC-070`); redacción variada de Forms A adoptada como principal (`DEC-071`); Estudio A circunscrito a **parejas heterosexuales `H`/`M`** (`DEC-072`, revisar `S02`, expediente ético y art. 9 RGPD); jerarquía provisional de $Q$: **`M05_025` principal**, **`M01` baseline** y **`PLS-SEM` exploratorio** (`DEC-073`, pendiente de ratificación del tutor). |
| 29–30 dic | `DEC-074`–`077` | Revisión de 5 enunciados TIPI en Formulario A v1.2 (`DEC-074`), criterio `H`/`M` informado en invitación/`S00`–`S02` sin `A05b` (`DEC-075`), separación A/B (`DEC-076`), reordenación final 25 Salida / 26 Consulta / 27 Gracias (`DEC-077`) y cierre técnico `P4` + documentación `R1` (49 columnas). |

---

## 7. Decisiones todavía abiertas (pendientes de ratificación o acuerdo)

- Ratificación formal del tutor sobre `PEND-01`–`07` (enunciados TIPI v1.2, regla de incompletos/`Q14`/ediciones, criterio `H`/`M`, jerarquía `M05_025`/`M01`/`PLS`, 49 columnas y `A48`).
- Resolución ética CEUMA y conformidad UMA/DPD (incluido art. 9 RGPD y plazos de conservación) sobre la solicitud vigente (`MANUAL/Comite etica/SOLICITUD_COMITE/`).
- Posible ajuste formal de alcance para la convocatoria de febrero/marzo 2027 (p. ej., posponer `F6` y `F8` a trabajo futuro y acotar `F3`/`F7`), siempre sujeto a acuerdo explícito con el tutor.
