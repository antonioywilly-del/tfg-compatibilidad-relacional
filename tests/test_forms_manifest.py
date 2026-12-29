"""Suite P2.03: manifiesto congelado v2.0, registro TEST explícito y bloqueo estructural."""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import secrets

import pytest

from tfg.custodia import Custodia, ErrorCustodia, gestor, recepcion, store
from tfg.data import forms_consent, forms_hm, forms_manifest


FORM_ID_TEST_REAL = "1sFudAPov3XRIvk2jSuH2gbQFFmj1WY4NbZAUvaLYcDI"
FORM_ID_CANDIDATO = "1v352Gh8nf5pp1Mhs_bMdyADWpLqESexR8CORICyXp8Q"
FORM_ID_ORIGINAL = "1AycldWc0ZhjHdbUWk-BX1_EWFPtH16c3S-lfAryEfQ0"


def _construir_forms_get_completo(
    *,
    form_id: str = FORM_ID_TEST_REAL,
    notice_version: str = "TEST-FORM-A-V1",
) -> dict:
    """Construye un payload fiel a `forms.get` v1 con las 27 secciones, 80 preguntas y saltos."""
    spec_v1 = forms_manifest.cargar_especificacion_v1()
    por_codigo = {q["codigo"]: q for q in spec_v1["preguntas"]}
    items: list[dict] = []

    sec_ids = {p["pantalla"]: ("__FIRST__" if p["pantalla"] == 1 else f"sec_{p['pantalla']:02d}") for p in spec_v1["pantallas"]}

    def _destino_salto(pantalla: int, clave: str, opcion: str) -> dict:
        # Saltos representativos clave del Formulario A (S00-S04, S06, S12, S15, S17)
        if clave == "participacion":
            return {"goToSectionId": sec_ids[2] if opcion == forms_consent.YES else sec_ids[27]}
        if clave in ("mayor_ahora", "mayor_inicio", "desde_espana"):
            return {"goToSectionId": sec_ids[pantalla + 1] if opcion == "Sí" else sec_ids[27]}
        if clave == "referencia_confirmada":
            return {"goToSectionId": sec_ids[7] if opcion.startswith("Sí,") else sec_ids[26]}
        if clave == "minimo_3m":
            return {"goToSectionId": sec_ids[8] if opcion == "Sí" else (sec_ids[27] if opcion == "No" else sec_ids[26])}
        if clave == "estado_declarado":
            if opcion == "Seguimos juntos":
                return {"goToSectionId": sec_ids[10]}
            if opcion == "La relación ha terminado":
                return {"goToSectionId": sec_ids[9]}
            return {"goToSectionId": sec_ids[26]}
        if clave == "maximo_12m":
            return {"goToSectionId": sec_ids[10] if opcion == "Sí" else (sec_ids[27] if opcion == "No" else sec_ids[26])}
        if clave == "situacion_laboral":
            empleo = {"Trabajaba por cuenta ajena", "Trabajaba por cuenta propia", "Estudiaba y trabajaba"}
            return {"goToSectionId": sec_ids[12] if opcion in empleo else sec_ids[13]}
        if clave == "filtro_intereses":
            return {"goToSectionId": sec_ids[19] if opcion == "Sí, quiero indicar cuáles" else sec_ids[20]}
        if clave == "valoracion_general":
            if opcion == "Sí, puedo valorarla en su conjunto":
                return {"goToSectionId": sec_ids[23]}
            if opcion.startswith("Tengo dudas"):
                return {"goToSectionId": sec_ids[26]}
            return {"goToSectionId": sec_ids[24]}
        if clave == "respuesta_propia":
            return {"goToSectionId": sec_ids[25] if opcion.startswith("Sí,") else sec_ids[26]}
        return {}

    for pant in spec_v1["pantallas"]:
        num = pant["pantalla"]
        if num > 1:
            items.append({
                "itemId": sec_ids[num],
                "title": pant["titulo"],
                "pageBreakItem": {},
            })
        for cod in pant["preguntas"]:
            q = por_codigo[cod]
            qid = f"qid_{cod.lower()}"
            oblig = not q["obligatoria_forms"].startswith("No")
            q_body: dict = {"questionId": qid, "required": oblig}
            if q["tipo_forms"] in ("RADIO", "CHECKBOX"):
                opciones = []
                for etiqueta in q["opciones"]:
                    opt_obj = {"value": etiqueta}
                    opt_obj.update(_destino_salto(num, q["clave_piloto"], etiqueta))
                    opciones.append(opt_obj)
                q_body["choiceQuestion"] = {
                    "type": q["tipo_forms"],
                    "options": opciones,
                    "shuffle": False,
                }
            else:
                q_body["textQuestion"] = {"paragraph": False}
            item_obj: dict = {
                "itemId": f"item_{cod.lower()}",
                "title": q["enunciado_forms"],
                "questionItem": {"question": q_body},
            }
            if q["clave_piloto"] == "consentimiento":
                item_obj["description"] = f"Versión de la información: {notice_version}"
            items.append(item_obj)

    return {
        "formId": form_id,
        "info": {"title": "Formulario A · TEST API", "documentTitle": "Formulario A · TEST API"},
        "items": items,
    }


