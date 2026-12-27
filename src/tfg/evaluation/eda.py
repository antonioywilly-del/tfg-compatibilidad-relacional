import json
import os
from pathlib import Path
import numpy as np
import pandas as pd
# Caché local al proyecto, sin escribir en el perfil del investigador.
os.environ.setdefault("MPLCONFIGDIR", str(Path("tmp/matplotlib").resolve()))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tfg.data.schema import FIELDS
from tfg.evaluation.splits import component_groups

def eda(frame, directory):
    out = Path(directory)
    out.mkdir(parents=True,exist_ok=True)
    counts = frame.estado_relacion.value_counts()
    groups = pd.Series(component_groups(frame)).value_counts()
    summary = {"warning":"DATOS SINTÉTICOS. No evidencia sobre relaciones humanas.",
               "n_relationships":len(frame),"n_people":len(set(frame.person_a_id)|set(frame.person_b_id)),
               "n_components":len(groups),"largest_component_relationships":int(groups.max()),
               "state_counts":counts.to_dict(),"state_proportions":(counts/len(frame)).to_dict(),
               "target":frame.calidad_relacion_0_100.describe().to_dict(),
               "missing_t0_fraction":float(frame[[k for k,s in FIELDS.items() if s.role=="T0_RAW"]].isna().mean().mean())}
    (out/"eda.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    frame.groupby("estado_relacion").calidad_relacion_0_100.agg(["count","mean","std","min","max"]).to_csv(out/"target_by_state.csv")
    frame.isna().mean().sort_values(ascending=False).to_csv(out/"missingness.csv")
    fig,axs = plt.subplots(1,3,figsize=(13,4),layout="constrained")
    axs[0].hist(frame.calidad_relacion_0_100,bins=20,color="#255f85")
    axs[0].set(xlabel="Calidad artificial 0–100",ylabel="Relaciones")
    axs[1].bar(counts.index,counts.values,color=["#255f85","#c18438"])
    axs[1].set(ylabel="Relaciones")
    axs[2].scatter(frame.duracion_relacion_meses,frame.calidad_relacion_0_100,s=10,alpha=.5)
    axs[2].set(xlabel="Duración artificial (meses)",ylabel="Calidad artificial 0–100")
    fig.suptitle("EDA sintético — solo verificación técnica")
    fig.savefig(out/"eda.png",dpi=150)
    plt.close(fig)
    return summary

def error_analysis(frame,predictions,out):
    """Solo artefactos locales; filas individuales nunca al resumen público."""
    out = Path(out)
    result = predictions.merge(frame[["relationship_id","estado_relacion","duracion_relacion_meses","a_edad","b_edad"]],on="relationship_id",validate="many_to_one")
    result["residual"] = result.target-result.prediction
    result["absolute_error"] = result.residual.abs()
    result["edad_media"] = result[["a_edad","b_edad"]].mean(axis=1,skipna=False)
    result["edad_grupo"] = pd.cut(result.edad_media,[17,30,45,60,101],right=False).astype(str)
    result["duracion_grupo"] = pd.cut(result.duracion_relacion_meses,[0,12,60,120,1201]).astype(str)
    for col in ("estado_relacion","edad_grupo","duracion_grupo"):
        result.groupby(["variant","model",col]).absolute_error.agg(["count","mean","max"]).to_csv(out/f"errors_{col}.csv")
    result.sort_values("absolute_error",ascending=False).groupby(["variant","model"]).head(5).to_csv(out/"extreme_errors.csv",index=False)
    baseline = result[(result.variant=="raw_pair") & (result.model=="ridge")]
    fig,ax=plt.subplots(figsize=(6,4),layout="constrained")
    ax.scatter(baseline.prediction,baseline.residual,s=12,alpha=.5)
    ax.axhline(0,color="black",linewidth=.8)
    ax.set(xlabel="Predicción OOF",ylabel="Observado artificial − predicho",title="Residuos sintéticos Ridge RAW + PAIR")
    fig.savefig(out/"residuals.png",dpi=150)
    plt.close(fig)
