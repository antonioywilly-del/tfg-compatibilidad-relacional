# F1.18 — Ficha breve para el tutor

**1-12-2026. Material para acordar el target; no resolución metodológica aprobada.**

## Idea principal para explicar en un minuto

Ambos miembros responden sobre su satisfacción. Primero medimos por separado S_A y S_B. Después podemos estudiar qué parte de sus respuestas covaría y llamarla satisfacción compartida Q_c. Cada miembro mantiene también una parte específica: que no coincida con la pareja no la convierte en error.

[Diagrama exportable](SEM_Q_DIAGRAM_2026-12-01.svg) · [Informe completo](../F1_18_SEM_MEASUREMENT_AND_FEASIBILITY.md).

## Cuatro temas para resolver

| Tema | Explicación sencilla | Propuesta que se lleva a revisión |
| --- | --- | --- |
| Qué representa Q | Un promedio incluye lo que siente cada miembro; un factor común recoge la parte compartida. No son equivalentes por definición | Estudiar dos satisfacciones correlacionadas y una descomposición compartida restringida; conservar las dos |
| Cómo identificarlo | Un factor superior libre con solo dos satisfacciones admite varias soluciones | Ambas cargas superiores1 y componentes específicos no correlacionados; supuestos explícitos, no validados por un ajuste perfecto |
| Qué se pregunta y sobre qué periodo | Hace falta una copia RAS coherente y la misma referencia temporal A/B | Cerrar copia, clave, ancla ordinal e instrucciones; resolver ventana T1 en F1.20 |
| Cuándo se considera viable | 250–400 relaciones no garantizan tamaño suficiente en cada train | Comprobar identificabilidad, software, recuperación, estabilidad y componentes; no forzar Q si falla |

## Qué está hecho y qué no demuestra

- Especificación de factores, restricciones, escala, estimador, faltantes y calibración.
- Comprobación reproducible de estructura/covarianzas y simetría con ejemplos ficticios.
- Plan de evaluación, recuperación y contingencia antes de resultados.
- No hay calibración ordinal ni datos reales; no se ha demostrado validez psicológica o suficiencia muestral.

## Cómo evitar que el modelo se examine a sí mismo

Dividir por personas conectadas → calibrar Q solo en train → puntuar las respuestas T1 de los casos reservados con esos parámetros → evaluar el predictor T0 contra esa misma referencia. Durante selección de preguntas, esa regla se repite dentro de cada entrenamiento interno.

Las respuestas T1 del caso sirven para medir su resultado. No se usan para reajustar el calibrador reservado. T0 nunca fabrica Q; las ramas predictivas completa/reducida comparan exactamente el mismo resultado.

## Límite importante de la propuesta

La descomposición con cargas1 puede identificarse algebraicamente, pero tiene el mismo ajuste que dos factores correlacionados admisibles. No prueba por sí sola el significado de calidad compartida. Un score estimado es un proxy con incertidumbre, no la calidad real observada ni una probabilidad de éxito.

Si no hay componente compartido estable o el diseño no resulta viable, se documenta y se eleva una alternativa bilateral simple o resultados separados. No se vuelve automáticamente a A/H ni se cambia el target tras mirar el test.