def test_registro_explicitamente_autoriza_test_y_bloquea_candidato_y_original():
    ok = forms_manifest.validar_form_id_test(
        FORM_ID_TEST_REAL,
        notice_version="TEST-FORM-A-V1",
        timezone_str="Europe/Madrid",
    )
    assert ok["modo"] == "INSTANCIA_REAL_TEST_AUTORIZADA"
    assert ok["estado"] == "TEST_AUTORIZADO"

    # Retrocompatibilidad con prefijo simulado TEST-*
    sim = forms_manifest.validar_form_id_test("TEST-A", notice_version="TEST-1", timezone_str="UTC")
    assert sim["modo"] == "SIMULADO_TEST"

    # Aviso o zona horaria distintos a los autorizados en el registro -> rechazo
    with pytest.raises(ValueError, match="notice_version"):
        forms_manifest.validar_form_id_test(FORM_ID_TEST_REAL, notice_version="TEST-OTRA")
    with pytest.raises(ValueError, match="timezone"):
        forms_manifest.validar_form_id_test(FORM_ID_TEST_REAL, timezone_str="UTC")

    # Candidato definitivo y original pausado -> BLOQUEADOS siempre en TEST
    for prohibido in (FORM_ID_CANDIDATO, FORM_ID_ORIGINAL):
        with pytest.raises(ValueError, match="bloqueado"):
            forms_manifest.validar_form_id_test(prohibido)

    # Cualquier ID desconocido sin registro ni prefijo TEST- -> BLOQUEADO
    with pytest.raises(ValueError, match="no está autorizado"):
        forms_manifest.validar_form_id_test("1ArbitraryUnknownGoogleFormId12345")


def test_congelar_y_verificar_manifiesto_v2_completo():
    form = _construir_forms_get_completo()
    man = forms_manifest.construir_manifiesto_desde_forms_get(
        form,
        notice_version="TEST-FORM-A-V1",
        timezone_str="Europe/Madrid",
        revisado_por="Antonio Vera",
        evidencia_revision="Prueba estructural P2.03",
        fecha_congelacion="2026-12-28T22:30:00Z",
    )
    assert man["manifest_version"] == "2.0"
    assert man["form_id"] == FORM_ID_TEST_REAL
    assert man["contract_version"] == "0.2.0-hm-draft"
    assert man["spec_version"] == "FORM-A-P2.01-v1.2"
    assert len(man["question_ids"]) == 80
    assert len(man["question_id_to_variable"]) == 80
    assert len(man["sections"]) == 27
    assert len(man["conditional_jumps"]) == 12
    assert len(man["normalized_spec_sha256"]) == 64

    res = forms_manifest.verificar_formulario_contra_manifiesto(form, man)
    assert res.valido is True
    assert res.diferencias == ()
    assert res.huella_observada == man["normalized_spec_sha256"]


