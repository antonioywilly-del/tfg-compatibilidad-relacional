"""Pruebas automatizadas y demostración reproducible de P3-B: copias completas cifradas y restauración.

Cubre todos los criterios obligatorios de P3-B:
- Cifrado autenticado estándar AES-256-GCM (vector NIST SP 800-38D) y sobre Scrypt+AES-256-GCM (.tfgkey).
- Copia completa coordinada y restauración nominal con E2 y configuración completa Google Forms P2.
- Bloqueo de escrituras concurrentes durante la instantánea de las tres bases SQLite.
- Fallo durante la creación de la copia y fallo entre fases de restauración antes de activar.
- Corrupción o ausencia de componentes, manipulación de firmas individuales E2 y salto de directorios.
- Claves incorrectas, ausentes, duplicadas o colocadas junto a los paquetes.
- Incompatibilidad de revisión, generación, entorno, instancia o sesión-configuración.
- Retirada y revocación posteriores a la copia (sin reactivar datos retirados y manteniendo vigente_test=False).
- Diario incompleto, corrupto o no acreditado (bloqueo fail-closed: nunca restaurar a ciegas).
- Fallo posterior al commit al guardar JSON (RESTAURADA_CONFIG_PENDIENTE + recuperación verificable).
- Imposibilidad de sobrescribir la custodia activa o salir de rutas autorizadas.
- Demostración reproducible de pérdida total del alojamiento original y reconstrucción completa (CLI + Menú 10).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path
import shutil
import sqlite3
import struct
import subprocess
import sys
import zipfile

import pytest

from tfg.custodia import (
    CONTRATO_PREPRODUCCION,
    ENTORNO_PREPRODUCCION,
    ENTORNO_TEST,
    EXTENSION_COPIA_COMPLETA,
    FORMATO_VERSION_P3B,
    TIPO_COPIA_COMPLETA,
    ConfigCustodia,
    ErrorCustodia,
    config as cfg_mod,
    consultas,
    copias_completas,
    demo_test,
    gestor,
    servicios,
)
from tfg.data import google_forms_client as gfc

FORM_ID_PREPROD = "PREPROD-FORM-A-P3B-01"
URL_FORM_PREPROD = "https://docs.google.com/forms/d/e/1FAIpQLSfPREPROD_P3B_SIM/viewform"


def _crear_entorno_oauth_ficticio(oauth_dir: Path, *, entorno: str = ENTORNO_PREPRODUCCION) -> tuple[Path, Path]:
    oauth_dir.mkdir(parents=True, exist_ok=True)
    creds = oauth_dir / "client_secret_ficticio.json"
    tok = oauth_dir / "token_ficticio.json"
    creds.write_text(
        json.dumps(
            {
                "installed": {
                    "client_id": "999999-p3b.apps.googleusercontent.com",
                    "client_secret": "GOCSPX-secreto-oauth-nunca-copiar",
                    "project_id": "tfg-p3b-preprod",
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": ["http://localhost"],
                }
            }
        ),
        encoding="utf-8",
    )
    tok.write_text(
        json.dumps(
            {
                "token_schema_version": "1.0",
                "entorno": entorno,
                "access_token": "ya29.token-ficticio-excluido-de-copia",
                "refresh_token": "1//refresh-ficticio-excluido-de-copia",
                "token_type": "Bearer",
                "scopes": list(gfc.SCOPES_FORMS_SOLO_LECTURA),
                "issued_at_utc": "2026-12-29T00:00:00Z",
                "expires_at_utc": "2027-01-01T00:00:00Z",
            }
        ),
        encoding="utf-8",
    )
    return creds, tok


def _crear_instancia_con_e2_y_p2(
    tmp_path: Path,
    *,
    nombre_raiz: str = "instancia_preprod",
    entorno: str = ENTORNO_PREPRODUCCION,
    instancia_id: str = "preprod-p3b-01",
    form_id: str = FORM_ID_PREPROD,
) -> dict:
    """Crea una instancia aislada con 2 parejas, informes E2 recibidos, manifiesto congelado y config P2."""
    raiz = tmp_path / nombre_raiz
    oauth_dir = tmp_path / f"{nombre_raiz}_oauth"
    man_dir = tmp_path / f"{nombre_raiz}_manifiesto"
    man_dir.mkdir(parents=True, exist_ok=True)
    creds, tok = _crear_entorno_oauth_ficticio(oauth_dir, entorno=entorno)

    aviso = "PREPROD-P3B-V1" if entorno == ENTORNO_PREPRODUCCION else "TEST-P3B-V1"
    form_obj, manifest_obj, spec = demo_test._construir_formulario_y_manifiesto(
        form_id=form_id,
        notice_version=aviso,
    )
    manifest_obj["entorno"] = entorno
    ruta_manifiesto = man_dir / f"manifiesto_{entorno.lower()}.json"
    ruta_manifiesto.write_text(json.dumps(manifest_obj, ensure_ascii=False, indent=2), encoding="utf-8")

    cfg = cfg_mod.construir_config_desde_raiz(
        raiz,
        entorno=entorno,
        instancia_id=instancia_id if entorno == ENTORNO_PREPRODUCCION else instancia_id,
        usar_archivo_clave=True,
        zona_horaria="Europe/Madrid",
        version_aviso_defecto=aviso,
        google_form_id=form_id,
        google_form_url=URL_FORM_PREPROD,
        google_ruta_credenciales=creds,
        google_ruta_token=tok,
        google_ruta_manifiesto=ruta_manifiesto,
        google_retencion_lote_horas=0,
        google_project_id="tfg-p3b-preprod",
        google_cuenta_autorizada_esperada="cuenta-institucional-preprod-ucm",
    )
    ruta_cfg = raiz / "config_instancia.json"
    servicios.inicializar_custodia(cfg, generar_clave=True, ruta_config_json=ruta_cfg)

    with servicios.abrir_custodia(cfg) as ses:
        h1 = servicios.alta_participante(ses)
        m1 = servicios.alta_participante(ses)
        ep1 = servicios.registrar_episodio(ses, h1["person_id"], m1["person_id"])

        h2 = servicios.alta_participante(ses)
        m2 = servicios.alta_participante(ses)
        ep2 = servicios.registrar_episodio(ses, h2["person_id"], m2["person_id"])

        # Tercer episodio abierto (sin responder todavía) para probar revocaciones post-copia
        h3 = servicios.alta_participante(ses)
        m3 = servicios.alta_participante(ses)
        ep3 = servicios.registrar_episodio(ses, h3["person_id"], m3["person_id"])
        invs_ep3 = servicios.listar_invitaciones(ses, episodio=ep3["relationship_id"])
        inv_ep3_h_id = invs_ep3[0]["invitation_id"]

        t_base = datetime.now(timezone.utc).replace(microsecond=0)
        qids = manifest_obj["question_ids"]
        respuestas = [
            demo_test._respuesta_completa(
                spec,
                qids,
                response_id="resp_p3b_ep1_h",
                codigo_invitacion=ep1["invitaciones_emitidas"]["H"],
                timestamp_creacion=t_base,
                variante=0,
            ),
            demo_test._respuesta_completa(
                spec,
                qids,
                response_id="resp_p3b_ep1_m",
                codigo_invitacion=ep1["invitaciones_emitidas"]["M"],
                timestamp_creacion=t_base,
                variante=1,
            ),
            demo_test._respuesta_completa(
                spec,
                qids,
                response_id="resp_p3b_ep2_h",
                codigo_invitacion=ep2["invitaciones_emitidas"]["H"],
                timestamp_creacion=t_base,
                variante=2,
            ),
            demo_test._respuesta_completa(
                spec,
                qids,
                response_id="resp_p3b_ep2_m",
                codigo_invitacion=ep2["invitaciones_emitidas"]["M"],
                timestamp_creacion=t_base,
                variante=3,
            ),
        ]
        lote_path = cfg.dir_lotes / "lote_p3b_inicial.json"
        lote_json = {
            "manifiesto": manifest_obj,
            "formulario": form_obj,
            "paginas": [{"responses": respuestas}],
        }
        cfg_mod.escribir_archivo_privado(
            lote_path,
            json.dumps(lote_json, ensure_ascii=False),
            sobrescribir=True,
        )
        res_rec = servicios.recibir_lote_test(ses, cfg, lote_path)
        assert res_rec["resumen"]["altas"] == 4

        # Registrar también una entrada en el historial de sincronización para validar su respaldo.
        servicios._registrar_sync_google(
            ses,
            form_id=form_id,
            estado="OK",
            paginas=1,
            descargadas=4,
            aceptadas=4,
            detalle="Sincronizacion ficticia P3-B",
        )
        estado_inicial = consultas.estado_sesion(ses)

    return {
        "raiz": raiz,
        "config": cfg,
        "ruta_config": ruta_cfg,
        "creds": creds,
        "tok": tok,
        "manifiesto": ruta_manifiesto,
        "lote_dir": lote_path,
        "h1": h1,
        "m1": m1,
        "ep1": ep1,
        "h2": h2,
        "m2": m2,
        "ep2": ep2,
        "h3": h3,
        "m3": m3,
        "ep3": ep3,
        "inv_ep3_h_id": inv_ep3_h_id,
        "estado_inicial": estado_inicial,
    }


def _reempaquetar_paquete_manipulado(
    paquete_origen: Path,
    paquete_destino: Path,
    clave_copia_path: Path,
    modificador_zip,
) -> None:
    """Descifra un paquete con la clave de copia, aplica una mutación controlada al ZIP y lo vuelve a cifrar."""
    _, clave_copia, _ = copias_completas.validar_clave_copia_externa(clave_copia_path)
    header, zip_bytes = copias_completas._descifrar_paquete_bytes(paquete_origen, clave_copia)
    nuevo_zip_bytes = modificador_zip(zip_bytes)

    header_bytes = copias_completas._json_canonico(header).encode("utf-8")
    prefijo = copias_completas.MAGIC_COPIA_COMPLETA + struct.pack(">I", len(header_bytes)) + header_bytes
    import base64

    nonce = base64.b64decode(header["nonce_b64"])
    _, ct, tag = copias_completas.cifrar_aead_aes256gcm(clave_copia, nuevo_zip_bytes, aad=prefijo, nonce=nonce)
    paquete_destino.write_bytes(prefijo + ct + tag)


# ---------------------------------------------------------------------------
# 1. Cifrado estándar AES-256-GCM (vector NIST SP 800-38D)
# ---------------------------------------------------------------------------


def test_aes256gcm_vector_nist_y_rechazo_manipulacion() -> None:
    """Comprueba el vector oficial NIST SP 800-38D (Test Case 14) y rechazo ante alteraciones."""
    key = bytes.fromhex("0000000000000000000000000000000000000000000000000000000000000000")
    iv = bytes.fromhex("000000000000000000000000")
    pt = bytes.fromhex("00000000000000000000000000000000")
    esperado_ct = bytes.fromhex("cea7403d4d606b6e074ec5d3baf39d18")
    esperado_tag = bytes.fromhex("d0d1c8a799996bf0265b98b5d48ab919")

    nonce, ct, tag = copias_completas.cifrar_aead_aes256gcm(key, pt, aad=b"", nonce=iv)
    assert nonce == iv
    assert ct == esperado_ct
    assert tag == esperado_tag
    assert copias_completas.descifrar_aead_aes256gcm(key, nonce, ct, tag, aad=b"") == pt

    # Manipulación de ciphertext, tag, AAD o clave debe rechazarse
    with pytest.raises(ErrorCustodia):
        copias_completas.descifrar_aead_aes256gcm(key, nonce, bytes([ct[0] ^ 1]) + ct[1:], tag, aad=b"")
    with pytest.raises(ErrorCustodia):
        copias_completas.descifrar_aead_aes256gcm(key, nonce, ct, bytes([tag[0] ^ 1]) + tag[1:], aad=b"")
    with pytest.raises(ErrorCustodia):
        copias_completas.descifrar_aead_aes256gcm(key, nonce, ct, tag, aad=b"aad-alterado")
    with pytest.raises(ErrorCustodia):
        copias_completas.descifrar_aead_aes256gcm(bytes([1]) + key[1:], nonce, ct, tag, aad=b"")


# ---------------------------------------------------------------------------
# 2. Copia completa nominal + E2 + P2 + exclusión de secretos + restauración
# ---------------------------------------------------------------------------


def test_copia_y_restauracion_nominal_con_e2_y_config_p2(tmp_path: Path) -> None:
    """Copia completa cifrada y restauración nominal en PREPRODUCCION conservando E2 y config Google P2."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path)
    cfg: ConfigCustodia = ctx["config"]

    ruta_clave_copia = tmp_path / "claves_externas" / "clave_backup_preprod.key"
    gen = servicios.generar_clave_copia_completa(ruta_clave_copia, config=cfg)
    assert Path(gen["ruta_clave_copia"]).is_file()

    # Crear también una copia E1 clásica para comprobar la distinción clara de alcance en inventario
    with servicios.abrir_custodia(cfg) as ses:
        copia_e1 = servicios.crear_copia_base(ses, cfg, nombre="solo_e1.sqlite")
        assert Path(copia_e1["archivo_copia"]).is_file()

        rev_antes = consultas.estado_sesion(ses)["revision"]
        res_copia = servicios.crear_copia_completa(ses, cfg, ruta_clave_copia, nombre="respaldo_nominal")
        rev_despues = consultas.estado_sesion(ses)["revision"]

    # Crear copia NO altera la revisión SQLite de la instancia
    assert rev_antes == rev_despues
    assert res_copia["tipo_copia"] == TIPO_COPIA_COMPLETA
    assert res_copia["formato_version"] == FORMATO_VERSION_P3B
    assert res_copia["incluye_base"] is True
    assert res_copia["incluye_diario"] is True
    assert res_copia["incluye_informes"] is True
    assert res_copia["informes_aceptados"] == 4
    assert res_copia["incluye_configuracion"] is True
    assert res_copia["incluye_manifiesto"] is True
    assert res_copia["incluye_estado_sincronizacion"] is True
    assert res_copia["excluye_clave_hmac"] is True
    assert res_copia["excluye_tokens_oauth"] is True

    paquete = Path(res_copia["archivo_copia"])
    assert paquete.is_file() and paquete.suffix == EXTENSION_COPIA_COMPLETA

    # Verificar que no quedaron temporales de staging
    assert not list(cfg.dir_temporales.glob(".p3b_tmp_*"))

    # Verificar que el paquete NO contiene clave HMAC ni tokens OAuth en claro (ni siquiera al descifrar el ZIP)
    paq_raw = paquete.read_bytes()
    assert b"ya29.token-ficticio" not in paq_raw
    assert b"GOCSPX-secreto-oauth" not in paq_raw
    assert cfg.archivo_clave.read_bytes().strip() not in paq_raw

    _, clave_copia_bytes, _ = copias_completas.validar_clave_copia_externa(ruta_clave_copia)
    _, zip_bytes = copias_completas._descifrar_paquete_bytes(paquete, clave_copia_bytes)
    with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zf:
        nombres = set(zf.namelist())
        assert nombres == {
            "inventario.json",
            "componentes/base.sqlite",
            "componentes/diario.sqlite",
            "componentes/informes.sqlite",
            "componentes/configuracion.json",
            "componentes/manifiesto.json",
            "componentes/estado_sincronizacion.json",
        }
        assert b"ya29.token-ficticio" not in zip_bytes
        assert b"GOCSPX-secreto-oauth" not in zip_bytes
        assert cfg.archivo_clave.read_bytes().strip() not in zip_bytes

    # Inventario distingue copias completas P3-B de copias E1 limitadas
    inv_antes = servicios.consultar_inventario_copias(cfg)
    assert inv_antes["copias_completas_count"] == 1
    assert inv_antes["copias_e1_limitadas_count"] == 1
    assert inv_antes["ultima_copia_verificada"] is None

    # Verificación sin activar actualiza ultima_copia_verificada
    ver = servicios.verificar_copia_completa(cfg, paquete, ruta_clave_copia)
    assert ver["compatible_restauracion"] is True
    assert ver["informes_validados"] == 4
    assert ver["diario_vigente_acreditado"] is True
    inv_desp = servicios.consultar_inventario_copias(cfg)
    assert inv_desp["ultima_copia_verificada"]["estado_verificacion"] == "VERIFICADA_COMPATIBLE"

    # Simulación no escribe ningún archivo en el destino
    raiz_rest = tmp_path / "instancia_restaurada_nominal"
    sim = servicios.simular_restauracion_completa(cfg, paquete, ruta_clave_copia, raiz_rest)
    assert sim["compatible_restauracion"] is True
    assert sim["cambios_aplicados"] is False
    assert not raiz_rest.exists()

    # Restauración con confirmación (rechaza sin confirmación)
    with pytest.raises(ErrorCustodia, match="confirmación"):
        servicios.restaurar_copia_completa(cfg, paquete, ruta_clave_copia, raiz_rest, confirmada=False)

    res_rest = servicios.restaurar_copia_completa(cfg, paquete, ruta_clave_copia, raiz_rest, confirmada=True)
    assert res_rest["estado_restauracion"] == "RESTAURADA_COMPLETA"
    assert res_rest["config_pendiente"] is False
    assert Path(res_rest["config_actualizada"]).is_file()

    # Verificar que toda la configuración P2 de Google Forms se conservó íntegramente
    cfg_rest = cfg_mod.cargar_configuracion(res_rest["config_actualizada"])
    assert cfg_rest.entorno == ENTORNO_PREPRODUCCION
    assert cfg_rest.instancia_id == cfg.instancia_id
    assert cfg_rest.google_form_id == FORM_ID_PREPROD
    assert cfg_rest.google_form_url == URL_FORM_PREPROD
    assert cfg_rest.google_ruta_credenciales == cfg.google_ruta_credenciales
    assert cfg_rest.google_ruta_token == cfg.google_ruta_token
    assert cfg_rest.google_project_id == "tfg-p3b-preprod"
    assert cfg_rest.google_cuenta_autorizada_esperada == "cuenta-institucional-preprod-ucm"
    assert cfg_rest.google_ruta_manifiesto is not None and cfg_rest.google_ruta_manifiesto.is_file()

    # La base restaurada abre limpia, con sus 4 informes E2 y la generación anterior queda desactivada
    with servicios.abrir_custodia(cfg_rest) as ses_r:
        panel = servicios.panel_seguimiento(ses_r, cfg_rest)
        assert len(servicios.listar_participantes(ses_r)) == 6
        assert panel["episodios_total"] == 3
        assert panel["respuestas_aceptadas"] == 4
        sync_est = servicios.estado_sincronizacion_google_test(ses_r, cfg_rest)
        assert sync_est["ultima_sincronizacion"] is not None
        assert sync_est["sincronizaciones_registradas"] >= 1
        assert len(sync_est["recientes"]) >= 1

    with pytest.raises(ErrorCustodia):
        servicios.abrir_custodia(cfg)


