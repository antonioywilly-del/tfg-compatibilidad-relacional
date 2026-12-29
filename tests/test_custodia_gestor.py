"""Pruebas de aceptación e integración del gestor operativo de custodia TEST (Bloque P1).

Verifica configuración, servicios, consultas seguras, menú interactivo, subcomandos CLI,
lanzador Windows (.cmd), demostración autosuficiente y compatibilidad con la referencia E3.
"""
from __future__ import annotations

import csv
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys

import pytest

from tfg.custodia import ConfigCustodia, Custodia, ErrorCustodia, store
from tfg.custodia import config as cfg_mod
from tfg.custodia import demo_test
from tfg.custodia import gestor
from tfg.custodia import servicios
from tfg.evaluation import matriz_hm as mx


FIXTURE_E3 = Path(__file__).resolve().parent / "fixtures" / "forms_a_e3_test.json"
PARES_E3 = (
    (0, 0), (1, 1), (0, 1), (2, 2), (2, 3), (2, 4),
    (3, 5), (4, 6), (5, 7), (6, 8), (7, 9), (8, 10),
)


def _crear_config_inicializada(tmp_path: Path, nombre: str = "sesion") -> tuple[ConfigCustodia, Path]:
    raiz = tmp_path / nombre
    raiz.mkdir(parents=True, exist_ok=True)
    conf = cfg_mod.construir_config_desde_raiz(raiz, usar_archivo_clave=True)
    ruta_cfg = raiz / "config_custodia_test.json"
    servicios.inicializar_custodia(conf, generar_clave=True, ruta_config_json=ruta_cfg)
    return conf, ruta_cfg


# ---------------------------------------------------------------------------
# 1. Configuración, rutas, plantilla y límites estrictos TEST vs producción
# ---------------------------------------------------------------------------


def test_rechaza_produccion_rutas_git_onedrive_y_secretos(tmp_path, monkeypatch):
    for entorno_invalido in ("PRODUCCION", "REAL", "PROD", "live", "", "real"):
        with pytest.raises(ErrorCustodia):
            cfg_mod.validar_entorno_test(entorno_invalido)

    # Ruta dentro del repositorio Git
    with pytest.raises(ErrorCustodia):
        cfg_mod.construir_config_desde_raiz(store._ROOT / "carpeta_prohibida")

    # Ruta dentro de otro repo .git
    otro_repo = tmp_path / "repo_ajeno"
    (otro_repo / ".git").mkdir(parents=True)
    with pytest.raises(ErrorCustodia):
        cfg_mod.construir_config_desde_raiz(otro_repo / "custodia")

    # Ruta bajo OneDrive
    od = tmp_path / "OneDrive - Universidad"
    od.mkdir()
    with pytest.raises(ErrorCustodia):
        cfg_mod.construir_config_desde_raiz(od / "custodia")

    # Directorios no separados (base y diario en misma carpeta)
    misma = tmp_path / "misma"
    misma.mkdir()
    with pytest.raises(ErrorCustodia):
        ConfigCustodia(
            entorno="TEST",
            base=misma / "base.sqlite",
            diario=misma / "diario.sqlite",
            informes=tmp_path / "inf" / "inf.sqlite",
            archivo_clave=tmp_path / "clave" / "k.key",
            dir_copias=tmp_path / "copias",
            dir_lotes=tmp_path / "lotes",
            dir_exportaciones=tmp_path / "exportaciones",
        )

    # Clave incrustada en JSON de configuración
    conf_val = cfg_mod.construir_config_desde_raiz(tmp_path / "ok")
    datos_con_clave = conf_val.to_dict()
    datos_con_clave["clave_hex"] = secrets.token_hex(32)
    with pytest.raises(ErrorCustodia):
        ConfigCustodia.from_dict(datos_con_clave)

    datos_hex = conf_val.to_dict()
    datos_hex["descripcion"] = secrets.token_hex(32)
    with pytest.raises(ErrorCustodia):
        ConfigCustodia.from_dict(datos_hex)


def test_no_sobrescribe_base_ni_clave_existente_y_plantilla_limpia(tmp_path):
    conf, ruta_cfg = _crear_config_inicializada(tmp_path)
    tam_clave = conf.archivo_clave.read_bytes()
    with servicios.abrir_custodia(conf) as s:
        p = servicios.alta_participante(s)

    # Reintentar inicializar no reemplaza base ni clave
    with pytest.raises(ErrorCustodia):
        servicios.inicializar_custodia(conf, generar_clave=True, ruta_config_json=ruta_cfg)
    assert conf.archivo_clave.read_bytes() == tam_clave
    with servicios.abrir_custodia(conf) as s:
        assert servicios.reconocer_participante(s, p["codigo_personal"])["person_id"] == p["person_id"]

    # Plantilla en repositorio válida, sin claves ni rutas reales
    plantilla_repo = json.loads(
        (store._ROOT / "configs" / "custodia_gestor_test.template.json").read_text(encoding="utf-8")
    )
    assert plantilla_repo["entorno"] == "TEST"
    assert plantilla_repo == cfg_mod.plantilla_configuracion()
    assert not any(
        k in plantilla_repo for k in ("clave_hex", "hmac", "token", "secret", "credentials")
    )


# ---------------------------------------------------------------------------
# 2. Participantes, episodios, Q14, invitaciones, consentimientos e incidencias
# ---------------------------------------------------------------------------


def test_participantes_episodios_q14_invitaciones_y_consentimientos(tmp_path):
    conf, _ = _crear_config_inicializada(tmp_path)
    with servicios.abrir_custodia(conf) as s:
        h1 = servicios.alta_participante(s)
        m1 = servicios.alta_participante(s)
        m2 = servicios.alta_participante(s)

        # Reconocer no crea segunda identidad
        rec = servicios.reconocer_participante(s, h1["codigo_personal"])
        assert rec["person_id"] == h1["person_id"]
        assert len(servicios.listar_participantes(s)) == 3

        # Episodio normal y segundo episodio con otra pareja
        ep1 = servicios.registrar_episodio(s, h1["person_id"], m1["person_id"])
        ep2 = servicios.registrar_episodio(s, h1["person_id"], m2["person_id"])
        assert ep1["estado"] == "SIN_ENVIOS" and not ep1["en_q14"]
        assert ep2["estado"] == "SIN_ENVIOS" and not ep2["en_q14"]

        # Consentimiento NO marcado automáticamente al crear invitación
        cons_inicial = servicios.consultar_consentimientos(s, episodio=ep1["relationship_id"])
        assert all(r["estado_consentimiento"] == "NO_RECIBIDO" for r in cons_inicial["registros"])

        # Par repetido aplica Q14 a ambos episodios del par, sin afectar al tercer episodio
        ep1_rep = servicios.registrar_episodio(s, h1["person_id"], m1["person_id"])
        assert ep1_rep["en_q14"] and ep1_rep["estado"] == "REVISION_Q14"
        assert servicios.consultar_episodio(s, ep1["relationship_id"])["estado"] == "REVISION_Q14"
        assert servicios.consultar_episodio(s, ep2["relationship_id"])["estado"] == "SIN_ENVIOS"

        # Listado de invitaciones nunca expone códigos en claro
        invs = servicios.listar_invitaciones(s, episodio=ep2["relationship_id"])
        texto_invs = json.dumps(invs)
        for cod in (*ep1["invitaciones_emitidas"].values(), *ep2["invitaciones_emitidas"].values()):
            assert cod not in texto_invs

        # Revocación por invitation_id (sin necesitar código perdido) y reemisión con trazabilidad
        inv_h_ep2 = next(i for i in invs if i["role_hm"] == "H")
        with pytest.raises(ErrorCustodia):
            servicios.revocar_invitacion(s, invitation_id=inv_h_ep2["invitation_id"], confirmada=False)
        servicios.revocar_invitacion(s, invitation_id=inv_h_ep2["invitation_id"], confirmada=True)

        # El código revocado no puede recibir consentimiento
        with pytest.raises(ErrorCustodia):
            servicios.simular_consentimiento_test(
                s,
                ep2["invitaciones_emitidas"]["H"],
                decision=True,
                version="TEST-1",
                confirmada_simulacion_test=True,
            )

        reem = servicios.reemitir_invitacion(
            s, ep2["relationship_id"], h1["person_id"], confirmada=True
        )
        assert reem["codigo_invitacion"] != ep2["invitaciones_emitidas"]["H"]

        # Simulación TEST exige confirmación explícita y versión TEST-*
        with pytest.raises(ErrorCustodia):
            servicios.simular_consentimiento_test(
                s, reem["codigo_invitacion"], decision=True, version="PROD-1", confirmada_simulacion_test=True
            )
        sim = servicios.simular_consentimiento_test(
            s, reem["codigo_invitacion"], decision=True, version="TEST-1", confirmada_simulacion_test=True
        )
        assert sim["simulacion_test"] is True

        # Negativa en M de ep2
        servicios.simular_consentimiento_test(
            s, ep2["invitaciones_emitidas"]["M"], decision=False, version="TEST-1", confirmada_simulacion_test=True
        )
        cons_ep2 = servicios.consultar_consentimientos(s, episodio=ep2["relationship_id"])["registros"]
        estados = {(r["role_hm"], r["estado_consentimiento"]) for r in cons_ep2}
        assert ("H", "REVOCADA") in estados or ("H", "NO_RECIBIDO") in estados
        assert ("H", "VALIDO") in estados
        assert ("M", "NEGATIVO") in estados