@pytest.mark.parametrize(
    "mutacion,codigo_esperado",
    [
        ("titulo", "TITULO_MODIFICADO"),
        ("opcion_ras", "OPCIONES_MODIFICADAS"),
        ("tipo", "TIPO_MODIFICADO"),
        ("obligatoriedad", "OBLIGATORIEDAD_MODIFICADA"),
        ("shuffle", "ORDEN_ALEATORIO_MODIFICADO"),
        ("aviso_a02", "DESCRIPCION_MODIFICADA"),
        ("salto", "SALTO_CONDICIONAL_MODIFICADO"),
        ("seccion", "SECCIONES_MODIFICADAS"),
        ("pregunta_eliminada", "PREGUNTA_ELIMINADA"),
        ("pregunta_anadida", "PREGUNTA_ANADIDA"),
        ("huella_manifiesto", "HUELLA_MANIFIESTO_ALTERADA"),
    ],
)
def test_verificador_detecta_todos_los_cambios_de_estructura(mutacion, codigo_esperado):
    form = _construir_forms_get_completo()
    man = forms_manifest.construir_manifiesto_desde_forms_get(
        form,
        notice_version="TEST-FORM-A-V1",
        timezone_str="Europe/Madrid",
    )
    f_mod = deepcopy(form)
    m_mod = deepcopy(man)

    def _buscar_item(qid: str) -> dict:
        return next(
            it for it in f_mod["items"]
            if "questionItem" in it and it["questionItem"]["question"]["questionId"] == qid
        )

    if mutacion == "titulo":
        _buscar_item("qid_a19")["title"] = "1. Extravertido/a, entusiasta (editado)."
    elif mutacion == "opcion_ras":
        _buscar_item("qid_a76")["questionItem"]["question"]["choiceQuestion"]["options"][0]["value"] = "1 · Jamás"
    elif mutacion == "tipo":
        q = _buscar_item("qid_a42")["questionItem"]["question"]
        q["choiceQuestion"]["type"] = "CHECKBOX"
    elif mutacion == "obligatoriedad":
        _buscar_item("qid_a19")["questionItem"]["question"]["required"] = True
    elif mutacion == "shuffle":
        _buscar_item("qid_a19")["questionItem"]["question"]["choiceQuestion"]["shuffle"] = True
    elif mutacion == "aviso_a02":
        _buscar_item("qid_a02")["description"] = "Versión de la información: TAB-2027-01-V1"
    elif mutacion == "salto":
        _buscar_item("qid_a01")["questionItem"]["question"]["choiceQuestion"]["options"][1]["goToSectionId"] = "sec_02"
    elif mutacion == "seccion":
        idx = next(i for i, it in enumerate(f_mod["items"]) if it.get("itemId") == "sec_25")
        f_mod["items"][idx]["title"] = "Cierre alterado"
    elif mutacion == "pregunta_eliminada":
        f_mod["items"] = [it for it in f_mod["items"] if it.get("itemId") != "item_a79"]
    elif mutacion == "pregunta_anadida":
        f_mod["items"].append({
            "itemId": "item_extra",
            "title": "Pregunta no autorizada",
            "questionItem": {"question": {"questionId": "qid_extra", "required": False, "textQuestion": {"paragraph": False}}},
        })
    elif mutacion == "huella_manifiesto":
        m_mod["normalized_spec_sha256"] = "0" * 64

    res = forms_manifest.verificar_formulario_contra_manifiesto(f_mod, m_mod)
    assert res.valido is False
    codigos = {d.codigo for d in res.diferencias}
    assert codigo_esperado in codigos