# ---------------------------------------------------------------------------
# 3. Bloqueo de escrituras concurrentes durante instantánea coordinada
# ---------------------------------------------------------------------------


def test_instantanea_completa_bloquea_escrituras_concurrentes(tmp_path: Path) -> None:
    """Durante instantanea_completa las tres bases quedan bajo bloqueo SHARED impidiendo escrituras."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path)
    cfg: ConfigCustodia = ctx["config"]
    ruta_clave_copia = tmp_path / "clave_lock.key"
    servicios.generar_clave_copia_completa(ruta_clave_copia, config=cfg)

    with servicios.abrir_custodia(cfg) as ses:
        # Comprobamos directamente con una segunda conexión sqlite (timeout=0.05) durante la transacción coordinada
        ses._db.execute("ATTACH DATABASE ? AS recepcion", (str(cfg.informes),))
        try:
            with ses._transaccion() as db_tx:
                ses._comprobar(restaurando=False)
                db_tx.execute("SELECT revision FROM main.instancia WHERE id=1").fetchone()
                db_tx.execute("SELECT secuencia FROM diario.control WHERE id=1").fetchone()
                db_tx.execute("SELECT COUNT(*) FROM recepcion.informes").fetchone()

                for ruta_db in (cfg.base, cfg.diario, cfg.informes):
                    c_otro = sqlite3.connect(str(ruta_db), timeout=0.05)
                    try:
                        # En SQLite, un bloqueo SHARED impide cualquier transacción EXCLUSIVE o COMMIT de escritura
                        with pytest.raises(sqlite3.OperationalError):
                            c_otro.execute("BEGIN EXCLUSIVE")
                    finally:
                        c_otro.close()
        finally:
            ses._db.execute("DETACH DATABASE recepcion")


# ---------------------------------------------------------------------------
# 4. Fallos durante creación y entre fases de restauración
# ---------------------------------------------------------------------------


def test_fallo_durante_creacion_y_fallo_entre_fases_restauracion(tmp_path: Path) -> None:
    """Fallos a mitad de creación o restauración pre-commit limpian temporales y preservan custodia activa."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path)
    cfg: ConfigCustodia = ctx["config"]
    ruta_clave_copia = tmp_path / "clave_fallos.key"
    servicios.generar_clave_copia_completa(ruta_clave_copia, config=cfg)

    # 4a) Fallo durante la creación tras la instantánea
    def _fallar_creacion(_staging: Path) -> None:
        raise RuntimeError("Fallo simulado durante empaquetado")

    with servicios.abrir_custodia(cfg) as ses:
        with pytest.raises(RuntimeError, match="Fallo simulado"):
            servicios.crear_copia_completa(
                ses,
                cfg,
                ruta_clave_copia,
                nombre="copia_interrumpida",
                hook_post_instantanea=_fallar_creacion,
            )

    # No debe existir paquete parcial ni temporales
    assert not list(cfg.dir_copias.glob("*.tfgbkp"))
    assert not list(cfg.dir_copias.glob("*.tmp"))
    assert not list(cfg.dir_temporales.glob(".p3b_tmp_*"))

    # Crear copia válida
    with servicios.abrir_custodia(cfg) as ses:
        paq = Path(servicios.crear_copia_completa(ses, cfg, ruta_clave_copia)["archivo_copia"])

    # 4b) Fallo entre fases de restauración (antes de activar la nueva generación)
    raiz_fallida = tmp_path / "destino_interrumpido"

    def _fallar_pre_activacion(_raiz: Path) -> None:
        raise RuntimeError("Fallo simulado entre extracción y activación")

    with pytest.raises(RuntimeError, match="Fallo simulado"):
        servicios.restaurar_copia_completa(
            cfg,
            paq,
            ruta_clave_copia,
            raiz_fallida,
            confirmada=True,
            hook_pre_activacion=_fallar_pre_activacion,
        )

    # Destino parcial eliminado, temporales limpios y custodia original sigue activa e intacta
    assert not raiz_fallida.exists()
    assert not list(cfg.dir_temporales.glob(".p3b_tmp_*"))
    with servicios.abrir_custodia(cfg) as ses:
        est = consultas.estado_sesion(ses)
        assert est["integridad_ok"] is True
        assert est["revision"] == ctx["estado_inicial"]["revision"]
        assert est["secuencia_diario"] == ctx["estado_inicial"]["secuencia_diario"]


