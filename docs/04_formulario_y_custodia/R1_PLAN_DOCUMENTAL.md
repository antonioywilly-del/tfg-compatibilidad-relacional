# R1 · Plan actualizado de consolidación y revisión documental

**Fecha de actualización:** 30-12-2026 · **Base técnica auditada:** commit `cccc75e58fe798f01b76a545c5f47b113e4f45ef` (ensayo P4 ejecutado sobre `7f702ce`).  
**Estado operativo:** circuito `TEST` validado con reservas · **PRODUCCIÓN BLOQUEADA** (`0` participantes reales).

---

## Qué persigue R1

Dejar toda la parte de **formulario, custodia, recepción desde Google Forms y preparación de datos** explicada de forma clara, ordenada y en **lenguaje sencillo**, de modo que sirva directamente para redactar y defender la memoria del TFG sin contradicciones entre carpetas ni archivos.

### Reglas de trabajo de esta revisión

1. **Lenguaje claro primero:** cada documento maestro empieza explicando *qué hace el sistema y por qué* en español llano, y deja debajo las tablas técnicas y los enlaces exactos al código.
2. **Un único punto de entrada:** en vez de repartir la información en 24 documentos sueltos de distintas fases (`E1–E3`, `P1–P3`), se crea una portada (`docs/04_formulario_y_custodia/README.md`) y cinco documentos maestros vigentes.
3. **Conservar el histórico sin borrar nada:** [P4_ACTA_ACEPTACION_TECNICA.md](P4_ACTA_ACEPTACION_TECNICA.md) se mantiene intacta como registro histórico del ensayo. Los documentos anteriores de fase (`E1–E3`, `P1–P3`) se conservan con su texto original y un aviso breve de vigencia cuando han quedado superados.
4. **No mover `esquemas_piloto/`:** los archivos JSON de `docs/04_formulario_y_custodia/esquemas_piloto/` los importan directamente Python y `pytest`, por lo que permanecen en su ruta exacta.
5. **Sincronizar toda la documentación afectada:** además de `docs/04_formulario_y_custodia/` y `docs/README.md`, se alinean los datos desfasados (46 → 49 columnas, 314 pruebas, P2–P4, `DEC-074`–`DEC-077`) en `01_gestion_y_alcance/`, `03_diseno_metodologico_y_datos/` y `07_arquitectura_y_experimentos/`.
6. **Sin secretos ni datos reales:** cero claves, tokens, códigos, respuestas, rutas personales de Windows o nombres de cuenta local en Git.
7. **Fuera del alcance de R1:** no se modifica código Python/SQL, no se alteran permisos de Windows, no se realizan nuevas recogidas, no se abre producción ni se entrenan modelos. Cualquier fallo técnico se anota como tarea independiente.

---

## Plan de trabajo en seis subtareas

| Subtarea | Depende de | Qué entrega | Criterio de cierre |
| --- | --- | --- | --- |
| **R1.1 · Inventario y vigencia** | Cierre P4 (`cccc75e`) | [README.md](README.md) (guía de entrada) y [R1_INVENTARIO_Y_VIGENCIA.md](R1_INVENTARIO_Y_VIGENCIA.md) | Todos los documentos, módulos, CLI, plantillas, pruebas (314) y auxiliares externos clasificados (*vigente / histórico / legado / externo*). Contradicciones listadas sin borrar archivos. Exclusiones de `.gitignore` verificadas. |
| **R1.2 · Arquitectura consolidada** | R1.1 | [ARQUITECTURA_CUSTODIA_Y_FLUJO.md](ARQUITECTURA_CUSTODIA_Y_FLUJO.md) | Explica en lenguaje sencillo el sistema completo vigente (`E1–E3` + `P1–P3`), las tres bases SQLite, entornos (`TEST`/`PREPRODUCCION`/`PRODUCCION` bloqueada), seguridad y tres diagramas Mermaid (recepción y exportación, retirada y propagación, copias cifradas y recuperación/bloqueo sin diario), vinculados al código real. |
| **R1.3 · Diccionario de datos y 49 variables** | R1.1 y R1.2 | [DICCIONARIO_DATOS_Y_49_VARIABLES.md](DICCIONARIO_DATOS_Y_49_VARIABLES.md) + sincronización de [DATASET.md](../03_diseno_metodologico_y_datos/DATASET.md) | Contraste 1 a 1 con `matriz_hm.py`, `hm_derived.py`, `scoring.py`, `target_candidates.py` y Formulario A v1.2. Documenta las **49 columnas** (`46 + 3` indicadores; 25 en `CONTINUAS` + 24 binarias), preguntas `A01–A80`, fórmulas, dominios, ausencias, exclusión de T1/identificadores, `M05_025` provisional, `M01`, `Q14`, elegibilidad y particiones por componentes sin fugas. |
| **R1.4 · Trazabilidad y validación** | R1.2 y R1.3 | [MATRIZ_TRAZABILIDAD_Y_VALIDACION.md](MATRIZ_TRAZABILIDAD_Y_VALIDACION.md) | Matriz clara por bloques de capacidad (no burocracia función por función) conectando requisitos, módulos, archivos de prueba, evidencias de P4.1–P4.8 y lagunas reales. Separa explícitamente simulación, comprobación manual en Windows y OAuth `TEST`. |
| **R1.5 · Riesgos y checklist único de apertura** | R1.4 | [RIESGOS_Y_CHECKLIST_APERTURA.md](RIESGOS_Y_CHECKLIST_APERTURA.md) + revisión de [P3_D_MANUAL_Y_PREPARACION.md](P3_D_MANUAL_Y_PREPARACION.md) | Unifica en una sola tabla las reservas de P4 (propietario/ACL de archivos nuevos en Windows, unidad C sin cifrar, copia de la generación activa, independencia física, desastre total sin diario), `PEND-01`–`PEND-07` y requisitos institucionales (tutor, CEUMA, UMA, DPD). Ningún riesgo se da por resuelto por estar documentado. |
| **R1.6 · Cierre, enlaces y guía de memoria** | R1.1 a R1.5 | Sincronización de [docs/README.md](../README.md), [ARCHITECTURE.md](../07_arquitectura_y_experimentos/ARCHITECTURE.md), [ROADMAP.md](../01_gestion_y_alcance/ROADMAP.md), [INVENTORY.md](../01_gestion_y_alcance/INVENTORY.md) y avisos de vigencia en documentos históricos | Guía de correspondencia con los capítulos de la memoria incluida en [README.md](README.md). Todos los enlaces relativos verificados, revisión de privacidad/rutas personales limpia, `pytest` en verde y `git diff` listo para decidir commit y etiqueta de R1. |
