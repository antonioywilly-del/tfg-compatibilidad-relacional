"""Regenera diccionario y matriz de preguntas desde el contrato versionado."""
import json
from pathlib import Path
import pandas as pd
from tfg.data.schema import FIELDS, PERSON, INTERESTS, VALUES, export_schema
from tfg.data.synthetic import generate
from tfg.features.pairs import build

QUESTIONS = {
    "edad": "¿Qué edad tenías al empezar la relación? (años cumplidos)",
    "zona": "¿Vivías en la provincia de referencia del estudio, otra provincia o en el extranjero? (fijar provincia antes del piloto)",
    "estudios": "¿Cuál era el nivel más alto de estudios que habías completado?",
    "sector_profesional": "¿En qué sector desarrollabas tu actividad principal?",
    "situacion_laboral": "¿Cuál era tu situación laboral principal?",
    "necesidad_autonomia": "En general, ¿cuánta necesidad tenías de tomar tus propias decisiones? (1 muy poca; 3 intermedia; 5 mucha)",
    "flexibilidad": "¿Con qué facilidad te adaptabas a cambios de planes? (1 mucha dificultad; 3 intermedia; 5 mucha facilidad)",
    "estilo_conflicto": "Antes de esta relación, ante desacuerdos cercanos, ¿cuál solía ser tu primera respuesta? No pienses en conflictos ocurridos con esta pareja.",
    "modelo_relacion": "¿Qué modelo de relación deseabas al inicio? Abierta es una categoría específica; otra no monogamia consensuada evita doble selección.",
    "objetivo_relacional": "¿Qué objetivo describía mejor lo que buscabas? Estable sin horizonte definido; largo plazo con intención de continuidad; sin definir; otro.",
    "deseo_hijos": "¿Deseabas tener hijos en algún momento?",
    "actitud_matrimonio": "¿Qué actitud tenías hacia casarte?",
    "ritmo_relacion": "¿A qué ritmo deseabas avanzar en compromiso? (1 muy lentamente; 3 intermedio; 5 muy rápidamente)",
    "contacto_deseado": "¿Cuánto contacto remoto deseabas? (1 menos de semanal; 2 semanal; 3 varios días/semana; 4 diario; 5 varias veces/día)",
    "encuentros_deseados": "¿Con qué frecuencia deseabas veros? (1 menos de mensual; 2 mensual; 3 semanal; 4 varios días/semana; 5 diario)",
    "independencia_deseada": "¿Cuánta independencia deseabas mantener dentro de la pareja? (1 muy poca; 3 intermedia; 5 mucha)",
    "limites_amistades": "¿Qué importancia tenía conservar tus amistades propias? (1 ninguna; 3 intermedia; 5 mucha)",
    "limites_tiempo_individual": "¿Qué importancia tenía disponer de tiempo a solas? (1 ninguna; 3 intermedia; 5 mucha)",
    "privacidad_deseada": "¿Cuánta privacidad deseabas mantener en comunicaciones personales? (1 muy poca; 3 intermedia; 5 mucha)",
    "espacio_personal": "¿Qué importancia tenía disponer de espacio personal propio? (1 ninguna; 3 intermedia; 5 mucha)",
    "integracion_familiar": "¿Cuánta participación de las familias deseabas en la vida de pareja? (1 muy poca; 3 intermedia; 5 mucha)",
    "movilidad_geografica": "¿Qué disposición tenías a cambiar de localidad por un proyecto de pareja? (1 ninguna; 3 intermedia; 5 mucha)",
    "preferencia_rutina": "¿Cuánto preferías una rutina cotidiana previsible? (1 muy poco; 3 intermedio; 5 mucho)",
    "horario_vital": "¿Qué patrón de actividad diaria describía mejor tus horarios habituales?",
    "centralidad_trabajo": "¿Qué prioridad tenía el trabajo en tu vida? (1 muy baja; 3 intermedia; 5 muy alta)",
    "frecuencia_ocio_nocturno": "¿Con qué frecuencia salías por ocio nocturno? (1 nunca; 2 menos de mensual; 3 mensual; 4 semanal; 5 varias veces/semana)",
    "preferencia_mascotas": "¿Querías convivir con mascotas?",
    "preferencia_edad_min": "¿Cuál era la edad mínima que preferías para una posible pareja adulta?",
    "preferencia_edad_max": "¿Cuál era la edad máxima que preferías para una posible pareja adulta?",
    "distancia_maxima_km": "¿Qué distancia máxima aproximada entre residencias aceptarías al iniciar una relación? (km; no responde si no puedes concretarlo)",
    "preferencia_hijos": "¿Qué deseo de tener hijos preferías que tuviera una posible pareja?",
    "preferencia_objetivo_relacional": "¿Qué objetivo relacional preferías que tuviera una posible pareja?",
    "preferencia_rutina_pareja": "¿Cuánta preferencia por una rutina previsible deseabas en otra persona? (1 muy poca; 3 intermedia; 5 mucha)",
    "preferencia_ocio_nocturno_pareja": "¿Con qué frecuencia preferías que tu pareja saliera por ocio nocturno? (1 nunca; 2 menos de mensual; 3 mensual; 4 semanal; 5 varias veces/semana)",
    "preferencia_valor_familia_pareja": "¿Qué importancia deseabas que otra persona diera a la familia? (1 ninguna; 3 intermedia; 5 mucha)",
}