def test_recepcion_e2_acepta_form_id_real_autorizado_y_bloquea_alteracion(tmp_path, monkeypatch):
    for carpeta in ("base", "diario", "recepcion"):
        (tmp_path / carpeta).mkdir(mode=0o700)
    monkeypatch.setenv("TFG_CUSTODIA_HMAC_HEX", secrets.token_hex(32))

    form = _construir_forms_get_completo(form_id=FORM_ID_TEST_REAL, notice_version="TEST-FORM-A-V1")
    man = forms_manifest.construir_manifiesto_desde_forms_get(
        form,
        notice_version="TEST-FORM-A-V1",
        timezone_str="Europe/Madrid",
    )
    qids = man["question_ids"]
    spec = forms_hm.load_forms_spec()
    t = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(days=1)

    with Custodia.crear(tmp_path / "base" / "b.sqlite", tmp_path / "diario" / "d.sqlite") as s:
        h, m = s.reconocer(s.alta()), s.reconocer(s.alta())
        with monkeypatch.context() as mp:
            mp.setattr(store, "_utc", lambda fecha: int(t.timestamp()) - 600)
            _, cs = s.nuevo_episodio({"H": h, "M": m})

        def _resp(rol: str) -> dict:
            fila = {
                "participacion": forms_consent.YES,
                "consentimiento": forms_consent.CONSENT_TEXT,
                "mayor_ahora": "Sí",
                "mayor_inicio": "Sí",
                "desde_espana": "Sí",
                "referencia_confirmada": "Sí, puedo identificarla y es mi primera respuesta",
                "codigo": cs[rol],
                "inicio_declarado": (t.date() - timedelta(days=400)).isoformat(),
                "minimo_3m": "Sí",
                "estado_declarado": "Seguimos juntos",
                "edad": "27",
                "situacion_laboral": "Estudiaba sin trabajar",
                "distancia_declarada": "Desde 20 km hasta menos de 50 km",
                "filtro_intereses": "Ninguno de la lista",
                "valoracion_general": "Sí, puedo valorarla en su conjunto",
                "respuesta_propia": "Sí, he respondido de forma individual",
            }
            for item in spec.ras_spec["items"]:
                fila[item["campo"]] = item["opciones"]["4"]
            answers = {
                qids[k]: {"questionId": qids[k], "textAnswers": {"answers": [{"value": v}]}}
                for k, v in fila.items()
            }
            stamp = t.isoformat().replace("+00:00", "Z")
            return {
                "formId": FORM_ID_TEST_REAL,
                "responseId": f"real-resp-{rol}",
                "createTime": stamp,
                "lastSubmittedTime": stamp,
                "answers": answers,
            }

        informes = tmp_path / "recepcion" / "informes.sqlite"
        paginas = [{"formId": FORM_ID_TEST_REAL, "responses": [_resp("H"), _resp("M")]}]

        # 1) Manifiesto v2 íntegro con formId real autorizado -> recepción OK
        res = recepcion.recibir_test(s, informes, form, man, lambda **params: paginas[0])
        assert res.altas == 2 and res.pares_concordantes == 1

        # 2) Alterar una opción de una escala en el formulario -> BLOQUEO total en recepción
        form_alterado = deepcopy(form)
        item_ras = next(
            it for it in form_alterado["items"]
            if "questionItem" in it and it["questionItem"]["question"]["questionId"] == "qid_a73"
        )
        item_ras["questionItem"]["question"]["choiceQuestion"]["options"][0]["value"] = "1 · Pésimo"
        with pytest.raises(ErrorCustodia):
            recepcion.recibir_test(s, informes, form_alterado, man, lambda **params: paginas[0])

        # 3) Intentar usar el formId del candidato definitivo -> BLOQUEO total
        form_cand = _construir_forms_get_completo(form_id=FORM_ID_CANDIDATO, notice_version="TEST-FORM-A-V1")
        man_cand = deepcopy(man)
        man_cand["form_id"] = FORM_ID_CANDIDATO
        with pytest.raises(ErrorCustodia):
            recepcion.recibir_test(s, informes, form_cand, man_cand, lambda **params: {"responses": []})


def test_cli_gestor_y_modulo_forms_manifest(tmp_path, capsys):
    form = _construir_forms_get_completo()
    form_path = tmp_path / "forms_get_test.json"
    man_path = tmp_path / "manifiesto_test.json"
    form_path.write_text(json.dumps(form, ensure_ascii=False), encoding="utf-8")

    # 1) Subcomando registro
    rc = gestor.main(["formulario", "registro", "--json"])
    assert rc == 0
    reg_out = json.loads(capsys.readouterr().out)
    assert FORM_ID_TEST_REAL in reg_out["instancias_test_autorizadas"]
    assert FORM_ID_CANDIDATO in reg_out["instancias_bloqueadas_en_test"]

    # 2) Congelar manifiesto desde CLI del gestor
    rc = gestor.main([
        "formulario", "congelar",
        "--form", str(form_path),
        "--notice-version", "TEST-FORM-A-V1",
        "--output", str(man_path),
        "--json",
    ])
    assert rc == 0
    cong_out = json.loads(capsys.readouterr().out)
    assert cong_out["estado"] == "CONGELADO_TEST"
    assert man_path.is_file()

    # 3) Verificar sin cambios -> exit 0
    rc = gestor.main([
        "formulario", "verificar",
        "--form", str(form_path),
        "--manifest", str(man_path),
        "--json",
    ])
    assert rc == 0
    ver_ok = json.loads(capsys.readouterr().out)
    assert ver_ok["valido"] is True and ver_ok["num_diferencias"] == 0

    # 4) Modificar una pregunta y verificar -> exit 1 y lista de diferencias
    form_mod = deepcopy(form)
    next(
        it for it in form_mod["items"]
        if "questionItem" in it and it["questionItem"]["question"]["questionId"] == "qid_a66"
    )["questionItem"]["question"]["choiceQuestion"]["options"].pop()
    form_mod_path = tmp_path / "forms_get_mod.json"
    form_mod_path.write_text(json.dumps(form_mod, ensure_ascii=False), encoding="utf-8")

    rc = gestor.main([
        "formulario", "verificar",
        "--form", str(form_mod_path),
        "--manifest", str(man_path),
        "--json",
    ])
    assert rc == 1
    ver_bad = json.loads(capsys.readouterr().out)
    assert ver_bad["valido"] is False
    assert any(d["codigo"] == "OPCIONES_MODIFICADAS" for d in ver_bad["diferencias"])

    # 5) Módulo standalone python -m tfg.data.forms_manifest verificar -> exit 0 / 1
    assert forms_manifest.main(["verificar", "--form", str(form_path), "--manifest", str(man_path), "--json"]) == 0
    capsys.readouterr()
    assert forms_manifest.main(["verificar", "--form", str(form_mod_path), "--manifest", str(man_path), "--json"]) == 1
    capsys.readouterr()


