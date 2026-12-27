# F1.08 — Identidad y particiones sin personas compartidas

**Vigencia 23-11-2026, posterior al acta y a las aclaraciones del investigador:** TIPI-SPA10 por persona, selección estadística de ítems con datos TFG, duración mínima3 meses y ruptura máxima12 meses; T0 anterior al inicio, una observación por par y estudio SEM para Q. RAS7 se mantiene como línea. Copias, ventanaT1 y modelo exacto siguen por concretar. [Consolidación y orden de trabajo](../08_archivo_historico/cortes_anteriores/POST_TUTOR_PROJECT_UPDATE_2026-11-23.md). El prototipo v0.1 es legado de ingeniería y no habilita recogida real.

**23-11-2026. Diseño documental compatible con v0.1; implementación de captación pendiente de protocolo.** [F1.07](INCLUSION_AND_RECRUITMENT_PROPOSAL.md), [alcance](../01_gestion_y_alcance/PROJECT_SCOPE.md), [DATASET](DATASET.md), DEC-027 y PROV-008. El acta indica usar la propuesta actual de identidad; se desarrolla sin inventar responsable, lugar de custodia o retención.

## 1. Tres identificadores, tres funciones

| Identificador | Función | Regla |
| --- | --- | --- |
| Código personal estable | Reconocer la misma persona en diferentes relaciones | Aleatorio, opaco, distinto entre personas; no derivarlo de nombre, correo, teléfono o fecha de nacimiento |
| Código de relación | Enlazar las dos autorrespuestas al mismo registro | No sustituye al código personal; no se regenera una relación al cambiar quién ocupa A/B |
| Versión/estado de envío | Resolver correcciones y duplicados de una respuesta | Un nuevo envío no crea automáticamente otra relación o persona |

La aleatoriedad no convierte los datos en anónimos. La identidad estable y el grafo de relaciones permiten vinculación y necesitan control de acceso. La versión anonimizada de entrega se prepara por separado conforme a F1.15; no se publica un grafo de personas real por quitar los nombres.

## 2. Flujo propuesto de códigos y autorrespuesta

1. Antes de responder, cada participante recibe o recupera su código personal por el mecanismo aprobado. La generación técnica puede emplear tokens aleatorios robustos; no se establece aquí un canal de contacto o autenticación obligatorio.
2. Para una relación se crea un código común de enlace. Cada miembro usa su código personal y responde sus propias secciones. No mostrar respuestas o puntuaciones del otro para verificar el enlace.
3. La recepción comprueba dos códigos personales distintos, correspondencia de relación/episodio, versiones y participación. A/B son posiciones administrativas, no géneros ni jerarquías.
4. Antes de convertir a ML se resuelven duplicados y referencias temporales; los identificadores quedan como CONTROL. No hacer one-hot ni usarlos como atributos del predictor.
5. La persona puede guardar su código según el procedimiento acordado. Si hay recuperación mediante contacto, la tabla de enlace se custodia en un entorno separado con permisos definidos; no se incorpora a ML, Git o Notion.

El mecanismo de emisión/recuperación, quién custodia, dónde, por cuánto tiempo y cómo se verifica una solicitud son campos del protocolo institucional pendientes. Este diseño no afirma que Google Forms resuelva identidad, privacidad interpersonal o recuperación por sí mismo. No confundir un código que cualquiera pueda copiar con una identidad autenticada.

## 3. Duplicados, pérdida y duda de identidad

| Incidencia | Tratamiento propuesto |
| --- | --- |
| Mismo código en ambos miembros | Detener incorporación y revisar; no es una díada válida |
| Mismo código utilizado aparentemente por personas distintas | Cuarentena/revisión según protocolo, sin corregir por suposición |
| Misma persona declara que perdió el código | Recuperación por mecanismo aprobado si existe; no generar otro y asumir independencia |
| No puede recuperarse o verificarse la continuidad | Marcar identidad incierta y apartar de las particiones evaluables hasta resolver; registrar pérdida sin inventar enlace |
| Dos envíos del mismo miembro/relación | Versionar y resolver cuál es válido por regla previa; no seleccionar el que mejore predicción |
| Par repetido o reconciliación | Aplicar política de episodios de F1.07/Q14; v0.1 rechaza un par duplicado |
| Corrección o retirada posterior | Actualizar linaje/versiones y auditar otra vez componentes/splits; las predicciones derivadas pueden verse afectadas |