def test_incidencias_sanitizacion_idempotencia_y_no_rehabilitacion(tmp_path):
    conf, _ = _crear_config_inicializada(tmp_path)
    with servicios.abrir_custodia(conf) as s:
        h = servicios.alta_participante(s)
        m = servicios.alta_participante(s)
        ep_a = servicios.registrar_episodio(s, h["person_id"], m["person_id"])
        ep_b = servicios.registrar_episodio(s, h["person_id"], m["person_id"])  # Q14

        # Rechaza PII/códigos en anotación controlada
        for mala in (
            f"Persona {h['codigo_personal']}",
            f"Codigo {ep_a['invitaciones_emitidas']['H']}",
            "Contacto correo@ejemplo.es",
            "DNI 12345678A",
            "Tel 612345678",
        ):
            with pytest.raises(ErrorCustodia):
                servicios.sanitizar_nota_administrativa(mala)

        # Idempotencia al registrar misma incidencia dos veces
        r1 = servicios.registrar_incidencia_administrativa(
            s,
            tipo="REVISION",
            referencia_evento="evento-admin-01",
            episodio=ep_a["relationship_id"],
            codigo_motivo="INCIDENCIA_OPERATIVA_TEST",
            nota_sanitizada="Comprobación administrativa de ensayo",
            confirmada=True,
        )
        r2 = servicios.registrar_incidencia_administrativa(
            s,
            tipo="REVISION",
            referencia_evento="evento-admin-01",
            episodio=ep_a["relationship_id"],
            codigo_motivo="INCIDENCIA_OPERATIVA_TEST",
            nota_sanitizada="Repetida",
            confirmada=True,
        )
        assert r1["creada"] is True and r2["ya_existia"] is True
        assert r1["incident_id"] == r2["incident_id"]

        # Resolver incidencia administrativa NO rehabilita Q14
        upd = servicios.actualizar_incidencia_administrativa(
            s,
            r1["incident_id"],
            "RESUELTA",
            codigo_motivo="VERIFICACION_ADMINISTRATIVA",
            nota_sanitizada="Cerrada parte administrativa; Q14 persiste",
            confirmada=True,
        )
        assert upd["aviso_bloqueo"] is not None
        assert servicios.consultar_episodio(s, ep_a["relationship_id"])["estado"] == "REVISION_Q14"

        # Incidencia Q14 o EDICION no puede cerrarse como RESUELTA sin regla aprobada
        inc_ed = servicios.registrar_incidencia_administrativa(
            s,
            tipo="EDICION",
            referencia_evento="evento-edicion-pendiente",
            episodio=ep_b["relationship_id"],
            codigo_motivo="ESCALADO_PENDIENTE_REGLA",
            confirmada=True,
        )
        with pytest.raises(ErrorCustodia):
            servicios.actualizar_incidencia_administrativa(
                s,
                inc_ed["incident_id"],
                "RESUELTA",
                codigo_motivo="VERIFICACION_ADMINISTRATIVA",
                confirmada=True,
            )
        # Sí permite pasar a EN_REVISION
        rev = servicios.actualizar_incidencia_administrativa(
            s,
            inc_ed["incident_id"],
            "EN_REVISION",
            codigo_motivo="ESCALADO_PENDIENTE_REGLA",
            nota_sanitizada="Pendiente de política aprobada",
            confirmada=True,
        )
        assert rev["incidencia"]["estado"] == "EN_REVISION"


# ---------------------------------------------------------------------------
# 3. Referencia externa E3 (20 personas, 12 episodios, 24 resp, 11 elegibles, 8 comp)
# ---------------------------------------------------------------------------


