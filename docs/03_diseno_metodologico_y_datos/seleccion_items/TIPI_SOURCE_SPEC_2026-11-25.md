# TIPI-SPA v2: fuente y especificación verificadas para F1.19

Comprobación: 25-11-2026. Documentación de fuente completada; administración retrospectiva y reglas propias del TFG pendientes. No es un formulario aprobado ni una implementación del scorer.

DEC-036 recoge la elección de diez ítems por persona, veinte respuestas por díada. Cada miembro informa de sí mismo y obtiene cinco puntuaciones separadas. La [comparación histórica F1.02](../../02_bibliografia_y_estado_del_arte/PERSONALITY_INSTRUMENT_COMPARISON.md) sirve como antecedente de verificación; su preferencia anterior por BFI-2-S30 no sustituye el acuerdo del 23-11. Este informe no añade una decisión científica.

## Derechos y copia canónica, antes de reutilizar los ítems

La [ficha específica de Renau et al. (2013) en DAU](https://dau.url.edu/handle/20.500.14342/2035?show=full) identifica la versión publicada y su licencia **CC BY-NC-SA 4.0**. Es evidencia del artículo de 2013: no se extrapola la política genérica de Aloma aplicable desde 2021.

La licencia permite copiar y adaptar para usos no comerciales con atribución, enlace e indicación de cambios; las adaptaciones distribuidas deben conservar la misma licencia. Véase el [resumen oficial de Creative Commons](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es). Fundamenta conservar la copia íntegra, incluidos sus diez ítems, y preparar una adaptación documentada. No declara dominio público, uso comercial irrestricto ni validez psicométrica de modificaciones.

La [página oficial de Gosling](https://gosling.psy.utexas.edu/scales-weve-developed/ten-item-personality-measure-tipi/) permite usar TIPI sin pedir permiso al autor. Para traducciones recomienda contactar por cortesía; no se transforma esa recomendación en autorización obligatoria ni se ha enviado ningún mensaje.

**Atribución de la copia archivada:** Renau, V., Oberst, U., Gosling, S. D., Rusiñol, J., y Chamarro, A. (2013). *Translation and validation of the Ten-Item-Personality Inventory into Spanish and Catalan*. Aloma, 31(2), 85–97. DAU, Universitat Ramon Llull; derechos atribuidos en su ficha a la Facultat de Psicologia, Ciències de l’Educació i de l’Esport – URL; [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Copia íntegra sin modificar. No se afirma respaldo de los autores al TFG.

| Copia archivada | Bytes | SHA-256 |
|---|---:|---|
| Institucional licenciada, canónica (`MANUAL/Bibliografía/01. Principal/02. Diseño del dataset/Renau_2013_TIPI_SPA_CAT_DAU_licensed.pdf`) | 285667 | 0dbb11a825d12a15fb22451c32aac0f6379c680394e835aa3daf132a3e32dea0 |
| Distribuida por Gosling (`MANUAL/Bibliografía/01. Principal/02. Diseño del dataset/Renau_2013_TIPI_SPA_CAT_original.pdf`) | 285392 | 15d7a487452b22ec04f2d35eea2feb8620361784e0aadd5af068fe9f01aed9e7 |

Ambas tienen trece páginas. No son binariamente idénticas; coinciden los trece textos extraídos y normalizados por espacios. No se infiere igualdad de metadatos o bytes. La referencia de reutilización es la copia DAU.

## Versión y orden que deben conservarse

La copia española está en el **apéndice, página impresa 97, página PDF 13**, encabezamiento TIPI-SPA (v2). El instrumento completo y sus instrucciones se consultan en la copia licenciada. Este informe y su JSON aportan identificadores, claves y paráfrasis: **las paráfrasis no son enunciados de administración**.

El orden es el del apéndice. La tabla 7 del cuerpo agrupa por dominio y no conserva esa numeración; su fila no sirve como clave. No mezclar v2 con la primera traducción española, otra traducción web o TIPI-CAT. La revisión v2 modifica los ítems 2 y 7.

Se inspeccionó visualmente todo el apéndice. El guion bajo previo a la palabra del ítem 10 es tipográfico, no una inversión adicional. Su eliminación al transcribir debe registrarse como limpieza tipográfica, sin cambiar vocabulario, orden ni género gramatical por iniciativa técnica.

## Banco tipificado por posición

Todas las respuestas son enteros de 1 a 7 antes de invertir. Las descripciones son controles semánticos; el texto literal se toma de la fuente, página 97.

| ID propuesto | Posición original | Resumen de la posición, no enunciado | Dominio | Operación |
|---|---:|---|---|---|
| TIPI-SPA-V2-01 | 1 | Exteriorización de la interacción y energía social | Extraversión | x1 |
| TIPI-SPA-V2-02 | 2 | Conflicto interpersonal y reacción de enfado | Afabilidad | 8 − x2 |
| TIPI-SPA-V2-03 | 3 | Cumplimiento y regulación de la propia conducta | Responsabilidad | x3 |
| TIPI-SPA-V2-04 | 4 | Nerviosismo y reactividad emocional | Estabilidad emocional | 8 − x4 |
| TIPI-SPA-V2-05 | 5 | Exploración de experiencias y diversidad de actividades | Apertura a la experiencia | x5 |
| TIPI-SPA-V2-06 | 6 | Contención expresiva y baja participación verbal | Extraversión | 8 − x6 |
| TIPI-SPA-V2-07 | 7 | Trato considerado y disposición benévola | Afabilidad | x7 |
| TIPI-SPA-V2-08 | 8 | Falta de orden y cuidado en la actividad | Responsabilidad | 8 − x8 |
| TIPI-SPA-V2-09 | 9 | Calma y equilibrio de las reacciones emocionales | Estabilidad emocional | x9 |
| TIPI-SPA-V2-10 | 10 | Preferencia por lo conocido y menor elaboración imaginativa | Apertura a la experiencia | 8 − x10 |

Se invierten **2, 4, 6, 8 y 10** mediante 8 − x. Después se calcula la media de los dos ítems orientados de cada dominio. La clave del apéndice coincide con la [puntuación oficial de Gosling](https://gosling.psy.utexas.edu/scales-weve-developed/ten-item-personality-measure-tipi/).

| Dominio | Fórmula nativa |
|---|---|
| Extraversión | (x1 + 8 − x6) / 2 |
| Afabilidad | (8 − x2 + x7) / 2 |
| Responsabilidad | (x3 + 8 − x8) / 2 |
| Estabilidad emocional | (8 − x4 + x9) / 2 |
| Apertura a la experiencia | (x5 + 8 − x10) / 2 |

Cada media tiene rango 1–7 y pasos de 0,5 con dos respuestas enteras. Se conservan cinco puntuaciones por persona: no hay total de personalidad ni se mezclan A y B.

El método utiliza siete categorías de acuerdo. El apéndice español **no imprime una tabla de los siete anclajes verbales**. La lista española de etiquetas intermedias queda pendiente de fijar con procedencia documentada; no se inventa como texto original. El valor 4 no representa una omisión.

## Omisiones: fuente y propuesta propia

No se localizó una regla de prorrateo o imputación por ítems omitidos en el artículo, el apéndice o la página oficial de puntuación consultados. Esto describe la búsqueda efectuada, no demuestra la inexistencia de cualquier recomendación adicional.

**Propuesta conservadora TFG, pendiente de ratificación:** puntuar cada dominio solo con sus dos respuestas válidas; si falta una, dejar ausente ese dominio. Conservar otros dominios completos sin invalidar automáticamente a toda la persona. No sustituir por el punto medio, la respuesta de la pareja o un único ítem. Diferenciar omisión, no recuerdo, preferencia por no responder y valor inválido con categorías que concretará el protocolo.

No es una regla original de TIPI. La eventual imputación de X para un modelo se decide aparte, dentro de entrenamiento, sin convertir una medida incompleta en una puntuación observada.

## Adaptaciones y conexión con el TFG

- **Tiempo:** las instrucciones originales son autodescriptivas; no validan reconstruir rasgos anteriores a la relación. Un bloque T0 recordado debe referirse a antes del inicio, con texto y versión separados de la copia original. No es medición prospectiva ni recuerdo al comienzo de la relación. No se ha redactado aquí una adaptación para administrar.
- **Escala de trabajo:** si se necesita 0–1, la transformación candidata es (s − 1) / 6 desde la media nativa s; conservar s. Es una transformación propia, no el rango original.
- **Dirección emocional:** TIPI mide estabilidad emocional. Un campo heredado neuroticismo o big_five_n tiene sentido opuesto. Si se acuerda ese mapeo, n = 8 − s o n01 = 1 − (s − 1) / 6. No se cambia el contrato o scorer en este informe.
- **Reducción:** DEC-038 encarga estudiar selección con los datos del TFG. Quitar ítems produciría una forma experimental sin heredar automáticamente puntuación o validación de TIPI-SPA v2. Se conserva la referencia íntegra; el protocolo estadístico separado decidirá cómo evaluar la reducción sin usar el test.
- **Evidencia:** el artículo estudia la traducción para España y reconoce dificultades en afabilidad. No valida la aplicación retrospectiva, un diagnóstico, una puntuación de compatibilidad ni una mejora del predictor. No se ha medido la duración del formulario TFG.

Quedan pendientes los anclajes, las instrucciones retrospectivas y la ratificación de omisiones antes de congelar el formulario. No se han creado Forms, recogido datos, modificado código científico o escrito en Notion.

## Lectura real y comprobaciones

Lectura focal del apéndice completo, formato de respuesta, discusión de v2 y afabilidad; consulta de la página oficial de uso/puntuación, los metadatos específicos de DAU y el resumen CC. Contraste con F1.02 y DEC-036/038. No se declara una nueva revisión íntegra de toda la literatura psicométrica.

Se comprobó visualmente la página 97, se contrastaron diez correspondencias y se comparó el texto de las trece páginas de ambas copias. Las verificaciones aritméticas del [JSON](TIPI_SOURCE_SPEC_2026-11-25.json) usan solo datos ficticios: no son entrenamiento ni evidencia sobre personas.
