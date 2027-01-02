"""Operaciones del custodio. Posiciones administrativas 1 y 2, sin inferir roles."""
import hmac
import json
import time

from tfg.custodia import operacion_test as e1, servicios as sv
from tfg.custodia.store import ErrorCustodia, _exigir, _mac, _publica
from .contrato import ahora, correo, huella, leer, opaco, validar
from .registro import Registro, tareas


def persona(d, i):
    _exigir(type(i) is int and i in (1, 2))
    return d["personas"][i - 1]


def contacto(valor):
    return dict(correo=valor, contacto="PENDIENTE", confirmacion="PENDIENTE", reto=None, fecha=None,
                enlace="PENDIENTE", invitacion="PENDIENTE", cierre="PENDIENTE")


def par(d):
    return sorted(p["correo"] for p in d["personas"])


def confirmado(d):
    return all(p["confirmacion"] == "CONFIRMADA" and p.get("evidencia") for p in d["personas"])


class Captacion(Registro):
    def _transportar(self, d, i, tipo, cuerpo):
        p = persona(d, i)
        try:
            resultado = self.transporte.enviar(p["correo"], tipo, cuerpo)
        except Exception:
            raise ErrorCustodia("Resultado incierto. Conciliar antes de continuar") from None
        _exigir(resultado in ("SIMULADO", "ERROR", "INCIERTO"))
        p[tipo] = resultado
        self._evento(d, i, tipo, resultado)
        return resultado

    def _duplicado(self, d):
        for datos, in self.db.execute("SELECT datos FROM casos WHERE ref<>?", (d["ref"],)):
            if par(d) == par(json.loads(datos)):
                d["estado"] = "DUPLICADO"
                return

    @_publica
    def importar(self, texto):
        origen, contenido, datos = leer(texto)
        with self._tx():
            fila = self.db.execute("SELECT datos FROM casos WHERE origen=?", (origen,)).fetchone()
            if fila:
                d = json.loads(fila[0])
                self._sincronizar(d)
                if d["contenido"] != contenido and d.get("revision_origen") != contenido:
                    d["revision_origen"] = contenido
                    if not d["tareas"]:
                        d["estado"] = "MODIFICADA"
                    self._evento(d, 0, "origen", "REVISION")
                self._guardar(d)
                return d["ref"]
            a, b = validar(datos)
            ref = _mac(self._clave, "e0-origen", origen).hex()[:48]
            d = dict(ref=ref, contenido=contenido, aviso=datos["aviso"], recibida=datos["recibida"],
                     conjunta=True, estado="ABIERTA", episodio=None, tareas={},
                     personas=[contacto(a), contacto(b)])
            self._duplicado(d)
            self.db.execute("INSERT INTO casos VALUES (?,?,?)", (origen, d["ref"], json.dumps(d)))
            self._evento(d, 0, "importacion", d["estado"])
            return d["ref"]

    @_publica
    def solicitar(self, ref, i, destino, *, reenviar=False, anterior=None, caduca=None):
        with self._tx(ref) as d:
            p = persona(d, i)
            _exigir(d["estado"] == "ABIERTA" and p["confirmacion"] == "PENDIENTE")
            _exigir(all(q["confirmacion"] not in ("RECHAZADA", "REVISION") for q in d["personas"]))
            _exigir(correo(destino) == p["correo"] and bool(p["reto"]) is reenviar)
            if reenviar:
                _exigir(anterior and anterior == p.get("intento_contacto"), "Reenvío desactualizado")
            _exigir(p["contacto"] in ("PENDIENTE", "SIMULADO"))
            _exigir(caduca is None or type(caduca) is int)
            reto = opaco()
            p.update(reto=huella(reto), caduca=caduca, contacto="INCIERTO", intento_contacto=opaco())
            self._evento(d, i, "contacto", "INCIERTO")
        with self._tx(ref) as d:
            p = persona(d, i)
            _exigir(d["estado"] == "ABIERTA" and p["contacto"] == "INCIERTO" and p["reto"] == huella(reto))
            _exigir(p["confirmacion"] == "PENDIENTE" and correo(destino) == p["correo"])
            _exigir(all(q["confirmacion"] not in ("RECHAZADA", "REVISION") for q in d["personas"]))
            cuerpo = ("Confirma que esta dirección es propia y privada. "
                      "No implica consentimiento científico. TEST " + reto)
            if self._transportar(d, i, "contacto", cuerpo) == "SIMULADO":
                return reto

    @_publica
    def verificar(self, ref, i, remitente, reto, decision):
        with self._tx(ref) as d:
            p = persona(d, i)
            _exigir(d["estado"] == "ABIERTA" and p["confirmacion"] == "PENDIENTE")
            _exigir(p["contacto"] == "SIMULADO" and correo(remitente) == p["correo"]
                    and p["reto"] and isinstance(reto, str)
                    and hmac.compare_digest(huella(reto), p["reto"]), "Respuesta no válida")
            _exigir(p["caduca"] is None or time.time() < p["caduca"], "Referencia caducada")
            _exigir(decision in ("CONFIRMADA", "RECHAZADA", "REVISION"))
            p.update(confirmacion=decision, fecha=ahora(), evidencia=opaco(), reto=None)
            self._evento(d, i, "respuesta", decision)

    @_publica
    def corregir(self, ref, i, nuevo=None):
        with self._tx(ref) as d:
            p = persona(d, i)
            _exigir(d["estado"] in ("ABIERTA", "REVISADA") and not d["episodio"])
            _exigir(p["contacto"] not in ("ERROR", "INCIERTO"), "Conciliar el contacto antes de corregir")
            _exigir(p["confirmacion"] not in ("RECHAZADA", "REVISION"))
            d["estado"] = "ABIERTA"
            if nuevo is None:
                p.update(confirmacion="ERROR", reto=None, fecha=None, evidencia=None)
            else:
                _exigir(correo(nuevo) not in par(d))
                d["personas"][i - 1] = contacto(correo(nuevo))
                self._duplicado(d)
            self._evento(d, i, "correccion", "ERROR" if nuevo is None else "SUSTITUIDA")

    @_publica
    def revisar(self, ref, roles, modos, *, elegible, identidad):
        with self._tx(ref) as d:
            _exigir(d["estado"] == "ABIERTA" and confirmado(d))
            _exigir(roles in ("HM", "MH") and isinstance(modos, (tuple, list)) and len(modos) == 2)
            for p, rol, modo in zip(d["personas"], roles, modos):
                _exigir(modo in ("NUEVA", "EXISTENTE"))
                p.update(rol=rol, modo=modo, personal="PENDIENTE" if modo == "NUEVA" else "EXISTENTE")
            d["estado"] = "REVISADA" if elegible is True and identidad is True else "REVISION"
            d["revision"] = opaco()
            self._evento(d, 0, "revision", d["estado"])

    @_publica
    def emitir(self, ref, codigos=None):
        with self._tx(ref) as d:
            if d["episodio"]:
                return d["episodio"]
            _exigir(d["estado"] == "REVISADA" and confirmado(d))
            _exigir(codigos is None or isinstance(codigos, dict))
            seleccion = {p["rol"]: (p["modo"], (codigos or {}).get(i))
                         for i, p in enumerate(d["personas"], 1)}
            personales, invitaciones = e1.registrar(self.s, ref, seleccion, d["revision"])
            self._sincronizar(d)
            for p in d["personas"]:
                rol = p["rol"]
                self._secretos[p["iid"]] = invitaciones[rol]
                if rol in personales:
                    self._secretos[ref, rol] = personales[rol]
            return d["episodio"]

    def _comprobar(self, db, d, i, destino, episodio):
        p = persona(d, i)
        _exigir(d["estado"] == "EMITIDA" and confirmado(d) and episodio == d["episodio"])
        _exigir(correo(destino) == p["correo"] and p["vigente"] and not p.get("perdida"))
        iid, pid = e1.vigente(self.s, db, episodio, p["rol"])
        _exigir(iid == p["iid"])
        return p, pid

    def _mensaje(self, d, p, tipo):
        if tipo == "personal":
            valor = self._secretos.get((d["ref"], p["rol"]))
            _exigir(valor, "Código personal no recuperable. Revisar identidad")
            return valor
        _exigir(tipo in ("invitacion", "enlace"))
        _exigir(p["personal"] in ("EXISTENTE", "SIMULADO"), "Revise la entrega del código personal")
        if tipo == "invitacion":
            _exigir(p["enlace"] == "SIMULADO")
        codigo = self._secretos.get(p["iid"])
        _exigir(codigo and self.s._invitacion(codigo) == p["iid"], "Revisar reemisión individual")
        datos = sv.preparar_entrega_invitacion_test(
            self.c, relationship_id=d["episodio"], role_hm=p["rol"], codigo_invitacion=codigo)
        if tipo == "enlace":
            return ("Estudio A TEST para parejas heterosexuales H/M. Participación voluntaria. "
                    + datos["enlace_formulario_limpio"])
        return datos["codigo_invitacion_separado"]

    @_publica
    def preparar(self, ref, i, tipo, destino, episodio):
        with self._tx(ref) as d, self.s._lote_recepcion() as db:
            p, _ = self._comprobar(db, d, i, destino, episodio)
            _exigir(tipo in ("personal", "enlace", "invitacion") and p[tipo] == "PENDIENTE")
            self._mensaje(d, p, tipo)
            p[tipo] = "PREPARADA"
            self._evento(d, i, tipo, p[tipo])

    @_publica
    def enviar(self, ref, i, tipo, destino, episodio):
        # Reserva durable antes del efecto. Ningún reintento implícito tras una caída.
        with self._tx(ref) as d, self.s._lote_recepcion() as db:
            p, _ = self._comprobar(db, d, i, destino, episodio)
            _exigir(tipo in ("personal", "enlace", "invitacion") and p[tipo] == "PREPARADA")
            self._mensaje(d, p, tipo)
            intento = opaco()
            p[tipo], p["intento_" + tipo] = "INCIERTO", intento
            self._evento(d, i, tipo, "INCIERTO")
        with self._tx(ref) as d, self.s._lote_recepcion() as db:
            p, _ = self._comprobar(db, d, i, destino, episodio)
            _exigir(p[tipo] == "INCIERTO" and p["intento_" + tipo] == intento)
            cuerpo = self._mensaje(d, p, tipo)
            resultado = self._transportar(d, i, tipo, cuerpo)
            if resultado == "SIMULADO" and tipo != "enlace":
                self._secretos.pop(p["iid"] if tipo == "invitacion" else (ref, p["rol"]), None)
                return cuerpo  # entrega única al buzón privado ficticio en memoria

    @_publica
    def conciliar(self, ref, i, tipo, resultado, *, intento):
        with self._tx(ref) as d:
            p = persona(d, i)
            estados = {"contacto": "ABIERTA", "cierre": "CERRADA", "personal": "EMITIDA",
                       "enlace": "EMITIDA", "invitacion": "EMITIDA"}
            _exigir(estados.get(tipo) == d["estado"])
            _exigir(intento and p.get("intento_" + tipo) == intento, "Intento desactualizado")
            _exigir(p[tipo] in ("ERROR", "INCIERTO") and resultado in ("SIMULADO", "NO_ENVIADO"))
            if resultado == "SIMULADO":
                _exigir(p[tipo] == "INCIERTO")
                if tipo in ("personal", "invitacion"):
                    self._secretos.pop(p["iid"] if tipo == "invitacion" else (ref, p["rol"]), None)
            elif tipo == "contacto":
                p["reto"] = None
            p[tipo] = "PENDIENTE" if resultado == "NO_ENVIADO" else resultado
            self._evento(d, i, "conciliar_" + tipo, resultado)

    @_publica
    def revocar(self, ref, i, destino, episodio):
        # La autorización se conserva antes del asiento irreversible en el diario.
        with self._tx(ref) as d:
            p = persona(d, i)
            if not p.get("perdida"):
                with self.s._lote_recepcion() as db:
                    self._comprobar(db, d, i, destino, episodio)
                _exigir("INCIERTO" not in (p["enlace"], p["invitacion"], p["personal"]))
                _exigir(p["iid"] not in self._secretos)
                p["perdida"] = p["iid"]
                self._evento(d, i, "invitacion", "PERDIDA")
        with self._tx(ref) as d:
            p = persona(d, i)
            _exigir(d["estado"] == "EMITIDA" and episodio == d["episodio"])
            _exigir(correo(destino) == p["correo"] and p["perdida"] == p["iid"])
            e1.revocar_perdida(self.s, episodio, p["rol"], p["iid"])
            self._evento(d, i, "invitacion", "REVOCADA")

    @_publica
    def reemitir(self, ref, i, destino, episodio):
        with self._tx(ref) as d, self.s._lote_recepcion() as db:
            p = persona(d, i)
            _exigir(d["estado"] == "EMITIDA" and episodio == d["episodio"] and confirmado(d))
            _exigir(correo(destino) == p["correo"] and not p["vigente"])
            _exigir(p.get("perdida") == p["iid"], "Revocación ajena al proceso de pérdida")
            e1.exigir_perdida(self.s, db, episodio, p["rol"], p["iid"])
            _exigir(p["personal"] in ("SIMULADO", "EXISTENTE"), "Revisión de identidad pendiente")
            _exigir("INCIERTO" not in (p["enlace"], p["invitacion"]))
            _exigir(self.s.estado(episodio) in ("SIN_ENVIOS", "FALTA_INFORME"))
            fila = db.execute("SELECT person_id FROM invitaciones WHERE invitation_id=? AND "
                              "relationship_id=? AND revocada_utc IS NOT NULL AND NOT EXISTS "
                              "(SELECT 1 FROM envios WHERE invitation_id=?) AND NOT EXISTS "
                              "(SELECT 1 FROM consentimientos WHERE invitation_id=?)",
                              (p["iid"], episodio, p["iid"], p["iid"])).fetchone()
            _exigir(fila)
            nuevo = sv.reemitir_invitacion(self.s, episodio, fila[0], confirmada=True)
            iid, _ = e1.vigente(self.s, db, episodio, p["rol"])
            e1.registrar_cambio(self.s, db, p["iid"], iid)
            self._secretos[iid] = nuevo["codigo_invitacion"]
            p.update(iid=iid, vigente=True, invitacion="PENDIENTE", perdida=None)
            self._evento(d, i, "invitacion", "REEMITIDA")

    @_publica
    def finalizar(self, ref, *, cancelar):
        with self._tx(ref) as d:
            _exigir(type(cancelar) is bool and not d["tareas"])
            if not cancelar:
                _exigir(d.get("control") not in ("RETIRADA", "REVISION", "REVISION_Q14"))
                _exigir(d["estado"] == "EMITIDA" and all(
                    p["vigente"] and not p.get("perdida") and p["invitacion"] == "SIMULADO"
                    and p["personal"] in ("SIMULADO", "EXISTENTE")
                    for p in d["personas"]))
            tareas(d, "CANCELADA" if cancelar else "CERRADA")
            self._evento(d, 0, "disposicion", d["estado"])
        if cancelar:
            self.anular_pendientes(ref)

    @_publica
    def anular_pendientes(self, ref):
        with self._tx(ref) as d:
            _exigir(d["estado"] == "CANCELADA")
            for p in d["personas"]:
                if p.get("vigente") and p["invitacion"] != "SIMULADO":
                    sv.revocar_invitacion(self.s, invitation_id=p["iid"], confirmada=True, solo_sin_uso=True)

    @_publica
    def cierre_neutral(self, ref, i, destino):
        with self._tx(ref) as d:
            p = persona(d, i)
            _exigir(d["estado"] == "CERRADA" and p["cierre"] == "PENDIENTE" and p["vigente"])
            _exigir(correo(destino) == p["correo"])
            intento = opaco()
            p.update(cierre="INCIERTO", intento_cierre=intento)
            self._evento(d, i, "cierre", "INCIERTO")
        with self._tx(ref) as d, self.s._lote_recepcion() as db:
            p = persona(d, i)
            _exigir(d["estado"] == "CERRADA" and p["cierre"] == "INCIERTO" and p["intento_cierre"] == intento)
            iid, _ = e1.vigente(self.s, db, d["episodio"], p["rol"])
            _exigir(iid == p["iid"])
            self._transportar(d, i, "cierre", "Gestión TEST finalizada. Gracias.")