def test_referencia_externa_e3_a_traves_de_servicios_y_bloqueo_copia_sin_informes(tmp_path):
    conf, _ = _crear_config_inicializada(tmp_path, nombre="ref_e3")

    with servicios.abrir_custodia(conf) as s:
        hs = [servicios.alta_participante(s)["person_id"] for _ in range(9)]
        ms = [servicios.alta_participante(s)["person_id"] for _ in range(11)]

        # Reproducir únicamente los códigos congelados del fixture E3 usando la API de E1.
        episodios = []
        with pytest.MonkeyPatch.context() as patch:
            emision = datetime.fromisoformat("2025-12-01T10:00:00+00:00")
            patch.setattr(store, "_utc", lambda fecha: int(emision.timestamp()))
            sec = iter(range(1, 1000))
            patch.setattr(store, "_id", lambda: f"{next(sec):032x}")
            for letra, (ih, im) in zip("ABCDEFGHJKLM", PARES_E3, strict=True):
                codigos = iter("TEST-E33" + rol + "-AAA" + letra for rol in ("H", "M"))
                patch.setattr(store, "_codigo", lambda n: next(codigos))
                ep = servicios.registrar_episodio(s, hs[ih], ms[im])
                episodios.append(ep["relationship_id"])

        # Inspección previa del lote E3
        insp = servicios.inspeccionar_lote_test(FIXTURE_E3)
        assert insp["num_paginas"] == 2 and insp["num_respuestas"] == 24
        assert insp["respuestas_con_misma_marca_temporal"] is True

        # Procesar y exportar mediante servicio operativo
        exp1 = servicios.procesar_y_exportar_test(s, conf, FIXTURE_E3, nombre_salida="ref_1")
        r1 = exp1["resultado"]
        assert r1["recepcion"]["altas"] == 24
        assert r1["recepcion"]["pares_concordantes"] == 12
        assert (r1["elegibles"], r1["componentes"], r1["reserva"], r1["estado"]) == (
            11, 8, 2, "PREPARADA_TEST"
        )
        assert exp1["vigente"] is True

        # Verificar 46 columnas de X y separación de y provisional
        dir_exp1 = Path(exp1["directorio_salida"])
        with (dir_exp1 / "matriz" / "X.csv").open(encoding="utf-8", newline="") as f:
            filas_x = list(csv.DictReader(f))
        assert len(filas_x) == 11
        assert tuple(filas_x[0].keys()) == mx.X_COLUMNAS and len(filas_x[0]) == 49
        assert exp1["resumen_control"]["objetivo"] == "M05_025"
        assert exp1["resumen_control"]["referencia"] == "M01"
        assert exp1["resumen_control"]["q_sem"] is None
        assert exp1["resumen_control"]["ratified"] is False

        # Reimportación: 0 altas nuevas y 24 repeticiones
        rec2 = servicios.recibir_lote_test(s, conf, FIXTURE_E3)
        assert rec2["resumen"]["altas"] == 0 and rec2["resumen"]["repetidas"] == 24

        # Copia firmada antes de retirar
        copia = servicios.crear_copia_base(s, conf, nombre="copia_ref_e3.sqlite")
        assert copia["tipo_copia"] == "SOLO_BASE_PRINCIPAL_E1"
        assert copia["incluye_informes"] is False and copia["incluye_diario"] is False

        # Retirada invalida la exportación anterior
        ret = servicios.registrar_retirada(
            s, hs[0], episodio=episodios[0], confirmada=True, config=conf
        )
        assert ret["propagaciones_confirmadas"] == ["CUSTODIA"]
        assert set(ret["propagaciones_pendientes"]) == {"RECEPCION", "ANALISIS", "EXPORTACIONES"}
        vig = servicios.consultar_vigencia_exportacion(s, dir_exp1)
        assert vig["vigente"] is False

        # Confirmar propagación requiere verificación expresa
        with pytest.raises(ErrorCustodia):
            servicios.confirmar_propagacion_retirada(
                s, ret["withdrawal_id"], "EXPORTACIONES", verificada_manualmente=False
            )
        prop = servicios.confirmar_propagacion_retirada(
            s, ret["withdrawal_id"], "EXPORTACIONES", verificada_manualmente=True
        )
        assert "EXPORTACIONES" in prop["propagaciones_confirmadas"]

    # Bloqueo explícito si falta el archivo de informes al restaurar copia con E2
    informes_respaldo = conf.informes.with_name("informes_movido.sqlite")
    conf.informes.rename(informes_respaldo)
    try:
        ver_sin_inf = servicios.verificar_copia_base(conf, copia["archivo_copia"])
        assert ver_sin_inf["compatible_restauracion"] is False
        assert ver_sin_inf["informes_compatible"] is False
        with pytest.raises(ErrorCustodia):
            servicios.restaurar_copia_base(
                conf,
                copia["archivo_copia"],
                tmp_path / "dest_bloqueado" / "base.sqlite",
                confirmada=True,
            )
    finally:
        informes_respaldo.rename(conf.informes)

    # Con informes presentes y consistentes, restaurar sí funciona y conserva la retirada
    destino_ok = tmp_path / "dest_ok" / "base_rest.sqlite"
    rest = servicios.restaurar_copia_base(
        conf, copia["archivo_copia"], destino_ok, confirmada=True
    )
    assert rest["restaurada"] is True and rest["informes_verificados"] is True
    nueva_conf = ConfigCustodia.from_dict(rest["nueva_config"])
    with servicios.abrir_custodia(nueva_conf) as s_rest:
        assert servicios.consultar_episodio(s_rest, episodios[0])["estado"] == "RETIRADA"


# ---------------------------------------------------------------------------
# 4. Demostración autosuficiente sin IDs ni claves deterministas
# ---------------------------------------------------------------------------


def test_demostracion_completa_autosuficiente(tmp_path):
    res = demo_test.ejecutar_demostracion_completa(tmp_path / "demo_integral")
    assert res["demo_ok"] is True
    assert res["inicializacion"] == "TEST"
    assert res["recepcion_primera"]["altas"] > 0
    assert res["recepcion_primera"]["ediciones"] == 1
    assert res["recepcion_primera"]["reenvios"] == 2
    assert res["recepcion_primera"]["negativas"] == 1
    assert res["recepcion_primera"]["sin_evidencia"] == 1
    assert res["recepcion_segunda"]["altas"] == 0
    assert res["exportacion_resultado"]["estado"] == "PREPARADA_TEST"
    assert res["vigente_antes_retirada"] is True
    assert res["vigente_despues_retirada"] is False
    assert res["restauracion_conserva_retirada"] is True
    assert res["rechazo_ruta_git"] is True
    assert res["rechazo_entorno_produccion"] is True
    assert res["cero_secretos_en_salidas"] is True


# ---------------------------------------------------------------------------
# 5. Vía real de usuario: menú interactivo, CLI subprocess y lanzador .cmd
# ---------------------------------------------------------------------------


def test_menu_interactivo_recorrido_real_y_persistencia(tmp_path):
    raiz = tmp_path / "menu_real"
    raiz.mkdir()
    ruta_cfg = raiz / "config_custodia_test.json"

    # Sesión 1: inicializar, dar de alta 2 personas, crear episodio, revocar y reemitir,
    # provocar un error controlado (opción inválida y entorno REAL), diagnóstico y salir.
    entradas_1 = iter([
        "1", "a", "REAL",  # rechazo controlado de entorno REAL -> vuelve al menú
        "1", "a", "TEST", str(raiz), "UTC", "TEST-1", "s", "s", "s",
        "2", "a", "s",  # persona 1
        "2", "a", "s",  # persona 2
        "3", "a", "1", "2", "s",  # crear episodio H=1, M=2
        "4", "b", "1", "s",  # revocar invitación 1
        "4", "c", "1", "H", "s",  # reemitir para H
        "6", "n",  # panel sin entrar al detalle
        "7", "b", "REVISION", "ref-menu-01", "", "INCIDENCIA_OPERATIVA_TEST", "Nota limpia", "s",
        "8", "a", "1", "1", "n",  # cancelar retirada sin alterar datos
        "10", "a", "copia_menu.sqlite", "s",  # crear copia firmada
        "12",  # diagnóstico
        "0",  # salir
    ])
    salidas_1: list[str] = []
    menu1 = gestor.MenuCustodia(
        input_fn=lambda _prompt: next(entradas_1),
        output_fn=salidas_1.append,
    )
    assert menu1.ejecutar() == 0
    texto_1 = "\n".join(salidas_1)
    assert "Entorno rechazado" in texto_1
    assert "Custodia TEST creada correctamente" in texto_1
    assert "CÓDIGO PERSONAL (mostrar UNA vez)" in texto_1
    assert "Retirada cancelada." in texto_1
    assert "Copia creada:" in texto_1

    # Sesión 2: abrir desde JSON guardado y comprobar que todo persiste intacto.
    entradas_2 = iter([
        "1", "c", str(ruta_cfg),
        "2", "c",  # listar participantes
        "3", "c",  # listar episodios
        "6", "n",  # panel
        "0",
    ])
    salidas_2: list[str] = []
    menu2 = gestor.MenuCustodia(
        input_fn=lambda _prompt: next(entradas_2),
        output_fn=salidas_2.append,
    )
    assert menu2.ejecutar() == 0
    texto_2 = "\n".join(salidas_2)
    assert "Total de participantes: 2" in texto_2
    assert "Episodios totales: 1" in texto_2
    assert "revocadas=1" in texto_2

    # La clave nunca aparece en el texto de consola ni en config
    clave_hex = (raiz / "clave" / "custodia_test.key").read_bytes().hex()
    assert clave_hex not in texto_1 and clave_hex not in texto_2
    assert clave_hex not in ruta_cfg.read_text(encoding="utf-8")


