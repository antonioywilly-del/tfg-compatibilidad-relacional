# Artefactos del diseño 0.2-draft

Diseño candidato del 3 de diciembre de 2026. Documento principal: [DATASET_MVP_DESIGN](../DATASET_MVP_DESIGN.md).

- `dictionary.json`: diccionario por tabla/campo, tipo, rol, dominio, procedencia, fórmula, núcleo o extensión. No es JSON Schema ni un validador de recogida.
- `dictionary.csv`: el mismo diccionario para revisión en una hoja de cálculo.
- `legacy_crosswalk.csv`: correspondencia de los 225 nombres históricos y presencia comprobada en el anexo actual de Notion (214 filas).
- `f1_01_source_metadata.json`: metadatos efectivamente recuperados del anexo; sin participantes ni textos de cuestionarios.
- `templates/`: cinco CSV con cabeceras, cero filas y extensiones opcionales omitidas. Incluyen columnas calculadas como reservas de estructura; no implementan puntuación, Q ni importación.

Todos los nombres de categorías propias, omisiones, priorización y operaciones nuevas son propuestas hasta su revisión. La elección actual de ECR12 precisa la dirección del diseño; no cierra copia/referente ni sus instrucciones T0. RAS conserva siete posiciones sin rango/clave elegidos por inferencia. `collection_ready=false` y `scoring_ready=false`.

Las plantillas vacías son documentación. Para datos reales deben copiarse a la ubicación privada que establezca el protocolo, fuera de Git y Notion. No introducir aquí participantes, códigos reales, respuestas, contactos o fotografías. Tampoco ejecutar estas plantillas con la CLI v0.1.

Comprobaciones realizadas: 225 nombres históricos únicos; 60 fuentes T0 de núcleo y 20 de extensión por persona; 10 TIPI/12 ECR/7 RAS; claves de columnas sin duplicados; cinco plantillas con cero filas. No son pruebas de validez psicológica ni del futuro importador.
