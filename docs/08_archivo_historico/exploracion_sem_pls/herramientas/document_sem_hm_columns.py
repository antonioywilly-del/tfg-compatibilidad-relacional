"""Document only headers/metadata. Never read or export participant rows."""
import csv
import hashlib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / "MANUAL/Dataset/dataset_parejas_v0_3.csv"
with source.open(encoding="utf-8-sig", newline="") as handle:
    columns = next(csv.reader(handle))
with (ROOT / "outputs/dataset_parejas_20261205/diccionario_parejas_v0_3.csv").open(encoding="utf-8-sig", newline="") as handle:
    dictionary = {r["columna"]: r for r in csv.DictReader(handle)}
assert len(columns) == len(set(columns)) == 232
assert set(columns) == set(dictionary)

def classify(name):
    base = name[:-2] if name.endswith(("_H", "_M")) else name
    role = dictionary[name]["role"]
    if base.startswith("ras7_") and base[-2:].isdigit():
        return "Indicador reflexivo T1", "RAS7_" + name[-1], "Siete ítems; copia/rango/clave pendientes."
    if base.startswith("ecr12_") and base[-2:].isdigit():
        factor = "ANX" if int(base[-2:]) in (2,3,7,8,10,12) else "AVO"
        return "Indicador reflexivo T0", factor + "_" + name[-1], "Orden2023 condicionado a copia; 11 inverso."
    if base.startswith("tipi_") and base[-2:].isdigit():
        return "Ítem para compuesto observado", "TIPI", "No AFC de cinco factores de dos ítems como modelo principal."
    if base.startswith("big_five_"):
        return "Compuesto observado T0", "TIPI", "N es neuroticismo; evitar duplicar ítems/compuesto."
    if base.startswith("apego_"):
        return "Compuesto observado T0 alternativo", "ECR", "Solo sensibilidad al modelo latente, sin duplicar indicadores."
    if base == "satisfaccion_ras":
        return "Compuesto observado T1 alternativo", "RAS", "No predictor T0 ni octavo indicador."
    if name.startswith("dif_abs_"):
        return "Derivado observado excluido", "Histórico", "No entra en APIM/DRSA; conservar trazabilidad."
    if name == "q_sem":
        return "Target derivado pendiente", "T1", "No usar como indicador/causa de RAS; calibración T1 separada."
    if name in ("duracion_observada_dias", "ruptura_observada"):
        return "Resultado observado secundario", "T1", "No control/predictor T0 automático."
    if role in ("KEY", "CONTROL"):
        return "Control/agrupación", "Metadatos", "Excluir de X; trazabilidad, calidad, versiones e inclusión."
    if name.startswith(("ajuste_", "coincide_")) or name == "jaccard_intereses":
        return "Índice observado derivado", "T0 condicionado", "Reglas/linaje antes del cálculo; no factor de compatibilidad."
    if base.startswith("interes_"):
        return "Observado; índice formativo opcional", "Intereses T0", "Intereses heterogéneos; no AFC reflexivo común."
    if base.startswith("valor_"):
        return "Observado de un ítem", "Valores T0", "Dominio distinto; DRSA selectiva, sin factor libre de un indicador."
    if base in ("edad", "zona", "estudios", "situacion_laboral", "sector_profesional"):
        return "Observado/control contextual T0", "Contexto", "Continuas/dummies/contrastes según catálogo y estimando."
    if role == "T0_RAW":
        return "Observado T0", "Proyecto/hábitos/preferencias", "No factor reflexivo sin escala; revisar tipo y temporalidad."
    raise AssertionError((name, role))

rows = [(name, *classify(name)) for name in columns]
target = ROOT / "docs/06_modelos_y_variable_objetivo/SEM_DYADIC_HM.md"
marker = "<!-- COLUMN_CLASSIFICATION_START -->"
text = target.read_text(encoding="utf-8").split(marker)[0].rstrip()
table = [marker, "", "| Columna exacta | Clase | Bloque/factor | Justificación |", "| --- | --- | --- | --- |"]
table += ["| `" + row[0] + "` | " + " | ".join(row[1:]) + " |" for row in rows]
target.write_text(text + "\n\n" + "\n".join(table) + "\n", encoding="utf-8")
print("Cobertura exhaustiva: 232/232 columnas; duplicados=0; sin clasificar=0.")
print("SHA256 CSV fuente:", hashlib.sha256(source.read_bytes()).hexdigest())
print(dict(Counter(row[1] for row in rows)))
