# Documentación del TFG

**Predicción de Compatibilidad Relacional y Recomendación de Emparejamientos mediante Aprendizaje Automático Multimodal** · Corte vigente: **27-12-2026** (`DEC-001`–`DEC-070`, `F4.01`).

La carpeta `docs/` está organizada en **8 bloques numerados** que siguen el orden natural del proyecto, desde el alcance y el marco teórico hasta la recogida, el modelado, los experimentos y el archivo histórico.

---

## Mapa general de carpetas

| Carpeta | Qué contiene | Documentos clave para empezar |
| --- | --- | --- |
| [`01_gestion_y_alcance/`](01_gestion_y_alcance/) | Marco del anteproyecto, planificación por fases (`F1`–`F10`), decisiones, tareas F2, reuniones con el tutor y seguimiento en Notion. | [PROJECT_SCOPE.md](01_gestion_y_alcance/PROJECT_SCOPE.md) · [ROADMAP.md](01_gestion_y_alcance/ROADMAP.md) · [DECISIONS.md](01_gestion_y_alcance/DECISIONS.md) · [QUESTIONS_TUTOR.md](01_gestion_y_alcance/QUESTIONS_TUTOR.md) · [F2_TASKS.md](01_gestion_y_alcance/F2_TASKS.md) |
| [`02_bibliografia_y_estado_del_arte/`](02_bibliografia_y_estado_del_arte/) | Catálogo de 76 referencias, borrador del Estado del arte, fichas críticas, comparaciones de escalas (`F1.02`–`F1.04`) y síntesis SEM/PLS. | [REFERENCES.md](02_bibliografia_y_estado_del_arte/REFERENCES.md) · [STATE_OF_THE_ART.md](02_bibliografia_y_estado_del_arte/STATE_OF_THE_ART.md) · [SEM_PLS_UPDATE_2026-12-07.md](02_bibliografia_y_estado_del_arte/SEM_PLS_UPDATE_2026-12-07.md) · [AUDIT.md](02_bibliografia_y_estado_del_arte/AUDIT.md) |
| [`03_diseno_metodologico_y_datos/`](03_diseno_metodologico_y_datos/) | Contrato operativo del dataset (`v0.2-hm`), guía de escalas y scoring (`TIPI`, `ECR-12`, `RAS-7`), reglas temporales (`DEC-039`/`DEC-067`), elegibilidad, identidad sin fugas y selección de ítems (`F1.19`). | [DATASET.md](03_diseno_metodologico_y_datos/DATASET.md) · [SCALES_AND_SCORING_GUIDE.md](03_diseno_metodologico_y_datos/SCALES_AND_SCORING_GUIDE.md) · [F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md](03_diseno_metodologico_y_datos/F1_20_TEMPORAL_WINDOW_AND_ELIGIBILITY.md) · [IDENTITY_AND_SPLIT_PROTOCOL.md](03_diseno_metodologico_y_datos/IDENTITY_AND_SPLIT_PROTOCOL.md) |
| [`04_formulario_y_custodia/`](04_formulario_y_custodia/) | Diseño de Google Forms A (`S00`–`S19` sin `S18`), resultados del QA técnico del 19-12, custodia de códigos sin correo (`DEC-059`/`DEC-060`) y los 4 JSON de `esquemas_piloto/` usados por `src/tfg/` y `pytest`. | [FORM_DESIGN.md](04_formulario_y_custodia/FORM_DESIGN.md) · [PILOT_QA_20261219.md](04_formulario_y_custodia/PILOT_QA_20261219.md) · [CUSTODIA_CODIGOS.md](04_formulario_y_custodia/CUSTODIA_CODIGOS.md) · [GOOGLE_FORM_PILOT_STRUCTURE.md](04_formulario_y_custodia/GOOGLE_FORM_PILOT_STRUCTURE.md) |
| [`05_etica_y_privacidad/`](05_etica_y_privacidad/) | Expediente ético conjunto A+B (`DEC-069`), cribado EIPD y riesgos, ficha RAT para DPD UMA, aviso por capas y protocolo de gestión de datos. | [ETHICS.md](05_etica_y_privacidad/ETHICS.md) · [EIPD_AND_RISK_ASSESSMENT.md](05_etica_y_privacidad/EIPD_AND_RISK_ASSESSMENT.md) · [RECORD_OF_PROCESSING_ACTIVITIES.md](05_etica_y_privacidad/RECORD_OF_PROCESSING_ACTIVITIES.md) · [LAYERED_NOTICE_AND_FORMS_CONSENT.md](05_etica_y_privacidad/LAYERED_NOTICE_AND_FORMS_CONSENT.md) |
| [`06_modelos_y_variable_objetivo/`](06_modelos_y_variable_objetivo/) | Definición y alternativas de $Q$, modelos SEM/AFC diádicos (`Ωnyx`/`lavaan` y `tfg.sem`), plan de predicción PLS-SEM (`DEC-055`) y mapa teórico de constructos e hipótesis candidatas. | [PLS_Q_PREDICTION_PLAN.md](06_modelos_y_variable_objetivo/PLS_Q_PREDICTION_PLAN.md) · [SEM_MODEL.md](06_modelos_y_variable_objetivo/SEM_MODEL.md) · [SEM_DYADIC_HM.md](06_modelos_y_variable_objetivo/SEM_DYADIC_HM.md) · [F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md](06_modelos_y_variable_objetivo/F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md) |
| [`07_arquitectura_y_experimentos/`](07_arquitectura_y_experimentos/) | Arquitectura de software (`v0.2-hm` + `v0.1` aislada), plan experimental `EXP-001`–`009`, protocolo de evaluación y congelación, sesgos y delimitación de fases `F6`–`F8` (visual, matching y Modern Hopfield). | [ARCHITECTURE.md](07_arquitectura_y_experimentos/ARCHITECTURE.md) · [EXPERIMENTS.md](07_arquitectura_y_experimentos/EXPERIMENTS.md) · [EVALUATION_AND_FREEZE_PLAN.md](07_arquitectura_y_experimentos/EVALUATION_AND_FREEZE_PLAN.md) · [BIAS_AND_GENERALIZATION_PLAN.md](07_arquitectura_y_experimentos/BIAS_AND_GENERALIZATION_PLAN.md) |
| [`08_archivo_historico/`](08_archivo_historico/) | Documentos sustituidos por decisiones posteriores (`DEC-049`–`DEC-070`): diseños antiguos de dataset, ventana de 30 días retirada, entregas parciales de Forms, cortes previos y reuniones de oct–nov. | [08_archivo_historico/README.md](08_archivo_historico/README.md) |

---

## Reglas rápidas de mantenimiento
- **No mover ni borrar** los 4 archivos JSON de `04_formulario_y_custodia/esquemas_piloto/`: los importan directamente `src/tfg/data/forms_hm.py`, `tools/qa_forms_pilot.py` y `tests/test_satisfaccion_global.py`.
- **Nunca guardar datos personales, fotografías, códigos reales ni PDFs firmados** dentro de `docs/` ni en Git (ver [`.gitignore`](../.gitignore)).
