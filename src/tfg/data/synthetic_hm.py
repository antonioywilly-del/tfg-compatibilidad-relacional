"""Generador sintético determinista para el contrato v0.2-hm (solo ingeniería F4).

AVISO METODOLÓGICO ESTRICTO:
- Genera exclusivamente relaciones 100 % ficticias (`participantes_reales = 0`).
- Sirve únicamente para verificar el pipeline de modelado F4 (49 columnas T0,
  M05_025 principal provisional, M01 baseline, particiones person-disjoint por
  componentes conexas, ablaciones y bootstrap por componentes) antes de contar
  con datos reales autorizados.
- Nunca sustituye al piloto humano, al trámite ético CEUMA/UMA/DPD ni a resultados
  científicos con personas reales.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import csv
import json
import math
from pathlib import Path
import random
from typing import Any

from tfg.data import contract_hm as chm
from tfg.data import scoring
from tfg.evaluation import matriz_hm as mx


@dataclass(frozen=True)
class ConjuntoSinteticoHM:
    """Instantánea sintética compatible 1:1 con el contrato de matriz_hm y flujo_test."""

    filas_x: tuple[tuple[float | int | None, ...], ...]
    y_m05_025: tuple[float, ...]
    y_m01: tuple[float, ...]
    pares: tuple[tuple[str, str], ...]
    componentes: tuple[str, ...]
    bloques: tuple[int, ...]
    metadatos_control: tuple[dict[str, Any], ...]
    semilla: int
    entorno: str = "SINTETICO_F4"
    es_sintetico: bool = True
    ratified: bool = False
    participantes_reales: int = 0


def _clip_int(val: float, low: int, high: int) -> int:
    return max(low, min(high, int(round(val))))


def _generar_perfil_persona(
    rng: random.Random,
    *,
    edad_base: int | None = None,
    primera_relacion: bool = False,
    sin_intereses: bool = False,
    indecision_prob: float = 0.07,
) -> tuple[dict[str, Any], dict[str, float]]:
    """Genera un perfil T0 válido bajo contract_hm.validate_hm_profile y rasgos latentes."""
    edad = edad_base if edad_base is not None else rng.randint(19, 55)
    situacion = rng.choice(chm.SITUACION_LABORAL_CHOICES)
    sector = rng.choice(chm.SECTOR_CHOICES) if situacion in chm.WORKING_SITUATIONS else None

    # Rasgos latentes suaves en [1.5, 6.5] para producir TIPI y ECR-12 coherentes.
    lat = {
        "o": rng.uniform(2.0, 6.2),
        "c": rng.uniform(2.0, 6.2),
        "e": rng.uniform(2.0, 6.2),
        "a": rng.uniform(2.2, 6.3),
        "n": rng.uniform(1.8, 5.8),
        "anx": rng.uniform(1.6, 5.8),
        "evi": rng.uniform(1.6, 5.6),
    }

    # TIPI-SPA v2 (ítems negativos: 2, 6, 8, 9, 10 -> orientar inversamente al generar).
    tipi_raw = {
        "tipi_01": _clip_int(lat["e"] + rng.gauss(0, 0.7), 1, 7),
        "tipi_02": _clip_int(8 - (lat["a"] + rng.gauss(0, 0.7)), 1, 7),
        "tipi_03": _clip_int(lat["c"] + rng.gauss(0, 0.7), 1, 7),
        "tipi_04": _clip_int(lat["n"] + rng.gauss(0, 0.7), 1, 7),
        "tipi_05": _clip_int(lat["o"] + rng.gauss(0, 0.7), 1, 7),
        "tipi_06": _clip_int(8 - (lat["e"] + rng.gauss(0, 0.7)), 1, 7),
        "tipi_07": _clip_int(lat["a"] + rng.gauss(0, 0.7), 1, 7),
        "tipi_08": _clip_int(8 - (lat["c"] + rng.gauss(0, 0.7)), 1, 7),
        "tipi_09": _clip_int(8 - (lat["n"] + rng.gauss(0, 0.7)), 1, 7),
        "tipi_10": _clip_int(8 - (lat["o"] + rng.gauss(0, 0.7)), 1, 7),
    }

    # ECR-12 orden 2023 (ansiedad: 2,3,7,8,10,12; evitación: 1,4,5,6,9 y 11 invertido).
    ecr_raw: dict[str, int | None] = {}
    if primera_relacion:
        for item in scoring.ECR12_ITEMS:
            ecr_raw[item] = None
    else:
        for idx, item in enumerate(scoring.ECR12_ITEMS, 1):
            if idx in (2, 3, 7, 8, 10, 12):
                ecr_raw[item] = _clip_int(lat["anx"] + rng.gauss(0, 0.8), 1, 7)
            elif idx == 11:
                ecr_raw[item] = _clip_int(8 - (lat["evi"] + rng.gauss(0, 0.8)), 1, 7)
            else:
                ecr_raw[item] = _clip_int(lat["evi"] + rng.gauss(0, 0.8), 1, 7)

    modelo = (
        "no_decidido"
        if rng.random() < indecision_prob
        else rng.choices(
            ("monogamia", "relacion_abierta", "poliamor", "otro_modelo"),
            weights=(0.82, 0.08, 0.05, 0.05),
            k=1,
        )[0]
    )
    hijos = (
        "no_decidido"
        if rng.random() < indecision_prob
        else rng.choice(("si", "no"))
    )
    matrimonio = (
        "no_decidido"
        if rng.random() < indecision_prob
        else rng.choice(("desea_casarse", "no_desea_casarse", "indiferente"))
    )
    mascotas = (
        "no_decidido"
        if rng.random() < indecision_prob
        else rng.choice(("desea_convivir", "no_desea_convivir", "indiferente"))
    )

    valores = {f: rng.randint(1, 5) for f in chm.VALUE_FIELDS_HM}
    if sin_intereses:
        intereses = {f: 0 for f in chm.INTEREST_FIELDS_HM}
    else:
        intereses = {f: int(rng.random() < 0.35) for f in chm.INTEREST_FIELDS_HM}
        if sum(intereses.values()) == 0:
            intereses[rng.choice(chm.INTEREST_FIELDS_HM)] = 1

    # Preferencias de edad (DISC-01: admite None en un extremo o en ambos).
    modo_edad = rng.random()
    if modo_edad < 0.10:
        pref_min, pref_max = None, None
    elif modo_edad < 0.20:
        pref_min, pref_max = max(18, edad - rng.randint(2, 8)), None
    else:
        pref_min = max(18, edad - rng.randint(2, 8))
        pref_max = min(90, max(pref_min, edad + rng.randint(2, 10)))

    val_fam = valores["valor_familia"]
    pref_val_fam = sorted(
        {
            max(1, min(5, val_fam + d))
            for d in rng.sample((-1, 0, 1), k=rng.randint(1, 3))
        }
    )

    perfil: dict[str, Any] = {
        "edad": edad,
        "zona": rng.choice(chm.ZONA_CHOICES),
        "estudios": rng.choice(chm.ESTUDIOS_CHOICES),
        "situacion_laboral": situacion,
        "sector_profesional": sector,
        **tipi_raw,
        **ecr_raw,
        "modelo_relacion": modelo,
        "deseo_hijos": hijos,
        "actitud_matrimonio": matrimonio,
        "ritmo_relacion": rng.choice(chm.RITMO_RELACION_CHOICES),
        "contacto_deseado": rng.choice(chm.CONTACTO_CHOICES),
        "encuentros_deseados": rng.randint(1, 7),
        "independencia_deseada": rng.randint(1, 5),
        "contacto_habitual": rng.choice(chm.CONTACTO_CHOICES),
        "encuentros_disponibles": rng.randint(1, 7),
        **valores,
        **intereses,
        "horario_vital": rng.choice(chm.HORARIO_VITAL_CHOICES),
        "frecuencia_ocio_nocturno": rng.choice(chm.OCIO_NOCTURNO_CHOICES),
        "necesidad_autonomia": rng.randint(1, 5),
        "estilo_conflicto": rng.choice(chm.ESTILO_CONFLICTO_CHOICES),
        "preferencia_edad_min": pref_min,
        "preferencia_edad_max": pref_max,
        "distancia_maxima_km": rng.randint(0, 5),
        "preferencia_hijos": sorted(
            rng.sample(chm.DESEO_HIJOS_CHOICES, k=rng.randint(1, 2))
        ),
        "preferencia_ocio_nocturno_pareja": rng.choice(chm.OCIO_NOCTURNO_CHOICES),
        "preferencia_mascotas": mascotas,
        "preferencia_rutina_pareja": rng.choice(chm.HORARIO_VITAL_CHOICES),
        "preferencia_valor_familia_pareja": pref_val_fam,
    }
    scores, _ = scoring.score_t0_profile(perfil)
    perfil.update(scores)
    chm.validate_hm_profile(perfil)
    return perfil, lat


def _generar_t1_desde_latente(rng: random.Random, media_latente: float) -> dict[str, Any]:
    """Genera 7 ítems RAS-7 enteros (1..5) con inversión coherente en ítems 4 y 7."""
    brutos: list[int] = []
    for idx in range(1, 8):
        orientado = _clip_int(media_latente + rng.gauss(0, 0.55), 1, 5)
        bruto = 6 - orientado if idx in scoring.RAS7_REVERSE_ITEMS else orientado
        brutos.append(bruto)
    res = scoring.score_ras7("valora", brutos)
    assert res.mean_exact is not None
    t1 = {f"ras7_{i:02d}": v for i, v in enumerate(brutos, 1)}
    t1["satisfaccion_ras"] = float(res.mean_exact)
    return t1


def _construir_pares_con_componentes(
    rng: random.Random,
    n: int,
    fraccion_reutilizacion: float = 0.25,
) -> list[tuple[str, str]]:
    """Genera N pares H/M únicos (Q14) con componentes aisladas y componentes conectadas."""
    if n < 5:
        raise ValueError("Se requieren al menos 5 relaciones para generar 5 bloques.")
    usados: set[tuple[str, str]] = set()
    hombres: list[str] = []
    mujeres: list[str] = []
    pares: list[tuple[str, str]] = []
    cont_h = 0
    cont_m = 0

    # Asegurar al menos 5 componentes completamente independientes iniciales.
    for _ in range(5):
        cont_h += 1
        cont_m += 1
        ph, pm = f"SYN_H_{cont_h:04d}", f"SYN_M_{cont_m:04d}"
        hombres.append(ph)
        mujeres.append(pm)
        usados.add((ph, pm))
        pares.append((ph, pm))

    while len(pares) < n:
        reusar = rng.random() < fraccion_reutilizacion and len(hombres) >= 5
        if reusar:
            # Conectar una persona existente con una nueva (crea componentes de tamaño 2..4 sin violar Q14).
            if rng.random() < 0.5:
                ph = rng.choice(hombres[-min(len(hombres), 15):])
                cont_m += 1
                pm = f"SYN_M_{cont_m:04d}"
                mujeres.append(pm)
            else:
                cont_h += 1
                ph = f"SYN_H_{cont_h:04d}"
                hombres.append(ph)
                pm = rng.choice(mujeres[-min(len(mujeres), 15):])
        else:
            cont_h += 1
            cont_m += 1
            ph, pm = f"SYN_H_{cont_h:04d}", f"SYN_M_{cont_m:04d}"
            hombres.append(ph)
            mujeres.append(pm)
        if (ph, pm) in usados:
            continue
        usados.add((ph, pm))
        pares.append((ph, pm))

    return pares


def _senal_compatibilidad_t0(fila_x: tuple[float | int | None, ...]) -> float:
    """Señal sintética suave T0 -> satisfacción en escala RAS [1..5] (solo verificación de ingeniería)."""
    idx = {col: i for i, col in enumerate(mx.X_COLUMNAS)}
    dif_bf = sum(float(fila_x[i]) for i in range(5)) / 5.0  # [0..6]
    dif_val = sum(float(fila_x[i]) for i in range(7, 15)) / 8.0  # [0..4]
    anx = fila_x[idx["dif_abs_apego_ansiedad"]]
    evi = fila_x[idx["dif_abs_apego_evitacion"]]
    pen_apego = 0.0 if anx is None or evi is None else 0.28 * (float(anx) + float(evi)) / 2.0

    jac = fila_x[idx["jaccard_intereses"]]
    bonus_jac = 0.0 if jac is None else 0.90 * float(jac)

    acuerdos = (
        0.55 * float(fila_x[idx["coincide_modelo_relacion"]])
        + 0.65 * float(fila_x[idx["acuerdo_confirmado_hijos"]])
        + 0.35 * float(fila_x[idx["acuerdo_confirmado_matrimonio"]])
    )
    ajustes = (
        0.45 * float(fila_x[idx["ajuste_edad"]])
        + 0.45 * float(fila_x[idx["ajuste_distancia"]])
        + 0.45 * float(fila_x[idx["ajuste_ocio_nocturno"]])
        + 0.35 * float(fila_x[idx["ajuste_mascotas"]])
        + 0.45 * float(fila_x[idx["ajuste_rutina"]])
        + 0.55 * float(fila_x[idx["ajuste_valor_familia"]])
        + 0.35 * float(fila_x[idx["semejanza_ritmo_relacion"]])
    )
    bonus_conflicto = (
        0.70 * float(fila_x[idx["bl_colaborador__colaborador"]])
        + 0.45 * float(fila_x[idx["bl_colaborador__comprometido"]])
        + 0.30 * float(fila_x[idx["bl_comprometido__comprometido"]])
        - 0.70 * float(fila_x[idx["bl_competitivo__competitivo"]])
        - 0.55 * float(fila_x[idx["bl_competitivo__evitativo"]])
        - 0.45 * float(fila_x[idx["bl_evitativo__evitativo"]])
    )
    # Interacción no lineal suave para que árboles/XGBoost tengan estructura real que capturar en el test.
    no_lineal = (
        0.55 * float(fila_x[idx["acuerdo_confirmado_hijos"]]) * float(fila_x[idx["ajuste_valor_familia"]])
        - 0.30 * math.sqrt(max(0.0, dif_bf * dif_val))
    )

    base = (
        2.10
        - 0.42 * dif_bf
        - 0.55 * dif_val
        - pen_apego
        + bonus_jac
        + acuerdos
        + ajustes
        + bonus_conflicto
        + no_lineal
    )
    return max(1.25, min(4.85, base))


def generar_dataset_sintetico_hm(
    n: int = 300,
    seed: int = 20261230,
    *,
    ruido_diadico: float = 0.28,
    ruido_asimetria: float = 0.25,
    fraccion_reutilizacion: float = 0.25,
) -> ConjuntoSinteticoHM:
    """Genera un dataset sintético v0.2-hm validado de extremo a extremo por matriz_hm."""
    rng = random.Random(seed)
    pares = _construir_pares_con_componentes(rng, n, fraccion_reutilizacion=fraccion_reutilizacion)

    # Perfil base por persona para coherencia en componentes conectadas; varía ligeramente por episodio T0.
    edad_persona: dict[str, int] = {}
    relaciones_grafo = []
    filas_x: list[tuple[float | int | None, ...]] = []
    y_m05: list[float] = []
    y_m01: list[float] = []
    metadatos: list[dict[str, Any]] = []

    for i, (ph, pm) in enumerate(pares):
        rid = f"SYN_REL_{i + 1:04d}"
        if ph not in edad_persona:
            edad_persona[ph] = rng.randint(19, 52)
        if pm not in edad_persona:
            edad_persona[pm] = max(18, min(65, edad_persona[ph] + rng.randint(-6, 6)))

        primera_h = rng.random() < 0.06
        primera_m = rng.random() < 0.06
        sin_intereses_ambos = rng.random() < 0.04

        perfil_h, _ = _generar_perfil_persona(
            rng,
            edad_base=edad_persona[ph],
            primera_relacion=primera_h,
            sin_intereses=sin_intereses_ambos,
        )
        perfil_m, _ = _generar_perfil_persona(
            rng,
            edad_base=edad_persona[pm],
            primera_relacion=primera_m,
            sin_intereses=sin_intereses_ambos,
        )
        distancia = rng.randint(0, 4)
        fila_x = mx.codificar_t0(perfil_h, perfil_m, distancia, distancia)
        if fila_x is None:
            raise RuntimeError(f"Error interno: el generador sintético produjo fila T0 inválida en {rid}.")

        senal = _senal_compatibilidad_t0(fila_x)
        comun = senal + rng.gauss(0, ruido_diadico)
        sat_h = max(1.1, min(4.9, comun + rng.gauss(0, ruido_asimetria)))
        sat_m = max(1.1, min(4.9, comun + rng.gauss(0, ruido_asimetria)))

        t1_h = _generar_t1_desde_latente(rng, sat_h)
        t1_m = _generar_t1_desde_latente(rng, sat_m)
        obj = mx.objetivos("valora", t1_h, "valora", t1_m)
        if obj is None:
            raise RuntimeError(f"Error interno: objetivos T1 nulos en {rid}.")
        m05, m01 = obj

        estado_rel = "vigente" if (comun > 3.15 or rng.random() < 0.35) else "finalizada"
        duracion_meses = rng.randint(3, 72)

        relaciones_grafo.append({"relationship_id": rid, "person_h_id": ph, "person_m_id": pm})
        filas_x.append(fila_x)
        y_m05.append(m05)
        y_m01.append(m01)
        metadatos.append(
            {
                "relationship_id": rid,
                "edad_media_inicio": (perfil_h["edad"] + perfil_m["edad"]) / 2.0,
                "estado_declarado": estado_rel,
                "duracion_meses_sintetica": duracion_meses,
            }
        )

    mapa_comp = chm.compute_hm_components(relaciones_grafo)
    componentes = tuple(mapa_comp[r["relationship_id"]] for r in relaciones_grafo)
    bloques = mx.repartir(pares, componentes)
    if bloques is None:
        raise ValueError("No se pudieron formar 5 bloques disjuntos con los parámetros dados.")

    # Verificar que los 4 pliegues de desarrollo admiten imputación/escalado válido.
    if mx.preparar_pliegues(filas_x, bloques) is None:
        raise RuntimeError("Alguno de los pliegues sintéticos carece de soporte para imputación.")

    return ConjuntoSinteticoHM(
        filas_x=tuple(filas_x),
        y_m05_025=tuple(y_m05),
        y_m01=tuple(y_m01),
        pares=tuple(pares),
        componentes=componentes,
        bloques=bloques,
        metadatos_control=tuple(metadatos),
        semilla=seed,
    )


def exportar_paquete_sintetico_hm(conjunto: ConjuntoSinteticoHM, destino: Path) -> Path:
    """Exporta un ConjuntoSinteticoHM en la estructura exacta de paquete de `flujo_test.py`."""
    raiz = Path(destino).resolve()
    matriz_dir = raiz / "matriz"
    control_dir = raiz / "control"
    desarrollo_dir = raiz / "desarrollo"
    for d in (matriz_dir, control_dir, desarrollo_dir):
        d.mkdir(parents=True, exist_ok=True)

    def _csv(ruta: Path, cols: tuple[str, ...], filas: Any) -> None:
        with ruta.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(cols)
            for fila in filas:
                writer.writerow(["" if v is None else v for v in fila])

    mx.auditar_columnas(mx.X_COLUMNAS)
    _csv(matriz_dir / "X.csv", mx.X_COLUMNAS, conjunto.filas_x)
    _csv(matriz_dir / "y.csv", ("M05_025",), [(v,) for v in conjunto.y_m05_025])
    _csv(matriz_dir / "M01.csv", ("M01",), [(v,) for v in conjunto.y_m01])
    _csv(
        control_dir / "particiones.csv",
        ("posicion", "componente", "bloque"),
        [
            (i, conjunto.componentes[i], conjunto.bloques[i])
            for i in range(len(conjunto.filas_x))
        ],
    )
    (control_dir / "linaje.json").write_text(
        json.dumps({k: list(v) for k, v in mx.linaje().items()}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    pliegues = mx.preparar_pliegues(conjunto.filas_x, conjunto.bloques)
    if pliegues is None:
        raise RuntimeError("No se pudieron preparar pliegues válidos al exportar paquete sintético.")
    for k, (train, valid, ajuste) in pliegues.items():
        carpeta = desarrollo_dir / f"pliegue_{k}"
        carpeta.mkdir(parents=True, exist_ok=True)
        for nombre, indices in (("ajuste", train), ("validacion", valid)):
            _csv(
                carpeta / f"X_{nombre}.csv",
                mx.X_COLUMNAS,
                (mx.transformar(conjunto.filas_x[i], ajuste) for i in indices),
            )
            _csv(
                carpeta / f"y_{nombre}.csv",
                ("M05_025",),
                [(conjunto.y_m05_025[i],) for i in indices],
            )
        (control_dir / f"ajuste_{k}.json").write_text(
            json.dumps(
                {
                    **asdict(ajuste),
                    "columnas_continuas": [mx.X_COLUMNAS[j] for j in mx.CONTINUAS],
                    "posiciones_ajuste": list(train),
                    "posiciones_validacion": list(valid),
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )

    bloques_cnt = {str(b): conjunto.bloques.count(b) for b in range(5)}
    (control_dir / "resumen.json").write_text(
        json.dumps(
            {
                "estado": "PREPARADA_SINTETICA_F4",
                "n": len(conjunto.filas_x),
                "componentes": len(set(conjunto.componentes)),
                "bloques": bloques_cnt,
                "entorno": conjunto.entorno,
                "objetivo": "M05_025",
                "referencia": "M01",
                "q_sem": None,
                "ratified": False,
                "participantes_reales": 0,
                "semilla": conjunto.semilla,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    return raiz
