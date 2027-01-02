# Plan de trabajo bajo el anteproyecto presentado

**Revisión de E0 · 02-01-2027.** Se incorporan ensayos de concurrencia, caída de proceso y recuperación del registro TEST. Para una eventual apertura falta acreditar la actualidad de las restauraciones mediante evidencia independiente del equipo local.

**Adenda F2–F3 · 02-01-2027 (DEC-078).** Ensayo técnico de captación y distribución individual en TEST, reproducible según el [manual E0](../04_formulario_y_custodia/E0_CAPTACION_Y_DISTRIBUCION_INVITACIONES.md). Pendientes la revisión del primer contacto, protocolo de retirada y conservación, permisos y decisión institucional. Sin incremento de participantes, cambio de horas ni cierre de F3.

**Corte vigente:** 30-12-2026 (`DEC-001`–`DEC-077`, ensayo `P4`, consolidación documental `R1` e infraestructura `F4` sobre `v0.2-hm`).  
**Marco rector:** [PROJECT_SCOPE.md](PROJECT_SCOPE.md) (10 fases y **296 horas previstas**, sin incluir presentación y defensa).  
**Calendario oficial UMA 2026–27 (`DEC-046`):** entrega/solicitud **8–19 de febrero de 2027**; informe del tutor hasta el 23 de febrero; defensa **8–18 de marzo** (alternativa 3.er llamamiento: entrega 2–15 de junio / defensa 5–16 de julio).  
**Estado de recogida:** **PRODUCCIÓN BLOQUEADA** (`0` participantes reales). El registro detallado de cortes anteriores (octubre–diciembre 2026) se conserva en [ROADMAP_HISTORIAL_2026.md](../08_archivo_historico/cortes_anteriores/ROADMAP_HISTORIAL_2026.md).

---

## 1. Estado actual por fases (`F1`–`F10`)

| Fase | Denominación presentada | Horas prev. | Estado (30-12-2026) | Evidencia completada y criterio pendiente de cierre |
| --- | --- | ---: | --- | --- |
| **F1** | Revisión bibliográfica y diseño metodológico | 35 | En progreso (diseño completo; falta ratificación) | 76 referencias, Estado del arte en borrador, escalas elegidas (`TIPI-SPA v2`, `ECR-12`, `RAS-7`), contrato `v0.2-hm` y jerarquía `Q` (`M05_025` / `M01` / `PLS` exploratorio). **Pendiente:** ratificación formal del tutor (`PEND-01`–`07`). |
| **F2** | Diseño del formulario | 30 | En progreso (ingeniería `TEST` cerrada en `P4`/`R1`) | Formulario A v1.2, custodia SQLite + OAuth solo lectura `TEST`, copias cifradas `.tfgbkp`, retiradas en 6 destinos, flujo `Forms → X (49 cols) / y`, 314 pruebas y maestros `R1`. **Pendiente:** cerrar `RSK-01`–`07`, autorización CEUMA/UMA/DPD, `PREPRODUCCION` OAuth y piloto humano. |
| **F3** | Recogida y preparación de datos | 40 | Bloqueado (`0` reales) | Pendiente de dictamen CEUMA, aprobación DPD/UMA, piloto humano y captación real (o ajuste explícito con el tutor si se prioriza febrero). |
| **F4** | Modelo de compatibilidad | 40 | En progreso técnico (ingeniería sintética `v0.2-hm` lista) | Implementado motor `F4` sobre `v0.2-hm` (`f4_hm.py`, `cli_f4.py`, `synthetic_hm.py`, 9 pruebas): `dummy`, `ridge`, `random_forest`, `gradient_boosting`, **`xgboost`** y `pls` exploratorio sobre `M05_025`/`M01`, con bootstrap por componentes, ablaciones e importancia OOF. **Pendiente:** ejecución congelada sobre datos reales autorizados. |
| **F5** | Análisis de variables y sesgos | 25 | Pendiente | Base de ablaciones e importancia OOF disponible en `f4_hm.py`. **Pendiente:** análisis de errores por edad, estado (`vigente`/`finalizada`), duración, selección de ítems `F1.19` en *train* y evaluación real. |
| **F6** | Experimento de atracción visual | 30 | Pendiente *(candidato a recorte febrero)* | Protocolo B (`DEC-069`: 40–80 personas, 1 foto, escala 1–5) incluido en `SOLICITUD_COMITE/`. Sin código en `src/tfg/vision/` ni recogida. |
| **F7** | Integración y matching | 20 | Pendiente *(versión mínima ranking directo si febrero)* | Carpeta `src/tfg/recommender/` reservada. Pendiente definir relevancia externa y alcance exacto con el tutor. |
| **F8** | Redes de Hopfield | 30 | Pendiente *(candidato a recorte febrero)* | Carpeta `src/tfg/hopfield/` reservada. |
| **F9** | Aplicación demostradora | 21 | Pendiente | Carpeta `app/` reservada para demo **Streamlit** conectada al predictor `F4`. |
| **F10** | Evaluación y memoria | 25 | En progreso documental | Cuatro capítulos con borradores parciales y mapa directo desde `docs/04_formulario_y_custodia/README.md`. **Pendiente:** redacción integrada, resultados, discusión y revisión académica. |
| **Total** | | **296** | | Horas planificadas; la infraestructura sintética no acredita trabajo científico con personas reales. |

