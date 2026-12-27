# Cuestiones abiertas para el tutor

**Corte vigente: 27-12-2026.** Usar junto con la [agenda vigente en Notion](https://app.notion.com/p/405512f7b5128106bba2ea2193ed5dca) y el [corte del 27 de diciembre](https://app.notion.com/p/443512f7b51281fb80e4c59257934372).

---

## 1. Cuatro cierres prioritarios para la próxima reunión

A ~6 semanas de la ventana oficial de entrega (**8–19 de febrero de 2027**; informe del tutor hasta el 23 feb; defensa **8–18 de marzo**) con **0 participantes reales**, estos son los cuatro puntos que desbloquean la recogida y la recta final:

| # | Tema | Qué falta concretar / aprobar | Referencia |
| --- | --- | --- | --- |
| 1 | **Copia única de instrumentos** | Resolver las diferencias de redacción en RAS-7 ítems 3 y 5 (copia del 18-12 vs. CSV del 19-12), revisar «Comprensiva, calido/a» en TIPI 7 y fijar la regla definitiva de incompletos. | [PILOT_QA_20261219.md](../04_formulario_y_custodia/PILOT_QA_20261219.md) · [SCALES_AND_SCORING_GUIDE.md](../03_diseno_metodologico_y_datos/SCALES_AND_SCORING_GUIDE.md) |
| 2 | **Regla principal de $Q$ y PLS-SEM** | Ratificar el estimando principal de $Q$ apoyándose en la sensibilidad sintética `v043` (`M00`–`M10` y AFC ordinal `lavaan`) y definir si PLS-SEM (`DEC-055`) actúa como predictor principal o comparador junto a los baselines supervisados (incl. XGBoost). | [PLS_Q_PREDICTION_PLAN.md](../06_modelos_y_variable_objetivo/PLS_Q_PREDICTION_PLAN.md) · [target_candidates.py](../../src/tfg/data/target_candidates.py) |
| 3 | **Ética A+B y apertura de Forms A** | Revisar y firmar la solicitud ética conjunta A+B (`DEC-069`), validar EIPD/RAT y exposición/borrado de fotos con DPD/CEUMA, sustituir `TAB-2026-12-13-DRAFT` y definir cómo gestionar el botón «Enviar» en salidas/negativa de Forms A. | [ETHICS.md](../05_etica_y_privacidad/ETHICS.md) · [PILOT_QA_20261219.md](../04_formulario_y_custodia/PILOT_QA_20261219.md) |
| 4 | **Viabilidad febrero 2027 y F6–F9** | Confirmar el estado real del trámite UMA y evaluar con realismo si se alcanza muestra real + Estudio B + memoria para febrero 2027 (o acordar ajustes explícitos de alcance/convocatoria). Aterrizar el problema objetivo del comparador genético (`F7.01`) y alcance de F6–F9. | [ROADMAP.md](ROADMAP.md) · [PROJECT_SCOPE.md](PROJECT_SCOPE.md) |

---

## 2. Estado consolidado del registro histórico `Q01`–`Q15`

No se reabren decisiones ya confirmadas (bilateralidad, TIPI-SPA v2, Spanish ECR-12 orden 2023, RAS-7 Moral 2008 global, filtros 3/12 meses, España, 18+ inicio/respuesta, código permanente sin correo).

| ID | Pregunta original | Estado actual (27-12-2026) |
| --- | --- | --- |
| Q01 | Escala breve de Big Five | **Decidida (`DEC-036`, `DEC-062`):** TIPI-SPA v2 (10 ítems/persona), scoring en `scoring.py`. Pendiente revisar errata menor en TIPI 7 y regla de incompletos. |
| Q02 | Instrumento breve de apego | **Decidida (`DEC-047`, `DEC-062`):** Spanish ECR-12 (orden 2023), referente general a relaciones anteriores, scoring en `scoring.py`. Pendiente regla de incompletos. |
| Q03 | Escala de satisfacción | **Decidida (`DEC-066`, `DEC-067`):** RAS-7 de Moral (2008) adaptada a toda la relación (1–5, inversión `6 − x` en ítems 4 y 7). Pendiente conciliar redacción ítems 3 y 5. |
| Q04 | ¿Solo satisfacción o compromiso/confianza? | **Decidida (`DEC-035`, `DEC-037`):** solo satisfacción bilateral; compromiso y confianza quedan inactivos. |
| Q05 | Fórmula/pesos de $Q$ | **Abierta (Cierre #2):** `M00`–`M10` y PLS-SEM (`DEC-055`) preparados; falta ratificar estimando principal y sensibilidad. |
| Q06 | Longitud máxima razonable | **Parcial:** Forms A montado (80 preguntas, 27 pantallas, 29 ítems psicométricos/persona); falta medir tiempo real y fatiga móvil en piloto humano. |
| Q07 | Requisitos éticos/formales UMA | **Abierta (Cierre #3):** expediente conjunto A+B + EIPD/RAT preparados (`DEC-056`, `DEC-069`), pendientes de firmas, presentación y resolución. |
| Q08 | Arquitectura concreta Modern Hopfield | **Diferida a F8 (`DEC-042`):** fijar antes catálogo, relevancia externa y baseline común. |
| Q09 | Referencia temporal T1 vigentes/finalizadas | **Decidida (`DEC-067`):** valoración global de la relación completa (retirada la ventana de 30 días y tarjeta común). Falta evaluar efecto de estado/duración/recuerdo en análisis. |
| Q10 | Población y elegibilidad | **Decidida (`DEC-039`, `DEC-044`, `DEC-045`):** España, 18+ al inicio y al responder, mín. 3 meses, ruptura ≤ 12 meses. Falta concretar canales de captación. |
| Q11 | Enlazar personas repetidas sin nombres | **Decidida (`DEC-034`, `DEC-059`, `DEC-060`):** código personal permanente sin correo + invitación por relación en custodia separada. Falta despliegue en entorno autorizado (`F2.07`). |
| Q12 | Referencia externa para rankings | **Diferida a F7 (`DEC-042`):** definir relevancia bilateral independiente antes de evaluar `EXP-008`/`EXP-009`. |
| Q13 | Respuestas incompletas de un miembro | **Abierta en detalle (Cierre #1/#2):** sin ambas satisfacciones no hay target principal ni imputación T1; falta ratificar regla formal de parciales. |
| Q14 | Una relación por par / episodios repetidos | **Decidida (`DEC-033`):** una observación por par no ordenado; detección implementada en `contract_hm.py` y `forms_hm.py`. |
| Q15 | Generalización prospectiva a desconocidos | **Acotada:** se reportará como hipótesis no validada en memoria y limitaciones (`F1.13`). |
