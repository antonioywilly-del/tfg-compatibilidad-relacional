"""Features deterministas exclusivamente T0; linaje para ablaciones seguras."""
import numpy as np
import pandas as pd
from tfg.data.schema import FIELDS, PERSON, INTERESTS, VALUES

RAW = [n for n,s in FIELDS.items() if s.role == "T0_RAW"]

def swap(frame):
    mapping = {}
    for n in PERSON:
        mapping[f"a_{n}"] = f"b_{n}"
        mapping[f"b_{n}"] = f"a_{n}"
    return frame.rename(columns=mapping)

def build(frame, derived=True, drop_blocks=()):
    missing = set(RAW)-set(frame.columns)
    if missing:
        raise ValueError(f"Faltan columnas T0: {sorted(missing)}")
    out = frame[RAW].copy()
    lineage = {n: (n,) for n in RAW}
    def add(n, values, sources):
        if any(FIELDS[s].role != "T0_RAW" for s in sources):
            raise ValueError("Leakage en linaje")
        out[n] = values
        lineage[n] = tuple(sources)
    if derived:
        for n,s in PERSON.items():
            cols = [f"a_{n}", f"b_{n}"]
            a,b = out[cols[0]],out[cols[1]]
            if s.kind in ("number","integer"):
                add(f"par_diferencia_{n}", (a-b).abs()/(s.high-s.low), cols)
                if n == "edad":
                    add("par_edad_media", (a+b)/2, cols)
            else:
                add(f"par_coincidencia_{n}", (a==b).astype(float).where(a.notna() & b.notna()), cols)
        def vector(names):
            ac,bc = [f"a_{n}" for n in names], [f"b_{n}" for n in names]
            a,b = out[ac].to_numpy(float),out[bc].to_numpy(float)
            return a,b,ac+bc
        a,b,cols = vector(["interes_"+n for n in INTERESTS])
        union, intersection = np.maximum(a,b).sum(axis=1), np.minimum(a,b).sum(axis=1)
        add("par_jaccard_intereses", np.divide(intersection,union,out=np.full(len(out),np.nan),where=union>0),cols)
        for label,names in (("valores",["valor_"+v for v in VALUES]),("personalidad",["big_five_"+v for v in "ocean"])):
            a,b,cols = vector(names)
            d = np.sqrt(np.mean((a-b)**2,axis=1))
            add("par_distancia_"+label,d,cols)
            add("par_similitud_"+label,1-d,cols)
        for side,other in (("a","b"),("b","a")):
            lo,hi,age = f"{side}_preferencia_edad_min",f"{side}_preferencia_edad_max",f"{other}_edad"
            dc = f"{side}_distancia_maxima_km"
            terms = [((out[age]>=out[lo]) & (out[age]<=out[hi])).astype(float).where(out[[lo,hi,age]].notna().all(axis=1)),
                     (out["distancia_aproximada_km"]<=out[dc]).astype(float).where(out[[dc,"distancia_aproximada_km"]].notna().all(axis=1))]
            sources = [lo,hi,age,dc,"distancia_aproximada_km"]
            for pref, actual in (("preferencia_hijos","deseo_hijos"),("preferencia_objetivo_relacional","objetivo_relacional")):
                pc,vc = f"{side}_{pref}",f"{other}_{actual}"
                terms.append(((out[pc]==out[vc]) | (out[pc]=="indiferente")).astype(float).where(out[[pc,vc]].notna().all(axis=1)))
                sources += [pc,vc]
            for pref,actual in (("preferencia_rutina_pareja","preferencia_rutina"),("preferencia_ocio_nocturno_pareja","frecuencia_ocio_nocturno"),("preferencia_valor_familia_pareja","valor_familia")):
                pc,vc = f"{side}_{pref}",f"{other}_{actual}"
                terms.append(1-(out[pc]-out[vc]).abs())
                sources += [pc,vc]
            add(f"par_ajuste_{side}_{other}", pd.concat(terms,axis=1).mean(axis=1,skipna=False),sources)
        x,y = out.par_ajuste_a_b,out.par_ajuste_b_a
        result = (2*x*y/(x+y)).mask((x+y)==0,0)
        add("par_ajuste_reciproco",result,lineage["par_ajuste_a_b"]+lineage["par_ajuste_b_a"])
    keep = [n for n in out if not any(FIELDS[s].block in drop_blocks for s in lineage[n])]
    if not keep:
        raise ValueError("La ablación elimina todas las variables")
    return out[keep], {n:lineage[n] for n in keep}

def assert_feature_contract(columns, lineage):
    for n in columns:
        if n not in lineage or not lineage[n] or any(s not in FIELDS or FIELDS[s].role != "T0_RAW" for s in lineage[n]):
            raise ValueError(f"Feature prohibida/no registrada: {n}")
        if n in FIELDS and FIELDS[n].role != "T0_RAW":
            raise ValueError(f"Feature no T0: {n}")
