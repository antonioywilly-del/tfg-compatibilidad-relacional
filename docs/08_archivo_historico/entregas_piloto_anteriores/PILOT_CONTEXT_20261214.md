# Entrega 2. Instrucciones y contexto

**Actualización del 16 de diciembre.** La [entrega 3](PILOT_SCALES_20261216.md) sustituye el cierre provisional por S07. El recorrido de prueba inferior corresponde al estado anterior.

14–15 de diciembre de 2026 · DEC-061 · Pendiente de revisión manual antes de S07.

[Vista previa](https://docs.google.com/forms/d/1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0/preview) · [Editor institucional](https://docs.google.com/forms/d/1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0/edit) · [Seguimiento en F2](https://app.notion.com/p/3ea512f7b51281b796eded2b2b747f59) · [Plantilla vacía](../../archive/outputs/recogida_20261214/Dataset_recogida_S06.xlsx)

## Revisión en dos recorridos

Usar solo la vista previa con ejemplos ficticios. Seguir la [entrada](PILOT_ENTRY_20261214.md) con los filtros positivos, primera respuesta, código ficticio `TEST-2345-ABCD`, inicio `2024-06` y duración suficiente. Cerrar sin enviar.

1. Elegir «Seguimos juntos». Comprobar que S05 se lee antes de ver las preguntas. En S06 probar 17 y después 18, elegir Bachillerato o FP, una distancia de 20 km y «Estudiaba y trabajaba». Debe aparecer el sector. Continuar hasta «Fin de la segunda parte».
2. Elegir «La relación ha terminado», ruptura `2026-03-16` y recencia afirmativa para la prueba de diciembre de 2026. Debe aparecer el mismo S05. Introducir NR en edad y elegir «Estudiaba sin trabajar». Debe pasar al cierre sin preguntar el sector. Volver y probar «Prefiero no responder».

Las pruebas en vista previa cubrieron las dos ramas, las diez opciones laborales, la edad de 17 rechazada y 18, NR y vacío admitidos. El editor guardó 15 secciones y 18 preguntas en total. El panel indicó cero respuestas y recepción desactivada. No se comprobó la exportación de envíos. Faltan la revisión manual, el ensayo de importación y la resolución de las condiciones de apertura.

## S05 · Justo antes de empezar la relación

> Piensa en cómo eras, cómo vivías y qué buscabas justo antes de iniciar la relación que acabas de indicar. Deja fuera los primeros meses en pareja y los cambios posteriores. Intenta que lo que ocurrió después no influya en tus respuestas.
>
> Responde a solas y por separado, sin consultar ni acordar las respuestas con tu pareja o expareja. Si no recuerdas algo, indícalo en la pregunta. Evita adivinar o elegir una respuesta intermedia por falta de recuerdo.

La sección 10 sustituye al cierre provisional de la entrega 1. No añade variables. La instrucción orienta la respuesta individual sin demostrar independencia ni eliminar el posible sesgo de recuerdo.

## S06 · Correspondencia de campos

| Pantalla | Pregunta | Destino de trabajo | Regla |
| --- | --- | --- | --- |
| 11 | Años cumplidos al inicio | `t0_persona.edad` | Entero de dos o tres cifras desde 18, NR o vacío. Comprobar plausibilidad posteriormente. |
| 11 | Tipo de zona | `t0_persona.zona` | Rural, urbana o periurbana. Ignorar la unidad km heredada del inventario. |
| 11 | Estudios más altos terminados | `t0_persona.estudios` | Seis niveles en el orden de la fila 6. Bachillerato y FP de grado medio o superior se asignan a `superior_no_universitaria`. |
| 11 | Distancia previa entre viviendas | `Entrada.distancia_declarada` | Una declaración por envío. Ver tramos debajo. |
| 11 | Situación laboral | `t0_persona.situacion_laboral` | Ocho categorías en el orden de la fila 7. Selección obligatoria para el salto, con «No lo recuerdo» y «Prefiero no responder». |
| 12 | Sector del trabajo principal | `t0_persona.sector_profesional` | Trece sectores en el orden de la fila 8. Pregunta opcional. |

Solo `empleo_cuenta_ajena`, `empleo_cuenta_propia` y `estudiante_con_empleo` muestran la pantalla 12. Las otras siete selecciones van a la 13, cierre temporal. Las pantallas 14 y 15 siguen reservadas a consulta y salida. Al importar, comprobar de nuevo la rama elegida. Si al retroceder se conservase un sector incompatible, excluirlo del perfil y revisar la incidencia.

Las omisiones, la falta de recuerdo, la negativa y los saltos quedan fuera de las categorías analíticas. Conservar su motivo en el origen restringido y dejar nulo el valor de trabajo. Una situación laboral desconocida no acredita que el sector fuese inaplicable. No inferir empleo ni edad a partir de otras respuestas.

| Código | Distancia previa entre viviendas |
| --- | --- |
| 0 | Menos de 5 km, incluido vivir en la misma vivienda |
| 1 | Desde 5 hasta menos de 20 km |
| 2 | Desde 20 hasta menos de 50 km |
| 3 | Desde 50 hasta menos de 150 km |
| 4 | 150 km o más |

Cada límite entra en el tramo superior. Mantener ambas declaraciones y revisar diferencias antes de completar `relaciones.distancia_aproximada_km`. No promediar los códigos ordinales ni interpretarlos como kilómetros. El código 5 de la fuente queda sin uso en S06. Verificar la escala de preferencias en su entrega antes de calcular ajustes de distancia. El código actual que compara kilómetros requiere revisión previa a la integración.

La copia conserva las nueve hojas y las 134 entradas del inventario, incluido el dominio histórico en Diccionario. Solo cambian la explicación en Guía y Controles y las listas de Entrada O y relaciones F, filas 2–1001. La fuente `MANUAL/Dataset/Variables_dtype.xlsx` y la primera plantilla se conservan. Mantener toda copia cumplimentada fuera de Git y Notion.