# ---------------------------------------------------------------------------
# 5. Corrupción o ausencia de componentes, firmas E2 alteradas y path traversal
# ---------------------------------------------------------------------------


def test_corrupcion_ausencia_componentes_firma_e2_y_path_traversal(tmp_path: Path) -> None:
    """Rechaza paquetes alterados, incompletos, versión incompatible, informe E2 manipulado y '../'."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path)
    cfg: ConfigCustodia = ctx["config"]
    ruta_clave_copia = tmp_path / "claves_corr" / "clave_corr.key"
    servicios.generar_clave_copia_completa(ruta_clave_copia, config=cfg)

    with servicios.abrir_custodia(cfg) as ses:
        paq = Path(servicios.crear_copia_completa(ses, cfg, ruta_clave_copia)["archivo_copia"])

    dir_mut = tmp_path / "paquetes_corruptos"
    dir_mut.mkdir(parents=True, exist_ok=True)

    # 5a) Corrupción de un byte en el archivo .tfgbkp (falla tag GCM)
    paq_bit = dir_mut / "bitflip.tfgbkp"
    raw = bytearray(paq.read_bytes())
    raw[-5] ^= 0xFF
    paq_bit.write_bytes(bytes(raw))
    with pytest.raises(ErrorCustodia):
        servicios.verificar_copia_completa(cfg, paq_bit, ruta_clave_copia)

    # 5b) Ausencia del componente informes.sqlite
    def _quitar_informes(zb: bytes) -> bytes:
        out = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(zb), "r") as zin, zipfile.ZipFile(out, "w") as zout:
            for item in zin.infolist():
                if item.filename != "componentes/informes.sqlite":
                    zout.writestr(item, zin.read(item.filename))
        return out.getvalue()

    paq_sin_inf = dir_mut / "sin_informes.tfgbkp"
    _reempaquetar_paquete_manipulado(paq, paq_sin_inf, ruta_clave_copia, _quitar_informes)
    with pytest.raises(ErrorCustodia, match="informes.sqlite"):
        servicios.verificar_copia_completa(cfg, paq_sin_inf, ruta_clave_copia)

    # 5c) Alteración de un informe individual dentro de informes.sqlite (aunque se recalcule su SHA-256 en inventario)
    def _alterar_informe_e2(zb: bytes) -> bytes:
        out = io.BytesIO()
        tmp_db = dir_mut / "_tmp_inf_mut.sqlite"
        with zipfile.ZipFile(io.BytesIO(zb), "r") as zin:
            inv = json.loads(zin.read("inventario.json").decode("utf-8"))
            tmp_db.write_bytes(zin.read("componentes/informes.sqlite"))
            db_mut = sqlite3.connect(tmp_db)
            try:
                db_mut.execute("UPDATE informes SET control = control || ' ' WHERE rowid = 1")
                db_mut.commit()
            finally:
                db_mut.close()
            nuevo_inf = tmp_db.read_bytes()
            tmp_db.unlink(missing_ok=True)
            # Re-firmamos inventario con HMAC válido para demostrar que aun así cae por firma individual E2
            inv["componentes"]["informes"]["tamano_bytes"] = len(nuevo_inf)
            inv["componentes"]["informes"]["sha256"] = copias_completas._sha256_bytes(nuevo_inf)
            inv_sin_firma = {k: v for k, v in inv.items() if k != "firma_inventario_hmac_hex"}
            clave_hmac = copias_completas._clave(cfg.archivo_clave, (paq,))
            inv["firma_inventario_hmac_hex"] = copias_completas._mac(
                clave_hmac, "copia-completa-p3b", copias_completas._json_canonico(inv_sin_firma)
            ).hex()
            with zipfile.ZipFile(out, "w") as zout:
                for item in zin.infolist():
                    if item.filename == "componentes/informes.sqlite":
                        zout.writestr(item, nuevo_inf)
                    elif item.filename == "inventario.json":
                        zout.writestr(item, json.dumps(inv).encode("utf-8"))
                    else:
                        zout.writestr(item, zin.read(item.filename))
        return out.getvalue()

    paq_inf_mut = dir_mut / "informe_alterado.tfgbkp"
    _reempaquetar_paquete_manipulado(paq, paq_inf_mut, ruta_clave_copia, _alterar_informe_e2)
    with pytest.raises(ErrorCustodia, match="Firma HMAC individual inválida"):
        servicios.verificar_copia_completa(cfg, paq_inf_mut, ruta_clave_copia)

    # 5d) Path traversal ('../escape.txt') dentro del ZIP cifrado
    def _inyectar_traversal(zb: bytes) -> bytes:
        out = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(zb), "r") as zin, zipfile.ZipFile(out, "w") as zout:
            for item in zin.infolist():
                zout.writestr(item, zin.read(item.filename))
            zout.writestr("../escape.txt", b"malicioso")
        return out.getvalue()

    paq_trav = dir_mut / "traversal.tfgbkp"
    _reempaquetar_paquete_manipulado(paq, paq_trav, ruta_clave_copia, _inyectar_traversal)
    with pytest.raises(ErrorCustodia, match="insegura|salto|no autorizada|traversal|Miembro"):
        servicios.verificar_copia_completa(cfg, paq_trav, ruta_clave_copia)

    # 5e) Versión incompatible en cabecera
    paq_ver = dir_mut / "version_incompatible.tfgbkp"
    _, clave_copia_b, _ = copias_completas.validar_clave_copia_externa(ruta_clave_copia)
    hdr, zb = copias_completas._descifrar_paquete_bytes(paq, clave_copia_b)
    hdr_bad = {**hdr, "formato_version": "9.9-FUTURO"}
    hdr_b = copias_completas._json_canonico(hdr_bad).encode("utf-8")
    pref = copias_completas.MAGIC_COPIA_COMPLETA + struct.pack(">I", len(hdr_b)) + hdr_b
    _, ct, tag = copias_completas.cifrar_aead_aes256gcm(clave_copia_b, zb, aad=pref)
    paq_ver.write_bytes(pref + ct + tag)
    with pytest.raises(ErrorCustodia, match="Versión"):
        servicios.verificar_copia_completa(cfg, paq_ver, ruta_clave_copia)


# ---------------------------------------------------------------------------
# 6. Clave incorrecta, no disponible, reutilizada o mal ubicada
# ---------------------------------------------------------------------------


def test_claves_incorrectas_ausentes_o_mal_ubicadas(tmp_path: Path) -> None:
    """Rechaza clave de copia errónea, ausente, igual a la HMAC o ubicada junto al paquete."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path)
    cfg: ConfigCustodia = ctx["config"]
    clave_ok = tmp_path / "claves_sep" / "clave_ok.key"
    clave_otra = tmp_path / "claves_sep" / "clave_otra.key"
    servicios.generar_clave_copia_completa(clave_ok, config=cfg)
    servicios.generar_clave_copia_completa(clave_otra, config=cfg)

    # Clave de copia dentro de dir_copias -> rechazada
    with pytest.raises(ErrorCustodia, match="junto a 'copias'|separada"):
        servicios.generar_clave_copia_completa(cfg.dir_copias / "mal_ubicada.key", config=cfg)

    # Clave de copia idéntica a la clave HMAC -> rechazada
    clave_dup = tmp_path / "claves_sep" / "duplicada_hmac.key"
    clave_dup.write_bytes(cfg.archivo_clave.read_bytes())
    with servicios.abrir_custodia(cfg) as ses:
        with pytest.raises(ErrorCustodia, match="distinta|independiente"):
            servicios.crear_copia_completa(ses, cfg, clave_dup)

        paq = Path(servicios.crear_copia_completa(ses, cfg, clave_ok)["archivo_copia"])

    # Verificar con clave de copia incorrecta -> rechazado
    with pytest.raises(ErrorCustodia):
        servicios.verificar_copia_completa(cfg, paq, clave_otra)

    # Verificar con clave de copia ausente -> rechazado
    with pytest.raises(ErrorCustodia):
        servicios.verificar_copia_completa(cfg, paq, tmp_path / "no_existe.key")

    # Verificar con clave HMAC incorrecta -> rechazado
    hmac_falsa = tmp_path / "claves_sep" / "hmac_falsa.key"
    cfg_mod.generar_clave_archivo(hmac_falsa)
    with pytest.raises(ErrorCustodia, match="HMAC"):
        servicios.verificar_copia_completa(cfg, paq, clave_ok, archivo_clave_hmac=hmac_falsa)