def main():
    Path("docs").mkdir(exist_ok=True)
    lines=["# Diccionario exhaustivo v0.1.1", "", "Generado con `python scripts/build_design_tables.py`. RAW son puntuaciones/códigos preparados, no ítems originales de escalas. Todos los campos existen; null solo donde se indica. Reglas adicionales en DATASET y validador Python.", "", "| Campo | Clase | Bloque | Tipo | Dominio/codificación | Admite null |", "|---|---|---|---|---|---|"]
    for n,s in FIELDS.items():
        domain=", ".join(s.choices) if s.choices else (f"[{s.low}, {s.high}]" if s.low is not None else ("true/false" if s.kind=="boolean" else "cadena no vacía"))
        lines.append(f"| {n} | {s.role} | {s.block} | {s.kind} | {domain} | {'sí' if s.nullable else 'no'} |")
    Path("docs/DATA_DICTIONARY.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    export_schema("configs/relationship.schema.json")
    x,lineage=build(pd.DataFrame(generate(12)))
    registry={n:{"role":"T0_RAW" if n in FIELDS else "T0_DERIVED","sources":list(sources),"blocks":sorted({FIELDS[s].block for s in sources})} for n,sources in lineage.items()}
    Path("configs/feature_registry.json").write_text(json.dumps(registry,indent=2,ensure_ascii=False),encoding="utf-8")
    lines=["# Matriz de preguntas individuales v0.1.1", "", "Repetir para Persona A y Persona B. Todos los campos de esta matriz son T0 retrospectivos: prefijos `a_` y `b_`. Los nombres técnicos no se muestran a participantes. Ninguna pregunta propia se presenta como escala validada. No lo recuerdo/no respondo → null. El vocabulario nominal completo está en DATA_DICTIONARY.", "", "Las escalas 1–5 propias se convierten a (x−1)/4, con opciones 2 y 4 como niveles intermedios salvo frecuencias explícitas. Es una codificación ordinal provisional: no se ha demostrado equidistancia psicológica. Campos 0/1 corresponden a selección/no selección; ambas opciones requieren respuesta al bloque.", "", "| Variable por persona | Borrador de pregunta o bloque | Respuesta | Recuerdo | Aporte y posible feature de pareja | Prioridad/coste |", "|---|---|---|---|---|---|"]
    for name,s in PERSON.items():
        if name.startswith('big_five_'):
            question="Bloque Big Five validado pendiente: dominio "+{"o":"apertura","c":"responsabilidad","e":"extraversion","a":"amabilidad","n":"neuroticismo/afectividad negativa"}[name[-1]]+". No preguntar una autocalificación única."
            response="Puntuación por clave del instrumento → [0,1]"
        elif name.startswith('apego_'):
            question="Bloque de apego global validado pendiente: "+name.removeprefix('apego_')+". Referir a tendencias previas, no vínculo actual con esta pareja."
            response="Puntuación por clave del instrumento → [0,1]"
        elif name.startswith('interes_'):
            question="Al inicio, ¿te interesaba "+name.removeprefix('interes_').replace('_',' ')+"? (parte de selección múltiple)"
            response="Sí/no en multiselección → 1/0"
        elif name.startswith('valor_'):
            question="¿Qué importancia tenía para ti "+name.removeprefix('valor_').replace('_',' ')+"? (1 ninguna; 3 intermedia; 5 mucha)"
            response="1–5 → [0,1]"
        else:
            question=QUESTIONS[name]
            response=" / ".join(s.choices) if s.choices else ("1–5 → [0,1]" if s.high==1 else f"Número [{s.low}, {s.high}]")
        recall="Más concreto; confirmar recuerdo" if s.block=="contexto" else "Riesgo retrospectivo; permitir no recuerda"
        contribution={"contexto":"Contexto distinto de preferencias; diferencia/coincidencia", "personalidad":"Rasgos; distancia multivariada sin asumir beneficio", "apego":"Dimensiones continuas; diferencias", "autonomia":"Autonomía general; revisar redundancia con independencia", "flexibilidad":"Adaptación; secundaria", "conflicto":"Tendencia general; coincidencia descriptiva, no tabla de compatibilidad", "intereses":"Ocio compartido; Jaccard", "valores":"Prioridades; distancia, revisar carrera/trabajo", "proyecto_vital":"Objetivos estructurales; coincidencia y ajustes", "expectativas":"Cercanía deseada; diferencias, revisar autonomía", "limites":"Privacidad/amistades/espacio; diferencias y redundancia", "estilo_de_vida":"Hábitos/proyecto cotidiano; coincidencia/diferencias", "preferencias":"Diferencia entre rasgo propio y deseo sobre otro; ajuste dirigido"}[s.block]
        cost="Alta prioridad; varios ítems por escala" if s.block in ("personalidad","apego") else ("Opcional; recortar primero" if name in ("flexibilidad","sector_profesional") else "Un ítem o celda; revisar carga en piloto")
        lines.append(f"| {name} | {question} | {response} | {recall} | {contribution} | {cost} |")
    lines += ["", "## Preguntas comunes, control y resultado", "", "| Campo | Pregunta / origen | Clase | Decisión |", "|---|---|---|---|"]
    for n,s in FIELDS.items():
        if n.startswith(('a_','b_')): continue
        if n=='distancia_aproximada_km': q="Al inicio, ¿a cuántos kilómetros aproximadamente vivíais? Sin dirección exacta."
        elif n=='referente_satisfaccion': q="Metadato de protocolo relacion_completa para ambos estados. DEC-067."
        elif n.startswith('satisfaccion_'): q="RAS de Moral (2008) adaptada. Siete respuestas individuales sobre toda la relación, desde el inicio hasta hoy o hasta la ruptura."
        elif n.startswith(('compromiso_','confianza_')): q="Reservado y excluido del formulario mínimo; escala pendiente."
        elif n.startswith('atraccion_'): q="No se recoge aquí; futuro experimento independiente de fotografía y valoración 1–5."
        elif n.startswith('consentimiento_'): q="¿Aceptas participar tras leer la información del estudio? Sí/no, individual."
        elif n.startswith('respuesta_propia_'): q="¿Has respondido personalmente tus propias preguntas? Sí/no."
        elif n.startswith('mayor_edad_actual_'): q="¿Tienes 18 años o más? Sí/no, individual."
        elif n=='estado_relacion': q="¿La relación continúa actualmente o ha finalizado?"
        elif n=='duracion_relacion_meses': q="¿Cuántos meses duró o lleva durando esta relación? Mínimo un mes."
        else: q="Generado/derivado por el sistema o revisión del protocolo; no pregunta subjetiva."
        lines.append(f"| {n} | {q} | {s.role} | No input salvo distancia T0 |")
    lines += ["", "Edad al inicio también comprueba elegibilidad adulta provisional. La recogida de identificadores usa tokens estables de custodia separada, no nombres. No recolectar metadatos extra de plataforma sin necesidad documentada."]
    Path("docs/FORM_ITEMS.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    for d in ('data/raw','data/interim','data/processed'):
        Path(d).mkdir(parents=True,exist_ok=True)
    print(f"Diccionario: {len(FIELDS)} campos; features: {len(x.columns)}; preguntas/variables por persona: {len(PERSON)}")

if __name__=='__main__': main()
