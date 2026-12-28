# Cuestiones abiertas para el tutor

**Corte vigente: 28-12-2026 (`DEC-071`–`DEC-073`).** Usar junto con la [agenda vigente en Notion](https://app.notion.com/p/405512f7b5128106bba2ea2193ed5dca) y el [corte del 27 de diciembre](https://app.notion.com/p/443512f7b51281fb80e4c59257934372).

---

## 1. Cuatro cierres prioritarios para la próxima reunión

A ~6 semanas de la ventana oficial de entrega (**8–19 de febrero de 2027**; informe del tutor hasta el 23 feb; defensa **8–18 de marzo**; alternativa 3.º llamamiento **2–15 jun / defensa 5–16 jul 2027**) con **0 participantes reales**, estos son los cuatro puntos que desbloquean la recogida y la recta final:

| # | Tema | Qué falta concretar / aprobar | Referencia |
| --- | --- | --- | --- |
| 1 | **Instrumentos e incompletos** | **Redacción principal decidida (`DEC-071`):** se mantiene la versión variada actual de Google Forms A (`RAS-7` y `TIPI-7`). Falta validar con el tutor la regla definitiva de incompletos y decidir si se corrige la tilde opcional `calido/a` → `cálido/a` en `TIPI-7`. | [PILOT_QA_20261219.md](../04_formulario_y_custodia/PILOT_QA_20261219.md) · [SCALES_AND_SCORING_GUIDE.md](../03_diseno_metodologico_y_datos/SCALES_AND_SCORING_GUIDE.md) |
| 2 | **Ratificación de $Q$ (`M05_025`) y `PLS-SEM`** | **Jerarquía decidida (`DEC-073`):** **`M05_025`** como `Q` principal (`0,75 × media + 0,25 × mín` en 0–100), **`M01`** (media 50/50) como *baseline* y **`PLS-SEM`** (`DEC-055`) como alternativa exploratoria. Falta ratificación formal del tutor para habilitar `q_sem` en ingesta real y acotar el rol de `R/lavaan`. | [target_candidates.py](../../src/tfg/data/target_candidates.py) · [PLS_Q_PREDICTION_PLAN.md](../06_modelos_y_variable_objetivo/PLS_Q_PREDICTION_PLAN.md) |
| 3 | **Ética A+B, inclusión H/M y apertura de Forms A** | Revisar y firmar la solicitud ética conjunta A+B (`DEC-069`), incorporar explícitamente el criterio de **parejas heterosexuales con roles `H`/`M` (`DEC-072`)** en `S02` y en los PDFs `01`/`02A`/`03A`, validar EIPD/RAT (incluido art. 9 RGPD y fotos de B), sustituir `TAB-2026-12-13-DRAFT` y definir manejo del botón «Enviar». | [ETHICS.md](../05_etica_y_privacidad/ETHICS.md) · [PILOT_QA_20261219.md](../04_formulario_y_custodia/PILOT_QA_20261219.md) |
| 4 | **Convocatoria 2027 y F6–F9** | Confirmar el estado real del trámite UMA y fijar convocatoria objetivo realista (febrero/marzo con ajuste explícito vs. junio/julio 2027). Aterrizar el problema objetivo del comparador genético (`F7.01`) y alcance de F6–F9. | [ROADMAP.md](ROADMAP.md) · [PROJECT_SCOPE.md](PROJECT_SCOPE.md) |

---

## 2. Estado consolidado del registro histórico `Q01`–`Q15`

No se reabren decisiones ya confirmadas (bilateralidad, parejas heterosexuales `H`/`M`, redacción actual Forms A, TIPI-SPA v2, Spanish ECR-12 orden 2023, RAS-7 Moral 2008 global, filtros 3/12 meses, España, 18+ inicio/respuesta, código permanente sin correo).

| ID | Pregunta original | Estado actual (28-12-2026) |
| --- | --- | --- |
| Q01 | Escala breve de Big Five | **Decidida (`DEC-036`, `DEC-062`, `DEC-071`):** TIPI-SPA v2 (10 ítems/persona) con la redacción vigente de Forms A; scoring en `scoring.py`. Pendiente regla de incompletos (y revisión opcional de tilde en `TIPI-7`). |
| Q02 | Instrumento breve de apego | **Decidida (`DEC-047`, `DEC-062`):** Spanish ECR-12 (orden 2023), referente general a relaciones anteriores, scoring en `scoring.py`. Pendiente regla de incompletos. |
| Q03 | Escala de satisfacción | **Decidida (`DEC-066`, `DEC-067`, `DEC-071`):** RAS-7 de Moral (2008) con la redacción variada vigente de Forms A (1–5, inversión `6 − x` en ítems 4 y 7). |
| Q04 | ¿Solo satisfacción o compromiso/confianza? | **Decidida (`DEC-035`, `DEC-037`):** solo satisfacción bilateral; compromiso y confianza quedan inactivos. |
| Q05 | Fórmula/pesos de $Q$ | **Decidida por el investigador (`DEC-073`), pendiente de ratificación del tutor (Cierre #2):** `M05_025` principal, `M01` baseline, `PLS-SEM` alternativa exploratoria. |
| Q06 | Longitud máxima razonable | **Parcial:** Forms A montado (80 preguntas, 27 pantallas, 29 ítems psicométricos/persona); falta medir tiempo real y fatiga móvil en piloto humano. |
| Q07 | Requisitos éticos/formales UMA | **Abierta (Cierre #3):** expediente conjunto A+B + EIPD/RAT preparados (`DEC-056`, `DEC-069`), pendientes de actualizar con `DEC-072`, firmas, presentación y resolución. |
| Q08 | Arquitectura concreta Modern Hopfield | **Diferida a F8 (`DEC-042`):** fijar antes catálogo, relevancia externa y baseline común. |
| Q09 | Referencia temporal T1 vigentes/finalizadas | **Decidida (`DEC-067`, `DEC-071`):** valoración global de la relación completa con la redacción variada de Forms A. Falta evaluar efecto de estado/duración/recuerdo en análisis. |
| Q10 | Población y elegibilidad | **Decidida (`DEC-039`, `DEC-044`, `DEC-045`, `DEC-072`):** España, 18+ al inicio y al responder, **parejas heterosexuales `H`/`M`**, mín. 3 meses, ruptura ≤ 12 meses. Falta explicitarlo en `S02`/ética y concretar canales de captación. |
| Q11 | Enlazar personas repetidas sin nombres | **Decidida (`DEC-034`, `DEC-059`, `DEC-060`):** código personal permanente sin correo + invitación por relación en custodia separada. Falta despliegue en entorno autorizado (`F2.07`). |
| Q12 | Referencia externa para rankings | **Diferida a F7 (`DEC-042`):** definir relevancia bilateral independiente antes de evaluar `EXP-008`/`EXP-009`. |
| Q13 | Respuestas incompletas de un miembro | **Abierta en detalle (Cierre #1/#2):** sin 7/7 ítems RAS en ambos miembros no hay `M05_025` ni imputación T1; falta ratificar regla formal de parciales. |
| Q14 | Una relación por par / episodios repetidos | **Decidida (`DEC-033`):** una observación por par no ordenado; detección implementada en `contract_hm.py` y `forms_hm.py`. |
| Q15 | Generalización prospectiva a desconocidos | **Acotada:** se reportará como hipótesis no validada en memoria y limitaciones (`F1.13`). |