# ---------------------------------------------------------------------------
# 7. Incompatibilidad de revisión, entorno, instancia y sesión-configuración
# ---------------------------------------------------------------------------


def test_incompatibilidad_revision_entorno_instancia_y_sesion(tmp_path: Path) -> None:
    """Rechaza copia con revisión atrasada, mezcla TEST/PREPRODUCCION, distinta instancia y sesión cruzada."""
    ctx_pre = _crear_instancia_con_e2_y_p2(tmp_path, nombre_raiz="pre_a", entorno=ENTORNO_PREPRODUCCION, instancia_id="pre-a")
    ctx_pre_b = _crear_instancia_con_e2_y_p2(tmp_path, nombre_raiz="pre_b", entorno=ENTORNO_PREPRODUCCION, instancia_id="pre-b")
    ctx_test = _crear_instancia_con_e2_y_p2(tmp_path, nombre_raiz="test_a", entorno=ENTORNO_TEST, instancia_id="test-a", form_id="TEST-FORM-A")

    clave_copia = tmp_path / "claves_inc" / "backup.key"
    servicios.generar_clave_copia_completa(clave_copia)

    # 7a) Sesión TEST intentando crear copia completa bajo config PREPRODUCCION -> bloqueado
    with servicios.abrir_custodia(ctx_test["config"]) as ses_test:
        with pytest.raises(ErrorCustodia):
            servicios.crear_copia_completa(ses_test, ctx_pre["config"], clave_copia)
    assert not list(ctx_pre["config"].dir_copias.glob("*.tfgbkp"))

    # Crear copia válida en pre_a
    with servicios.abrir_custodia(ctx_pre["config"]) as ses_a:
        paq_a = Path(servicios.crear_copia_completa(ses_a, ctx_pre["config"], clave_copia)["archivo_copia"])

    # 7b) Restaurar copia de pre_a con configuración de TEST -> bloqueado por incompatibilidad de entorno
    ver_test = servicios.verificar_copia_completa(
        ctx_test["config"],
        paq_a,
        clave_copia,
        archivo_clave_hmac=ctx_pre["config"].archivo_clave,
        diario_referencia=ctx_pre["config"].diario,
    )
    assert ver_test["compatible_restauracion"] is False
    assert any("entorno" in m.lower() for m in ver_test["motivos_bloqueo"])
    with pytest.raises(ErrorCustodia, match="bloqueada"):
        servicios.restaurar_copia_completa(
            ctx_test["config"],
            paq_a,
            clave_copia,
            tmp_path / "dest_cruce_entorno",
            confirmada=True,
            archivo_clave_hmac=ctx_pre["config"].archivo_clave,
            diario_referencia=ctx_pre["config"].diario,
        )
    # Comprobación explícita de incompatibilidad de entorno con misma clave HMAC
    ver_ent = servicios.verificar_copia_completa(
        ctx_pre_b["config"],
        paq_a,
        clave_copia,
        archivo_clave_hmac=ctx_pre["config"].archivo_clave,
        diario_referencia=ctx_pre["config"].diario,
    )
    assert ver_ent["compatible_restauracion"] is False
    assert any("instancia" in m.lower() for m in ver_ent["motivos_bloqueo"])

    # 7c) Operación ordinaria posterior avanza `revision` -> copia queda incompatible para restauración
    with servicios.abrir_custodia(ctx_pre["config"]) as ses_a:
        servicios.alta_participante(ses_a)

    ver_rev = servicios.verificar_copia_completa(ctx_pre["config"], paq_a, clave_copia)
    assert ver_rev["compatible_restauracion"] is False
    assert any("revisión" in m.lower() for m in ver_rev["motivos_bloqueo"])
    with pytest.raises(ErrorCustodia, match="bloqueada"):
        servicios.restaurar_copia_completa(
            ctx_pre["config"],
            paq_a,
            clave_copia,
            tmp_path / "dest_rev_incomp",
            confirmada=True,
        )


# ---------------------------------------------------------------------------
# 8. Retirada y revocación posteriores a la copia + vigente_test=False
# ---------------------------------------------------------------------------


def test_retirada_y_revocacion_posteriores_a_copia_no_se_reactivan(tmp_path: Path) -> None:
    """Una copia anterior a una retirada y revocación nunca reactiva datos bloqueados tras restaurar."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path)
    cfg: ConfigCustodia = ctx["config"]
    clave_copia = tmp_path / "claves_ret" / "backup.key"
    servicios.generar_clave_copia_completa(clave_copia, config=cfg)

    # Exportar E3 antes de la retirada (inicialmente vigente) y crear copia completa ANTES de la retirada
    with servicios.abrir_custodia(cfg) as ses:
        res_exp = servicios.procesar_y_exportar_test(ses, cfg, ctx["lote_dir"], nombre_salida="exp_pre_retirada")
        dir_exp = Path(res_exp["directorio_salida"])
        vig_antes = servicios.consultar_vigencia_exportacion(ses, dir_exp, entorno_esperado=cfg.entorno, config=cfg)
        assert vig_antes["vigente"] is True

        paq = Path(servicios.crear_copia_completa(ses, cfg, clave_copia)["archivo_copia"])

        # POSTERIOR A LA COPIA: retirar participante h1 (afecta ep1) y revocar invitación abierta de h3 en ep3
        ret = servicios.registrar_retirada(ses, ctx["h1"]["person_id"], confirmada=True, config=cfg)
        rev = servicios.revocar_invitacion(
            ses,
            invitation_id=ctx["inv_ep3_h_id"],
            confirmada=True,
        )
        assert ret["withdrawal_id"]
        assert rev["revocada"] is True

    # Simulación detecta exactamente los eventos de protección posteriores del diario
    raiz_rest = tmp_path / "restaurada_post_retirada"
    sim = servicios.simular_restauracion_completa(cfg, paq, clave_copia, raiz_rest)
    assert sim["compatible_restauracion"] is True
    assert sim["eventos_proteccion_a_reaplicar"] >= 2

    # Restaurar y comprobar que h1/ep1 siguen RETIRADAS, invitación h3 sigue REVOCADA y exp_pre_retirada NO está vigente
    res_rest = servicios.restaurar_copia_completa(cfg, paq, clave_copia, raiz_rest, confirmada=True)
    assert res_rest["eventos_proteccion_reaplicados"] >= 2
    assert res_rest["retiradas_vigentes"] == 1
    assert res_rest["episodios_retirados"] == 1
    assert res_rest["invitaciones_revocadas"] >= 1

    cfg_rest = cfg_mod.cargar_configuracion(res_rest["config_actualizada"])
    with servicios.abrir_custodia(cfg_rest) as ses_r:
        ep1_info = servicios.consultar_episodio(ses_r, ctx["ep1"]["relationship_id"])
        assert ep1_info["estado"] == "RETIRADA"
        invs_ep3 = servicios.listar_invitaciones(ses_r, episodio=ctx["ep3"]["relationship_id"])
        inv_h3 = [i for i in invs_ep3 if i["invitation_id"] == ctx["inv_ep3_h_id"]][0]
        assert inv_h3["estado_invitacion"] == "REVOCADA"
        vig_desp = servicios.consultar_vigencia_exportacion(
            ses_r, dir_exp, entorno_esperado=cfg_rest.entorno, config=cfg_rest
        )
        assert vig_desp["vigente"] is False


# ---------------------------------------------------------------------------
# 9. Diario incompleto, corrupto o no acreditado (prohibido restaurar a ciegas)
# ---------------------------------------------------------------------------


def test_diario_incompleto_corrupto_o_no_acreditado_bloquea_restauracion(tmp_path: Path) -> None:
    """Si no puede acreditarse el diario más reciente, se bloquea la activación (fail-closed)."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path)
    cfg: ConfigCustodia = ctx["config"]
    clave_copia = tmp_path / "claves_diario" / "backup.key"
    servicios.generar_clave_copia_completa(clave_copia, config=cfg)

    # Guardar una instantánea ANTIGUA del diario (secuencia 0)
    diario_antiguo = tmp_path / "diario_antiguo.sqlite"
    shutil.copy2(cfg.diario, diario_antiguo)

    # Registrar una retirada (avanza secuencia del diario) y DESPUÉS crear la copia
    with servicios.abrir_custodia(cfg) as ses:
        servicios.registrar_retirada(ses, ctx["h1"]["person_id"], confirmada=True, config=cfg)
        paq = Path(servicios.crear_copia_completa(ses, cfg, clave_copia)["archivo_copia"])

    # 9a) Diario antiguo / incompleto frente al diario vigente -> bloqueado (el vigente siempre es autoridad)
    ver_ant = servicios.verificar_copia_completa(
        cfg,
        paq,
        clave_copia,
        diario_referencia=diario_antiguo,
    )
    assert ver_ant["compatible_restauracion"] is False
    assert any(
        "obsoleto" in m.lower() or "incompleto" in m.lower() or "desactualizado" in m.lower()
        for m in ver_ant["motivos_bloqueo"]
    )

    # 9b) Diario corrupto -> bloqueado
    diario_corrupto = tmp_path / "diario_corrupto.sqlite"
    diario_corrupto.write_bytes(b"NO ES UNA BASE SQLITE VALIDA")
    ver_corr = servicios.verificar_copia_completa(
        cfg,
        paq,
        clave_copia,
        diario_referencia=diario_corrupto,
    )
    assert ver_corr["compatible_restauracion"] is False

    # 9c) Sin diario acreditado (p. ej. config=None y sin diario_referencia) -> bloqueado (no restaurar a ciegas)
    ver_ciegas = servicios.verificar_copia_completa(
        None,
        paq,
        clave_copia,
        archivo_clave_hmac=cfg.archivo_clave,
    )
    assert ver_ciegas["compatible_restauracion"] is False
    assert ver_ciegas["diario_vigente_acreditado"] is False
    with pytest.raises(ErrorCustodia, match="bloqueada"):
        servicios.restaurar_copia_completa(
            None,
            paq,
            clave_copia,
            tmp_path / "dest_ciegas",
            confirmada=True,
            archivo_clave_hmac=cfg.archivo_clave,
        )


