# Dataset por relación con miembros H/M

Diseño 0.3 solicitado el **5 de diciembre de 2026** (DEC-049). Fuente: `MANUAL/Entregables/Dataset/Variables.xlsx`, hoja `Variables`, 153 filas. SHA-256: `47b086ab9424b18f5aad95199192732f89b203d464c73bd1d6893094f2a7b8b1`.

El investigador pide una sola instancia por pareja/relación, `relationship_id` único, sufijos `_H` y `_M` solo para variables personales y campos de relaciones, derivados y control sin duplicación personal. Aclara expresamente **H = hombre y M = mujer**. Esta versión representa una díada H/M; otras composiciones necesitan otra representación. El historial A/B anterior se conserva.

## Estructura física

Una única tabla ancha, sin filas separadas por informante:

| Bloque | Columnas | Regla |
| --- | ---: | --- |
| Identificadores | 3 | `relationship_id`, `person_id_H`, `person_id_M`, una vez cada uno |
| T0 del hombre | 76 | Sufijo `_H` |
| T0 de la mujer | 76 | Sufijo `_M` |
| T1 del hombre | 10 | RAS, satisfacción y metadatos personales con `_H` |
| T1 de la mujer | 10 | Mismas bases con `_M` |
| Control de respuesta | 15 | Una columna por control |
| Relaciones | 7 | Una copia por relación |
| Derivados del par | 35 | Una copia de cada contraste, coincidencia, ajuste dirigido y versión |
| **Total** | **232** | Todos los encabezados distintos |

Las repeticiones de `relationship_id` entre bloques son referencias a la misma clave. `person_id_H/M` se reutilizan para T0/T1/control. `person_a_id/b_id` no añaden otras identidades. Al importar datos A/B existentes, hay que resolver H/M por información confirmada: A no significa automáticamente hombre.

La clave relacional es obligatoria y globalmente única. Un reenvío no crea otra instancia. Se conserva DEC-033: si vuelve a aparecer el mismo par de identidades, revisar el episodio aunque tenga otro ID. Los dos IDs personales de una fila deben ser distintos. Una persona sí puede aparecer en otra relación con el mismo código estable: la unicidad relacional no reemplaza los splits person-disjoint.

## Controles compartidos

Las 15 variables de `control_respuesta` describen declaraciones individuales en origen. Para conservar ambas sin duplicar columnas se usan objetos JSON con claves `H` y `M`. Es una elección técnica de la plantilla, no una agregación científica ratificada. Ejemplo: `consentimiento` = `{"H": true, "M": true}`. Una única columna `response_id` conserva los dos identificadores de respuesta originales. Los valores internos mantienen el tipo del inventario y admiten null. No promediar ni fusionar distancias, fechas, estados o versiones discrepantes, ni asumir que el consentimiento de un miembro vale para el otro. La inclusión futura evalúa ambos valores según el protocolo.

En Excel/CSV, objetos y selecciones `category_set` se serializan como texto JSON. En un registro JSON son objetos/listas reales. Una celda vacía equivale a null; 0 y false son valores presentes. Los booleanos escalares de Excel usan 0/1 y necesitan conversión explícita en el futuro importador JSON. El importador no se implementa en esta entrega. `ras_valid_H/M` y `scoring_version_H/M` sí se despliegan: pertenecen a `t1_persona`, no al bloque compartido.

## Derivados y correcciones trazadas

Cada derivado aparece una vez. `_h_m` indica preferencia del hombre frente al perfil de la mujer; `_m_h`, el inverso. Son direcciones del par y no sufijos personales. `ajuste_edad_h_m` usa `preferencia_edad_min_H`, `preferencia_edad_max_H` y `edad_M`.

- La fila 153 repite `ajuste_valor_familia_a_b` pero declara fuentes B→A. Se representa como `ajuste_valor_familia_m_h` sin perder su origen.
- La referencia `valor_estabilidadl` se corrige al campo existente `valor_estabilidad_H/M`.
- `ajuste_hijos_h_m` usa `preferencia_hijos_H` y `deseo_hijos_M`, conforme a preferencia→perfil; en origen comparaba dos preferencias.
- `ajuste_estilo_conflicto` tenía `computed` en nullable; se admite null para el caso no evaluable.

`interes_mascotas` conserva como incidencia su referencia errónea a videojuegos. Jaccard mantiene los 12 intereses enumerados en sources; no incluye automáticamente mascotas. Los ajustes de mascotas/rutina carecen de perfil factual homólogo suficiente en esta lista; ocio/familia necesitan una regla de aceptación. Esos campos se conservan con cálculo pendiente, sin inventar variables sustantivas ni comparar dos preferencias como si una fuera un perfil.

## Relleno y controles

El Excel contiene **Dataset** (encabezados en fila 1, primera relación futura en fila 2), **Diccionario** (232 campos), **Correspondencia** (destino de las 153 filas originales) y **Guia**. No contiene participantes o ejemplos ficticios. El formato reservado para 400 filas no equivale a observaciones.

Se mantiene el tipo técnico del inventario para las variables personales, sin adoptar automáticamente los catálogos y recodificaciones propuestos en la revisión anterior de dtype/domain. Un ítem entero puede tener significado ordinal sin intervalos iguales. Los campos calculados están vacíos. RAS conserva su discrepancia documental de copia/rango/receta; Q no tiene escala ni modelo final ratificados. Inicio/fin solo tienen campos de precisión: la duración necesita fechas en custodia, no se puede derivar de esa precisión. No se añaden al listado variables nuevas por inferencia.

La plantilla valida/avisa de IDs duplicados, dos identidades iguales y pares repetidos dentro de las primeras 10.000 filas de entrada. La unicidad debe comprobarse sobre el archivo completo al importar: pegar celdas puede saltarse validaciones Excel. El esquema JSON incluido valida forma y tipos de una fila; no garantiza unicidad entre filas. No se afirma una comprobación nativa en Microsoft Excel.

Solo T0_RAW, T0_SCORE y T0_DERIVED son candidatos X. Identidades, versiones, controles, RAS, satisfacción, duración, ruptura y Q quedan fuera. T0 es retrospectivo anterior al inicio. Q se calibra solo desde T1 dentro del entrenamiento pertinente. El modelado distinguible H/M y la importación necesitan adaptación; no se atribuye al backend SEM anterior un análisis H/M ya implementado.

Este diseño no migra la CLI/contrato v0.1, completa F2.03/F3 ni cambia los siete objetivos, cuatro entregables, diez fases o 296 horas. El original permanece intacto. Los datos rellenados serán seudonimizados y permanecerán fuera de Git/Notion; la entrega anonimizada se acuerda en el protocolo.

## Entregables

- [Plantilla Excel](../../archive/outputs/dataset_parejas_20261205/Dataset_parejas_H_M_v0_3.xlsx).
- [CSV vacío](../../archive/outputs/dataset_parejas_20261205/dataset_parejas_v0_3.csv).
- [Esquema de fila](../../archive/outputs/dataset_parejas_20261205/pareja_v0_3.schema.json).
- [Diccionario](../../archive/outputs/dataset_parejas_20261205/diccionario_parejas_v0_3.csv) y [correspondencia](../../archive/outputs/dataset_parejas_20261205/correspondencia_v0_3.csv).

El detalle estructural y restricciones entre filas se guardan en `outputs/dataset_parejas_20261205/design.json`. La salida queda excluida de Git para impedir que una plantilla rellenada termine versionada. Solo contiene estructura y metadatos en esta entrega.
