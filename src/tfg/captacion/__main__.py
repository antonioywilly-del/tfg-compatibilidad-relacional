"""Consola privada de ensayo. No se aceptan secretos como argumentos."""
import getpass
import json
import sys
import warnings

from tfg.custodia.store import ErrorCustodia, _exigir
from .contrato import ficticia
from .registro import abrir


def privado(texto):
    _exigir(sys.stdin.isatty() and sys.stdout.isatty())
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        return getpass.getpass(texto + " > ")


def si(texto):
    return input(texto + " [SI] > ") == "SI"


def accion(a, op, buzon):
    if op == "importar":
        print(a.importar(privado("Solicitud JSON v1")))
        return
    if op == "ejemplo":
        n = int(input("Número positivo > "))
        print(a.importar(json.dumps(ficticia(n))))
        return
    filas = a.panel()
    print("Solicitudes", len(filas))
    for j, fila in enumerate(filas, 1):
        print(j, json.dumps(fila, ensure_ascii=False))
    if op == "panel":
        return
    j = int(input("Número de solicitud > "))
    _exigir(1 <= j <= len(filas))
    d = filas[j - 1]
    ref = d["ref"]
    if op == "historial":
        print(a.historial(ref))
        return
    if op == "revisar":
        roles = input("Roles de 1 y 2 [HM/MH] > ")
        modos = [input(f"Persona {i} [NUEVA/EXISTENTE] > ") for i in (1, 2)]
        a.revisar(ref, roles, modos, elegible=si("¿Todos los criterios comprobados?"),
                  identidad=si("¿Identidades seudónimas revisadas y distintas?"))
        return
    if op == "emitir":
        codigos = {i: privado(f"Código personal de {i}") for i, p in enumerate(d["personas"], 1)
                   if p["personal"] == "EXISTENTE"}
        _exigir(si("¿Registrar o recuperar episodio TEST?"))
        print("Episodio", a.emitir(ref, codigos))
        return
    if op in ("cancelar", "cerrar", "anular"):
        _exigir(si("¿Confirmar operación y revisar tareas de supresión?"))
        if op == "anular":
            a.anular_pendientes(ref)
        else:
            a.finalizar(ref, cancelar=op == "cancelar")
        return
    i = int(input("Destinatario [1/2] > "))
    _exigir(i in (1, 2))
    persona = d["personas"][i-1]
    if op == "error":
        a.corregir(ref, i)
        return
    if op == "conciliar":
        tipo = input("Mensaje [contacto/personal/enlace/invitacion/cierre] > ")
        _exigir(si("¿Resultado individual verificado?"))
        a.conciliar(ref, i, tipo, input("Resultado [SIMULADO/NO_ENVIADO] > "),
                    intento=persona.get("intento_" + tipo))
        return
    destino = privado("Dirección TEST individual")
    if op == "sustituir":
        a.corregir(ref, i, destino)
    elif op in ("solicitar", "reenviar"):
        buzon[ref, i] = a.solicitar(ref, i, destino, reenviar=op == "reenviar",
                                   anterior=persona["intento_contacto"])
    elif op == "verificar":
        _exigir(si("¿Respuesta del buzón individual simulado comprobada?"))
        reto = buzon.get((ref, i)) or privado("Referencia individual")
        a.verificar(ref, i, destino, reto, input("CONFIRMADA/RECHAZADA/REVISION > "))
        buzon.pop((ref, i), None)
    elif op == "neutral":
        a.cierre_neutral(ref, i, destino)
    elif op in ("preparar", "enviar", "revocar", "reemitir"):
        rid = input("Referencia completa del episodio revisado > ")
        _exigir(si("¿Destinatario, vigencia e instancia TEST verificados?"))
        if op in ("revocar", "reemitir"):
            _exigir(si("¿Pérdida individual comprobada y sin envío incierto?"))
            getattr(a, op)(ref, i, destino, rid)
        else:
            tipo = input("Mensaje [personal/enlace/invitacion] > ")
            mostrar = op == "enviar" and tipo == "personal" and si(
                "¿Mostrar una vez solo a esta persona en consola privada sin grabación?")
            valor = getattr(a, op)(ref, i, tipo, destino, rid)
            if mostrar and valor:
                print(valor)
    else:
        raise ErrorCustodia("Opción desconocida")


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    try:
        if not args:
            args = [input("TEST [nueva/abrir/demo] > "), input("Raíz absoluta externa > ")]
        _exigir(len(args) == 2 and args[0] in ("nueva", "abrir", "demo"))
        if args[0] == "demo":
            from .demo import demo
            print(json.dumps(demo(args[1])))
            return 0
        with abrir(args[1], nueva=args[0] == "nueva") as a:
            buzon = {}
            while True:
                print("TEST · ejemplo importar panel historial solicitar reenviar verificar error sustituir\n"
                      "revisar emitir preparar enviar conciliar revocar reemitir cancelar anular cerrar neutral salir")
                op = input("> ")
                if op == "salir":
                    return 0
                try:
                    accion(a, op, buzon)
                except (ErrorCustodia, ValueError):
                    print("Operación bloqueada. Consulte panel e historial antes de continuar.")
    except (Exception, KeyboardInterrupt):
        print("Sesión interrumpida. Verifique la instancia TEST y concilie operaciones pendientes.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
