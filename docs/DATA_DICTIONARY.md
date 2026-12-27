# Diccionario exhaustivo v0.1.1

Generado con `python scripts/build_design_tables.py`. RAW son puntuaciones/códigos preparados, no ítems originales de escalas. Todos los campos existen; null solo donde se indica. Reglas adicionales en DATASET y validador Python.

| Campo | Clase | Bloque | Tipo | Dominio/codificación | Admite null |
|---|---|---|---|---|---|
| relationship_id | CONTROL | identidad | string | cadena no vacía | no |
| person_a_id | CONTROL | identidad | string | cadena no vacía | no |
| person_b_id | CONTROL | identidad | string | cadena no vacía | no |
| fecha_medicion | CONTROL | protocolo | string | cadena no vacía | no |
| schema_version | CONTROL | protocolo | string | 0.1.1 | no |
| is_synthetic | CONTROL | protocolo | boolean | true/false | no |
| estado_relacion | T1_VALIDATION | resultado | string | actual, finalizada | no |
| duracion_relacion_meses | T1_VALIDATION | resultado | number | [1, 1200] | no |
| referente_satisfaccion | T1_VALIDATION | resultado | string | relacion_completa | no |
| distancia_aproximada_km | T0_RAW | contexto | number | [0, 20000] | sí |
| calidad_relacion_0_100 | T1_TARGET | resultado | number | [0, 100] | no |
| consentimiento_a | CONTROL | protocolo | boolean | true/false | no |
| respuesta_propia_a | CONTROL | protocolo | boolean | true/false | no |
| mayor_edad_actual_a | CONTROL | protocolo | boolean | true/false | no |
| satisfaccion_a | T1_TARGET | resultado | number | [0, 1] | no |
| compromiso_a | T1_TARGET | resultado | number | [0, 1] | sí |
| confianza_a | T1_TARGET | resultado | number | [0, 1] | sí |
| atraccion_a_b | EXPERIMENTAL_VISUAL | visual | integer | [1, 5] | sí |
| a_edad | T0_RAW | contexto | integer | [18, 100] | no |
| a_zona | T0_RAW | contexto | string | misma_provincia, otra_provincia, extranjero | sí |
| a_estudios | T0_RAW | contexto | string | basicos, secundaria, fp, universidad, posgrado, otros | sí |
| a_sector_profesional | T0_RAW | contexto | string | servicios, industria, educacion, salud, tecnologia, administracion, otros, no_aplica | sí |
| a_situacion_laboral | T0_RAW | contexto | string | estudia, trabaja, desempleo, jubilacion, cuidados, otra | sí |
| a_big_five_o | T0_RAW | personalidad | number | [0, 1] | sí |
| a_big_five_c | T0_RAW | personalidad | number | [0, 1] | sí |
| a_big_five_e | T0_RAW | personalidad | number | [0, 1] | sí |
| a_big_five_a | T0_RAW | personalidad | number | [0, 1] | sí |
| a_big_five_n | T0_RAW | personalidad | number | [0, 1] | sí |
| a_apego_ansiedad | T0_RAW | apego | number | [0, 1] | sí |
| a_apego_evitacion | T0_RAW | apego | number | [0, 1] | sí |
| a_necesidad_autonomia | T0_RAW | autonomia | number | [0, 1] | sí |
| a_flexibilidad | T0_RAW | flexibilidad | number | [0, 1] | sí |
| a_estilo_conflicto | T0_RAW | conflicto | string | resolver_inmediatamente, tomar_distancia, negociar, evitar, mixto | sí |
| a_interes_deporte | T0_RAW | intereses | integer | [0, 1] | sí |
| a_interes_viajes | T0_RAW | intereses | integer | [0, 1] | sí |
| a_interes_naturaleza | T0_RAW | intereses | integer | [0, 1] | sí |
| a_interes_videojuegos | T0_RAW | intereses | integer | [0, 1] | sí |
| a_interes_cine | T0_RAW | intereses | integer | [0, 1] | sí |
| a_interes_musica | T0_RAW | intereses | integer | [0, 1] | sí |
| a_interes_lectura | T0_RAW | intereses | integer | [0, 1] | sí |
| a_interes_tecnologia | T0_RAW | intereses | integer | [0, 1] | sí |
| a_interes_cultura | T0_RAW | intereses | integer | [0, 1] | sí |
| a_interes_gastronomia | T0_RAW | intereses | integer | [0, 1] | sí |
| a_interes_ocio_nocturno | T0_RAW | intereses | integer | [0, 1] | sí |
| a_interes_actividades_sociales | T0_RAW | intereses | integer | [0, 1] | sí |
| a_valor_familia | T0_RAW | valores | number | [0, 1] | sí |
| a_valor_carrera | T0_RAW | valores | number | [0, 1] | sí |
| a_valor_estabilidad | T0_RAW | valores | number | [0, 1] | sí |
| a_valor_aventura | T0_RAW | valores | number | [0, 1] | sí |
| a_valor_independencia | T0_RAW | valores | number | [0, 1] | sí |
| a_valor_crecimiento_personal | T0_RAW | valores | number | [0, 1] | sí |
| a_valor_situacion_economica | T0_RAW | valores | number | [0, 1] | sí |
| a_valor_vida_social | T0_RAW | valores | number | [0, 1] | sí |
| a_valor_salud | T0_RAW | valores | number | [0, 1] | sí |
| a_modelo_relacion | T0_RAW | proyecto_vital | string | monogamia, abierta, otra_no_monogamia_consensuada, otro, sin_definir | sí |
| a_objetivo_relacional | T0_RAW | proyecto_vital | string | estable, largo_plazo, sin_definir, otro | sí |
| a_deseo_hijos | T0_RAW | proyecto_vital | string | si, no, indeciso | sí |
| a_actitud_matrimonio | T0_RAW | proyecto_vital | string | a_favor, indiferente, en_contra, indeciso | sí |
| a_ritmo_relacion | T0_RAW | expectativas | number | [0, 1] | sí |
| a_contacto_deseado | T0_RAW | expectativas | number | [0, 1] | sí |
| a_encuentros_deseados | T0_RAW | expectativas | number | [0, 1] | sí |
| a_independencia_deseada | T0_RAW | expectativas | number | [0, 1] | sí |
| a_limites_amistades | T0_RAW | limites | number | [0, 1] | sí |
| a_limites_tiempo_individual | T0_RAW | limites | number | [0, 1] | sí |
| a_privacidad_deseada | T0_RAW | limites | number | [0, 1] | sí |
| a_espacio_personal | T0_RAW | limites | number | [0, 1] | sí |
| a_integracion_familiar | T0_RAW | estilo_de_vida | number | [0, 1] | sí |
| a_movilidad_geografica | T0_RAW | estilo_de_vida | number | [0, 1] | sí |
| a_preferencia_rutina | T0_RAW | estilo_de_vida | number | [0, 1] | sí |
| a_centralidad_trabajo | T0_RAW | estilo_de_vida | number | [0, 1] | sí |
| a_frecuencia_ocio_nocturno | T0_RAW | estilo_de_vida | number | [0, 1] | sí |
| a_horario_vital | T0_RAW | estilo_de_vida | string | matutino, intermedio, nocturno, variable | sí |
| a_preferencia_mascotas | T0_RAW | estilo_de_vida | string | si, no, indiferente | sí |
| a_preferencia_edad_min | T0_RAW | preferencias | integer | [18, 100] | sí |
| a_preferencia_edad_max | T0_RAW | preferencias | integer | [18, 100] | sí |
| a_distancia_maxima_km | T0_RAW | preferencias | number | [0, 20000] | sí |
| a_preferencia_hijos | T0_RAW | preferencias | string | si, no, indeciso, indiferente | sí |
| a_preferencia_objetivo_relacional | T0_RAW | preferencias | string | estable, largo_plazo, sin_definir, otro, indiferente | sí |
| a_preferencia_rutina_pareja | T0_RAW | preferencias | number | [0, 1] | sí |
| a_preferencia_ocio_nocturno_pareja | T0_RAW | preferencias | number | [0, 1] | sí |
| a_preferencia_valor_familia_pareja | T0_RAW | preferencias | number | [0, 1] | sí |
| consentimiento_b | CONTROL | protocolo | boolean | true/false | no |
| respuesta_propia_b | CONTROL | protocolo | boolean | true/false | no |
| mayor_edad_actual_b | CONTROL | protocolo | boolean | true/false | no |
| satisfaccion_b | T1_TARGET | resultado | number | [0, 1] | no |
| compromiso_b | T1_TARGET | resultado | number | [0, 1] | sí |
| confianza_b | T1_TARGET | resultado | number | [0, 1] | sí |
| atraccion_b_a | EXPERIMENTAL_VISUAL | visual | integer | [1, 5] | sí |
| b_edad | T0_RAW | contexto | integer | [18, 100] | no |
| b_zona | T0_RAW | contexto | string | misma_provincia, otra_provincia, extranjero | sí |
| b_estudios | T0_RAW | contexto | string | basicos, secundaria, fp, universidad, posgrado, otros | sí |
| b_sector_profesional | T0_RAW | contexto | string | servicios, industria, educacion, salud, tecnologia, administracion, otros, no_aplica | sí |
| b_situacion_laboral | T0_RAW | contexto | string | estudia, trabaja, desempleo, jubilacion, cuidados, otra | sí |
| b_big_five_o | T0_RAW | personalidad | number | [0, 1] | sí |
| b_big_five_c | T0_RAW | personalidad | number | [0, 1] | sí |
| b_big_five_e | T0_RAW | personalidad | number | [0, 1] | sí |
| b_big_five_a | T0_RAW | personalidad | number | [0, 1] | sí |
| b_big_five_n | T0_RAW | personalidad | number | [0, 1] | sí |
| b_apego_ansiedad | T0_RAW | apego | number | [0, 1] | sí |
| b_apego_evitacion | T0_RAW | apego | number | [0, 1] | sí |
| b_necesidad_autonomia | T0_RAW | autonomia | number | [0, 1] | sí |
| b_flexibilidad | T0_RAW | flexibilidad | number | [0, 1] | sí |
| b_estilo_conflicto | T0_RAW | conflicto | string | resolver_inmediatamente, tomar_distancia, negociar, evitar, mixto | sí |
| b_interes_deporte | T0_RAW | intereses | integer | [0, 1] | sí |
| b_interes_viajes | T0_RAW | intereses | integer | [0, 1] | sí |
| b_interes_naturaleza | T0_RAW | intereses | integer | [0, 1] | sí |
| b_interes_videojuegos | T0_RAW | intereses | integer | [0, 1] | sí |
| b_interes_cine | T0_RAW | intereses | integer | [0, 1] | sí |
| b_interes_musica | T0_RAW | intereses | integer | [0, 1] | sí |
| b_interes_lectura | T0_RAW | intereses | integer | [0, 1] | sí |
| b_interes_tecnologia | T0_RAW | intereses | integer | [0, 1] | sí |
| b_interes_cultura | T0_RAW | intereses | integer | [0, 1] | sí |
| b_interes_gastronomia | T0_RAW | intereses | integer | [0, 1] | sí |
| b_interes_ocio_nocturno | T0_RAW | intereses | integer | [0, 1] | sí |
| b_interes_actividades_sociales | T0_RAW | intereses | integer | [0, 1] | sí |
| b_valor_familia | T0_RAW | valores | number | [0, 1] | sí |
| b_valor_carrera | T0_RAW | valores | number | [0, 1] | sí |
| b_valor_estabilidad | T0_RAW | valores | number | [0, 1] | sí |
| b_valor_aventura | T0_RAW | valores | number | [0, 1] | sí |
| b_valor_independencia | T0_RAW | valores | number | [0, 1] | sí |
| b_valor_crecimiento_personal | T0_RAW | valores | number | [0, 1] | sí |
| b_valor_situacion_economica | T0_RAW | valores | number | [0, 1] | sí |
| b_valor_vida_social | T0_RAW | valores | number | [0, 1] | sí |
| b_valor_salud | T0_RAW | valores | number | [0, 1] | sí |
| b_modelo_relacion | T0_RAW | proyecto_vital | string | monogamia, abierta, otra_no_monogamia_consensuada, otro, sin_definir | sí |
| b_objetivo_relacional | T0_RAW | proyecto_vital | string | estable, largo_plazo, sin_definir, otro | sí |
| b_deseo_hijos | T0_RAW | proyecto_vital | string | si, no, indeciso | sí |
| b_actitud_matrimonio | T0_RAW | proyecto_vital | string | a_favor, indiferente, en_contra, indeciso | sí |
| b_ritmo_relacion | T0_RAW | expectativas | number | [0, 1] | sí |
| b_contacto_deseado | T0_RAW | expectativas | number | [0, 1] | sí |
| b_encuentros_deseados | T0_RAW | expectativas | number | [0, 1] | sí |
| b_independencia_deseada | T0_RAW | expectativas | number | [0, 1] | sí |
| b_limites_amistades | T0_RAW | limites | number | [0, 1] | sí |
| b_limites_tiempo_individual | T0_RAW | limites | number | [0, 1] | sí |
| b_privacidad_deseada | T0_RAW | limites | number | [0, 1] | sí |
| b_espacio_personal | T0_RAW | limites | number | [0, 1] | sí |
| b_integracion_familiar | T0_RAW | estilo_de_vida | number | [0, 1] | sí |
| b_movilidad_geografica | T0_RAW | estilo_de_vida | number | [0, 1] | sí |
| b_preferencia_rutina | T0_RAW | estilo_de_vida | number | [0, 1] | sí |
| b_centralidad_trabajo | T0_RAW | estilo_de_vida | number | [0, 1] | sí |
| b_frecuencia_ocio_nocturno | T0_RAW | estilo_de_vida | number | [0, 1] | sí |
| b_horario_vital | T0_RAW | estilo_de_vida | string | matutino, intermedio, nocturno, variable | sí |
| b_preferencia_mascotas | T0_RAW | estilo_de_vida | string | si, no, indiferente | sí |
| b_preferencia_edad_min | T0_RAW | preferencias | integer | [18, 100] | sí |
| b_preferencia_edad_max | T0_RAW | preferencias | integer | [18, 100] | sí |
| b_distancia_maxima_km | T0_RAW | preferencias | number | [0, 20000] | sí |
| b_preferencia_hijos | T0_RAW | preferencias | string | si, no, indeciso, indiferente | sí |
| b_preferencia_objetivo_relacional | T0_RAW | preferencias | string | estable, largo_plazo, sin_definir, otro, indiferente | sí |
| b_preferencia_rutina_pareja | T0_RAW | preferencias | number | [0, 1] | sí |
| b_preferencia_ocio_nocturno_pareja | T0_RAW | preferencias | number | [0, 1] | sí |
| b_preferencia_valor_familia_pareja | T0_RAW | preferencias | number | [0, 1] | sí |
| datos_completos | CONTROL | protocolo | boolean | true/false | no |
| respuesta_valida | CONTROL | protocolo | boolean | true/false | no |
