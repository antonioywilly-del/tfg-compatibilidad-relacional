# Clasificación temática de Bibliografía TFG

Aplicada el **2026-10-21** por petición del investigador en la base existente de [Bibliografía TFG](https://app.notion.com/p/d3fff309490a497cb82f08474694c67f). Organización documental alineada con el anteproyecto presentado; no modifica metodología, fases, horas ni decisiones científicas abiertas.

## Cómo clasificar un documento

- **Tema** es selección única: el área para la que el documento aporta su contribución principal al TFG. Evita que la misma ficha se repita en varias columnas del tablero.
- **Subtemas** es selección múltiple: conceptos y técnicas concretos. Permite encontrar, por ejemplo, todos los documentos de apego aunque se utilicen en áreas distintas.
- Prioridad, estado de lectura y clasificación Principal/Secundario son dimensiones diferentes del tema. Las tres referencias secundarias conservan esa condición y se sitúan temáticamente en Marco teórico.
- Para un documento transversal, elegir el uso principal y añadir los subtemas pertinentes. La carpeta física y las secciones adicionales ya documentadas se conservan.

## Áreas y criterios

| Tema | Cuándo utilizarlo | Referencias actuales |
|---|---|---:|
| 01. Marco teórico | Evidencia psicológica sobre calidad relacional, atracción, apego, compromiso y límites de la predicción | 7 |
| 02. Diseño del dataset | Instrumentos, cuestionarios, psicometría y diseño de las fotografías o medidas | 5 |
| 03. Modelo de datos y variables | Representación de personas y parejas, dependencia diádica y efectos actor/pareja | 4 |
| 04. Arquitectura y modelos de IA | Modelos predictivos tabulares, CNN, transferencia, aprendizaje contrastivo, multimodal y Modern Hopfield | 8 |
| 05. Recomendación y emparejamiento | Recomendación recíproca, combinación de preferencias, asignación y optimización de emparejamientos | 8 |
| 06. Evaluación y validación | Particiones, validación cruzada, fuga de información, incertidumbre y métricas de ranking | 5 |
| 07. Ética / privacidad / sesgos | Equidad, sesgos, consentimiento y documentación responsable de datos y modelos | 5 |
| **Total** | Cada ficha tiene un único tema principal | **42** |

El área 05 amplía la etiqueta de la carpeta «05. Optimización de emparejamientos»: incluye también recomendadores que no resuelven asignación global. No se han movido ni renombrado archivos. El área 07 usa barras porque Notion no admite comas en opciones de selección.

## Subtemas

Se crearon 30 etiquetas controladas, todas utilizadas: Apego; Aprendizaje multimodal; Asignación de máximo peso; Atracción inicial; Atractivo y percepción facial; Big Five; Calidad relacional; CNN; Compromiso de pareja; Datos diádicos; Documentación de datos y modelos; Fuga de información; Grafos y aprendizaje contrastivo; Hopfield clásico; Hopfield moderno; Matching estable; Métricas de ranking; Modelos tabulares; Muestras pequeñas e incertidumbre; Optimización combinatoria; Personalidad; Preferencias y personalización; Privacidad y consentimiento; Psicometría y cuestionarios; Recomendación recíproca; Reproducibilidad; Satisfacción de pareja; Sesgos y equidad; Transferencia de aprendizaje; Validación cruzada.

La etiqueta describe el contenido, no una evidencia de que ese método funcione para el TFG. Hopfield y Tank (1985) se distingue de Ramsauer et al. (2021); el problema de asignación no se etiqueta automáticamente como recomendación recíproca; el metaanálisis del Investment Model se clasifica como compromiso y satisfacción, no como apego. «Datos diádicos» no implica que todos esos trabajos apliquen APIM o SRM.

## Vistas y conservación

Se mantiene la base y las cinco vistas existentes. La tabla principal muestra Tema y Subtemas junto al título; Por tema agrupa por la propiedad original Tema, ahora de selección única, y muestra Subtemas en cada tarjeta. Pendiente de leer muestra ambas propiedades. Estas tres vistas incorporan filtros rápidos sin criterios preseleccionados. Se conservan los filtros de lectura/citación y el orden por prioridad existente.

No se escribieron títulos, notas, estados de lectura, prioridades, resúmenes, hallazgos, enlaces, relaciones ni cuerpos de página. Lectura final: cuatro Leído, treinta Leyendo y ocho Por leer; el tablero devuelve 42 fichas y Pendiente de leer 38. Se observó una nota nueva en Datasheets for datasets durante la operación y se conservó sin sobrescribirla.

## Migración y comprobación

Antes de escribir se guardaron esquema, vistas y las 42 filas completas. Se añadieron las nuevas opciones junto a las antiguas, se pobló cada ficha, se comprobó que todas tenían un único tema y después se convirtió Tema a selección única con siete opciones. No quedaron fichas vacías ni etiquetas antiguas activas en Tema.

- Copia previa y correspondencia de las 42 referencias (`notion_tema_migration_2026-10-21.json`, *histórico en Git `4753e25`*): permite recuperar las etiquetas originales; no debe reescribirse como si fuera el estado actual.
- Comprobación posterior (`notion_tema_verification_2026-10-21.json`, *histórico en Git `4753e25`*): filas finales, tipos, conteos, vistas y comparación de las demás propiedades. Sin diferencias no explicadas; única edición externa observada conservada en NOTAS de N33.

La recuperación de la clasificación anterior debe limitarse a Tema: reponer su tipo/opciones originales y los valores por ID del snapshot, conservando las notas y avances de lectura posteriores. No restaurar filas completas sobre el trabajo nuevo del investigador.