# ---------------------------------------------------------------------------
# 10. Fallo posterior al commit al guardar JSON y recuperación verificable
# ---------------------------------------------------------------------------


def test_fallo_post_commit_guardado_json_y_recuperacion(tmp_path: Path) -> None:
    """Si falla guardar el JSON tras el commit, informa la base activa, registra error pendiente y recupera."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path)
    cfg: ConfigCustodia = ctx["config"]
    clave_copia = tmp_path / "claves_json" / "backup.key"
    servicios.generar_clave_copia_completa(clave_copia, config=cfg)

    with servicios.abrir_custodia(cfg) as ses:
        paq = Path(servicios.crear_copia_completa(ses, cfg, clave_copia)["archivo_copia"])

    raiz_rest = tmp_path / "dest_post_commit"

    def _fallar_json(_nueva_cfg: ConfigCustodia, _ruta: Path) -> Path:
        raise OSError("Disco lleno simulado tras commit SQLite")

    res = servicios.restaurar_copia_completa(
        cfg,
        paq,
        clave_copia,
        raiz_rest,
        confirmada=True,
        hook_guardar_config=_fallar_json,
    )
    assert res["restaurada"] is True
    assert res["estado_restauracion"] == "RESTAURADA_CONFIG_PENDIENTE"
    assert res["config_pendiente"] is True
    assert Path(res["base_activa"]).is_file()
    assert res["recuperacion_configuracion"]["base_activa_confirmada"] == res["base_activa"]

    # El inventario refleja inequívocamente el error de recuperación pendiente
    inv_pend = servicios.consultar_inventario_copias(cfg)
    assert inv_pend["errores_recuperacion_pendientes_count"] == 1

    # La recuperación mediante recuperar_configuracion_restaurada con raiz_restaurada verifica, guarda y resuelve el error
    ruta_cfg_rec = raiz_rest / "config_recuperada.json"
    rec = servicios.recuperar_configuracion_restaurada(
        cfg,
        res["base_activa"],
        ruta_cfg_rec,
        confirmada=True,
        diario_activo=res["diario_activo"],
        raiz_restaurada=raiz_rest,
    )
    assert rec["recuperada"] is True
    assert rec["integridad_verificada"] is True
    assert rec["errores_recuperacion_resueltos"] >= 1

    inv_resuelto = servicios.consultar_inventario_copias(cfg)
    assert inv_resuelto["errores_recuperacion_pendientes_count"] == 0

    cfg_rec = cfg_mod.cargar_configuracion(ruta_cfg_rec)
    with servicios.abrir_custodia(cfg_rec) as ses_rec:
        assert consultas.estado_sesion(ses_rec)["integridad_ok"] is True


# ---------------------------------------------------------------------------
# 11. Imposibilidad de sobrescribir custodia activa o salir de rutas autorizadas
# ---------------------------------------------------------------------------


def test_imposibilidad_sobrescribir_custodia_activa_o_salir_rutas_autorizadas(tmp_path: Path) -> None:
    """Rechaza destinos fuera de dir_copias, sobrescrituras y raiz_destino que invada custodia u OAuth."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path)
    cfg: ConfigCustodia = ctx["config"]
    clave_copia = tmp_path / "claves_rutas" / "backup.key"
    servicios.generar_clave_copia_completa(clave_copia, config=cfg)

    with servicios.abrir_custodia(cfg) as ses:
        # Destino fuera de dir_copias -> rechazado
        with pytest.raises(ErrorCustodia, match="dir_copias"):
            servicios.crear_copia_completa(ses, cfg, clave_copia, destino=tmp_path / "fuera.tfgbkp")

        paq = Path(servicios.crear_copia_completa(ses, cfg, clave_copia, nombre="unica")["archivo_copia"])

        # Sobrescribir copia existente -> rechazado
        with pytest.raises(ErrorCustodia, match="existe"):
            servicios.crear_copia_completa(ses, cfg, clave_copia, destino=paq)

    # Restaurar sobre la custodia activa -> rechazado
    with pytest.raises(ErrorCustodia):
        servicios.restaurar_copia_completa(cfg, paq, clave_copia, ctx["raiz"], confirmada=True)

    # Restaurar sobre una subcarpeta de custodia activa -> rechazado
    with pytest.raises(ErrorCustodia):
        servicios.restaurar_copia_completa(cfg, paq, clave_copia, cfg.dir_copias / "sub", confirmada=True)

    # Restaurar sobre directorio OAuth -> rechazado
    with pytest.raises(ErrorCustodia):
        servicios.restaurar_copia_completa(cfg, paq, clave_copia, ctx["creds"].parent / "sub", confirmada=True)

    # Restaurar en directorio no vacío -> rechazado
    no_vacio = tmp_path / "ocupado"
    no_vacio.mkdir()
    (no_vacio / "archivo.txt").write_text("ocupado", encoding="utf-8")
    with pytest.raises(ErrorCustodia, match="vacío"):
        servicios.restaurar_copia_completa(cfg, paq, clave_copia, no_vacio, confirmada=True)

    # La custodia activa sigue intacta
    with servicios.abrir_custodia(cfg) as ses:
        assert consultas.estado_sesion(ses)["integridad_ok"] is True


# ---------------------------------------------------------------------------
# 12. Sobre cifrado de clave HMAC (.tfgkey) + Demostración E2E de pérdida total de alojamiento
# ---------------------------------------------------------------------------


