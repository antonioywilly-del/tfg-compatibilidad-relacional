"""CLI reproducible de Fase F4 sobre contrato v0.2-hm (`python -m tfg.compatibility.cli_f4`).

Escribe todos los artefactos estrictamente dentro de `--output`.
No altera las rutas legadas de v0.1 (`src/tfg/cli.py`).
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import platform
import sys
from typing import Any, Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
import sklearn
import xgboost

from tfg.compatibility.f4_hm import (
    MODELOS_PRINCIPALES,
    MODELOS_TODOS,
    OBJETIVOS_VALIDOS,
    cargar_paquete_hm,
    desde_sintetico,
    ejecutar_experimento_f4,
)
from tfg.data.synthetic_hm import generar_dataset_sintetico_hm


def _escribir_csv(ruta: Path, filas: Sequence[dict[str, Any]]) -> None:
    if not filas:
        return
    columnas = list(filas[0].keys())
    with ruta.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columnas, lineterminator="\n")
        writer.writeheader()
        writer.writerows(filas)


def _graficar_comparativa(
    resumen: Sequence[dict[str, Any]],
    ruta_png: Path,
    *,
    entorno: str = "",
) -> None:
    objetivos = list(dict.fromkeys(r["objetivo"] for r in resumen))
    fig, axes = plt.subplots(1, len(objetivos), figsize=(6.8 * len(objetivos), 4.4), squeeze=False)
    for ax, obj in zip(axes[0], objetivos, strict=True):
        sub = [r for r in resumen if r["objetivo"] == obj]
        sub.sort(key=lambda r: r["mae"])
        etiquetas = [
            f"{r['modelo']}*" if r["rol_modelo"] == "exploratorio" else r["modelo"]
            for r in sub
        ]
        maes = [r["mae"] for r in sub]
        stds = [r["fold_mae_std"] for r in sub]
        colores = [
            "#9aa0a6" if r["modelo"] == "dummy"
            else "#f9ab00" if r["rol_modelo"] == "exploratorio"
            else "#1a73e8"
            for r in sub
        ]
        y_pos = np.arange(len(etiquetas))
        ax.barh(y_pos, maes, xerr=stds, color=colores, alpha=0.9, capsize=4)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(etiquetas)
        ax.invert_yaxis()
        max_x = max((v + s for v, s in zip(maes, stds, strict=True)), default=10.0)
        ax.set_xlim(0.0, max_x * 1.18 + 0.5)
        ax.set_xlabel("MAE OOF en desarrollo (0–100, menor es mejor)")
        ax.set_title(f"Objetivo {obj} (4 pliegues · sin reserva)")
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        for idx, (val, sd) in enumerate(zip(maes, stds, strict=True)):
            ax.text(val + sd + max_x * 0.02, idx, f"{val:.2f}", va="center", fontsize=8.5)
    etiqueta_ent = f" [{entorno}]" if entorno else ""
    fig.suptitle(
        f"F4 (v0.2-hm){etiqueta_ent} — Comparativa de modelos (±1 DT entre pliegues; * exploratorio)",
        fontsize=10.5,
    )
    fig.tight_layout()
    ruta_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta_png, dpi=150)
    plt.close(fig)


def _construir_informe_md(resultado: dict[str, Any]) -> str:
    man = resultado["manifiesto"]
    lineas = [
        "# Informe F4 — Modelado de Compatibilidad (`v0.2-hm`)",
        "",
        f"> **Estado y procedencia:** `{man['entorno']}` · `es_sintetico={man['es_sintetico']}` · "
        f"`participantes_reales={man['participantes_reales']}` · `ratified={man['ratified']}` · "
        f"`bloque_reserva_usado={man['bloque_reserva_usado']}`",
        f"> {man['aviso_metodologico']}",
        "",
        "## 1. Configuración y particiones",
        "",
        f"- **Contrato:** `{man['contrato']}` ({man['n_columnas_x']} columnas T0 auditadas)",
        f"- **Fuente:** `{man['fuente']}`",
        f"- **Sello de custodia verificado (`vigente_test`):** `{man.get('sello_custodia_verificado', False)}`",
        f"- **Relaciones totales:** `{man['n_total']}` (desarrollo bloques 1–4: `{man['n_desarrollo']}`, "
        f"reserva bloque 0 excluida: `{man['n_reserva_excluida']}`)",
        f"- **Componentes conexas totales:** `{man['n_componentes_total']}`",
        f"- **Semilla:** `{man['semilla']}` · **Tuning interno:** `{man['tuning_interno']}`",
        "",
        "## 2. Comparativa de modelos OOF (bloques 1–4, sin reserva)",
        "",
        "| Objetivo | Modelo | Rol | MAE OOF | MAE/comp | MAE pliegues (media ± DT) | RMSE | R² | Pearson | Spearman |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in resultado["resumen_modelos"]:
        def _fmt(v: float | None) -> str:
            return "N/D" if v is None else f"{v:.3f}"

        lineas.append(
            f"| `{r['objetivo']}` | `{r['modelo']}` | {r['rol_modelo']} | "
            f"{r['mae']:.3f} | {r['mae_por_componente']:.3f} | "
            f"{r['fold_mae_mean']:.3f} ± {r['fold_mae_std']:.3f} | "
            f"{r['rmse']:.3f} | {_fmt(r['r2'])} | {_fmt(r['pearson'])} | {_fmt(r['spearman'])} |"
        )

    if resultado["bootstrap_pareado"]:
        lineas.extend(
            [
                "",
                "## 3. Bootstrap pareado por componentes conexas (`ΔMAE = modelo − referencia`)",
                "",
                "| Objetivo | Modelo | Referencia | ΔMAE | IC 95 % | P(mejora) | Componentes |",
                "| --- | --- | --- | ---: | --- | ---: | ---: |",
            ]
        )
        for b in resultado["bootstrap_pareado"]:
            aviso = " (!)" if b["advertencia_muestra_pequena"] else ""
            lineas.append(
                f"| `{b['objetivo']}` | `{b['modelo']}` | `{b['referencia']}` | "
                f"{b['delta_mae_observado']:+.3f} | "
                f"[{b['ic_95_inf']:+.3f}, {b['ic_95_sup']:+.3f}] | "
                f"{b['prob_mejora']:.1%} | {b['n_componentes']}{aviso} |"
            )

    if resultado["ablaciones"]:
        lineas.extend(
            [
                "",
                "## 4. Ablaciones por bloque T0 (`ΔMAE > 0` indica pérdida al retirar el bloque)",
                "",
                "| Objetivo | Modelo | Bloque excluido | Cols retiradas | MAE completo | MAE sin bloque | ΔMAE |",
                "| --- | --- | --- | ---: | ---: | ---: | ---: |",
            ]
        )
        for a in sorted(resultado["ablaciones"], key=lambda x: (x["modelo"], -x["delta_mae_ablacion"])):
            lineas.append(
                f"| `{a['objetivo']}` | `{a['modelo']}` | `{a['bloque_excluido']}` | "
                f"{a['n_columnas_eliminadas']} | {a['mae_completo']:.3f} | "
                f"{a['mae_sin_bloque']:.3f} | {a['delta_mae_ablacion']:+.3f} |"
            )

    if resultado["importancias"]:
        lineas.extend(
            [
                "",
                "## 5. Top 10 variables por importancia por permutación (solo validación OOF)",
                "",
                "| Objetivo | Modelo | Columna T0 | ΔMAE medio | DT entre pliegues |",
                "| --- | --- | --- | ---: | ---: |",
            ]
        )
        vistos: dict[tuple[str, str], int] = {}
        for imp in resultado["importancias"]:
            clave = (imp["objetivo"], imp["modelo"])
            vistos[clave] = vistos.get(clave, 0) + 1
            if vistos[clave] <= 10:
                lineas.append(
                    f"| `{imp['objetivo']}` | `{imp['modelo']}` | `{imp['columna']}` | "
                    f"{imp['delta_mae_medio']:+.4f} | {imp['delta_mae_std_pliegues']:.4f} |"
                )

    return "\n".join(lineas) + "\n"


def guardar_artefactos_f4(resultado: dict[str, Any], salida: Path) -> Path:
    """Guarda manifiesto, tablas CSV, informe Markdown y figura dentro de `salida`."""
    raiz = Path(salida).resolve()
    raiz.mkdir(parents=True, exist_ok=True)

    manifiesto = {
        **resultado["manifiesto"],
        "entorno_software": {
            "python": sys.version.split()[0],
            "plataforma": platform.platform(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "scikit_learn": sklearn.__version__,
            "xgboost": xgboost.__version__,
            "matplotlib": matplotlib.__version__,
        },
    }
    (raiz / "manifest.json").write_text(
        json.dumps(manifiesto, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (raiz / "resumen_modelos.json").write_text(
        json.dumps(resultado["resumen_modelos"], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    _escribir_csv(raiz / "resumen_modelos.csv", resultado["resumen_modelos"])
    _escribir_csv(raiz / "metricas_por_pliegue.csv", resultado["metricas_pliegues"])
    _escribir_csv(raiz / "predicciones_oof.csv", resultado["predicciones_oof"])
    _escribir_csv(raiz / "bootstrap_pareado.csv", resultado["bootstrap_pareado"])
    if resultado["ablaciones"]:
        _escribir_csv(raiz / "ablaciones.csv", resultado["ablaciones"])
    if resultado["importancias"]:
        _escribir_csv(raiz / "importancia_permutacion.csv", resultado["importancias"])
    (raiz / "informe_f4.md").write_text(_construir_informe_md(resultado), encoding="utf-8")
    _graficar_comparativa(
        resultado["resumen_modelos"],
        raiz / "figuras" / "comparativa_modelos.png",
        entorno=str(resultado["manifiesto"].get("entorno", "")),
    )
    return raiz


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Ejecución reproducible F4 sobre contrato v0.2-hm (49 cols T0, M05_025/M01)."
    )
    fuente = parser.add_mutually_exclusive_group(required=True)
    fuente.add_argument("--sintetico", action="store_true", help="Generar dataset sintético v0.2-hm.")
    fuente.add_argument("--paquete", type=Path, help="Ruta a un paquete exportado por flujo_test.py.")
    parser.add_argument(
        "--config-custodia",
        type=Path,
        default=None,
        help=(
            "Archivo JSON de configuración de custodia (TEST/PREPRODUCCION) para verificar "
            "control/sello mediante vigente_test al cargar un --paquete de custodia."
        ),
    )
    parser.add_argument("--n", type=int, default=300, help="Número de relaciones sintéticas (default: 300).")
    parser.add_argument("--seed", type=int, default=20261230, help="Semilla determinista.")
    parser.add_argument("--output", type=Path, required=True, help="Carpeta de salida (todos los artefactos aquí).")
    parser.add_argument(
        "--modelos",
        nargs="+",
        choices=MODELOS_TODOS,
        default=list(MODELOS_TODOS),
        help="Modelos a comparar (default: todos, incluido pls exploratorio).",
    )
    parser.add_argument(
        "--solo-principales",
        action="store_true",
        help="Ejecutar solo los 5 modelos de EXP-001 (sin pls exploratorio).",
    )
    parser.add_argument(
        "--objetivos",
        nargs="+",
        choices=OBJETIVOS_VALIDOS,
        default=list(OBJETIVOS_VALIDOS),
        help="Objetivos a evaluar (default: M05_025 M01).",
    )
    parser.add_argument("--tuning", action="store_true", help="Activar búsqueda interna person-disjoint.")
    parser.add_argument("--ablaciones", action="store_true", help="Ejecutar ablaciones por bloque T0.")
    parser.add_argument("--importancia", action="store_true", help="Calcular importancia por permutación OOF.")
    parser.add_argument("--replicas-bootstrap", type=int, default=1000, help="Réplicas bootstrap por componentes.")
    args = parser.parse_args(argv)

    if args.sintetico and args.config_custodia is not None:
        parser.error("--config-custodia solo puede utilizarse junto con --paquete.")

    if args.sintetico:
        ds = desde_sintetico(generar_dataset_sintetico_hm(n=args.n, seed=args.seed))
    else:
        ds = cargar_paquete_hm(args.paquete, config_custodia=args.config_custodia)

    modelos = list(MODELOS_PRINCIPALES) if args.solo_principales else list(args.modelos)
    objetivos = [o for o in args.objetivos if o in ds.objetivos]
    resultado = ejecutar_experimento_f4(
        ds,
        modelos=modelos,
        objetivos=objetivos,
        seed=args.seed,
        ajustar_hiperparametros=args.tuning,
        ejecutar_ablaciones=args.ablaciones,
        calcular_importancia=args.importancia,
        replicas_bootstrap=args.replicas_bootstrap,
    )
    destino = guardar_artefactos_f4(resultado, args.output)
    print(json.dumps({"salida": str(destino), "resumen_modelos": resultado["resumen_modelos"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
