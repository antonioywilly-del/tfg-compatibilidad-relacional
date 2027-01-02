"""Seis componentes independientes para ejercitar los pliegues y el sello E3."""
from datetime import datetime, timezone
import json

from tfg.custodia import demo_test, flujo_test
from tfg.custodia.store import _exigir
from tfg.compatibility.f4_hm import cargar_paquete_hm
from .contrato import ficticia
from .registro import abrir


def demo(raiz):
    form, manifest, spec = demo_test._construir_formulario_y_manifiesto(form_id="TEST-E0-SIMULADO")
    respuestas = []
    with abrir(raiz, nueva=True) as a:
        for n in range(1, 7):
            solicitud = ficticia(n)
            ref = a.importar(json.dumps(solicitud))
            for i, destino in enumerate(solicitud["correos"], 1):
                reto = a.solicitar(ref, i, destino)
                a.verificar(ref, i, destino, reto, "CONFIRMADA")
            a.revisar(ref, "HM", ("NUEVA", "NUEVA"), elegible=True, identidad=True)
            episodio = a.emitir(ref)
            for i, destino in enumerate(solicitud["correos"], 1):
                for tipo in ("personal", "enlace", "invitacion"):
                    a.preparar(ref, i, tipo, destino, episodio)
                    codigo = a.enviar(ref, i, tipo, destino, episodio)
                respuestas.append(demo_test._respuesta_completa(
                    spec, manifest["question_ids"], response_id=f"SINTETICA-{n}-{i}",
                    codigo_invitacion=codigo, timestamp_creacion=datetime.now(timezone.utc).replace(microsecond=0),
                    variante=len(respuestas), ras_nivel=2 if i == 1 else 5))
            a.finalizar(ref, cancelar=False)
        lote = {"formulario": form, "manifiesto": manifest, "paginas": [{"responses": respuestas}]}
        salida = a.c.dir_exportaciones / "e0_test"
        flujo_test.ejecutar_test(a.s, a.c.informes, lote, salida, entorno_esperado="TEST")
        ds = cargar_paquete_hm(salida, sesion_custodia=a.s)
        _exigir(ds.sello_verificado and len(ds.filas_x) == 6 and ds.participantes_reales == 0)
        return dict(solicitudes=len(a.panel()), respuestas=len(respuestas), filas_f4=len(ds.filas_x),
                    sello_verificado=ds.sello_verificado, reales=ds.participantes_reales)