def test_manifiesto_real_test_api_congelado_es_integro():
    """Valida que configs/manifiesto_form_a_test_api_v2.json esté congelado e íntegro."""
    man_path = forms_manifest.DEFAULT_REGISTRY_PATH.parent / "manifiesto_form_a_test_api_v2.json"
    assert man_path.is_file(), "Falta el manifiesto real congelado de Formulario A · TEST API"
    man = json.loads(man_path.read_text(encoding="utf-8-sig"))

    assert man["manifest_version"] == forms_manifest.MANIFEST_VERSION
    assert man["entorno"] == "TEST"
    assert man["form_id"] == FORM_ID_TEST_REAL
    assert man["notice_version"] == "TEST-FORM-A-V1"
    assert man["timezone"] == "Europe/Madrid"
    assert len(man["question_ids"]) == 80
    assert len(man["question_id_to_variable"]) == 80
    assert len(man["questions"]) == 80
    assert len(man["sections"]) == 27
    assert len(man["conditional_jumps"]) == 12

    # Recalcular la huella canónica y comprobar que coincide exactamente
    payload = forms_manifest._payload_huella(
        form_id=man["form_id"],
        contract_version=man["contract_version"],
        spec_version=man["spec_version"],
        notice_version=man["notice_version"],
        decision_question_id=man["decision_question_id"],
        consent_question_id=man["consent_question_id"],
        questions=man["questions"],
        sections=man["sections"],
        conditional_jumps=man["conditional_jumps"],
    )
    assert forms_manifest._sha256_canonico(payload) == man["normalized_spec_sha256"]

    # Confirmar que pasa validación de registro TEST
    reg = forms_manifest.validar_form_id_test(
        man["form_id"],
        notice_version=man["notice_version"],
        timezone_str=man["timezone"],
    )
    assert reg["modo"] == "INSTANCIA_REAL_TEST_AUTORIZADA"



def test_pend01_tipi_revision_nueva_y_manifiesto_antiguo_bloqueado():
    from copy import deepcopy
    form = _construir_forms_get_completo()
    man = forms_manifest.construir_manifiesto_desde_forms_get(form, notice_version="TEST-FORM-A-V1")
    assert man["spec_version"] == "FORM-A-P2.01-v1.2"
    expected = {"tipi_02": "2. Colérico/a, discutidor/a.", "tipi_03": "3. Fiable, autodisciplinado/a.",
                "tipi_05": "5. Abierto/a a nuevas experiencias, polifacético/a.",
                "tipi_07": "7. Comprensivo/a, amable.", "tipi_10": "10. Tradicional, poco imaginativo/a."}
    for key, title in expected.items():
        assert man["questions"][man["question_ids"][key]]["title"] == title
    assert forms_manifest.verificar_formulario_contra_manifiesto(form, man).valido
    anterior = deepcopy(man)
    anterior["spec_version"] = "FORM-A-P2.01-v1.1"
    keys = ("form_id", "contract_version", "spec_version", "notice_version", "decision_question_id",
            "consent_question_id", "questions", "sections", "conditional_jumps")
    anterior["normalized_spec_sha256"] = forms_manifest._sha256_canonico(forms_manifest._payload_huella(**{k: anterior[k] for k in keys}))
    ver = forms_manifest.verificar_formulario_contra_manifiesto(form, anterior)
    assert not ver.valido and any(d.codigo == "VERSION_ESPECIFICACION" for d in ver.diferencias)
    viejo = deepcopy(form)
    for item in viejo["items"]:
        if item.get("title") == expected["tipi_07"]:
            item["title"] = "7. Comprensiva, calido/a."
    with pytest.raises(ValueError):
        forms_manifest.construir_manifiesto_desde_forms_get(viejo, notice_version="TEST-FORM-A-V1")