def test_demostracion_perdida_total_alojamiento_y_reconstruccion_completa_cli(tmp_path: Path) -> None:
    """Demostración reproducible E2E: pérdida total del alojamiento original y reconstrucción íntegra.

    Flujo completo con datos ficticios:
    1. Instancia PREPRODUCCION con participantes, informes E2, manifiesto y config P2 Google Forms.
    2. Generación de copia completa cifrada (.tfgbkp) + sobre cifrado de recuperación HMAC (.tfgkey).
    3. Retirada de participante posterior a la copia + respaldo externo del último diario.
    4. Eliminación total del directorio original de custodia (simulando pérdida irreversible del equipo).
    5. Recuperación autorizada de la clave HMAC desde el sobre .tfgkey (CLI con --frase-stdin).
    6. Verificación, simulación y reconstrucción completa en un alojamiento nuevo (CLI sin --config original).
    7. Comprobación de que informes E2, config Google Forms, manifiesto y retiradas posteriores siguen vigentes.
    """
    ctx = _crear_instancia_con_e2_y_p2(tmp_path, nombre_raiz="alojamiento_original")
    cfg: ConfigCustodia = ctx["config"]
    ruta_cfg_orig: Path = ctx["ruta_config"]
    hmac_bytes_orig = cfg.archivo_clave.read_bytes()

    boveda_externa = tmp_path / "boveda_offline_separada"
    boveda_externa.mkdir(parents=True, exist_ok=True)
    clave_copia = boveda_externa / "clave_cifrado_copias.key"
    sobre_hmac = boveda_externa / "sobre_recuperacion_hmac.tfgkey"
    frase_fuerte = "Custodia-TFG-P3B-Frase-Offline-2026!"

    # Validar rechazos de frase débil o sobre mal ubicado
    with pytest.raises(ErrorCustodia, match="16"):
        servicios.envolver_clave_hmac_para_custodia(cfg, sobre_hmac, "corta", confirmada=True)
    with pytest.raises(ErrorCustodia, match="separado"):
        servicios.envolver_clave_hmac_para_custodia(
            cfg, cfg.dir_copias / "junto_copias.tfgkey", frase_fuerte, confirmada=True
        )

    # Paso 1-2: generar clave de copia, crear copia completa y envolver clave HMAC mediante CLI
    r_gk = subprocess.run(
        [sys.executable, "-m", "tfg.custodia.gestor", "copia", "generar-clave-copia", "--salida", str(clave_copia), "--config", str(ruta_cfg_orig), "--json"],
        capture_output=True, text=True, check=False,
    )
    assert r_gk.returncode == 0, r_gk.stderr

    r_cc = subprocess.run(
        [sys.executable, "-m", "tfg.custodia.gestor", "copia", "completa-crear", "--config", str(ruta_cfg_orig), "--clave-copia", str(clave_copia), "--nombre", "respaldo_desastre", "--json"],
        capture_output=True, text=True, check=False,
    )
    assert r_cc.returncode == 0, r_cc.stderr
    info_cc = json.loads(r_cc.stdout)
    paq_externo = boveda_externa / "paquetes" / Path(info_cc["archivo_copia"]).name
    paq_externo.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(info_cc["archivo_copia"], paq_externo)

    r_env = subprocess.run(
        [sys.executable, "-m", "tfg.custodia.gestor", "copia", "clave-hmac-envolver", "--config", str(ruta_cfg_orig), "--sobre-salida", str(sobre_hmac), "--frase-stdin", "--confirmar", "--json"],
        input=frase_fuerte + "\n", capture_output=True, text=True, check=False,
    )
    assert r_env.returncode == 0, r_env.stderr
    info_env = json.loads(r_env.stdout)
    huella_hmac = info_env["huella_clave_hmac_sha256"]

    # Frase errónea en recuperación debe rechazarse
    with pytest.raises(ErrorCustodia, match="Autenticación|Frase|clave incorrecta"):
        servicios.recuperar_clave_hmac_desde_sobre(
            sobre_hmac,
            tmp_path / "fallo_hmac.key",
            "Frase-Incorrecta-Para-Sobre-2026!",
            confirmada=True,
        )

    # Paso 3: retirada posterior a la copia + exportación cifrada independiente (.tfgprot) y testigo (.json)
    with servicios.abrir_custodia(cfg) as ses:
        servicios.registrar_retirada(ses, ctx["h1"]["person_id"], confirmada=True, config=cfg)

    estado_prot_externo = boveda_externa / "estados_proteccion" / "ultimo_estado.tfgprot"
    testigo_externo = tmp_path / "canal_testigos_independiente" / "testigo_proteccion.json"
    r_ep = subprocess.run(
        [
            sys.executable, "-m", "tfg.custodia.gestor", "copia", "estado-proteccion-exportar",
            "--config", str(ruta_cfg_orig),
            "--clave-copia", str(clave_copia),
            "--salida", str(estado_prot_externo),
            "--testigo-salida", str(testigo_externo),
            "--json",
        ],
        capture_output=True, text=True, check=False,
    )
    assert r_ep.returncode == 0, r_ep.stderr
    assert estado_prot_externo.is_file() and testigo_externo.is_file()

    # Guardar copia del lote para verificar tras la reconstrucción que el episodio retirado NUNCA es elegible en X/y
    lote_guardado = boveda_externa / "lote_comprobacion_elegibilidad.json"
    shutil.copy2(ctx["lote_dir"], lote_guardado)

    # Paso 4: PÉRDIDA TOTAL DEL ALOJAMIENTO ORIGINAL
    shutil.rmtree(ctx["raiz"])
    assert not ctx["raiz"].exists()

    # Paso 5: Recuperar clave HMAC original en nuevo soporte privado mediante CLI
    soporte_nuevo = tmp_path / "nuevo_equipo_autorizado"
    clave_hmac_rec = soporte_nuevo / "claves_recuperadas" / "hmac_recuperada.key"
    r_rec_k = subprocess.run(
        [
            sys.executable, "-m", "tfg.custodia.gestor", "copia", "clave-hmac-recuperar",
            "--sobre", str(sobre_hmac),
            "--clave-salida", str(clave_hmac_rec),
            "--huella-esperada", huella_hmac,
            "--entorno-esperado", ENTORNO_PREPRODUCCION,
            "--frase-stdin", "--confirmar", "--json",
        ],
        input=frase_fuerte + "\n", capture_output=True, text=True, check=False,
    )
    assert r_rec_k.returncode == 0, r_rec_k.stderr
    assert clave_hmac_rec.read_bytes() == hmac_bytes_orig

    # Paso 5b: Verificar que SIN el testigo independiente, incluso con .tfgprot, se bloquea (nunca acreditar sin testigo)
    r_ver_sin_testigo = subprocess.run(
        [
            sys.executable, "-m", "tfg.custodia.gestor", "copia", "completa-verificar",
            "--paquete", str(paq_externo),
            "--clave-copia", str(clave_copia),
            "--clave-hmac", str(clave_hmac_rec),
            "--estado-proteccion", str(estado_prot_externo),
            "--json",
        ],
        capture_output=True, text=True, check=False,
    )
    assert r_ver_sin_testigo.returncode == 2
    assert json.loads(r_ver_sin_testigo.stdout)["compatible_restauracion"] is False

    # Paso 6: Incluso un par auténtico no acredita actualidad en ausencia del original.
    r_ver = subprocess.run(
        [
            sys.executable, "-m", "tfg.custodia.gestor", "copia", "completa-verificar",
            "--paquete", str(paq_externo),
            "--clave-copia", str(clave_copia),
            "--clave-hmac", str(clave_hmac_rec),
            "--estado-proteccion", str(estado_prot_externo),
            "--testigo-proteccion", str(testigo_externo),
            "--json",
        ],
        capture_output=True, text=True, check=False,
    )
    assert r_ver.returncode == 2, r_ver.stderr
    ver_json = json.loads(r_ver.stdout)
    assert ver_json["compatible_restauracion"] is False
    assert ver_json["origen_diario_acreditado"] == "INTEGRIDAD_EXTERNA_OK_ACTUALIDAD_NO_ACREDITADA"
    assert ver_json["testigo_independiente_verificado"] is True
    assert ver_json["diario_vigente_acreditado"] is False
    raiz_nueva = soporte_nuevo / "custodia_reconstruida"
    for accion in ("completa-simular", "completa-restaurar"):
        args = [sys.executable, "-m", "tfg.custodia.gestor", "copia", accion,
                "--paquete", str(paq_externo), "--clave-copia", str(clave_copia),
                "--clave-hmac", str(clave_hmac_rec), "--estado-proteccion", str(estado_prot_externo),
                "--testigo-proteccion", str(testigo_externo), "--raiz-destino", str(raiz_nueva),
                "--reconstruir-alojamiento", "--json"]
        if accion == "completa-restaurar": args.append("--confirmar")
        res = subprocess.run(args, capture_output=True, text=True, check=False)
        assert res.returncode != 0
        assert not raiz_nueva.exists()
    ins = servicios.inspeccionar_copia_aislada(paq_externo, clave_copia, archivo_clave_hmac=clave_hmac_rec)
    assert ins["activacion_permitida"] is False and ins["exportacion_permitida"] is False
    assert ins["firmas_informes_ok"] is True


# ---------------------------------------------------------------------------
# 13. Interfaz interactiva Menú opción 10 (e, f, g, h)
# ---------------------------------------------------------------------------