---

## 2. Ruta crítica inmediata (enero–febrero 2027)

El cuello de botella actual **no es la ingeniería de custodia**, sino el cierre externo (tutor + CEUMA/DPD) y la ejecución de `F5`–`F10`:

1. **Cierre urgente con el tutor (primera semana de enero):** usar [QUESTIONS_TUTOR.md](QUESTIONS_TUTOR.md) y [RIESGOS_Y_CHECKLIST_APERTURA.md](../04_formulario_y_custodia/RIESGOS_Y_CHECKLIST_APERTURA.md) para:
   - Acordar convocatoria objetivo (febrero/marzo con recorte formal de `F6`/`F8` vs. junio/julio completo) y documentar cualquier cambio en `DECISIONS.md` y `PROJECT_SCOPE.md`.
   - Ratificar formalmente `PEND-01`–`07` (TIPI v1.2, reglas de incompletos/`Q14`/ediciones, criterio `H`/`M` `DEC-072`/`075`, `M05_025`/`M01`/`PLS` y 49 columnas).
   - Revisar situación de `SOLICITUD_COMITE/` (firmada el 21-12, anterior a `DEC-072` y v1.2) y respuesta de CEUMA/DPD.
2. **Avance técnico autónomo en paralelo (`v0.2-hm`):**
   - Completar **`F5`** (análisis de sesgos por edad/estado/duración, selección de ítems `F1.19` dentro de *train* y gráficos diagnósticos) sobre `f4_hm.py`.
   - Levantar **`F7` mínimo (ranking directo)** y **`F9` (demo Streamlit en `app/`)** conectados al modelo de `F4` usando datos sintéticos por defecto.
   - Cerrar reservas técnicas mínimas de `F2` que dependen solo del puesto (`RSK-01` NTFS en curso y `RSK-05` copia activa `TEST`), sin sobre-invertir en `RSK-02`/`03`/`04`/`07` antes de recibir requisitos de UMA/DPD.
3. **Memoria en paralelo (`F10`):** consolidar los capítulos independientes de datos reales (*Estado del arte*, *Metodología*, *Formulario y custodia* y *Arquitectura del sistema*) aprovechando los maestros `R1`.

---

## 3. Reglas de integridad vigentes

- **Sin fugas ni datos reales no autorizados:** mantener separación estricta T0/T1, particiones `person-disjoint` por componentes conexas y reserva bloque `0` intacta durante desarrollo.
- **No confundir ingeniería con resultados científicos:** los 323 tests automatizados y los benchmarks sintéticos (`v0.1` y `v0.2-hm`) validan ingeniería y reproducibilidad; no fundamentan conclusiones sobre parejas reales ni habilitan `PRODUCCION`.
- **Seguimiento en Notion:** reflejar cambios de fase/alcance únicamente tras acuerdos confirmados, sin duplicar bases existentes ([corte 27-12 en Notion](https://app.notion.com/p/443512f7b51281fb80e4c59257934372)).