def test_cli_subcomandos_por_subproceso_y_lanzador_windows(tmp_path):
    env = {
        **os.environ,
        "PYTHONPATH": str(store._ROOT / "src"),
        "PYTHONUTF8": "1",
        "TFG_NO_PAUSE": "1",
    }

    def run_cli(*args: str, stdin_text: str | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-B", "-m", "tfg.custodia.gestor", *args],
            input=stdin_text,
            text=True,
            capture_output=True,
            env=env,
            cwd=str(store._ROOT),
            timeout=60,
        )

    raiz = tmp_path / "cli_sub"
    cfg_json = raiz / "config_custodia_test.json"

    # 1. Rechazo de PRODUCCION en CLI
    bad = run_cli("init", "--entorno", "PRODUCCION", "--raiz", str(raiz), "--generar-clave")
    assert bad.returncode != 0
    assert "TEST" in bad.stderr

    # 2. Inicializar custodia nueva en CLI
    ok_init = run_cli("init", "--raiz", str(raiz), "--generar-clave", "--json")
    assert ok_init.returncode == 0, ok_init.stderr
    assert json.loads(ok_init.stdout)["entorno"] == "TEST"
    assert cfg_json.is_file()

    # 3. Alta de 2 participantes y reconocimiento por stdin (sin código en argv)
    p1 = json.loads(run_cli("participante", "alta", "--config", str(cfg_json), "--json").stdout)
    p2 = json.loads(run_cli("participante", "alta", "--config", str(cfg_json), "--json").stdout)
    rec = run_cli(
        "participante", "reconocer", "--config", str(cfg_json), "--codigo-stdin", "--json",
        stdin_text=p1["codigo_personal"] + "\n",
    )
    assert rec.returncode == 0, rec.stderr
    assert json.loads(rec.stdout)["person_id"] == p1["person_id"]

    # 4. Crear episodio y consultar panel + diagnóstico
    ep_cmd = run_cli(
        "episodio", "crear", "--config", str(cfg_json),
        "--h", p1["person_id"], "--m", p2["person_id"], "--json",
    )
    assert ep_cmd.returncode == 0, ep_cmd.stderr
    ep = json.loads(ep_cmd.stdout)
    panel = json.loads(run_cli("panel", "--config", str(cfg_json), "--json").stdout)
    assert panel["participantes"] == 2 and panel["episodios_total"] == 1

    # 5. Retirada por CLI y verificación de estado
    ret_cmd = run_cli(
        "retirada", "registrar", "--config", str(cfg_json),
        "--persona", p1["person_id"], "--episodio", ep["relationship_id"], "--confirmar", "--json",
    )
    assert ret_cmd.returncode == 0, ret_cmd.stderr
    det_ep = json.loads(
        run_cli("episodio", "detalle", "--config", str(cfg_json), "--episodio", ep["relationship_id"], "--json").stdout
    )
    assert det_ep["estado"] == "RETIRADA"

    # 6. Lanzador Windows INICIAR_CUSTODIA_TEST.cmd
    if os.name == "nt":
        launcher = store._ROOT / "INICIAR_CUSTODIA_TEST.cmd"
        assert launcher.is_file()
        cmd_ok = subprocess.run(
            ["cmd.exe", "/c", str(launcher), "plantilla", "--json"],
            text=True,
            capture_output=True,
            env=env,
            cwd=str(store._ROOT),
            timeout=60,
        )
        assert cmd_ok.returncode == 0, cmd_ok.stderr + cmd_ok.stdout
        assert json.loads(cmd_ok.stdout)["entorno"] == "TEST"

        cmd_err = subprocess.run(
            ["cmd.exe", "/c", str(launcher), "init", "--entorno", "PRODUCCION", "--raiz", str(tmp_path / "x")],
            text=True,
            capture_output=True,
            env=env,
            cwd=str(store._ROOT),
            timeout=60,
        )
        assert cmd_err.returncode != 0
        assert "codigo de error" in cmd_err.stdout.casefold() or "TEST" in cmd_err.stderr


def test_fallo_entre_paginas_y_reinicio_seguro_sin_altas_parciales(tmp_path):
    conf, _ = _crear_config_inicializada(tmp_path, nombre="fallo_pag")
    form, manifest, spec = demo_test._construir_formulario_y_manifiesto(
        form_id="TEST-PAG-FAIL", notice_version="TEST-PAG1"
    )
    qids = manifest["question_ids"]

    with servicios.abrir_custodia(conf) as s:
        h = servicios.alta_participante(s)
        m = servicios.alta_participante(s)
        ep = servicios.registrar_episodio(s, h["person_id"], m["person_id"])
        t_resp = datetime.now(timezone.utc).replace(microsecond=0)
        t_iso = t_resp.isoformat().replace("+00:00", "") + ".000000001Z"

        r_h = demo_test._respuesta_completa(
            spec, qids, response_id="PAG-H", codigo_invitacion=ep["invitaciones_emitidas"]["H"],
            timestamp_creacion=t_resp,
        )
        r_m = demo_test._respuesta_completa(
            spec, qids, response_id="PAG-M", codigo_invitacion=ep["invitaciones_emitidas"]["M"],
            timestamp_creacion=t_resp,
        )
        r_h["createTime"] = r_h["lastSubmittedTime"] = t_iso
        r_m["createTime"] = r_m["lastSubmittedTime"] = t_iso

        # Lote roto en la página 2 (formId discordante) -> debe fallar sin dejar altas parciales
        lote_roto = conf.dir_lotes / "lote_roto_TEST.json"
        cfg_mod.escribir_archivo_privado(
            lote_roto,
            json.dumps({
                "manifiesto": manifest,
                "formulario": form,
                "paginas": [
                    {"nextPageToken": "p2", "responses": [r_h]},
                    {"formId": "TEST-OTRO-FORM", "responses": [r_m]},
                ],
            }),
        )
        with pytest.raises(ErrorCustodia):
            servicios.recibir_lote_test(s, conf, lote_roto)

        # Cero envíos parciales y el archivo de informes no queda corrupto
        assert servicios.panel_seguimiento(s, conf)["envios_vinculados"] == 0
        assert servicios.consultar_episodio(s, ep["relationship_id"])["estado"] == "SIN_ENVIOS"

        # Lote corregido -> reinicio seguro y alta completa
        lote_ok = conf.dir_lotes / "lote_ok_TEST.json"
        cfg_mod.escribir_archivo_privado(
            lote_ok,
            json.dumps({
                "manifiesto": manifest,
                "formulario": form,
                "paginas": [
                    {"nextPageToken": "p2", "responses": [r_h]},
                    {"responses": [r_m]},
                ],
            }),
        )
        res = servicios.recibir_lote_test(s, conf, lote_ok)
        assert res["resumen"]["altas"] == 2 and res["resumen"]["pares_concordantes"] == 1
        assert servicios.consultar_episodio(s, ep["relationship_id"])["estado"] == "CANDIDATA_CONDICIONAL"


