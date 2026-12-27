"""Document existing calculations; do not score participant records."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
snapshot = json.loads((ROOT / 'SOURCE_ROWS.json').read_text(encoding='utf-8-sig'))
entries = []

fixed = {
 'big_five_e': '(tipi_01 + (8 - tipi_06)) / 2',
 'big_five_a': '((8 - tipi_02) + tipi_07) / 2',
 'big_five_c': '(tipi_03 + (8 - tipi_08)) / 2',
 'big_five_n': '(tipi_04 + (8 - tipi_09)) / 2',
 'big_five_o': '(tipi_05 + (8 - tipi_10)) / 2',
 'apego_ansiedad': '(ecr12_02 + ecr12_03 + ecr12_07 + ecr12_08 + ecr12_10 + ecr12_12) / 6',
 'apego_evitacion': '(ecr12_01 + ecr12_04 + ecr12_05 + ecr12_06 + ecr12_09 + (8 - ecr12_11)) / 6',
}
special = {
 'satisfaccion_ras': (
  'PENDIENTE: confirmar copia, rango y clave RAS7 antes de puntuar.\n'
  'Regla general: suma de los 7 ítems orientados / 7; inverso = L + U - respuesta (L/U = límites de la copia).\n'
  'Solo si se confirma orden con 4 y 7 negativos y rango 1–5: '
  '(ras7_01 + ras7_02 + ras7_03 + (6 - ras7_04) + ras7_05 + ras7_06 + (6 - ras7_07)) / 7.\n'
  'En una copia 1–7 se usaría 8 - x en los inversos confirmados. Sin clave verificada: null. '
  'Propuesta de omisiones: exigir 7/7 válidos; si falta alguno, null. Fuente: Guía escalas §5 y §8.'),
 'duracion_observada_dias': (
  'Con fechas exactas reconciliadas del mismo episodio: finalizada = fin_precision - inicio_precision; '
  'vigente = fecha_corte_duracion - inicio_precision, expresado en días (segundos / 86400 si hay horas).\n'
  'El corte debe estar documentado; no usar la fecha individual de respuesta por defecto. Vigente = duración censurada.\n'
  'Si falta el corte, hay contradicción, resultado negativo o fechas aproximadas: null en este campo puntual. '
  'Conservar intervalos aparte; el esquema no contiene todos los metadatos necesarios. Fuente: F1.20 §2–6.'),
 'q_sem': (
  'PENDIENTE: Q = puntuación obtenida del modelo/receta bilateral de satisfacción que se ratifique, '
  'con RAS T1 de A y B y su versión/calibrador de entrenamiento.\n'
  'Todavía no existe fórmula numérica final: mantener null. APIM no genera por sí mismo un Q único. '
  'No sustituirlo por media, suma o media armónica elegidas por defecto; no incorporar predictores T0.\n'
  'Requiere instrumento, referencia T1, validez bilateral y regla de omisiones acordados. Fuente: SEM diádico §2; F1.18/F1.20.'),
 'q_status': (
  'PROPUESTA operativa de precedencia, pendiente de ratificar: si incumple de forma confirmada criterios del análisis, '
  '"no_evaluable"; si no hay modelo/receta Q ratificados, "pendiente_modelo".\n'
  'Con modelo ratificado pero datos/metadatos requeridos todavía incompletos o en revisión: "pendiente_datos". '
  'Solo con Q válido realmente calculado y trazable: "calculado".\n'
  'No convertir datos ausentes en Q = 0. No usar como predictor. Fuente: dominio del Excel; F1.20 §5 y Dataset MVP.'),
 'coincide_deseo_hijos': (
  'PENDIENTE resolver contradicción de tipo: deseo_hijos figura como categoría, pero su dominio admite conjuntos.\n'
  'Si se confirma una única categoría por persona: 1 si deseo_hijos_A = deseo_hijos_B; 0 si difieren; '
  'null si falta alguna o alguna es no_decidido, según la regla histórica del derivado.\n'
  'Si se permiten varias categorías, acordar comparación de conjuntos antes de calcular: mientras tanto null. '
  'No equiparar igualdad con intersección. Fuente: diccionario; estructura piloto §auditoría.'),
 'jaccard_intereses': (
  'Para los 12 interes_* enumerados en sources (excluye interes_mascotas): '
  'n_comunes = número de intereses con A = 1 y B = 1; n_union = número con A = 1 o B = 1.\n'
  'jaccard_intereses = n_comunes / n_union. Resultado 0–1. Exigir los 12 valores 0/1 de cada miembro.\n'
  'Si hay un dato ausente/inválido o n_union = 0: null (no 0 ni 1). '
  'Añadir mascotas exigiría revisar y versionar sources y domain. Fuente: Dataset H/M, derivados.'),
 'ajuste_edad': (
  'Dirección A→B: 1 si preferencia_edad_min_A <= edad_B <= preferencia_edad_max_A; 0 si queda fuera.\n'
  'Si falta un dato, no es entero >= 18 o mínimo > máximo: null. Límites incluidos. '
  'A declara la preferencia y B aporta su perfil T0; para B→A se intercambian los roles. Fuente: Dataset MVP/H-M.'),
 'ajuste_distancia': (
  'Dirección A→B: 1 si distancia_aproximada_km <= distancia_maxima_km_A; 0 si la supera.\n'
  'Ambos datos deben ser finitos y >= 0; si falta alguno o la distancia está sin reconciliar: null. '
  'El límite 0 es válido. Para B→A usar distancia_maxima_km_B. Fuente: Dataset MVP; hipótesis C-E06.'),
 'ajuste_hijos': (
  'PENDIENTE confirmar significado y tipo de deseo_hijos. Si es deseo de hijos futuro, una sola categoría: '
  'A→B = 1 si deseo_hijos_B pertenece al conjunto preferencia_hijos_A; 0 si no pertenece.\n'
  'Sin respuestas válidas, con tipo/semántica sin resolver o si pregunta por hijos que B ya tiene (perfil ausente): null. '
  'No comparar preferencia_hijos_A con preferencia_hijos_B. Fuente: Dataset H/M; hipótesis C-E06.'),
 'ajuste_ocio_nocturno': (
  'PENDIENTE tabla de correspondencia/aceptación entre preferencia_ocio_nocturno_pareja_A '
  'y frecuencia_ocio_nocturno_B.\n'
  'Una vez acordada: A→B = 1 si la frecuencia de B está entre las aceptadas por A; 0 si no. '
  'Sin tabla o dato válido: null. No inventar cortes para ocasional/frecuente ni comparar dos preferencias. '
  'Fuente: Dataset H/M; hipótesis C-E06.'),
 'ajuste_mascotas': (
  'PENDIENTE: definir y recoger el perfil factual de B que corresponda a preferencia_mascotas_A. '
  'Con ese perfil y regla acordados: A→B = 1 si cumple lo aceptado por A; 0 si no.\n'
  'Actualmente null: dos preferencias o interes_mascotas_B no indican por sí solos tenencia/convivencia. '
  'Con datos ausentes o semántica pendiente: null. Fuente: Dataset H/M; hipótesis C-E06.'),
 'ajuste_rutina': (
  'PENDIENTE confirmar si preferencia_rutina_pareja significa cronotipo y qué categorías se aceptan.\n'
  'Solo si se confirma correspondencia exacta: A→B = 1 si horario_vital_B = preferencia_rutina_pareja_A; '
  '0 si difieren. Mientras no se ratifique, o si falta un dato válido: null. '
  'No comparar dos preferencias ni restar códigos horarios. Fuente: hipótesis C-E06; estructura piloto S14.'),
 'ajuste_valor_familia': (
  'Dirección A→B: S_A = conjunto de niveles 1–5 aceptados en preferencia_valor_familia_pareja_A. '
  'Resultado = 1 si valor_familia_B pertenece a S_A; 0 si no pertenece.\n'
  'Si falta un dato, S_A es vacío/inválido o valor_familia_B no es un entero 1–5: null. '
  'No comparar dos preferencias. Para B→A intercambiar roles. Fuente: dominio actual; hipótesis C-E06.'),
 'ajuste_estilo_conflicto': (
  '1 si estilo_conflicto_A = estilo_conflicto_B; 0 si difieren, con dos categorías válidas; '
  'null si falta alguna respuesta o es inválida.\n'
  'Es coincidencia categórica histórica, no ajuste a una preferencia ni puntuación de calidad del conflicto. '
  'No restar códigos ni ordenar estilos. Fuente: diccionario; SEM diádico.'),
}

for row in snapshot['rows']:
 if row.get('G') != 'computed':
  continue
 name = row['B']
 if name in fixed:
  text = f'{name} = {fixed[name]}.\n'
  if name.startswith('big_five_'):
   text += 'TIPI-SPA v2, respuestas originales 1–7. Invertir una sola vez. '
   if name == 'big_five_n':
    text += 'N = neuroticismo = 8 - estabilidad emocional; mayor N = menor estabilidad. '
   text += '\nOmisiones (propuesta conservadora): exigir los 2 ítems válidos; si falta alguno, null. Resultado 1–7. Fuente: Guía escalas §3 y §8.'
  else:
   text += 'Spanish ECR-12 (2020), orden abreviado 2023; respuestas originales 1–7. Solo el ítem 11 es inverso en esta copia.\n'
   text += 'Omisiones (propuesta conservadora): exigir los 6 ítems de esta dimensión válidos; si falta alguno, null. Resultado 1–7. Fuente: Guía escalas §4 y §8.'
 elif name.startswith('dif_abs_'):
  base = name.removeprefix('dif_abs_')
  text = f'{name} = abs({base}_A - {base}_B).\n'
  text += 'A/B = dos miembros distintos de la misma relación; usar puntuaciones T0 válidas en la misma escala. '
  text += 'Si falta o es inválido algún valor: null. '
  text += ('Rango 0–4; diferencia de niveles ordinales, con esa limitación.' if base.startswith('valor_') else 'Rango 0–6; conservar precisión completa.')
  text += '\nDerivado descriptivo histórico; no implica compatibilidad ni decide su inclusión en APIM/PLS. Fuente: diccionario; SEM diádico.'
 elif name in ['coincide_modelo_relacion','coincide_actitud_matrimonio']:
  base = name.removeprefix('coincide_')
  text = f'1 si {base}_A = {base}_B; 0 si difieren, con dos categorías válidas.\n'
  text += 'Si falta alguna o alguna es no_decidido: null, según la regla histórica de este derivado. '
  text += 'Conservar no_decidido en la respuesta original: no es un dato ausente. '
  text += 'Coincidencia categórica, no calidad de la relación. Fuente: diccionario.'
 else:
  text = special[name]
 entries.append({'row':row['row'],'table':row['A'],'name':name,'formula':text})

assert len(entries) == 38
assert len({e['row'] for e in entries}) == 38
(ROOT / 'FORMULA_SPEC.json').write_text(json.dumps({
 'source_sha256':snapshot['sha256'],
 'notation':'Especificaciones textuales, no fórmulas ejecutables de Excel. A/B no equivalen automáticamente a H/M. null = no calculable o ausente; 0 es válido cuando se define.',
 'entries':entries},ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Prepared {len(entries)} formula specifications')