No enlazar automáticamente a partir de combinaciones de edad, zona, rasgos o respuestas similares. Tampoco basta un hash de un dato personal: sin protocolo puede ser reproducible/adivinable y no evita identidades duplicadas o compartidas.

## 4. Grafo y unidad de partición

Cada persona es un nodo; cada relación, una arista. Una cadena A–B y B–C conecta tres personas: sus relaciones deben ir al mismo lado de cada división. Separar solo relationship_id, person_a_id o filas permite que B aparezca en entrenamiento y prueba.

`src/tfg/evaluation/splits.py` implementa `component_groups`, `person_disjoint_folds` y `assert_disjoint`. Las componentes se calculan **antes** del intercambio A/B y se conservan en todas las comparaciones, ablaciones y sensibilidades que compartan dataset. Cada transformación, imputación y ajuste se aprende dentro del entrenamiento correspondiente. El aumento de orientaciones no duplica N independiente.

| Ejemplo ficticio | Componentes | Implicación |
| --- | --- | --- |
| P1–P2, P2–P3 y P4–P5 | Dos: una de dos relaciones y otra de una | No dividir la cadena P1/P2/P3 entre train/test |
| Todas las relaciones forman una cadena | Una | No existe CV person-disjoint de dos o más grupos sobre ese conjunto |
| Hay cinco componentes de tamaños muy distintos | Cinco | El conteo permite considerar cinco grupos, pero no demuestra potencia, estabilidad o viabilidad de ajuste interno |

El código v0.1 usa cinco grupos como configuración de ingeniería. En datos reales, K se decide después de auditar el número/tamaño de componentes y se congela antes de comparar resultados. No separar una componente para forzar K, balancear target, estado o edad. Si no hay suficientes componentes, informar la limitación y revisar diseño/recogida con el tutor; no declarar la separación conseguida.

## 5. Auditoría previa de viabilidad

Registrar, sin publicar identificadores: número de relaciones, personas únicas, componentes, distribución de relaciones/personas por componente, fracción de la componente mayor, duplicados, self-pairs, identidades ausentes y casos inciertos. La auditoría debe incluir también los datos usados en cualquier ajuste interno; un outer split válido puede dejar insuficientes componentes para inner CV.

Para cada partición comprobar la intersección de personas train/test vacía, cobertura de relaciones, una asignación por relación, ausencia de clones/orientaciones cruzadas y que las transformaciones no vieron test. Documentar tamaños y distribución descriptiva por grupos. Ni el script ni un split sin solapamiento prueban que el recuerdo T0 sea válido o que las díadas colaboradoras representen todas las relaciones.

Se añade una utilidad de ingeniería de solo lectura, [audit_person_components.py](../../tools/audit_person_components.py), que produce únicamente agregados del grafo. Su modo demo contiene identidades ficticias y no crea registros de participantes. Las decisiones estadísticas y la elección final de K siguen en F1.12/cierre metodológico.

## 6. Cambios y reproducibilidad

Mantener versiones de formularios, importador, dataset y particiones; registrar hashes en almacenamiento autorizado. No confundir schema_version con versión de instrumento/instrucción. Una corrección de identidad puede fusionar componentes y cambia la evaluación; regenerar splits/versiones con motivo y no sobrescribir una corrida histórica como si usara los mismos datos.

No almacenar tablas de enlace/contacto ni identificadores reales en los entregables de seguimiento. El informe público puede describir tamaños agregados revisados y procedimiento; publicar particiones identificables o modelos reales requiere la revisión prevista, no esta tarea.

## 7. Cobertura de F1.08

Se entregan: diseño de códigos estables y custodia separada con pendientes identificados; tratamiento de duplicados/pérdida/duda; protocolo de componentes compatible con la infraestructura; auditoría de tamaño/viabilidad sin fijar cinco grupos reales. Completar el diseño no crea una identidad de participante, resuelve la custodia institucional ni ejecuta una evaluación real.