def test_cuarentena_edicion_no_se_rehabilita_y_panel_no_expone_ras(tmp_path):
    conf, _ = _crear_config_inicializada(tmp_path, nombre="cuarentena")
    form, manifest, spec = demo_test._construir_formulario_y_manifiesto(
        form_id="TEST-CUAR", notice_version="TEST-C1"
    )
    qids = manifest["question_ids"]

    with servicios.abrir_custodia(conf) as s:
        h = servicios.alta_participante(s)
        m = servicios.alta_participante(s)
        ep = servicios.registrar_episodio(s, h["person_id"], m["person_id"])
        t_resp = datetime.now(timezone.utc).replace(microsecond=0)
        t_c0 = t_resp.isoformat().replace("+00:00", "") + ".000000001Z"
        t_e1 = t_resp.isoformat().replace("+00:00", "") + ".000000002Z"

        r_h = demo_test._respuesta_completa(
            spec, qids, response_id="CUAR-H", codigo_invitacion=ep["invitaciones_emitidas"]["H"],
            timestamp_creacion=t_resp, ras_nivel=5,
        )
        r_m = demo_test._respuesta_completa(
            spec, qids, response_id="CUAR-M", codigo_invitacion=ep["invitaciones_emitidas"]["M"],
            timestamp_creacion=t_resp, ras_nivel=2,
        )
        r_h["createTime"] = r_h["lastSubmittedTime"] = t_c0
        r_m["createTime"] = r_m["lastSubmittedTime"] = t_c0

        lote1 = conf.dir_lotes / "lote1.json"
        cfg_mod.escribir_archivo_privado(
            lote1,
            json.dumps({"manifiesto": manifest, "formulario": form, "paginas": [{"responses": [r_h, r_m]}]}),
        )
        servicios.recibir_lote_test(s, conf, lote1)
        assert servicios.consultar_episodio(s, ep["relationship_id"])["estado"] == "CANDIDATA_CONDICIONAL"

        # Lote 2 trae una edición posterior del mismo responseId CUAR-H -> cuarentena
        r_h_ed = dict(r_h, lastSubmittedTime=t_e1)
        lote2 = conf.dir_lotes / "lote2.json"
        cfg_mod.escribir_archivo_privado(
            lote2,
            json.dumps({"manifiesto": manifest, "formulario": form, "paginas": [{"responses": [r_h_ed, r_m]}]}),
        )
        res2 = servicios.recibir_lote_test(s, conf, lote2)
        assert res2["resumen"]["ediciones"] == 1
        det = servicios.consultar_episodio(s, ep["relationship_id"])
        assert det["estado"] == "REVISION" and det["en_cuarentena"] is True

        # Intentar cerrar incidencia EDICION como RESUELTA queda bloqueado
        inc_ed = next(i for i in servicios.listar_incidencias(s, episodio=ep["relationship_id"]) if i["tipo"] == "EDICION")
        with pytest.raises(ErrorCustodia):
            servicios.actualizar_incidencia_administrativa(
                s, inc_ed["incident_id"], "RESUELTA",
                codigo_motivo="VERIFICACION_ADMINISTRATIVA", confirmada=True,
            )

        # Ni panel ni detalle de episodio exponen códigos ni respuestas RAS
        texto_panel = json.dumps(servicios.panel_seguimiento(s, conf), ensure_ascii=False)
        texto_det = json.dumps(det, ensure_ascii=False)
        for texto in (texto_panel, texto_det):
            assert ep["invitaciones_emitidas"]["H"] not in texto
            assert ep["invitaciones_emitidas"]["M"] not in texto
            assert "ras7_01" not in texto
            assert "satisfaccion_ras" not in texto
            assert "Extremadamente bien" not in texto


def test_menu_subproceso_real_y_cli_demo(tmp_path):
    env = {
        **os.environ,
        "PYTHONPATH": str(store._ROOT / "src"),
        "PYTHONUTF8": "1",
    }
    # Menú real lanzado sin subcomando por stdin/stdout
    proc_menu = subprocess.run(
        [sys.executable, "-B", "-m", "tfg.custodia.gestor"],
        input="12\n0\n",
        text=True,
        capture_output=True,
        env=env,
        cwd=str(store._ROOT),
        timeout=60,
    )
    assert proc_menu.returncode == 0, proc_menu.stderr
    assert "GESTOR DE CUSTODIA TFG — TEST" in proc_menu.stdout
    assert "Producción habilitada: False" in proc_menu.stdout

    # Subcomando demo completo por CLI verificando X (46), y (M05_025), linaje y particiones
    raiz_demo = tmp_path / "cli_demo"
    proc_demo = subprocess.run(
        [sys.executable, "-B", "-m", "tfg.custodia.gestor", "demo", "--raiz", str(raiz_demo), "--json"],
        text=True,
        capture_output=True,
        env=env,
        cwd=str(store._ROOT),
        timeout=90,
    )
    assert proc_demo.returncode == 0, proc_demo.stderr
    datos = json.loads(proc_demo.stdout)
    assert datos["demo_ok"] is True
    export_dir = Path(datos["exportacion"])
    with (export_dir / "matriz" / "X.csv").open(encoding="utf-8", newline="") as f:
        filas_x = list(csv.DictReader(f))
    assert tuple(filas_x[0].keys()) == mx.X_COLUMNAS and len(filas_x[0]) == 49
    mx.auditar_columnas(tuple(filas_x[0].keys()))
    linaje = json.loads((export_dir / "control" / "linaje.json").read_text(encoding="utf-8"))
    assert set(linaje.keys()) == set(mx.X_COLUMNAS)
    # Comprobar separación estricta entre train y valid en cada pliegue y reserva fuera de pliegues
    with (export_dir / "control" / "particiones.csv").open(encoding="utf-8", newline="") as f:
        particiones = list(csv.DictReader(f))
    bloques_por_comp = {}
    for row in particiones:
        bloques_por_comp.setdefault(row["componente"], set()).add(row["bloque"])
    assert all(len(bs) == 1 for bs in bloques_por_comp.values())
    for k in range(1, 5):
        aj = json.loads((export_dir / "control" / f"ajuste_{k}.json").read_text(encoding="utf-8"))
        assert set(aj["posiciones_ajuste"]).isdisjoint(aj["posiciones_validacion"])
        for pos in (*aj["posiciones_ajuste"], *aj["posiciones_validacion"]):
            assert particiones[pos]["bloque"] != "0"


# ---------------------------------------------------------------------------
# 6. Pruebas correctivas P1.1 (restauración segura, ConfigCustodia, POSIX, ocultación)
# ---------------------------------------------------------------------------


