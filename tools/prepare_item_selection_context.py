"""Extract questionnaire design metadata only; never participant observations."""
from pathlib import Path
import json
import hashlib
from collections import Counter
import openpyxl

root = Path(__file__).resolve().parents[1]
source = root / "MANUAL/Dataset/Variables_dtype.xlsx"
book = openpyxl.load_workbook(source, read_only=True, data_only=True)
raw = list(book["Variables"].values)
rows = [dict(zip(raw[0], row)) for row in raw[1:] if row and row[1]]

groups = [
    ("contexto", "Contexto personal previo", ["edad", "zona", "estudios", "situacion_laboral", "sector_profesional"], "Variables!A4:Q8", "Diccionario!B3:D3", "Datos sobre el contexto de la persona antes del inicio. No constituyen una escala psicológica única."),
    ("proyecto", "Proyecto y deseos", ["modelo_relacion", "deseo_hijos", "actitud_matrimonio"], "Variables!A9:Q11", "Diccionario!B4:D4", "Deseos sobre modelo de relación, hijos y matrimonio. Son contenidos distintos; conservar indecisión y otras respuestas con su significado."),
    ("cercania", "Cercanía deseada", ["ritmo_relacion", "contacto_deseado", "encuentros_deseados", "independencia_deseada", "contacto_habitual", "encuentros_disponibles"], "Variables!A12:Q17", "Diccionario!B5:D5", "Incluye deseos, conducta habitual previa y disponibilidad. Compartir bloque no demuestra una sola dimensión."),
    ("valores", "Valores mínimos", ["valor_familia", "valor_independencia", "valor_aventura", "valor_crecimiento_personal", "valor_estabilidad", "valor_salud", "valor_situacion_economica", "valor_vida_social"], "Variables!A18:Q25", "Diccionario!B6:D6", "Ocho prioridades vitales. No son ocho ítems equivalentes de una escala global de valores."),
    ("intereses", "Intereses", ["interes_actividades_sociales", "interes_cine", "interes_cultura", "interes_deporte", "interes_gastronomia", "interes_lectura", "interes_musica", "interes_naturaleza", "interes_ocio_nocturno", "interes_tecnologia", "interes_viajes", "interes_videojuegos", "interes_mascotas"], "Variables!A26:Q38", "Diccionario!B7:D7", "Trece indicadores de aficiones. Seleccionar una no implica seleccionar las demás; un bloque omitido no equivale a todas las respuestas no."),
    ("habitos", "Hábitos y conducta", ["horario_vital", "frecuencia_ocio_nocturno", "necesidad_autonomia", "estilo_conflicto"], "Variables!A39:Q42", "Diccionario!B8:D8", "Cuatro contenidos del listado efectivo. El resumen menciona preferencia_rutina, pero el campo en este tramo es horario_vital."),
    ("preferencias", "Preferencias de la pareja", ["preferencia_edad_min", "preferencia_edad_max", "distancia_maxima_km", "preferencia_hijos", "preferencia_ocio_nocturno_pareja", "preferencia_mascotas", "preferencia_rutina_pareja", "preferencia_valor_familia_pareja"], "Variables!A43:Q50", "Diccionario!B9:D9", "Ocho preferencias o límites. Distinguir lo que se desea en la pareja del perfil real de la otra persona."),
    ("personalidad", "Personalidad", [f"tipi_{i:02}" for i in range(1,11)], "Variables!A51:Q60", "Diccionario!B10:D10", "TIPI: diez ítems para cinco dominios. Las cinco puntuaciones calculadas no son cinco preguntas adicionales."),
    ("apego", "Apego", [f"ecr12_{i:02}" for i in range(1,13)], "Variables!A61:Q72", "Diccionario!B11:D11", "ECR-12: doce ítems y dos dimensiones candidatas, ansiedad y evitación. Sus dos puntuaciones derivadas no son nuevos ítems."),
    ("satisfaccion", "Satisfacción de la pareja", [f"ras7_{i:02}" for i in range(1,8)], "Variables!A82:Q88", "Diccionario!B14:D14", "Objetivo conceptual declarado. Siete posiciones RAS por persona; conservar ambas autorrespuestas. La agregación diádica y la copia exacta quedan abiertas."),
]
out = []
for ident, label, fields, variables_range, dict_range, note in groups:
    wanted_table = "t1_persona" if ident == "satisfaccion" else "t0_persona"
    selected = [r for r in rows if r["table"] == wanted_table and r["name"] in fields]
    assert len(selected) == len(fields), (ident, len(selected))
    out.append(dict(id=ident, label=label, fields=fields, n=len(fields),
                    moment="T1" if ident == "satisfaccion" else "T0",
                    variables_range=variables_range, dictionary_range=dict_range,
                    note=note, candidates=[{k:r[k] for k in ("name","dtype","tier","description")} for r in selected]))
assert sum(g["n"] for g in out) == 76
assert sum(g["n"] for g in out if g["moment"] == "T0") == 69
meta = dict(date="2026-12-06", source=str(source), sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            inventory_rows=len(rows), groups=out, raw_personal_fields=76, raw_t0_fields=69,
            raw_t1_fields=7, source_modified=False, model_designed=False,
            duplicate_names=[list(k) for k,v in Counter((r["table"],r["name"]) for r in rows).items() if v>1])
folder = root / "docs/06_modelos_y_variable_objetivo/mapa_constructos_pls"
folder.mkdir(parents=True, exist_ok=True)
(folder / "SOURCE_METADATA.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k:v for k,v in meta.items() if k != "groups"},ensure_ascii=False))
print("Bloques:", ", ".join(f"{g['label']}={g['n']}" for g in out))