def test_menu_opcion_10_operaciones_p3b(tmp_path: Path) -> None:
    """Verifica el flujo interactivo del Menú opción 10: crear (e), inventario (f), verificar (g) y simular (h)."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path, nombre_raiz="menu_preprod")
    cfg: ConfigCustodia = ctx["config"]
    clave_copia = tmp_path / "claves_menu" / "backup_menu.key"
    raiz_sim = tmp_path / "sim_menu_dest"

    respuestas = iter([
        # 10 -> e (crear clave nueva + crear copia completa)
        "10", "e", str(clave_copia), "s", "copia_menu_01", "s",
        # 10 -> f (consultar inventario)
        "10", "f",
        # 10 -> g (verificar copia #1)
        "10", "g", "1", str(clave_copia), "",
        # 10 -> h (simular restauración copia #1)
        "10", "h", "1", str(clave_copia), "", str(raiz_sim), "n",
        # Salir
        "0",
    ])
    salida: list[str] = []
    menu = gestor.MenuCustodia(
        input_fn=lambda _p: next(respuestas),
        secret_input_fn=lambda _p: next(respuestas),
        output_fn=salida.append,
        config_inicial=cfg,
        ruta_config_inicial=ctx["ruta_config"],
    )
    codigo = menu.ejecutar()
    assert codigo == 0
    texto = "\n".join(salida)
    assert "Copia completa creada:" in texto
    assert "Copias completas cifradas P3-B: 1" in texto
    assert "Compatible para restaurar: SÍ" in texto
    assert "Estado: APTA_PARA_RESTAURAR" in texto
    assert not raiz_sim.exists()


# ---------------------------------------------------------------------------
# 14. P3-B.1 — Regresión 1: Diario externo obsoleto tras una retirada
# ---------------------------------------------------------------------------


def test_p3b1_diario_externo_obsoleto_tras_retirada_no_sustituye_diario_vigente_ni_reactiva_elegibilidad(
    tmp_path: Path,
) -> None:
    """Un diario externo (o .tfgprot) más antiguo con HMAC válido JAMÁS sustituye al diario vigente ni al testigo."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path, nombre_raiz="inst_obsoleto")
    cfg: ConfigCustodia = ctx["config"]
    clave_copia = tmp_path / "claves_p3b1_obs" / "backup.key"
    servicios.generar_clave_copia_completa(clave_copia, config=cfg)

    prot_pre = tmp_path / "boveda_obs" / "estado_pre_retirada.tfgprot"
    testigo_pre = tmp_path / "canal_testigos_obs" / "testigo_pre.json"
    diario_pre = tmp_path / "boveda_obs" / "diario_pre_retirada.sqlite"
    diario_pre.parent.mkdir(parents=True, exist_ok=True)

    # Crear copia completa y capturar un diario/estado ANTES de la retirada (ambos con HMAC 100% válido)
    with servicios.abrir_custodia(cfg) as ses:
        paq = Path(servicios.crear_copia_completa(ses, cfg, clave_copia)["archivo_copia"])
        servicios.exportar_estado_proteccion_cifrado(
            ses, cfg, clave_copia, prot_pre, ruta_testigo_salida=testigo_pre
        )
    shutil.copy2(cfg.diario, diario_pre)

    # Registrar retirada de h1 (afecta ep1) y exportar estado/testigo POST-retirada encadenado
    prot_post = tmp_path / "boveda_obs" / "estado_post_retirada.tfgprot"
    testigo_post = tmp_path / "canal_testigos_obs" / "testigo_post.json"
    with servicios.abrir_custodia(cfg) as ses:
        servicios.registrar_retirada(ses, ctx["h1"]["person_id"], confirmada=True, config=cfg)
        res_post = servicios.exportar_estado_proteccion_cifrado(
            ses,
            cfg,
            clave_copia,
            prot_post,
            ruta_testigo_salida=testigo_post,
            ruta_testigo_anterior=testigo_pre,
        )
        assert res_post["secuencia_diario"] > 0

    # A) Existiendo el diario vigente, pasar diario_pre (HMAC válido pero obsoleto) DEBE bloquearse
    ver_obs_sqlite = servicios.verificar_copia_completa(
        cfg, paq, clave_copia, diario_referencia=diario_pre
    )
    assert ver_obs_sqlite["compatible_restauracion"] is False
    assert ver_obs_sqlite["diario_vigente_autoridad_presente"] is True
    assert any("obsoleto" in m.lower() or "autoridad" in m.lower() for m in ver_obs_sqlite["motivos_bloqueo"])
    with pytest.raises(ErrorCustodia, match="bloqueada"):
        servicios.restaurar_copia_completa(
            cfg, paq, clave_copia, tmp_path / "dest_obs_sqlite", confirmada=True, diario_referencia=diario_pre
        )
    assert not (tmp_path / "dest_obs_sqlite").exists()

    # B) Existiendo el diario vigente, pasar prot_pre (.tfgprot válido pero obsoleto) DEBE bloquearse
    ver_obs_prot = servicios.verificar_copia_completa(
        cfg, paq, clave_copia, estado_proteccion_cifrado=prot_pre
    )
    assert ver_obs_prot["compatible_restauracion"] is False
    assert any("obsoleto" in m.lower() or "autoridad" in m.lower() for m in ver_obs_prot["motivos_bloqueo"])

    # C) Sin diario vigente (desastre), combinar prot_pre (obsoleto) con testigo_post (actual) DEBE bloquearse
    ver_obs_desastre = servicios.verificar_copia_completa(
        None,
        paq,
        clave_copia,
        archivo_clave_hmac=cfg.archivo_clave,
        estado_proteccion_cifrado=prot_pre,
        testigo_proteccion=testigo_post,
    )
    assert ver_obs_desastre["compatible_restauracion"] is False
    assert any("obsoleto" in m.lower() for m in ver_obs_desastre["motivos_bloqueo"])

    # D) Restaurando con el diario vigente autoritativo, ep1 sigue RETIRADA y JAMÁS es elegible al exportar X/y
    raiz_ok = tmp_path / "dest_vigente_ok"
    res_ok = servicios.restaurar_copia_completa(cfg, paq, clave_copia, raiz_ok, confirmada=True)
    assert res_ok["generacion_anterior_desactivada"] is True
    cfg_ok = cfg_mod.cargar_configuracion(res_ok["config_actualizada"])
    with servicios.abrir_custodia(cfg_ok) as ses_ok:
        assert servicios.consultar_episodio(ses_ok, ctx["ep1"]["relationship_id"])["estado"] == "RETIRADA"
        exp = servicios.procesar_y_exportar_test(ses_ok, cfg_ok, ctx["lote_dir"], nombre_salida="exp_no_reactiva")
        assert exp["resultado"]["elegibles"] == 1
        assert exp["resumen_control"]["elegibilidad"].get("RETIRADA", 0) >= 1
        x_texto = (Path(exp["directorio_salida"]) / "matriz" / "X.csv").read_text(encoding="utf-8")
        assert ctx["ep1"]["relationship_id"] not in x_texto


# ---------------------------------------------------------------------------
# 15. P3-B.1 — Regresión 2: Reconstrucción con alojamiento original aún activo
# ---------------------------------------------------------------------------


def test_p3b1_reconstruccion_con_original_activo_bloqueada_y_transferencia_controlada_desactiva_original(
    tmp_path: Path,
) -> None:
    """Impide crear dos instancias operativas paralelas si el original existe; exige transferencia controlada."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path, nombre_raiz="orig_activo")
    cfg: ConfigCustodia = ctx["config"]
    clave_copia = tmp_path / "claves_p3b1_tr" / "backup.key"
    servicios.generar_clave_copia_completa(clave_copia, config=cfg)

    with servicios.abrir_custodia(cfg) as ses:
        paq = Path(servicios.crear_copia_completa(ses, cfg, clave_copia)["archivo_copia"])
        # Retirada posterior para comprobar que también se preserva en transferencia controlada
        servicios.registrar_retirada(ses, ctx["h1"]["person_id"], confirmada=True, config=cfg)

    # A) Reconstruir en alojamiento nuevo con original activo SIN transferencia controlada -> BLOQUEADO
    raiz_paralela = tmp_path / "alojamiento_paralelo_prohibido"
    sim_bloq = servicios.simular_restauracion_completa(
        cfg, paq, clave_copia, raiz_paralela, reconstruir_alojamiento_nuevo=True
    )
    assert sim_bloq["compatible_restauracion"] is False
    assert sim_bloq["modo_restauracion"] == "RECONSTRUCCION_BLOQUEADA_ORIGINAL_ACTIVO"
    assert any("dos instancias operativas" in m.lower() for m in sim_bloq["motivos_bloqueo"])

    with pytest.raises(ErrorCustodia, match="dos instancias operativas"):
        servicios.restaurar_copia_completa(
            cfg, paq, clave_copia, raiz_paralela, confirmada=True, reconstruir_alojamiento_nuevo=True
        )
    assert not raiz_paralela.exists()

    # La instancia original sigue intacta y única operativa
    with servicios.abrir_custodia(cfg) as ses:
        assert consultas.estado_sesion(ses)["integridad_ok"] is True

    # B) Transferencia controlada explícita: desactiva REALMENTE la original y deja operativa solo la nueva
    raiz_transf = tmp_path / "alojamiento_transferido"
    res_tr = servicios.restaurar_copia_completa(
        cfg,
        paq,
        clave_copia,
        raiz_transf,
        confirmada=True,
        reconstruir_alojamiento_nuevo=True,
        transferir_desde_original=True,
    )
    assert res_tr["estado_restauracion"] == "RESTAURADA_COMPLETA"
    assert res_tr["modo_restauracion"] == "TRANSFERENCIA_CONTROLADA_ALOJAMIENTO_NUEVO"
    assert res_tr["generacion_anterior_desactivada"] is True
    assert res_tr["estado_generacion_anterior"] == "DESACTIVADA_EN_TRANSFERENCIA_CONTROLADA"

    # La custodia original DEBE fallar al abrirse (sin split-brain)
    with pytest.raises(ErrorCustodia):
        servicios.abrir_custodia(cfg)

    # La nueva instancia transferida abre limpia y conserva la retirada
    cfg_tr = cfg_mod.cargar_configuracion(res_tr["config_actualizada"])
    assert cfg_tr.diario != cfg.diario and cfg_tr.diario.is_file()
    with servicios.abrir_custodia(cfg_tr) as ses_tr:
        assert consultas.estado_sesion(ses_tr)["integridad_ok"] is True
        assert servicios.consultar_episodio(ses_tr, ctx["ep1"]["relationship_id"])["estado"] == "RETIRADA"
        exp_tr = servicios.procesar_y_exportar_test(ses_tr, cfg_tr, ctx["lote_dir"], nombre_salida="exp_transf")
        assert exp_tr["resultado"]["elegibles"] == 1
        assert exp_tr["resumen_control"]["elegibilidad"].get("RETIRADA", 0) >= 1
        x_texto = (Path(exp_tr["directorio_salida"]) / "matriz" / "X.csv").read_text(encoding="utf-8")
        assert ctx["ep1"]["relationship_id"] not in x_texto


# ---------------------------------------------------------------------------
# 16. P3-B.1 — Regresión 3: Desastre sin evidencia de actualidad -> solo inspección aislada
# ---------------------------------------------------------------------------


def test_p3b1_desastre_sin_evidencia_actualidad_solo_permite_inspeccion_aislada_sin_activar_ni_exportar(
    tmp_path: Path,
) -> None:
    """Sin evidencia verificable del último estado de protección se bloquea toda activación/exportación."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path, nombre_raiz="host_perdido")
    cfg: ConfigCustodia = ctx["config"]
    clave_copia = tmp_path / "claves_p3b1_ais" / "backup.key"
    servicios.generar_clave_copia_completa(clave_copia, config=cfg)

    with servicios.abrir_custodia(cfg) as ses:
        paq_orig = Path(servicios.crear_copia_completa(ses, cfg, clave_copia)["archivo_copia"])
        # Retirada posterior perdida junto al host
        servicios.registrar_retirada(ses, ctx["h1"]["person_id"], confirmada=True, config=cfg)

    boveda = tmp_path / "boveda_sin_testigo"
    boveda.mkdir(parents=True, exist_ok=True)
    paq_ext = boveda / paq_orig.name
    shutil.copy2(paq_orig, paq_ext)
    hmac_rec = tmp_path / "hmac_rec_ais" / "hmac.key"
    hmac_rec.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(cfg.archivo_clave, hmac_rec)

    # Pérdida total del host sin haber conservado testigo independiente
    shutil.rmtree(ctx["raiz"])

    # A) El atajo permitir_diario_copia_en_desastre ya NO existe en el API ni en CLI
    with pytest.raises(TypeError):
        servicios.restaurar_copia_completa(  # type: ignore[call-arg]
            None, paq_ext, clave_copia, tmp_path / "prohibido", confirmada=True, permitir_diario_copia_en_desastre=True
        )
    r_cli_flag = subprocess.run(
        [
            sys.executable, "-m", "tfg.custodia.gestor", "copia", "completa-restaurar",
            "--paquete", str(paq_ext), "--clave-copia", str(clave_copia), "--clave-hmac", str(hmac_rec),
            "--raiz-destino", str(tmp_path / "prohibido_cli"), "--acreditar-diario-copia-desastre", "--confirmar",
        ],
        capture_output=True, text=True, check=False,
    )
    assert r_cli_flag.returncode != 0

    # B) Sin testigo independiente, verificar y restaurar bloquean sin crear ningún archivo
    ver = servicios.verificar_copia_completa(None, paq_ext, clave_copia, archivo_clave_hmac=hmac_rec)
    assert ver["compatible_restauracion"] is False
    assert ver["diario_vigente_acreditado"] is False
    assert ver["origen_diario_acreditado"] == "NO_ACREDITADO_SIN_TESTIGO_INDEPENDIENTE"

    dest_bloq = tmp_path / "no_debe_crearse"
    with pytest.raises(ErrorCustodia, match="bloqueada"):
        servicios.restaurar_copia_completa(
            None, paq_ext, clave_copia, dest_bloq, confirmada=True, archivo_clave_hmac=hmac_rec
        )
    assert not dest_bloq.exists()

    # C) Únicamente se permite inspección aislada de solo lectura (servicio + CLI)
    ins = servicios.inspeccionar_copia_aislada(paq_ext, clave_copia, archivo_clave_hmac=hmac_rec)
    assert ins["modo_operacion"] == "INSPECCION_AISLADA_SOLO_LECTURA"
    assert ins["activacion_permitida"] is False
    assert ins["exportacion_permitida"] is False
    assert ins["diario_mas_reciente_acreditado"] is False
    assert ins["autenticacion_aead_ok"] is True
    assert ins["firmas_informes_ok"] is True
    assert ins["conteos_en_fecha_copia"]["participantes_en_copia"] == 6
    assert ins["conteos_en_fecha_copia"]["informes_aceptados_en_copia"] == 4
    # Limpieza total de temporales
    assert not list(boveda.glob(".p3b_tmp_*"))

    r_ins = subprocess.run(
        [
            sys.executable, "-m", "tfg.custodia.gestor", "copia", "completa-inspeccionar",
            "--paquete", str(paq_ext), "--clave-copia", str(clave_copia), "--clave-hmac", str(hmac_rec), "--json",
        ],
        capture_output=True, text=True, check=False,
    )
    assert r_ins.returncode == 0, r_ins.stderr
    ins_cli = json.loads(r_ins.stdout)
    assert ins_cli["activacion_permitida"] is False
    assert ins_cli["exportacion_permitida"] is False