def test_p11_restauracion_rechaza_informe_t1_alterado_y_conserva_base_original_activa(tmp_path):
    """Caso reproducido en auditoría: alterar T1 en un informe manteniendo recuento,
    identidad y firma almacenada debe bloquearse ANTES de activar una nueva generación,
    manteniendo la base original activa y sin crear el destino nuevo.
    """
    from contextlib import closing
    import sqlite3
    from tfg.custodia import recepcion

    conf, _ = _crear_config_inicializada(tmp_path, nombre="p11_t1_tamper")
    form, manifest, spec = demo_test._construir_formulario_y_manifiesto(
        form_id="TEST-P11-REST", notice_version="TEST-P11"
    )
    qids = manifest["question_ids"]

    with servicios.abrir_custodia(conf) as s:
        h = servicios.alta_participante(s)
        m = servicios.alta_participante(s)
        ep = servicios.registrar_episodio(s, h["person_id"], m["person_id"])
        t_resp = datetime.now(timezone.utc).replace(microsecond=0)
        t_iso = t_resp.isoformat().replace("+00:00", "") + ".000000001Z"

        r_h = demo_test._respuesta_completa(
            spec, qids, response_id="P11-H", codigo_invitacion=ep["invitaciones_emitidas"]["H"],
            timestamp_creacion=t_resp, ras_nivel=5,
        )
        r_m = demo_test._respuesta_completa(
            spec, qids, response_id="P11-M", codigo_invitacion=ep["invitaciones_emitidas"]["M"],
            timestamp_creacion=t_resp, ras_nivel=4,
        )
        r_h["createTime"] = r_h["lastSubmittedTime"] = t_iso
        r_m["createTime"] = r_m["lastSubmittedTime"] = t_iso

        lote = conf.dir_lotes / "lote_p11.json"
        cfg_mod.escribir_archivo_privado(
            lote,
            json.dumps({"manifiesto": manifest, "formulario": form, "paginas": [{"responses": [r_h, r_m]}]}),
        )
        res_rec = servicios.recibir_lote_test(s, conf, lote)
        assert res_rec["resumen"]["altas"] == 2

        copia = servicios.crear_copia_base(s, conf, nombre="copia_p11.sqlite")

    # Alterar el contenido T1 de uno de los dos informes SIN cambiar recuento, identidad ni firma
    with closing(sqlite3.connect(conf.informes)) as db_inf:
        rev_obj, t1_orig = db_inf.execute(
            "SELECT revision, t1 FROM informes ORDER BY revision LIMIT 1"
        ).fetchone()
        t1_mod = json.loads(t1_orig)
        t1_mod["ras7_01"] = 1 if t1_mod["ras7_01"] != 1 else 2
        db_inf.execute(
            "UPDATE informes SET t1=? WHERE revision=?",
            (json.dumps(t1_mod, ensure_ascii=True, sort_keys=True, separators=(",", ":")), rev_obj),
        )
        db_inf.commit()
        assert db_inf.execute("SELECT count(*) FROM informes").fetchone() == (2,)

    # 1. verificar_copia_base DEBE detectar la firma HMAC inválida y devolver compatible_restauracion=False
    ver = servicios.verificar_copia_base(conf, copia["archivo_copia"])
    assert ver["compatible_restauracion"] is False
    assert ver["informes_compatible"] is False
    assert any("HMAC" in m or "revisiones" in m for m in ver["motivos_bloqueo"])

    # 2. restaurar_copia_base DEBE rechazar con ErrorCustodia (no OperationalError) sin crear destino
    destino_fallido = tmp_path / "p11_dest_rechazado" / "restaurada.sqlite"
    with pytest.raises(ErrorCustodia):
        servicios.restaurar_copia_base(conf, copia["archivo_copia"], destino_fallido, confirmada=True)
    assert not destino_fallido.exists()

    # 3. Defensa atómica en profundidad: incluso llamando a Custodia.restaurar directamente con
    #    archivo_informes, revierte antes del commit y no desactiva la base original
    destino_directo = tmp_path / "p11_dest_directo" / "restaurada_directa.sqlite"
    cfg_mod.crear_directorio_privado(destino_directo.parent)
    with pytest.raises(ErrorCustodia):
        Custodia.restaurar(
            Path(copia["archivo_copia"]),
            destino_directo,
            conf.diario,
            archivo_clave=conf.archivo_clave,
            archivo_informes=conf.informes,
        )
    assert not destino_directo.exists()

    # 4. La base original SIGUE ACTIVA y plenamente operativa
    with servicios.abrir_custodia(conf) as s_orig:
        assert servicios.consultar_episodio(s_orig, ep["relationship_id"])["estado"] == "CANDIDATA_CONDICIONAL"
        # También comprobar que recepcion._almacen falla limpiamente con ErrorCustodia (sin OperationalError en DETACH)
        with pytest.raises(ErrorCustodia):
            with recepcion._almacen(s_orig, conf.informes):
                pass
        # Y la sesión sigue sana tras el rollback + DETACH
        p_extra = servicios.alta_participante(s_orig)
        assert servicios.reconocer_participante(s_orig, p_extra["codigo_personal"])["person_id"] == p_extra["person_id"]


def test_p11_config_contrato_exacto_sin_anidamiento_y_sin_sobrescribir_protegidos(tmp_path):
    raiz = tmp_path / "p11_cfg"
    cfg_mod.crear_directorio_privado(raiz)
    conf = cfg_mod.construir_config_desde_raiz(raiz, usar_archivo_clave=True)

    # 1. Exigir versión exacta del contrato vigente
    for mala_version in ("0.1.1", "0.2.0-hm-draft", "otro", ""):
        datos = conf.to_dict()
        datos["version_contrato"] = mala_version
        with pytest.raises(ErrorCustodia):
            ConfigCustodia.from_dict(datos)

    datos_sin_version = conf.to_dict()
    del datos_sin_version["version_contrato"]
    with pytest.raises(ErrorCustodia):
        ConfigCustodia.from_dict(datos_sin_version)

    # 2. Impedir igualdad y anidamiento entre los 7 directorios
    # Igualdad lotes == copias
    with pytest.raises(ErrorCustodia):
        ConfigCustodia(**{**conf.to_dict(), "dir_lotes": conf.dir_copias})
    # Anidamiento copias dentro de base.parent
    with pytest.raises(ErrorCustodia):
        ConfigCustodia(**{**conf.to_dict(), "dir_copias": conf.base.parent / "sub_copias"})
    # Anidamiento base.parent dentro de exportaciones
    with pytest.raises(ErrorCustodia):
        ConfigCustodia(**{**conf.to_dict(), "base": conf.dir_exportaciones / "sub_base" / "b.sqlite"})
    # Anidamiento informes dentro de lotes
    with pytest.raises(ErrorCustodia):
        ConfigCustodia(**{**conf.to_dict(), "informes": conf.dir_lotes / "sub_inf" / "i.sqlite"})
    # Anidamiento clave dentro de diario.parent
    with pytest.raises(ErrorCustodia):
        ConfigCustodia(**{**conf.to_dict(), "archivo_clave": conf.diario.parent / "sub_k" / "k.key"})

    # 3. guardar_configuracion nunca puede sobrescribir archivos protegidos ni vivir en carpetas protegidas
    ruta_cfg = raiz / "config_ok.json"
    servicios.inicializar_custodia(conf, generar_clave=True, ruta_config_json=ruta_cfg)
    bytes_base = conf.base.read_bytes()
    bytes_clave = conf.archivo_clave.read_bytes()

    for destino_prohibido in (
        conf.base,
        conf.diario,
        conf.informes,
        conf.archivo_clave,
        conf.base.parent / "colision.json",
        conf.diario.parent / "colision.json",
        conf.informes.parent / "colision.json",
        conf.archivo_clave.parent / "colision.json",
        conf.dir_copias / "colision.json",
        conf.dir_lotes / "colision.json",
        conf.dir_exportaciones / "colision.json",
        raiz / "no_es_json.txt",
    ):
        with pytest.raises(ErrorCustodia):
            cfg_mod.guardar_configuracion(conf, destino_prohibido, sobrescribir=True)

    # Tampoco permite sobrescribir un archivo .json ajeno sin entorno TEST
    ajeno_json = raiz / "otro_archivo.json"
    cfg_mod.escribir_archivo_privado(ajeno_json, '{"ajeno": true}\n')
    with pytest.raises(ErrorCustodia):
        cfg_mod.guardar_configuracion(conf, ajeno_json, sobrescribir=True)
    assert ajeno_json.read_text(encoding="utf-8") == '{"ajeno": true}\n'

    assert conf.base.read_bytes() == bytes_base
    assert conf.archivo_clave.read_bytes() == bytes_clave


