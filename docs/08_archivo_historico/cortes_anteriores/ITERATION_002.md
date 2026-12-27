# Informe de la segunda iteración — revisión bibliográfica

Fecha: 2026-10-15. Encargo: auditar, clasificar, ampliar y reorganizar bibliografía, contrastando el adjunto con el anteproyecto presentado.

## ESTADO ACTUAL

Entrega de auditoría y ampliación dirigida preparada, organizada y verificada. Se conserva el alcance principal de calidad relacional con 250–400 relaciones; el usuario lo ratificó expresamente ante el adjunto antiguo. Hay 42 referencias científicas, 34 PDF y ocho enlaces con PDF pendiente. F1/F2 continúan abiertas por instrumentos y protocolo.

## TRABAJO REALIZADO

Inventario de 15 PDF, detección de duplicados, extracción y revisión focalizada de métodos/resultados/discusión; búsqueda de cinco candidatos por cada una de siete áreas, verificación de metadatos y selección de 27 incorporaciones. Descarga de 19 copias públicas, clasificación en una sola carpeta por artículo, conservación de hashes y retirada de las copias temporales redundantes después de verificar el destino. Elaboración de 42 fichas, diagnóstico de cobertura, correcciones y recomendaciones.

En Notion se actualizaron las diez fichas existentes y se crearon 32; el catálogo consultado devuelve 42 sin duplicados por DOI. Se verificaron por lectura de vuelta los cuerpos de las 32 fichas nuevas y las diez actualizadas, el informe y el dashboard. La tarea bibliográfica está en Revisión. No se subieron PDF, fotografías ni microdatos de participantes.

## DECISIONES INCORPORADAS

Se ratifica DEC-028: prevalece el anteproyecto presentado. CSI pasa de secundario a principal por su relación con la etiqueta de satisfacción, sin dar por elegida la escala ni la fórmula bilateral. Se separan reciprocidad, ranking, asignación máxima, estabilidad y memoria Modern Hopfield. Las interpretaciones corregidas quedan en las fichas; no se cambian las fases, el presupuesto de 296 horas ni las decisiones científicas provisionales.

## DECISIONES PENDIENTES

Versión española y permiso de instrumentos, instrucciones retrospectivas, scoring y faltantes; target y agregación, ventana T1 de relaciones actuales/finalizadas, identidad entre relaciones y procedimiento institucional. Protocolo visual, adaptación por historial y etiquetas independientes de ranking/matching. Ocho textos completos pendientes de descarga y lectura; el cuerpo chino de Li–Huang requiere revisión lingüística. No se afirma revisión sistemática exhaustiva ni reproducción de los experimentos publicados.

## ARCHIVOS CREADOS/MODIFICADOS

- Entregables: `docs/bibliography/AUDIT.md`, `CRITICAL_REVIEWS.md`, `SEARCH_AND_SELECTION.md`, `METHODOLOGY_AND_PRIORITIES.md`, `catalog.json`, `search_screening.json`, `movements.json`, `verification.json`, `notion_sync.json` y `notion_verification.json`.
- Biblioteca: siete carpetas principales numeradas, Secundario y Pendiente de revisar; 15 originales movidos conservando bytes, 19 PDF nuevos, ocho accesos oficiales y dos accesos normativos separados del cómputo científico. `Bibliografía/README.md` explica la organización; toda la biblioteca permanece excluida de Git.
- Herramientas de auditoría: `scripts/audit_bibliography.py`, `fetch_bibliography_metadata.py`, `download_bibliography.py`, `build_bibliography_review.py`, `verify_bibliography_review.py`. Extracciones y resultados brutos se conservan localmente en `tmp/bibliography_review/`, excluido de Git.
- Trazabilidad: README, REFERENCES, INVENTORY, ROADMAP, DECISIONS y NOTION_SETUP actualizados. Sin cambios en `src`, `configs` o `tests`.

## EXPERIMENTOS EJECUTADOS

No se entrenaron modelos ni se repitieron experimentos científicos. Se ejecutó la comprobación de conservación/unicidad/cobertura bibliográfica. La auditoría existente `verify_run.py` volvió a confirmar regeneración sintética idéntica, manifiestos, particiones y hashes de la ejecución previa: 300 relaciones, 180 ajustes ya registrados y 10.800 predicciones exteriores. Esta comprobación no convierte la bibliografía ni los sintéticos en evidencia sobre personas reales. No se añadieron pruebas que reflejen únicamente cambios documentales.

## RESULTADOS

15/15 originales conservados íntegramente, cero duplicados de PDF dentro de la biblioteca y cero DOI duplicados en el catálogo. 35 candidatos cribados, 27 nuevas referencias seleccionadas, 39 principales y tres secundarias. Se añadieron 19 PDF; ocho referencias mantienen descarga pendiente. La biblioteca final tiene 34 PDF y cada artículo tiene un único destino. Normativa/procedimiento: RGPD y CEUMA registrados aparte, sin contarlos como artículos científicos.

Correcciones principales: Großmann estudia 192 personas, no 192 parejas, y no empieza con desconocidos; Joel no acredita un 45% para T0 del TFG; el corrigendum de Palomares incorpora a James Neve; Li–Chan y Li–Huang son trabajos diferentes; ImRec requiere historial incluso en su cold start; las cifras del preprint y la publicación de Kapoor difieren. Las fuentes y límites concretos están en las fichas.

## RIESGOS DETECTADOS

Generalización histórica a desconocidos sin validar, recuerdo retrospectivo y supervivencia; muestra efectiva menor que el número de filas; preprocesamiento/identidades/historial con acceso al test; métricas de recomendación con relevancia desconocida; evaluación circular de matching sobre sus propios scores; confusión entre CNN de belleza y gustos personales; insuficiencia de datos para siamesas/grafos; función de energía o atención interpretada como garantía de asignación óptima. Ocho PDF no accesibles en esta entrega y versiones preprint identificadas. Instrumentos españoles y privacidad requieren cierre propio.

## SIGUIENTES 3 PASOS

1. Preparar las decisiones metodológicas para el tutor con las referencias prioritarias: target, escalas españolas, ventana T1, reconstrucción T0, identidades y procedimiento UMA.
2. Cerrar protocolo y formulario privado, versionar scoring y realizar un piloto que mida carga y comprensión.
3. Congelar plan de análisis e incorporar datos reales; empezar por baselines tabulares y mantener visual, matching y Modern Hopfield en sus fases previstas.

## PREGUNTAS PARA EL TUTOR

1. ¿Qué escala española y qué ventana temporal se usarán para satisfacción de relaciones actuales y finalizadas? ¿Qué agregación bilateral se acepta como definición operacional y qué sensibilidad debe informarse?
2. ¿Cómo se justificará reconstruir características T0 y qué conclusiones se permitirán al pasar de parejas ya formadas a recomendaciones para desconocidos?
3. ¿Se admitirán varias relaciones por persona y cómo se mantendrá una identidad seudonimizada que permita validar sin solapamientos?
4. ¿Qué procedimiento institucional, base/condiciones de tratamiento y medidas de retirada/conservación aplican al cuestionario y al experimento de fotografías?
5. ¿Qué etiqueta independiente permitirá evaluar ranking y combinación multimodal, y qué papel concreto de memoria/reordenación tendrá Modern Hopfield?

[Informe en Notion](https://app.notion.com/p/3fa512f7b5128128a068d54a3298f376). El protocolo, las escalas y las horas realizadas no se consideran aprobados por crear esta documentación.
