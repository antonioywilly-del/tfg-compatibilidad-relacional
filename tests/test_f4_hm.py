"""Pruebas unitarias e integración de Fase F4 sobre contrato v0.2-hm."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import pytest

from tfg.compatibility import cli_f4
from tfg.compatibility.f4_hm import (
    BLOQUES_ABLACION_HM,
    MODELOS_TODOS,
    PreprocesadorHM,
    bootstrap_pareado_componentes,
    cargar_paquete_hm,
    columnas_tras_ablacion,
    desde_sintetico,
    ejecutar_experimento_f4,
    evaluar_reserva_congelada,
    mapa_bloques_columnas,
)
from tfg.data.synthetic_hm import (
    exportar_paquete_sintetico_hm,
    generar_dataset_sintetico_hm,
)
from tfg.evaluation import matriz_hm as mx


@pytest.fixture(scope="module")
def dataset_sintetico_120():
    return desde_sintetico(generar_dataset_sintetico_hm(n=120, seed=20261230))


def test_generador_sintetico_reproducible_y_casos_borde():
    c1 = generar_dataset_sintetico_hm(n=120, seed=12345)
    c2 = generar_dataset_sintetico_hm(n=120, seed=12345)
    c3 = generar_dataset_sintetico_hm(n=120, seed=54321)
    assert c1 == c2
    assert c1 != c3
    assert c1.es_sintetico is True
    assert c1.ratified is False
    assert c1.participantes_reales == 0
    assert len(set(c1.pares)) == len(c1.pares)  # Respeta Q14
    assert len(set(c1.componentes)) < len(c1.pares)  # Incluye componentes con varias relaciones

    # Verifica que aparecen casos reales del contrato P2.01 (DISC-02 y DISC-03) y ausente_jaccard.
    idx_apego = mx.X_COLUMNAS.index("ausente_apego_bloque")
    idx_jac = mx.X_COLUMNAS.index("ausente_jaccard")
    idx_mod = mx.X_COLUMNAS.index("indecision_modelo_relacion")
    assert any(f[idx_apego] == 1 for f in c1.filas_x)
    assert any(f[idx_jac] == 1 for f in c1.filas_x)
    assert any(f[idx_mod] == 1 for f in c1.filas_x)
    # M05_025 <= M01 siempre (penalización al mínimo).
    for m05, m01 in zip(c1.y_m05_025, c1.y_m01, strict=True):
        assert m05 <= m01 + 1e-12


def test_preprocesador_paridad_exacta_con_matriz_hm(dataset_sintetico_120):
    ds = dataset_sintetico_120
    pliegues = mx.preparar_pliegues(ds.filas_x, ds.bloques)
    assert pliegues is not None
    for k, (train_idx, valid_idx, ajuste_ref) in pliegues.items():
        prep = PreprocesadorHM(mx.X_COLUMNAS)
        x_tr = prep.fit_transform([ds.filas_x[i] for i in train_idx])
        x_va = prep.transform([ds.filas_x[i] for i in valid_idx])
        ref_tr = np.array([mx.transformar(ds.filas_x[i], ajuste_ref) for i in train_idx])
        ref_va = np.array([mx.transformar(ds.filas_x[i], ajuste_ref) for i in valid_idx])
        np.testing.assert_allclose(x_tr, ref_tr, rtol=0, atol=1e-14)
        np.testing.assert_allclose(x_va, ref_va, rtol=0, atol=1e-14)


def test_preprocesador_sin_fugas_desde_validacion_o_reserva(dataset_sintetico_120):
    ds = dataset_sintetico_120
    train = [ds.filas_x[i] for i, b in enumerate(ds.bloques) if b in (2, 3, 4)]
    valid = [ds.filas_x[i] for i, b in enumerate(ds.bloques) if b == 1]

    prep = PreprocesadorHM(mx.X_COLUMNAS).fit(train)
    antes = prep.ajuste_
    _ = prep.transform(valid)
    assert prep.ajuste_ == antes

    # Alterar objetivos o filas de reserva no puede afectar el resultado de desarrollo.
    res_a = ejecutar_experimento_f4(
        ds, modelos=("ridge",), objetivos=("M05_025",), seed=7, replicas_bootstrap=100
    )
    y_alterado = list(ds.objetivos["M05_025"])
    for i, b in enumerate(ds.bloques):
        if b == 0:
            y_alterado[i] = 0.0 if y_alterado[i] > 50 else 100.0
    ds_alt = type(ds)(
        filas_x=ds.filas_x,
        objetivos={"M05_025": tuple(y_alterado), "M01": ds.objetivos["M01"]},
        componentes=ds.componentes,
        bloques=ds.bloques,
        entorno=ds.entorno,
        es_sintetico=ds.es_sintetico,
        ratified=ds.ratified,
        participantes_reales=ds.participantes_reales,
        fuente=ds.fuente,
        pares=ds.pares,
    )
    res_b = ejecutar_experimento_f4(
        ds_alt, modelos=("ridge",), objetivos=("M05_025",), seed=7, replicas_bootstrap=100
    )
    assert res_a["resumen_modelos"] == res_b["resumen_modelos"]
    assert res_a["predicciones_oof"] == res_b["predicciones_oof"]


def test_ablaciones_retiran_todos_los_derivados_dependientes():
    mapa = mapa_bloques_columnas()
    todas_cubiertas = {col for cols in mapa.values() for col in cols}
    assert todas_cubiertas == set(mx.X_COLUMNAS)
    assert "ajuste_valor_familia" in mapa["valores"]
    assert "ajuste_valor_familia" in mapa["preferencias"]
    assert "ausente_apego_bloque" in mapa["apego"]
    assert "ausente_jaccard" in mapa["intereses"]

    lin = mx.linaje()
    for bloque in BLOQUES_ABLACION_HM:
        restantes = columnas_tras_ablacion((bloque,))
        assert len(restantes) < len(mx.X_COLUMNAS)
        for col in restantes:
            assert col not in mapa[bloque]
            assert lin[col]  # Mantiene linaje T0 válido


def test_experimento_f4_completo_xgboost_pls_bootstrap_ablaciones_e_importancia(dataset_sintetico_120):
    res = ejecutar_experimento_f4(
        dataset_sintetico_120,
        modelos=MODELOS_TODOS,
        objetivos=("M05_025", "M01"),
        seed=20261230,
        ajustar_hiperparametros=False,
        ejecutar_ablaciones=True,
        modelos_ablacion=("ridge", "xgboost"),
        calcular_importancia=True,
        replicas_bootstrap=200,
        permutaciones_importancia=3,
    )
    man = res["manifiesto"]
    assert man["bloque_reserva_usado"] is False
    assert man["es_sintetico"] is True
    assert man["participantes_reales"] == 0
    assert man["ratified"] is False

    # Ninguna fila del bloque 0 (reserva) aparece en predicciones_oof.
    bloques_oof = {r["bloque"] for r in res["predicciones_oof"]}
    assert bloques_oof == {1, 2, 3, 4}

    # Todos los modelos (incluido xgboost y pls) predicen en [0, 100] y superan a dummy en señal sintética.
    por_modelo_m05 = {
        r["modelo"]: r for r in res["resumen_modelos"] if r["objetivo"] == "M05_025"
    }
    assert set(por_modelo_m05) == set(MODELOS_TODOS)
    assert por_modelo_m05["pls"]["rol_modelo"] == "exploratorio"
    mae_dummy = por_modelo_m05["dummy"]["mae"]
    for mod in ("ridge", "random_forest", "gradient_boosting", "xgboost", "pls"):
        assert por_modelo_m05[mod]["mae"] < mae_dummy

    for rec in res["predicciones_oof"]:
        assert 0.0 <= rec["y_pred"] <= 100.0

    # Bootstrap pareado y ablaciones completos.
    assert len(res["bootstrap_pareado"]) > 0
    assert len(res["ablaciones"]) == len(BLOQUES_ABLACION_HM) * 2
    assert len(res["importancias"]) == len(mx.X_COLUMNAS) * 5 * 2  # 5 modelos no-dummy * 2 objetivos


def test_tuning_interno_y_guarda_bloque_reserva(dataset_sintetico_120):
    res = ejecutar_experimento_f4(
        dataset_sintetico_120,
        modelos=("ridge", "xgboost"),
        objetivos=("M05_025",),
        seed=99,
        ajustar_hiperparametros=True,
        replicas_bootstrap=100,
    )
    assert res["manifiesto"]["tuning_interno"] is True
    assert res["manifiesto"]["bloque_reserva_usado"] is False

    with pytest.raises(ValueError, match="protegido"):
        evaluar_reserva_congelada(dataset_sintetico_120, modelo="xgboost")

    res_holdout = evaluar_reserva_congelada(
        dataset_sintetico_120,
        modelo="xgboost",
        objetivo="M05_025",
        confirmar_evaluacion_reserva=True,
    )
    assert res_holdout["uso_reserva"] is True
    assert res_holdout["n_reserva"] == sum(1 for b in dataset_sintetico_120.bloques if b == 0)
    assert np.isfinite(res_holdout["metricas"]["mae"])


def test_bootstrap_pareado_respeta_componentes():
    y = [50.0, 60.0, 70.0, 80.0, 40.0, 90.0]
    p_bueno = [51.0, 59.0, 71.0, 79.0, 41.0, 89.0]
    p_malo = [65.0, 65.0, 65.0, 65.0, 65.0, 65.0]
    comps = ["C1", "C1", "C2", "C3", "C4", "C5"]
    b1 = bootstrap_pareado_componentes(y, p_bueno, p_malo, comps, replicas=200, seed=42)
    b2 = bootstrap_pareado_componentes(y, p_bueno, p_malo, comps, replicas=200, seed=42)
    assert b1 == b2
    assert b1["delta_mae_observado"] < 0
    assert b1["ic_95_sup"] < 0
    assert b1["advertencia_muestra_pequena"] is True


def test_integracion_paquete_exportado_paridad_y_rechazos_fail_closed(tmp_path):
    conjunto = generar_dataset_sintetico_hm(n=60, seed=20261230)
    paquete = exportar_paquete_sintetico_hm(conjunto, tmp_path / "paquete_hm")

    ds = cargar_paquete_hm(paquete)
    assert ds.entorno == "SINTETICO_F4"
    assert ds.es_sintetico is True
    assert ds.participantes_reales == 0
    assert len(ds.filas_x) == 60

    # Verificar paridad exacta con los pliegues precalculados en disco (desarrollo/pliegue_1).
    ajuste_1 = json.loads((paquete / "control" / "ajuste_1.json").read_text(encoding="utf-8"))
    prep = PreprocesadorHM(mx.X_COLUMNAS)
    x_tr = prep.fit_transform([ds.filas_x[i] for i in ajuste_1["posiciones_ajuste"]])
    x_va = prep.transform([ds.filas_x[i] for i in ajuste_1["posiciones_validacion"]])
    with (paquete / "desarrollo" / "pliegue_1" / "X_validacion.csv").open(encoding="utf-8") as f:
        reader = csv.reader(f)
        cab = tuple(next(reader))
        assert cab == mx.X_COLUMNAS
        esperado_va = np.array([[float(v) for v in row] for row in reader], dtype=np.float64)
    np.testing.assert_allclose(x_va, esperado_va, rtol=0, atol=1e-12)
    assert x_tr.shape[1] == 49

    # Ejecutar CLI directamente sobre --paquete.
    salida_cli = tmp_path / "f4_desde_paquete"
    rc = cli_f4.main(
        [
            "--paquete",
            str(paquete),
            "--output",
            str(salida_cli),
            "--modelos",
            "dummy",
            "ridge",
            "xgboost",
            "pls",
            "--replicas-bootstrap",
            "100",
        ]
    )
    assert rc == 0
    assert (salida_cli / "informe_f4.md").is_file()

    # Rechazo fail-closed de paquete con linaje alterado.
    linaje_p = paquete / "control" / "linaje.json"
    lin_orig = linaje_p.read_text(encoding="utf-8")
    lin_malo = json.loads(lin_orig)
    lin_malo["dif_abs_big_five_o"] = ["h_ras7_01"]
    linaje_p.write_text(json.dumps(lin_malo), encoding="utf-8")
    with pytest.raises(ValueError, match="linaje"):
        cargar_paquete_hm(paquete)
    linaje_p.write_text(lin_orig, encoding="utf-8")

    # Rechazo fail-closed de paquete con estado no apto.
    resumen_p = paquete / "control" / "resumen.json"
    orig = json.loads(resumen_p.read_text(encoding="utf-8"))
    resumen_p.write_text(json.dumps({**orig, "estado": "COMPONENTES_INSUFICIENTES"}), encoding="utf-8")
    with pytest.raises(ValueError, match="Estado de paquete"):
        cargar_paquete_hm(paquete)

    # Rechazo fail-closed de paquete marcado como PRODUCCION.
    resumen_p.write_text(json.dumps({**orig, "entorno": "PRODUCCION"}), encoding="utf-8")
    with pytest.raises(ValueError, match="PRODUCCION bloqueada"):
        cargar_paquete_hm(paquete)


def test_cli_f4_escribe_todos_los_artefactos_en_output(tmp_path):
    salida = tmp_path / "f4_out"
    rc = cli_f4.main(
        [
            "--sintetico",
            "--n",
            "80",
            "--seed",
            "20261230",
            "--output",
            str(salida),
            "--modelos",
            "dummy",
            "ridge",
            "xgboost",
            "pls",
            "--objetivos",
            "M05_025",
            "--ablaciones",
            "--importancia",
            "--replicas-bootstrap",
            "120",
        ]
    )
    assert rc == 0
    esperados = [
        "manifest.json",
        "resumen_modelos.json",
        "resumen_modelos.csv",
        "metricas_por_pliegue.csv",
        "predicciones_oof.csv",
        "bootstrap_pareado.csv",
        "ablaciones.csv",
        "importancia_permutacion.csv",
        "informe_f4.md",
        "figuras/comparativa_modelos.png",
    ]
    for rel in esperados:
        p = salida / rel
        assert p.is_file() and p.stat().st_size > 0, f"Falta artefacto esperado: {rel}"
    man = json.loads((salida / "manifest.json").read_text(encoding="utf-8"))
    assert man["entorno_software"]["xgboost"]
    assert man["bloque_reserva_usado"] is False
    assert man["participantes_reales"] == 0