def test_p11_escritura_privada_y_clave_binaria_sin_depender_de_umask(tmp_path):
    carpeta = cfg_mod.crear_directorio_privado(tmp_path / "priv_dir" / "sub")
    assert carpeta.is_dir()

    archivo = carpeta / "sensible_test.json"
    contenido_bin = b"linea1\nlinea2\n\x0a\x0d" + bytes(range(32))
    cfg_mod.escribir_archivo_privado(archivo, contenido_bin, sobrescribir=False)
    assert archivo.read_bytes() == contenido_bin

    # No sobrescribe si sobrescribir=False
    with pytest.raises(ErrorCustodia):
        cfg_mod.escribir_archivo_privado(archivo, b"otro", sobrescribir=False)

    # Sobrescritura atómica preserva contenido exacto
    cfg_mod.escribir_archivo_privado(archivo, "nuevo\ncontenido\n", sobrescribir=True)
    assert archivo.read_text(encoding="utf-8") == "nuevo\ncontenido\n"

    if os.name == "posix":
        assert (carpeta.stat().st_mode & 0o777) == 0o700
        assert (archivo.stat().st_mode & 0o777) == 0o600

    # Generación de múltiples claves binarias en Windows/POSIX: siempre exactamente 32 bytes
    for i in range(25):
        k = cfg_mod.generar_clave_archivo(tmp_path / f"kdir_{i}" / "clave.key")
        assert len(k.read_bytes()) == 32
        if os.name == "posix":
            assert (k.stat().st_mode & 0o777) == 0o600


