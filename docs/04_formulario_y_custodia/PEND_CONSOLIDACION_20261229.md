# Consolidación del Formulario A v1.2 · 29-12-2026

**Alcance:** una entrega desde P3-D; sustituye al parche PEND-01 no instalado. Integración de cambios comunicados por el investigador y controles verificables. No es autorización de producción ni certificación de la edición remota.

| Punto | Decisión del investigador | Estado restante |
|---|---|---|
| PEND-01 | Cinco enunciados TIPI revisados, DEC-074. | Captura estructural y ratificación. |
| PEND-02 | Sin nueva decisión en esta entrega. | Ratificar reglas de incompletitud y discordancias. |
| PEND-03 | Opción A, DEC-075: criterio H/M informado sin A05b. | Confirmar textos y valoración tutor/DPD. |
| PEND-04 | Pospuesto, DEC-076: consentimientos y extracciones de A y B independientes. | Aprobación del aviso del Estudio A, consentimiento y garantías; B fuera del alcance. |
| PEND-05 | DEC-077: nueva navegación final comunicada. | Comprobación API + interfaz, protocolo remoto autorizado. |
| PEND-06 | Mantener DEC-073. | Ratificación del tutor; no cambia Q ni se guarda q_sem real. |
| PEND-07 | Mantener A48 sin cambios; descriptiva, fuera de X. | Ratificación y piloto autorizado de comprensión/duración. |

## Rutas esperadas

```text
Secciones 1–24: preguntas idénticas salvo los cinco títulos TIPI.
A80 Sí individual ───────────────────→ 27 Gracias por participar → ENVIAR
A80 No / duda ──→ 26 Consulta con el equipo ── Siguiente → 1
Negativa / incumplimiento ──→ 25 Salida ───── Siguiente → 1
Cerrar Salida o Consulta: sin envío.
```

A80 afirmativo tiene que apuntar **explícitamente a 27**; «siguiente sección» iría a Salida (25). También deben conservarse todos los destinos por opción de A01, A03–A06, A09–A10, A12, A17, A58 y A72. Volver a 1 no equivale a borrar el borrador ni las respuestas ya escritas; cerrar la pestaña es el camino previsto para desistir, no se debe incitar a cambiar una negativa. Evitar el enlace de nuevo envío, la edición posterior y el autoguardado. Candidato real cerrado; no realizar envíos de prueba al mismo.

## PEND-03, textos pendientes de comprobación

Texto propuesto para invitación y entrada/criterios iniciales, no para añadir una pregunta:

> El Estudio A se centra en relaciones de pareja heterosexuales entre un hombre y una mujer que cumplan los criterios de inclusión indicados.

No recoger una variable nueva de orientación; informar antes de emitir/usar códigos reales. El alcance H/M y demás criterios permanecen sujetos a aprobación del protocolo. No modificar A02, ni su descripción exacta de versión del aviso.

## Verificación estructural autenticada (TEST)

Seguir [PEND01_TIPI_REVISION_20261229.md](PEND01_TIPI_REVISION_20261229.md) para congelar el manifiesto desde `forms.get` (solo estructura). En la misma sesión de PowerShell tras la captura:

```powershell
& $py .\tools\verificar_revision_form_a.py --manifiesto (Join-Path $salida 'manifiesto_form_a_test_api_v2_v1_2.json') --estructura (Join-Path $salida 'estructura_test_forms_get.json')
if ($LASTEXITCODE -ne 0) { throw 'Estructura incorrecta; no importar ni sincronizar' }
```

El verificador verifica huella y registro TEST, compara contra el manifiesto histórico sin sobrescribirlo: 80 preguntas, opciones, tipos, obligatoriedad, misma ubicación, IDs estables si es la misma instancia, cinco enunciados esperados, tres secciones finales reordenadas y todos los saltos por opción (incluido A80). Si hay una copia nueva, exige registro TEST previo; los IDs pueden cambiar, las rutas lógicas no. Un manifiesto congelado no equivale por sí solo a una prueba funcional.

**Límite API:** [Google Forms API REST, PageBreakItem](https://developers.google.com/workspace/forms/api/reference/rest/v1/forms) no expone en este recurso el destino al terminar una sección. La captura sí permite revisar opciones de pregunta con salto, títulos, orden y descripciones originales. Verificar los saltos por defecto en el editor/vista previa, no declarar comprobado algo que la API no acredita.

## Lista de aceptación visual · ambos formularios

1. Editor: confirmar que 25 Salida y 26 Consulta tienen «Ir a la sección 1» después de cada sección; 27 Gracias por participar al final; A80 Sí apunta expresamente a 27 y las dos demás opciones a 26. Comprobar el resto de destinos por opción y que ninguna opción tenga «Enviar formulario».
2. Vista previa TEST, ventanas separadas, datos ficticios: A01 negativa, A03/A04/A05 No, A09/A12 No, dudas/NR, A06 reenvío/duda, A10 duda, A72 duda, A80 no/duda. Para cada caso, observar solo Siguiente, volver a 1; cerrar y comprobar que el contador TEST no aumenta. No probar con datos reales. Validar ambas ramas normales hasta 27 con A80 afirmativo; solo 27 muestra Enviar.
3. En ambos editores: confirmar instrucciones explícitas de cerrar sin enviar en Salida y Consulta, texto de PEND-03 en invitación y criterio inicial, autoguardado inhabilitado, edición posterior y resumen desactivados, avisos propios de A. El candidato sigue sin aceptar respuestas; comprobar su configuración por editor/vista previa sin enviar.
4. Si un retorno conserva datos, cerrar y abrir un formulario nuevo para corregir. No reutilizar códigos ni inventar un consentimiento. El software conserva rechazo local de NEGATIVA/SIN_EVIDENCIA/REVISION y los controles P3-C1.

## Contingencia de envíos improcedentes (borrador operativo, no autorizado)

No se confunde rechazo local con borrado en Forms. Si llega una negativa o respuesta improcedente a pesar de las rutas, detener la importación afectada, identificar inequívocamente su ID nativo en un entorno autorizado, confirmar que no es el informe válido de otra persona, y aplicar el protocolo aprobado por tutor/DPD. No hacer borrado masivo ni registrar contenido sensible en incidencias. La interfaz Responses > Individual permite borrar una respuesta concreta ([ayuda de Google](https://support.google.com/docs/answer/2917686?hl=es)); si el ID no se puede asociar sin ambigüedad, escalar antes de borrar. Revisar separadamente hojas vinculadas, copias, exportaciones y retención; comprobar ausencia remota mediante barrido autorizado antes de cerrar. P3-C1 cubre el circuito de retirada de informes aceptados y vinculados; no se presupone que mapea todas las negativas sin consentimiento. Falta formalizar esa contingencia y la autorización antes de producción. No borrar las respuestas anteriores del ensayo sin decisión explícita.

**Cierre:** conservar evidencia v1.1 intacta. Usar custodia TEST nueva y respuestas ficticias nuevas trazables a v1.2; no mezclar respuestas de instrumentos editados. Ningún cambio en modelos, 49 X, RAS, Q ni consentimientos de B. No activar producción.