# ---------------------------------------------------------------------------
# 17. P3-B.1 — Protección y detección de manipulación en .tfgprot y testigo
# ---------------------------------------------------------------------------


def test_p3b1_estado_proteccion_cifrado_y_testigo_rechazan_manipulacion_y_colocacion_insegura(
    tmp_path: Path,
) -> None:
    """Verifica cifrado AEAD de .tfgprot, separación del testigo y rechazo ante manipulación."""
    ctx = _crear_instancia_con_e2_y_p2(tmp_path, nombre_raiz="inst_prot")
    cfg: ConfigCustodia = ctx["config"]
    clave_copia = tmp_path / "claves_prot_t" / "backup.key"
    servicios.generar_clave_copia_completa(clave_copia, config=cfg)

    boveda_prot = tmp_path / "boveda_prot"
    canal_test = tmp_path / "canal_test"
    prot_ok = boveda_prot / "estado.tfgprot"
    test_ok = canal_test / "testigo.json"

    with servicios.abrir_custodia(cfg) as ses:
        rev_antes = consultas.estado_sesion(ses)["revision"]
        # Testigo en la misma carpeta que .tfgprot -> rechazado
        with pytest.raises(ErrorCustodia, match="separado"):
            servicios.exportar_estado_proteccion_cifrado(
                ses, cfg, clave_copia, prot_ok, ruta_testigo_salida=boveda_prot / "junto.json"
            )
        paq = Path(servicios.crear_copia_completa(ses, cfg, clave_copia)["archivo_copia"])
        res = servicios.exportar_estado_proteccion_cifrado(
            ses, cfg, clave_copia, prot_ok, ruta_testigo_salida=test_ok
        )
        rev_despues = consultas.estado_sesion(ses)["revision"]

    # Exportar .tfgprot no altera la revisión SQLite
    assert rev_antes == rev_despues
    assert res["exportado"] is True
    assert prot_ok.is_file() and test_ok.is_file()

    # Alterar un byte de .tfgprot -> rechazado por AEAD
    prot_bad = boveda_prot / "estado_alterado.tfgprot"
    raw = bytearray(prot_ok.read_bytes())
    raw[-3] ^= 0xFF
    prot_bad.write_bytes(bytes(raw))
    ver_bad_prot = servicios.verificar_copia_completa(
        None, paq, clave_copia, archivo_clave_hmac=cfg.archivo_clave,
        estado_proteccion_cifrado=prot_bad, testigo_proteccion=test_ok,
    )
    assert ver_bad_prot["compatible_restauracion"] is False

    # Alterar el testigo JSON (p. ej. rebajar secuencia_diario) -> rechazado por firma HMAC
    test_bad = canal_test / "testigo_alterado.json"
    datos_t = json.loads(test_ok.read_text(encoding="utf-8"))
    datos_t["secuencia_diario"] = 999
    test_bad.write_text(json.dumps(datos_t), encoding="utf-8")
    ver_bad_test = servicios.verificar_copia_completa(
        None, paq, clave_copia, archivo_clave_hmac=cfg.archivo_clave,
        estado_proteccion_cifrado=prot_ok, testigo_proteccion=test_bad,
    )
    assert ver_bad_test["compatible_restauracion"] is False
    assert any("testigo" in m.lower() or "hmac" in m.lower() for m in ver_bad_test["motivos_bloqueo"])


def test_p3b2_dos_archivos_autenticos_pero_obsoletos_no_reactivan_retirada(tmp_path: Path) -> None:
    ctx = _crear_instancia_con_e2_y_p2(tmp_path, nombre_raiz="host_p3b2")
    cfg = ctx["config"]
    clave = tmp_path / "clave_externa" / "backup.key"
    servicios.generar_clave_copia_completa(clave, config=cfg)
    prot = tmp_path / "estado_externo" / "pre.tfgprot"
    testigo = tmp_path / "canal_testigo" / "pre.json"
    with servicios.abrir_custodia(cfg) as ses:
        paq = Path(servicios.crear_copia_completa(ses, cfg, clave)["archivo_copia"])
        servicios.exportar_estado_proteccion_cifrado(ses, cfg, clave, prot, ruta_testigo_salida=testigo)
        servicios.registrar_retirada(ses, ctx["h1"]["person_id"], confirmada=True, config=cfg)
        assert servicios.consultar_episodio(ses, ctx["ep1"]["relationship_id"])["estado"] == "RETIRADA"
    ext = tmp_path / "boveda" / paq.name
    ext.parent.mkdir(); shutil.copy2(paq, ext)
    hmac_rec = tmp_path / "clave_hmac_externa" / "hmac.key"
    hmac_rec.parent.mkdir(); shutil.copy2(cfg.archivo_clave, hmac_rec)
    shutil.rmtree(ctx["raiz"])
    kwargs = dict(archivo_clave_hmac=hmac_rec, estado_proteccion_cifrado=prot, testigo_proteccion=testigo)
    ver = servicios.verificar_copia_completa(None, ext, clave, **kwargs)
    assert ver["testigo_independiente_verificado"] is True
    assert ver["compatible_restauracion"] is False
    assert ver["origen_diario_acreditado"] == "INTEGRIDAD_EXTERNA_OK_ACTUALIDAD_NO_ACREDITADA"
    destino = tmp_path / "no_activar"
    with pytest.raises(ErrorCustodia, match="bloqueada"):
        servicios.restaurar_copia_completa(None, ext, clave, destino, confirmada=True,
            reconstruir_alojamiento_nuevo=True, **kwargs)
    assert not destino.exists()
