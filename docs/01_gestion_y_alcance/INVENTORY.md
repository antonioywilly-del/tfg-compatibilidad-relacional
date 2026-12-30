# Inventario inicial y precedencia

**Actualización de estado y precedencia — 30-12-2026 (`DEC-069`–`DEC-077`, P4, R1, F4 sintético y limpieza documental):** el marco vigente es el [anteproyecto presentado V2.1](PROJECT_SCOPE.md) (`MANUAL/Entregables/Anteproyecto/Anteproyecto_AntonioVera_V2_1_signed.pdf`) junto con las decisiones registradas hasta `DEC-077` (Formulario A v1.2, parejas heterosexuales `H`/`M`, `M05_025` principal provisional / `M01` baseline / `PLS-SEM` exploratorio y matriz `X` de **49 columnas**). El repositorio Git/GitHub privado (`antonioywilly-del/tfg-compatibilidad-relacional`) excluye `MANUAL/`, copias cifradas `.tfgbkp`/`.tfgkey`/`.tfgprot`, credenciales, testigos, PDFs, Excels y datos sensibles, y contiene:
- El prototipo sintético aislado `v0.1` (`src/tfg/cli.py`).
- El contrato real `v0.2-hm`, el gestor completo de custodia (`P1`–`P4`, **314 pruebas** + 15 subpruebas) y el motor de modelado **F4 sobre `v0.2-hm`** (`synthetic_hm.py`, `f4_hm.py`, `cli_f4.py`, **9 pruebas** → **323 casos recolectados en total**; producción bloqueada, `0` participantes reales).
- El inventario técnico detallado de formulario y custodia en [R1_INVENTARIO_Y_VIGENCIA.md](../04_formulario_y_custodia/R1_INVENTARIO_Y_VIGENCIA.md).

**Auditoría bibliográfica (15-10-2026 → 30-12-2026):** los PDFs originales (incluidos los dos PDFs de Renau 2013 TIPI-SPA trasladados desde `docs/`) viven bajo `MANUAL/Bibliografía/` (fuera de Git); el catálogo suma **76 referencias** en Notion y en [catalog.json](../02_bibliografia_y_estado_del_arte/catalog.json). Ver [AUDIT.md](../02_bibliografia_y_estado_del_arte/AUDIT.md), [REFERENCES.md](../02_bibliografia_y_estado_del_arte/REFERENCES.md) y [movements.json](../02_bibliografia_y_estado_del_arte/movements.json).

---

## Registro histórico del inventario inicial (27-09-2026)

Antes de la primera iteración existían únicamente un DOCX (archivado ahora en `MANUAL/Entregables/Anteproyecto/historico/Contexto_y_Plan_TFG_IA_Compatibilidad.docx`) y ocho PDFs iniciales en `Bibliografía/`, sin `.git`, código, entorno Python, tests ni `AGENTS.md`:

| Material preexistente | Aporte para fases futuras | Estado |
| --- | --- | --- |
| `Contexto_y_Plan_TFG_IA_Compatibilidad.docx` | Plan histórico y estructura posible de memoria | Archivado en `MANUAL/Entregables/Anteproyecto/historico/` (excluido de Git) |
| `Attribute-Aware Convolutional Neural Networks for Facial Beauty Prediction.pdf` | CNN de atractivo agregado | Resumen revisado; no equivale a atracción individual |
| `CCR_A_Content-Collaborative_Reciprocal_Recommender.pdf` | Recomendación recíproca y *cold start* | Resumen revisado |
| `DCRS a deep contrast reciprocal recommender system.pdf` | Interés y atractivo en espacio latente | Resumen revisado |
| `HOPFIELD NETWORKS IS ALL YOU NEED.pdf` | Memoria asociativa moderna | Resumen revisado; lectura técnica pendiente |
| `ImRec Learning Reciprocal Preferences Using Images.pdf` | Preferencias visuales personalizadas | Resumen revisado |
| `Reciprocal Recommender Systems Analysis of state-of-art literature.pdf` | Revisión de reciprocidad | Resumen revisado |
| `Recommending people to people the nature of reciprocal recommenders with a case study in online dating.pdf` | Naturaleza recíproca de recomendar personas | Resumen revisado |
| `RECON A Reciprocal Recommender for Online Dating.pdf` | Baseline conceptual recíproco | Resumen revisado |

## Conflictos resueltos frente al DOCX inicial

El DOCX antiguo proponía 50–100 personas, compatibilidad 0–1 artificial y fotografía dentro del predictor tabular. El marco vigente establece **250–400 relaciones reales** en el Estudio A (`PROJECT_SCOPE`), parejas heterosexuales `H`/`M` (`DEC-072`), predictores tabulares T0 (49 columnas), satisfacción global T1 con RAS-7 Moral 2008 (`DEC-066`/`DEC-067`), `M05_025` principal provisional (`DEC-073`) y un **Estudio B visual independiente de 40–80 personas** (`DEC-069`, sujeto a revisión de alcance con tutor). Prevalece el marco vigente.
