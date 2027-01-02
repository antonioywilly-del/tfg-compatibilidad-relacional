"""Pruebas unitarias e integración de Fase F4 sobre contrato v0.2-hm."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import shutil

import numpy as np
import pytest

from tfg.compatibility import cli_f4
from tfg.custodia import config as custodia_config
from tfg.custodia import servicios as custodia_sv
from tests.test_p3d_preflight import instancia as crear_instancia_custodia
from tests.test_p3d_preflight import poblar as poblar_custodia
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
    assert ds.sello_verificado is False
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

    # Rechazo fail-closed si un paquete sintético se etiqueta como TEST o contiene control/sello sin custodia.
    resumen_p.write_text(json.dumps({**orig, "entorno": "TEST", "estado": "PREPARADA_TEST"}), encoding="utf-8")
    with pytest.raises(ValueError, match="vigente_test"):
        cargar_paquete_hm(paquete)
    resumen_p.write_text(json.dumps(orig), encoding="utf-8")
    sello_falso = paquete / "control" / "sello"
    sello_falso.write_bytes(b"\x00" * 32)
    with pytest.raises(ValueError, match="vigente_test"):
        cargar_paquete_hm(paquete)
    sello_falso.unlink()


def _preparar_paquete_custodia(tmp_path: Path, entorno: str = "TEST"):
    """Crea una instancia ficticia aislada (TEST o PREPRODUCCION) y exporta un paquete E3 sellado."""
    raiz_priv = custodia_config.crear_directorio_privado(tmp_path / f"priv_{entorno.lower()}")
    cfg, cfg_json, api, ids = crear_instancia_custodia(raiz_priv, entorno)
    lote = cfg.dir_lotes / "simulado_f4.json"
    with custodia_sv.abrir_custodia(cfg) as sesion:
        casos = poblar_custodia(sesion, cfg, api, ids)
        custodia_sv.sincronizar_google_forms_test(sesion, cfg, guardar_lote=lote, http_fn=api)
        exp = custodia_sv.procesar_y_exportar_test(sesion, cfg, lote, nombre_salida="paquete_vigente")
        assert exp["vigente"] is True
        paquete = Path(exp["directorio_salida"])
    return raiz_priv, cfg, cfg_json, lote, casos, paquete


@pytest.mark.parametrize("entorno", ["TEST", "PREPRODUCCION"])
def test_paquete_custodia_vigente_sesion_config_y_cli(tmp_path, entorno):
    _, cfg, cfg_json, _, _, paquete = _preparar_paquete_custodia(tmp_path, entorno=entorno)

    # 1) Sin sesion_custodia ni config_custodia debe rechazarse fail-closed.
    with pytest.raises(ValueError, match="control/sello"):
        cargar_paquete_hm(paquete)
    with pytest.raises(ValueError, match="control/sello"):
        cli_f4.main(["--paquete", str(paquete), "--output", str(tmp_path / "out_sin_cfg")])

    # 2) Con sesion_custodia abierta y vigente debe cargar y acreditar sello_verificado=True.
    with custodia_sv.abrir_custodia(cfg) as sesion:
        ds_ses = cargar_paquete_hm(paquete, sesion_custodia=sesion)
        assert ds_ses.entorno == entorno
        assert ds_ses.es_sintetico is True
        assert ds_ses.participantes_reales == 0
        assert ds_ses.sello_verificado is True
        assert len(ds_ses.filas_x) == 6
        assert "M05_025" in ds_ses.objetivos and "M01" in ds_ses.objetivos

        # Pasar ambos parámetros a la vez debe rechazarse.
        with pytest.raises(ValueError, match="no ambos"):
            cargar_paquete_hm(paquete, sesion_custodia=sesion, config_custodia=cfg_json)

    # 3) Con config_custodia (ruta JSON y ConfigCustodia) debe cargar y acreditar sello_verificado=True.
    ds_json = cargar_paquete_hm(paquete, config_custodia=cfg_json)
    ds_obj = cargar_paquete_hm(paquete, config_custodia=cfg)
    assert ds_json.sello_verificado is True and ds_obj.sello_verificado is True
    assert ds_json.filas_x == ds_obj.filas_x

    # 4) CLI F4 con --paquete y --config-custodia ejecuta y registra sello_custodia_verificado=True.
    salida_cli = tmp_path / f"cli_{entorno.lower()}"
    rc = cli_f4.main(
        [
            "--paquete",
            str(paquete),
            "--config-custodia",
            str(cfg_json),
            "--output",
            str(salida_cli),
            "--modelos",
            "dummy",
            "ridge",
            "--objetivos",
            "M05_025",
            "--replicas-bootstrap",
            "100",
        ]
    )
    assert rc == 0
    man = json.loads((salida_cli / "manifest.json").read_text(encoding="utf-8"))
    assert man["entorno"] == entorno
    assert man["sello_custodia_verificado"] is True
    assert man["es_sintetico"] is True
    assert man["participantes_reales"] == 0


def test_paquete_custodia_alterado_suplantado_o_entorno_incompatible_fail_closed(tmp_path):
    raiz_priv, cfg_test, cfg_test_json, _, _, paquete = _preparar_paquete_custodia(tmp_path, entorno="TEST")
    _, cfg_pre, cfg_pre_json, _, _, _ = _preparar_paquete_custodia(tmp_path, entorno="PREPRODUCCION")
    copias = raiz_priv / "ensayos_alteracion"
    copias.mkdir()

    # 1) Alteración de matriz/X.csv invalida el sello criptográfico.
    p_x = copias / "x_alterado"
    shutil.copytree(paquete, p_x)
    x_csv = p_x / "matriz" / "X.csv"
    x_csv.write_text(x_csv.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="vigente_test=False"):
        cargar_paquete_hm(p_x, config_custodia=cfg_test_json)

    # 2) Alteración de bytes de control/sello invalida la verificación.
    p_sello = copias / "sello_alterado"
    shutil.copytree(paquete, p_sello)
    sello = p_sello / "control" / "sello"
    bruto = bytearray(sello.read_bytes())
    bruto[0] ^= 0xFF
    sello.write_bytes(bytes(bruto))
    with pytest.raises(ValueError, match="vigente_test=False"):
        cargar_paquete_hm(p_sello, config_custodia=cfg_test_json)

    # 3) Ausencia de control/sello en paquete TEST se rechaza fail-closed.
    p_sin = copias / "sin_sello"
    shutil.copytree(paquete, p_sin)
    (p_sin / "control" / "sello").unlink()
    with pytest.raises(ValueError, match="Falta control/sello"):
        cargar_paquete_hm(p_sin, config_custodia=cfg_test_json)

    # 4) Intento de degradar resumen.json a SINTETICO_F4 conservando control/sello se rechaza.
    p_spoof = copias / "spoof_sintetico"
    shutil.copytree(paquete, p_spoof)
    res_p = p_spoof / "control" / "resumen.json"
    res_data = json.loads(res_p.read_text(encoding="utf-8"))
    res_p.write_text(
        json.dumps({**res_data, "entorno": "SINTETICO_F4", "estado": "PREPARADA_SINTETICA_F4"}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="control/sello"):
        cargar_paquete_hm(p_spoof)
    with pytest.raises(ValueError, match="no admisible"):
        cargar_paquete_hm(p_spoof, config_custodia=cfg_test_json)

    # 5) Configuración de otro entorno (PREPRODUCCION frente a paquete TEST) se rechaza.
    with pytest.raises(ValueError, match="Entorno incompatible"):
        cargar_paquete_hm(paquete, config_custodia=cfg_pre_json)
    with pytest.raises(ValueError, match="Entorno incompatible"):
        cargar_paquete_hm(paquete, config_custodia=cfg_pre)

    # 6) Sesión o configuración inválida se rechaza fail-closed.
    with pytest.raises(ValueError, match="Custodia"):
        cargar_paquete_hm(paquete, sesion_custodia=object())
    with pytest.raises(ValueError, match="Configuración de custodia"):
        cargar_paquete_hm(paquete, config_custodia=tmp_path / "inexistente.json")

    # 7) Pasar config_custodia con paquete sintético puro (sin sello) también se rechaza fail-closed.
    paquete_sint = exportar_paquete_sintetico_hm(
        generar_dataset_sintetico_hm(n=20, seed=7), tmp_path / "sintetico_puro"
    )
    with pytest.raises(ValueError, match="Falta control/sello"):
        cargar_paquete_hm(paquete_sint, config_custodia=cfg_test_json)

    # 8) CLI rechaza combinar --sintetico con --config-custodia.
    with pytest.raises(SystemExit) as exc_info:
        cli_f4.main(
            [
                "--sintetico",
                "--config-custodia",
                str(cfg_test_json),
                "--output",
                str(tmp_path / "cli_invalido"),
            ]
        )
    assert exc_info.value.code == 2


def test_paquete_custodia_invalidado_tras_retirada_y_reemplazado_por_nueva_exportacion(tmp_path):
    _, cfg, cfg_json, lote, casos, paquete_v1 = _preparar_paquete_custodia(tmp_path, entorno="TEST")
    persona_id, episodio_id = casos[0]

    # Antes de la retirada el paquete v1 carga correctamente.
    ds_antes = cargar_paquete_hm(paquete_v1, config_custodia=cfg_json)
    assert ds_antes.sello_verificado is True and len(ds_antes.filas_x) == 6

    # Registrar retirada en el diario de custodia invalida inmediatamente paquete_v1.
    with custodia_sv.abrir_custodia(cfg) as sesion:
        wid = custodia_sv.registrar_solicitud_retirada_p3c(
            sesion, persona_id, episodio=episodio_id, confirmada=True, config=cfg
        )["withdrawal_id"]
        with pytest.raises(ValueError, match="vigente_test=False"):
            cargar_paquete_hm(paquete_v1, sesion_custodia=sesion)

        # Regenerar la exportación tras la retirada produce un paquete v2 vigente (5 elegibles).
        nueva = custodia_sv.regenerar_exportacion_sin_retirados(
            sesion, cfg, wid, lote, nombre_salida="paquete_post_retirada", confirmada=True
        )
        assert nueva["vigente"] is True and nueva["elegibles"] == 5
        paquete_v2 = cfg.dir_exportaciones / "paquete_post_retirada"

    # Fuera de la sesión: v1 sigue rechazado (tanto API como CLI) y v2 carga con sello verificado.
    with pytest.raises(ValueError, match="vigente_test=False"):
        cargar_paquete_hm(paquete_v1, config_custodia=cfg_json)
    with pytest.raises(ValueError, match="vigente_test=False"):
        cli_f4.main(
            [
                "--paquete",
                str(paquete_v1),
                "--config-custodia",
                str(cfg_json),
                "--output",
                str(tmp_path / "out_v1_invalido"),
            ]
        )

    ds_v2 = cargar_paquete_hm(paquete_v2, config_custodia=cfg_json)
    assert ds_v2.sello_verificado is True
    assert len(ds_v2.filas_x) == 5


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
    assert man["sello_custodia_verificado"] is False