def test_p11_lectura_oculta_codigos_y_mensajes_interrupcion_honestos(tmp_path, monkeypatch):
    conf, ruta_cfg = _crear_config_inicializada(tmp_path, nombre="p11_menu_sec")
    with servicios.abrir_custodia(conf) as s:
        p1 = servicios.alta_participante(s)
        p2 = servicios.alta_participante(s)
        ep = servicios.registrar_episodio(s, p1["person_id"], p2["person_id"])

    # 1. MenuCustodia debe leer código personal (2->b) e invitación (4->e) por secret_input_fn
    prompts_normales: list[str] = []
    prompts_secretos: list[str] = []
    entradas_normales = iter([
        "2", "b",          # reconocer participante -> pide código por secret_input_fn
        "4", "e", "si", "TEST-1", "", "", "s",  # simular consentimiento -> pide invitación por secret_input_fn
        "0",
    ])
    entradas_secretas = iter([
        p1["codigo_personal"],
        ep["invitaciones_emitidas"]["H"],
    ])
    salidas: list[str] = []

    def fake_input(prompt: str) -> str:
        prompts_normales.append(prompt)
        return next(entradas_normales)

    def fake_secret(prompt: str) -> str:
        prompts_secretos.append(prompt)
        return next(entradas_secretas)

    menu = gestor.MenuCustodia(
        input_fn=fake_input,
        secret_input_fn=fake_secret,
        output_fn=salidas.append,
        config_inicial=conf,
        ruta_config_inicial=ruta_cfg,
    )
    assert menu.ejecutar() == 0
    assert len(prompts_secretos) == 2
    assert all("entrada oculta" in p for p in prompts_secretos)
    texto = "\n".join(salidas)
    assert p1["codigo_personal"] not in texto
    assert ep["invitaciones_emitidas"]["H"] not in texto

    # 2. En consola TTY interactiva, _leer_codigo_stdin_o_prompt usa getpass.getpass
    llamadas_getpass: list[str] = []
    monkeypatch.setattr(gestor.sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(gestor.getpass, "getpass", lambda p: (llamadas_getpass.append(p), "P-AAAA-BBBB-CCCC-DDDD")[1])
    leido = gestor._leer_codigo_stdin_o_prompt(False, "Código personal")
    assert leido == "P-AAAA-BBBB-CCCC-DDDD"
    assert len(llamadas_getpass) == 1 and "entrada oculta" in llamadas_getpass[0]

    # 3. Una interrupción KeyboardInterrupt NO promete falsamente que no se modificaron datos
    pasos = iter(["12", "0"])
    salidas_int: list[str] = []
    menu_int = gestor.MenuCustodia(
        input_fn=lambda _p: next(pasos),
        output_fn=salidas_int.append,
    )
    monkeypatch.setattr(menu_int, "_menu_diagnostico", lambda: (_ for _ in ()).throw(KeyboardInterrupt()))
    assert menu_int.ejecutar() == 0
    texto_int = "\n".join(salidas_int)
    assert "No se modificaron datos" not in texto_int
    assert "pasos previos ya confirmados" in texto_int


# ---------------------------------------------------------------------------
# 7. Pruebas correctivas P1.2 (cierre de restauración segura)
# ---------------------------------------------------------------------------


def test_p12_custodia_restaurar_exige_archivo_informes_en_copia_e2_y_admite_e1_pura(tmp_path):
    # A. Copia E1 pura (sin esquema E2): restaurar sin archivo_informes sigue funcionando
    conf_e1, _ = _crear_config_inicializada(tmp_path, nombre="p12_e1_pura")
    with servicios.abrir_custodia(conf_e1) as s1:
        p = servicios.alta_participante(s1)
        copia_e1 = servicios.crear_copia_base(s1, conf_e1, nombre="copia_e1.sqlite")
    dest_e1 = tmp_path / "p12_e1_dest" / "base_rest.sqlite"
    cfg_mod.crear_directorio_privado(dest_e1.parent)
    with Custodia.restaurar(
        Path(copia_e1["archivo_copia"]),
        dest_e1,
        conf_e1.diario,
        archivo_clave=conf_e1.archivo_clave,
    ) as s1_rest:
        assert s1_rest.reconocer(p["codigo_personal"]) == p["person_id"]

    # B. Copia con esquema E2: omitir archivo_informes o pasar uno inexistente debe
    #    rechazarse ANTES de cambiar la generación activa
    conf_e2, _ = _crear_config_inicializada(tmp_path, nombre="p12_e2_req")
    form, manifest, spec = demo_test._construir_formulario_y_manifiesto(
        form_id="TEST-P12-E2", notice_version="TEST-P12"
    )
    qids = manifest["question_ids"]
    with servicios.abrir_custodia(conf_e2) as s2:
        h = servicios.alta_participante(s2)
        m = servicios.alta_participante(s2)
        ep = servicios.registrar_episodio(s2, h["person_id"], m["person_id"])
        t_resp = datetime.now(timezone.utc).replace(microsecond=0)
        t_iso = t_resp.isoformat().replace("+00:00", "") + ".000000001Z"
        r_h = demo_test._respuesta_completa(
            spec, qids, response_id="P12-H", codigo_invitacion=ep["invitaciones_emitidas"]["H"],
            timestamp_creacion=t_resp,
        )
        r_m = demo_test._respuesta_completa(
            spec, qids, response_id="P12-M", codigo_invitacion=ep["invitaciones_emitidas"]["M"],
            timestamp_creacion=t_resp,
        )
        r_h["createTime"] = r_h["lastSubmittedTime"] = t_iso
        r_m["createTime"] = r_m["lastSubmittedTime"] = t_iso
        lote = conf_e2.dir_lotes / "lote_p12.json"
        cfg_mod.escribir_archivo_privado(
            lote,
            json.dumps({"manifiesto": manifest, "formulario": form, "paginas": [{"responses": [r_h, r_m]}]}),
        )
        servicios.recibir_lote_test(s2, conf_e2, lote)
        copia_e2 = servicios.crear_copia_base(s2, conf_e2, nombre="copia_e2.sqlite")

    dest_sin_inf = tmp_path / "p12_sin_inf" / "rest.sqlite"
    cfg_mod.crear_directorio_privado(dest_sin_inf.parent)
    with pytest.raises(ErrorCustodia):
        Custodia.restaurar(
            Path(copia_e2["archivo_copia"]),
            dest_sin_inf,
            conf_e2.diario,
            archivo_clave=conf_e2.archivo_clave,
        )
    assert not dest_sin_inf.exists()

    dest_inf_ausente = tmp_path / "p12_inf_ausente" / "rest.sqlite"
    cfg_mod.crear_directorio_privado(dest_inf_ausente.parent)
    with pytest.raises(ErrorCustodia):
        Custodia.restaurar(
            Path(copia_e2["archivo_copia"]),
            dest_inf_ausente,
            conf_e2.diario,
            archivo_clave=conf_e2.archivo_clave,
            archivo_informes=tmp_path / "p12_e2_req" / "informes" / "no_existe.sqlite",
        )
    assert not dest_inf_ausente.exists()

    # La base original E2 sigue activa tras ambos rechazos
    with servicios.abrir_custodia(conf_e2) as s2_orig:
        assert servicios.consultar_episodio(s2_orig, ep["relationship_id"])["estado"] == "CANDIDATA_CONDICIONAL"

    # Con archivo_informes válido, la restauración sí completa
    dest_e2_ok = tmp_path / "p12_e2_ok" / "rest.sqlite"
    cfg_mod.crear_directorio_privado(dest_e2_ok.parent)
    with Custodia.restaurar(
        Path(copia_e2["archivo_copia"]),
        dest_e2_ok,
        conf_e2.diario,
        archivo_clave=conf_e2.archivo_clave,
        archivo_informes=conf_e2.informes,
    ) as s2_rest:
        assert servicios.consultar_episodio(s2_rest, ep["relationship_id"])["estado"] == "CANDIDATA_CONDICIONAL"


def test_p12_restaurar_prevalida_destino_config_antes_del_commit(tmp_path):
    conf, _ = _crear_config_inicializada(tmp_path, nombre="p12_preval")
    with servicios.abrir_custodia(conf) as s:
        p = servicios.alta_participante(s)
        copia = servicios.crear_copia_base(s, conf, nombre="copia_preval.sqlite")

    destino_nuevo = tmp_path / "p12_preval_dest" / "base_nueva.sqlite"
    ajeno_json = tmp_path / "p12_preval" / "ajeno.json"
    cfg_mod.escribir_archivo_privado(ajeno_json, '{"entorno": "OTRO"}\n')

    # Todos estos destinos de configuración deben rechazarse ANTES del commit SQLite
    for mala_cfg in (
        conf.base.parent / "en_base.json",
        destino_nuevo.parent / "en_nuevo_destino.json",
        tmp_path / "p12_preval" / "no_json.txt",
        ajeno_json,
        store._ROOT / "prohibido.json",
    ):
        with pytest.raises(ErrorCustodia):
            servicios.restaurar_copia_base(
                conf,
                copia["archivo_copia"],
                destino_nuevo,
                confirmada=True,
                ruta_config_actualizar=mala_cfg,
            )
        assert not destino_nuevo.exists()

    # La base original permanece activa tras todos los rechazos previos
    with servicios.abrir_custodia(conf) as s_orig:
        assert s_orig.reconocer(p["codigo_personal"]) == p["person_id"]


def test_p12_fallo_escritura_config_tras_commit_distingue_estado_y_permite_recuperacion(
    tmp_path, monkeypatch
):
    conf, ruta_cfg = _crear_config_inicializada(tmp_path, nombre="p12_post_commit")
    with servicios.abrir_custodia(conf) as s:
        p = servicios.alta_participante(s)
        copia = servicios.crear_copia_base(s, conf, nombre="copia_post.sqlite")

    destino_nuevo = tmp_path / "p12_post_dest" / "base_activa.sqlite"

    # Inyectar fallo de escritura del JSON DESPUÉS del commit SQLite de Custodia.restaurar
    guardar_real = servicios.guardar_configuracion
    llamadas = []

    def fallar_guardar(*args, **kwargs):
        llamadas.append((args, kwargs))
        raise OSError("Disco temporalmente inaccesible")

    monkeypatch.setattr(servicios, "guardar_configuracion", fallar_guardar)
    res = servicios.restaurar_copia_base(
        conf,
        copia["archivo_copia"],
        destino_nuevo,
        confirmada=True,
        ruta_config_actualizar=ruta_cfg,
    )
    assert len(llamadas) == 1
    assert res["restaurada"] is True
    assert res["estado_restauracion"] == "RESTAURADA_CONFIG_PENDIENTE"
    assert res["config_pendiente"] is True
    assert res["config_actualizada"] is None
    assert res["generacion_anterior_desactivada"] is True
    assert res["base_activa"] == str(destino_nuevo.resolve())
    assert res["recuperacion_configuracion"]["base_activa_verificada"] == str(destino_nuevo.resolve())
    assert "recuperar-config" in res["recuperacion_configuracion"]["comando_cli"]
    assert destino_nuevo.is_file()

    # La base original YA está desactivada y el nuevo destino SÍ está activo
    with pytest.raises(ErrorCustodia):
        servicios.abrir_custodia(conf)

    # Restaurar guardar_configuracion real y probar el mecanismo verificable de recuperación
    monkeypatch.setattr(servicios, "guardar_configuracion", guardar_real)

    # Intentar recuperar apuntando a la base antigua desactivada debe fallar
    with pytest.raises(ErrorCustodia):
        servicios.recuperar_configuracion_restaurada(
            conf, conf.base, ruta_cfg, confirmada=True
        )

    # Recuperar apuntando a la base activa real verifica contra diario, guarda JSON y reabre
    rec = servicios.recuperar_configuracion_restaurada(
        conf, res["base_activa"], ruta_cfg, confirmada=True
    )
    assert rec["recuperada"] is True
    assert rec["integridad_verificada"] is True
    assert Path(rec["base_activa"]) == destino_nuevo.resolve()
    conf_rec = cfg_mod.cargar_configuracion(ruta_cfg)
    assert conf_rec.base == destino_nuevo.resolve()
    with servicios.abrir_custodia(conf_rec) as s_reabierta:
        assert s_reabierta.reconocer(p["codigo_personal"]) == p["person_id"]

    # También comprobar el recorrido interactivo en menú (10 -> c) cuando falla el JSON tras commit
    with servicios.abrir_custodia(conf_rec) as s_act:
        copia2 = servicios.crear_copia_base(s_act, conf_rec, nombre="copia_menu_post.sqlite")
    destino_menu = tmp_path / "p12_menu_dest" / "base_menu_activa.sqlite"
    ruta_cfg_alt = tmp_path / "p12_post_commit" / "config_recuperada_menu.json"

    primera_vez = {"fallar": True}

    def fallar_una_vez(*args, **kwargs):
        if primera_vez["fallar"]:
            primera_vez["fallar"] = False
            raise OSError("Error simulado tras commit en menú")
        return guardar_real(*args, **kwargs)

    monkeypatch.setattr(servicios, "guardar_configuracion", fallar_una_vez)

    entradas = iter([
        "10", "c", str(copia2["archivo_copia"]), str(destino_menu), "s",
        str(ruta_cfg_alt),  # guarda en ruta alternativa ofrecida inmediatamente
        "0",
    ])
    salidas: list[str] = []
    menu = gestor.MenuCustodia(
        input_fn=lambda _p: next(entradas),
        output_fn=salidas.append,
        config_inicial=conf_rec,
        ruta_config_inicial=ruta_cfg,
    )
    assert menu.ejecutar() == 0
    texto = "\n".join(salidas)
    assert "RESTAURACIÓN CONFIRMADA · CONFIGURACIÓN PENDIENTE" in texto
    assert "rechazada antes de activar" not in texto
    assert str(destino_menu.resolve()) in texto
    assert ruta_cfg_alt.is_file()
    with servicios.abrir_custodia(cfg_mod.cargar_configuracion(ruta_cfg_alt)) as s_menu_ok:
        assert s_menu_ok.reconocer(p["codigo_personal"]) == p["person_id"]



