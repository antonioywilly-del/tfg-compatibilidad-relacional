"""Read-only verification for the F1.09 documentary audit (no training/data writes)."""
from __future__ import annotations

import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def audit() -> dict:
    import numpy as np
    import pandas as pd
    from tfg.data.schema import FIELDS, PERSON, INTERESTS, VALUES
    from tfg.features.pairs import build, swap, assert_feature_contract

    protected = ["src/tfg/data/schema.py", "src/tfg/features/pairs.py",
                 "src/tfg/data/target.py", "src/tfg/compatibility/models.py",
                 "configs/relationship.schema.json", "configs/feature_registry.json",
                 "configs/baseline.json", "docs/FORM_ITEMS.md",
                 "scripts/build_design_tables.py", "docs/CONSTRUCT_TIME_MATRIX.json"]
    sha = lambda rel: hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    before = {rel: sha(rel) for rel in protected}
    schema = json.loads((ROOT / "configs/relationship.schema.json").read_text(encoding="utf-8"))["properties"]
    registry = json.loads((ROOT / "configs/feature_registry.json").read_text(encoding="utf-8"))
    matrix = json.loads((ROOT / "docs/CONSTRUCT_TIME_MATRIX.json").read_text(encoding="utf-8"))
    cross = {x["variable"]: x for x in matrix["crosswalk"]}
    raw = [n for n, spec in FIELDS.items() if spec.role == "T0_RAW"]
    excluded = sorted(set(FIELDS) - set(raw))
    derived = [n for n, v in registry.items() if v["role"] == "T0_DERIVED"]
    checks = {}
    def check(name, condition):
        checks[name] = bool(condition)
        if not condition:
            raise AssertionError(name)

    check("schema_python_names_equal", set(FIELDS) == set(schema))
    check("schema_python_roles_blocks_equal", all(s.role == schema[n]["x-role"] and s.block == schema[n]["x-block"] for n, s in FIELDS.items()))
    check("crosswalk_exact_225", len(cross) == len(matrix["crosswalk"]) == 225 and set(cross) == set(schema) | set(registry))
    check("crosswalk_classes_equal", all(x["role"] == (schema[n]["x-role"] if n in schema else registry[n]["role"]) for n, x in cross.items()))
    check("registered_raw_exact_127", set(raw) == {n for n, v in registry.items() if v["role"] == "T0_RAW"} and len(raw) == 127)
    check("derived_exact_72", len(derived) == 72 and set(derived) == set(registry) - set(schema))
    check("all_registered_sources_t0", all(v["sources"] and all(s in schema and schema[s]["x-role"] == "T0_RAW" for s in v["sources"]) for v in registry.values()))
    check("crosswalk_registered_lineage_equal", all(cross[n]["sources"] == v["sources"] for n, v in registry.items()))
    check("notion_links_present", all(x.get("notion_url", "").startswith("https://app.notion.com/p/") for x in cross.values()))
    fields_in_form = []
    for line in (ROOT / "docs/FORM_ITEMS.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| "):
            fields_in_form.append(line.split("|")[1].strip())
    check("form_templates_cover_all_63_person_variables", set(PERSON) <= set(fields_in_form) and len(PERSON) == 63)
    check("form_common_rows_cover_27_fields", (set(schema) - {f"{side}_{n}" for side in "ab" for n in PERSON}) <= set(fields_in_form))

    base = {}
    for n in raw:
        spec = FIELDS[n]
        if spec.choices:
            base[n] = spec.choices[0]
        elif spec.kind == "integer":
            base[n] = 1 if spec.high == 1 else 30
        else:
            base[n] = spec.low + (.3 if n.startswith("a_") else .7) * (spec.high-spec.low)
    base.update(distancia_aproximada_km=50, a_edad=30, b_edad=45,
                a_preferencia_edad_min=20, a_preferencia_edad_max=50,
                b_preferencia_edad_min=18, b_preferencia_edad_max=35,
                a_distancia_maxima_km=100, b_distancia_maxima_km=10,
                a_deseo_hijos="si", b_deseo_hijos="no",
                a_preferencia_hijos="indiferente", b_preferencia_hijos="no",
                a_objetivo_relacional="largo_plazo", b_objetivo_relacional="estable",
                a_preferencia_objetivo_relacional="estable", b_preferencia_objetivo_relacional="largo_plazo",
                a_preferencia_rutina=.2, b_preferencia_rutina=.8,
                a_preferencia_rutina_pareja=.8, b_preferencia_rutina_pareja=.3,
                a_frecuencia_ocio_nocturno=.1, b_frecuencia_ocio_nocturno=.9,
                a_preferencia_ocio_nocturno_pareja=.2, b_preferencia_ocio_nocturno_pareja=.1,
                a_valor_familia=.4, b_valor_familia=.7,
                a_preferencia_valor_familia_pareja=.7, b_preferencia_valor_familia_pareja=.9)
    missing = dict(base, a_big_five_o=None, a_interes_deporte=None,
                   a_preferencia_hijos=None, a_estudios=None)
    zero = dict(base, distancia_aproximada_km=50)
    coarse = dict(base)
    unknown_indifferent = dict(base, b_deseo_hijos=None)
    for side in "ab":
        for name in INTERESTS:
            zero[f"{side}_interes_{name}"] = 0
        zero.update({f"{side}_preferencia_edad_min":80, f"{side}_preferencia_edad_max":90,
                     f"{side}_distancia_maxima_km":0, f"{side}_deseo_hijos":"si",
                     f"{side}_preferencia_hijos":"no", f"{side}_objetivo_relacional":"estable",
                     f"{side}_preferencia_objetivo_relacional":"largo_plazo",
                     f"{side}_preferencia_rutina":0, f"{side}_preferencia_rutina_pareja":1,
                     f"{side}_frecuencia_ocio_nocturno":0, f"{side}_preferencia_ocio_nocturno_pareja":1,
                     f"{side}_valor_familia":0, f"{side}_preferencia_valor_familia_pareja":1})
        coarse.update({f"{side}_deseo_hijos":"indeciso", f"{side}_preferencia_hijos":"indeciso",
                       f"{side}_sector_profesional":"otros", f"{side}_objetivo_relacional":"sin_definir",
                       f"{side}_preferencia_objetivo_relacional":"sin_definir"})
    frame = pd.DataFrame([base, missing, zero, coarse, unknown_indifferent])
    features, lineage = build(frame)
    assert_feature_contract(features.columns, lineage)
    check("runtime_feature_names_registry_equal", set(features) == set(registry) and len(features.columns) == 199)
    check("runtime_lineage_registry_equal", all(list(lineage[n]) == v["sources"] for n, v in registry.items()))
    changed = frame.copy()
    for n in excluded:
        changed[n] = "IGNORED_NON_T0_METADATA"
    no_t1, _ = build(changed)
    check("non_t0_mutation_does_not_change_features", features.equals(no_t1))
    swapped, _ = build(swap(frame))
    symmetric = [n for n in derived if n not in ("par_ajuste_a_b", "par_ajuste_b_a")]
    check("70_derived_features_swap_invariant", len(symmetric) == 70 and all(np.allclose(features[n], swapped[n], equal_nan=True) for n in symmetric))
    check("two_directed_adjustments_exchange_on_swap", np.allclose(features.par_ajuste_a_b, swapped.par_ajuste_b_a, equal_nan=True) and np.allclose(features.par_ajuste_b_a, swapped.par_ajuste_a_b, equal_nan=True))
    check("directed_numeric_reference", math.isclose(features.at[0,"par_ajuste_a_b"], .9) and math.isclose(features.at[0,"par_ajuste_b_a"], 4.4/7))
    check("harmonic_reference", math.isclose(features.at[0,"par_ajuste_reciproco"], 2*.9*(4.4/7)/(.9+4.4/7)))
    check("personality_rms_reference", math.isclose(features.at[0,"par_distancia_personalidad"], .4))
    check("values_rms_reference", math.isclose(features.at[0,"par_distancia_valores"], math.sqrt((8*.4**2+.3**2)/9)))
    check("missing_propagation_vector_nominal_directed", all(pd.isna(features.at[1,n]) for n in ["par_distancia_personalidad", "par_similitud_personalidad", "par_jaccard_intereses", "par_coincidencia_estudios", "par_ajuste_a_b", "par_ajuste_reciproco"]) and pd.notna(features.at[1,"par_ajuste_b_a"]))
    check("empty_interest_union_is_missing", pd.isna(features.at[2,"par_jaccard_intereses"]))
    check("both_zero_adjustments_are_zero_not_missing", all(features.at[2,n] == 0 for n in ["par_ajuste_a_b", "par_ajuste_b_a", "par_ajuste_reciproco"]))
    check("coarse_categories_match_mechanically", features.at[3,"par_coincidencia_deseo_hijos"] == 1 and features.at[3,"par_coincidencia_sector_profesional"] == 1)
    check("indifferent_does_not_replace_unknown_candidate", pd.isna(features.at[4,"par_ajuste_a_b"]))
    check("distance_similarity_exact_complements", all(np.allclose(features[f"par_similitud_{b}"], 1-features[f"par_distancia_{b}"], equal_nan=True) for b in ("valores", "personalidad")))
    ablations = {}
    for block in sorted({FIELDS[n].block for n in raw}):
        remaining, remaining_lineage = build(frame, drop_blocks=(block,))
        expected = {n for n, src in lineage.items() if all(FIELDS[s].block != block for s in src)}
        check("ablation_" + block, set(remaining) == expected and set(remaining_lineage) == expected)
        ablations[block] = {"removed":len(features.columns)-len(remaining.columns), "remaining":len(remaining.columns)}
    check("protected_sources_unchanged", before == {rel:sha(rel) for rel in protected})
    csv_path = ROOT / "docs/VARIABLE_PAIR_FEATURE_AUDIT.csv"
    if csv_path.exists():
        with csv_path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        check("audit_csv_exact_225", len(rows) == 225 and {r["variable"] for r in rows} == set(cross))
        check("audit_csv_roles_matrix_and_times_equal", all(
            row["role"] == cross[row["variable"]]["role"]
            and row["block"] == cross[row["variable"]]["block"]
            and row["matrix_id"] == cross[row["variable"]]["matrix_id"]
            and row["reference_time_f101"] == cross[row["variable"]]["reference_time"]
            and row["administration_time"] == cross[row["variable"]]["administration_time"]
            for row in rows))
        check("audit_csv_lineage_exact", all(
            json.loads(row["sources_json"]) == cross[row["variable"]]["sources"]
            and int(row["source_count"]) == len(cross[row["variable"]]["sources"])
            and int(row["unique_source_count"]) == len(set(cross[row["variable"]]["sources"]))
            for row in rows))
        check("audit_csv_input_positive_list_exact", all(
            (row["predictor_candidate"] == "true") == (row["variable"] in registry)
            for row in rows))
    return {"date":"2026-11-23", "counts":{"schema":len(schema), "features":len(registry), "universe":len(cross), "raw":len(raw), "derived":len(derived), "excluded":len(excluded), "person_templates":len(PERSON), "fixture_rows":len(frame), "symmetric_derived":len(symmetric), "roles":dict(Counter(x["role"] for x in cross.values()))}, "checks":checks, "ablations":ablations, "protected_sha256":before, "directed_example":{"a_to_b":float(features.at[0,"par_ajuste_a_b"]), "b_to_a":float(features.at[0,"par_ajuste_b_a"]), "reciprocal":float(features.at[0,"par_ajuste_reciproco"])}, "lineage_repeated_source":{"feature":"par_ajuste_reciproco", "source_entries":len(registry["par_ajuste_reciproco"]["sources"]), "distinct_sources":len(set(registry["par_ajuste_reciproco"]["sources"])), "repeated":"distancia_aproximada_km"}, "runtime":{"python":sys.version.split()[0], "numpy":np.__version__, "pandas":pd.__version__}, "scientific_code_changed":False, "models_trained":False, "real_records_read":False}


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
