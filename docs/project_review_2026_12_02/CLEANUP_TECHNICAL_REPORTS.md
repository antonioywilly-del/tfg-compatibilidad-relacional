# Limpieza de informes técnicos de Notion — 2 de diciembre de 2026

Se revisaron y editaron únicamente los nueve informes asignados. Antes de cada cambio quedó guardada la respuesta completa de fetch en la carpeta notion_before. Se utilizaron sustituciones dirigidas; no se reemplazaron páginas completas ni se autorizó borrar contenido hijo.

Cada página contiene una sola nota de vigencia. Se distinguieron los acuerdos actuales de los antecedentes BFI/A y de las propuestas temporales; se retiraron cierres administrativos, contadores bibliográficos globales y próximos pasos caducados. F1.18 y F1.19 integran arriba sus actualizaciones finales. Se mantuvieron análisis, matrices, cálculos, fuentes y límites, incluida la corrección única sobre CSI en F1.04.

| Informe | Bytes antes | Bytes después | Delta | Verificación |
|---|---:|---:|---:|---|
| [F1.01](https://app.notion.com/p/403512f7b51281e4937bcb2dd3a15665) | 67984 | 68259 | +275 | PASS |
| [F1.02](https://app.notion.com/p/403512f7b51281168a3ce1e7542d03d9) | 19390 | 19498 | +108 | PASS |
| [F1.03](https://app.notion.com/p/403512f7b51281448191e92ff1f3c2c8) | 20229 | 20333 | +104 | PASS |
| [F1.04](https://app.notion.com/p/403512f7b512819f8260cc0264ca0ac0) | 23347 | 23533 | +186 | PASS |
| [F1.05](https://app.notion.com/p/405512f7b51281b0a67dcf0870346a66) | 26152 | 26324 | +172 | PASS |
| [F1.06](https://app.notion.com/p/40c512f7b512814085f2fde17bf2219e) | 26773 | 27171 | +398 | PASS |
| [F1.18](https://app.notion.com/p/429512f7b51281c686dcd44abe96c22f) | 22054 | 21906 | -148 | PASS |
| [F1.19](https://app.notion.com/p/423512f7b51281dca993ee4f5c315c25) | 21337 | 20921 | -416 | PASS |
| [F1.20](https://app.notion.com/p/429512f7b51281cc9864d50cbd212417) | 18462 | 18828 | +366 | PASS |

Los bytes corresponden al Markdown UTF-8 guardado dentro de content, sin el envoltorio de fetch. La nota de vigencia añade algo de extensión en los informes históricos sin apéndices repetidos; se conserva el contenido científico único. Total: 245728 → 246773 bytes.

Se leyó el resultado de las nueve páginas para esta medición y se comprobó la igualdad exacta de cinco etiquetas de páginas hijas, dos embeds, todas las menciones nativas y todos los enlaces Markdown externos. Títulos, iconos, cubierta y opciones de página permanecen iguales. No se editaron propiedades de tareas, estados, decisiones, bases, acta o recursos fuera de las nueve páginas.

## Incidencias de herramientas

Hubo dos avisos no_match al intentar retirar los bloques finales de actualización de F1.18 y F1.19: la búsqueda incluía un salto terminal. No se había retirado ese contenido. Se leyó cada página y se repitió la sustitución sin el salto final; ambas operaciones finalizaron sin avisos. La lectura final confirmó la consolidación. No quedan warnings pendientes.

## Registro por página

### F1.01

- Página: [F1.01](https://app.notion.com/p/403512f7b51281e4937bcb2dd3a15665).
- Copia previa: [JSON](notion_before/403512f7b51281e4937bcb2dd3a15665.json).
- Cambios: Una nota breve de vigencia al inicio; Retirado cierre administrativo y próximos pasos históricos; Contextualizada la lista histórica de abiertos.
- Verificación: etiquetas especiales, menciones, enlaces, propiedades y vigencia única conservados.

### F1.02

- Página: [F1.02](https://app.notion.com/p/403512f7b51281168a3ce1e7542d03d9).
- Copia previa: [JSON](notion_before/403512f7b51281168a3ce1e7542d03d9.json).
- Cambios: Una nota breve de vigencia al inicio; Marcada como histórica la prioridad BFI de octubre; Preservado el antecedente sin confundirlo con TIPI vigente; Contextualizado el balance instrumental; Consolidado cierre repetitivo de estados/horas; Retirado contador bibliográfico histórico.
- Verificación: etiquetas especiales, menciones, enlaces, propiedades y vigencia única conservados.

### F1.03

- Página: [F1.03](https://app.notion.com/p/403512f7b51281448191e92ff1f3c2c8).
- Copia previa: [JSON](notion_before/403512f7b51281448191e92ff1f3c2c8.json).
- Cambios: Una nota breve de vigencia al inicio; Retirado cierre administrativo repetido; Retirado contador y gestión bibliográfica ajenos al análisis.
- Verificación: etiquetas especiales, menciones, enlaces, propiedades y vigencia única conservados.

### F1.04

- Página: [F1.04](https://app.notion.com/p/403512f7b512819f8260cc0264ca0ac0).
- Copia previa: [JSON](notion_before/403512f7b512819f8260cc0264ca0ac0.json).
- Cambios: Una nota breve de vigencia al inicio; Diferenciado el resultado histórico de los acuerdos posteriores; Retirado cierre administrativo repetido.
- Verificación: etiquetas especiales, menciones, enlaces, propiedades y vigencia única conservados.

### F1.05

- Página: [F1.05](https://app.notion.com/p/405512f7b51281b0a67dcf0870346a66).
- Copia previa: [JSON](notion_before/405512f7b51281b0a67dcf0870346a66.json).
- Cambios: Una nota breve de vigencia al inicio; Contextualizada PROV-001 como antecedente; Marcada la candidatura A como histórica; Conservada la propuesta de octubre con fecha contextual; Consolidado cierre de criterios sin estados/horas repetidos; Retirada referencia administrativa caducable.
- Verificación: etiquetas especiales, menciones, enlaces, propiedades y vigencia única conservados.

### F1.06

- Página: [F1.06](https://app.notion.com/p/40c512f7b512814085f2fde17bf2219e).
- Copia previa: [JSON](notion_before/40c512f7b512814085f2fde17bf2219e.json).
- Cambios: Una nota breve de vigencia al inicio; Contextualizada la recomendación temporal histórica; Evitada reapertura aparente de T0/ventana ya orientados; Retiradas dependencias y estado histórico repetidos; Retirado contador bibliográfico histórico.
- Verificación: etiquetas especiales, menciones, enlaces, propiedades y vigencia única conservados.

### F1.18

- Página: [F1.18](https://app.notion.com/p/429512f7b51281c686dcd44abe96c22f).
- Copia previa: [JSON](notion_before/429512f7b51281c686dcd44abe96c22f.json).
- Cambios: Consolidada la actualización final de ventana en la vigencia; Una nota breve de vigencia al inicio; Consolidado siguiente paso sin repetir planificación global; Conservada en vigencia la cautela sobre tarjeta/evento e invariancia entre estados.
- Verificación: etiquetas especiales, menciones, enlaces, propiedades y vigencia única conservados.
- Aviso no_match resuelto mediante lectura y sustitución ajustada.

### F1.19

- Página: [F1.19](https://app.notion.com/p/423512f7b51281dca993ee4f5c315c25).
- Copia previa: [JSON](notion_before/423512f7b51281dca993ee4f5c315c25.json).
- Cambios: Consolidada la actualización final de Q en la vigencia; Una nota breve de vigencia al inicio; Retirados estados y próximo paso histórico repetidos; Retirado contador bibliográfico global.
- Verificación: etiquetas especiales, menciones, enlaces, propiedades y vigencia única conservados.
- Aviso no_match resuelto mediante lectura y sustitución ajustada.

### F1.20

- Página: [F1.20](https://app.notion.com/p/429512f7b51281cc9864d50cbd212417).
- Copia previa: [JSON](notion_before/429512f7b51281cc9864d50cbd212417.json).
- Cambios: Una nota breve de vigencia al inicio; Retirada repetición de planificación global.
- Verificación: etiquetas especiales, menciones, enlaces, propiedades y vigencia única conservados.

[Registro estructurado](CLEANUP_TECHNICAL_REPORTS.json).

