"""Punto de entrada único del gestor operativo de custodia TFG (entorno TEST).

Ofrece dos modos sobre los mismos servicios operativos (servicios.py):
- Menú interactivo en español para PowerShell/consola en Windows.
- Subcomandos CLI equivalentes para ejecución y verificación reproducible.

Prohíbe explícitamente entorno REAL/PRODUCCION, claves incrustadas y conexión a Google.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import getpass
import json
from pathlib import Path
import sys
from typing import Any, Callable

from . import config as cfg_mod
from . import consultas
from . import demo_test
from . import seguridad
from . import servicios
from .store import Custodia, ErrorCustodia


def _corto(identificador: str | None) -> str:
    if not identificador:
        return "-"
    return identificador[:12] + "…" if len(identificador) > 12 else identificador


def _json_limpio(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, default=str)


def _leer_secreto_consola(prompt: str) -> str:
    """Lee un código sensible sin mostrarlo en pantalla en consolas interactivas."""
    if sys.stdin is not None and sys.stdin.isatty():
        return getpass.getpass(prompt)
    return sys.stdin.readline()


def _leer_fecha_opcional(texto: str) -> datetime | None:
    limpio = texto.strip()
    if not limpio:
        return None
    try:
        dt = datetime.fromisoformat(limpio.replace("Z", "+00:00"))
    except ValueError:
        raise ErrorCustodia(
            "Formato de fecha inválido. Use ISO 8601 con zona horaria (p. ej. 2026-12-28T12:00:00Z)."
        ) from None
    if dt.utcoffset() is None:
        raise ErrorCustodia("La fecha debe incluir zona horaria explícita (p. ej. Z o +01:00).")
    return dt


# ---------------------------------------------------------------------------
# Interfaz de menú interactivo en español (PowerShell / consola Windows)
# ---------------------------------------------------------------------------


class MenuCustodia:
    """Consola interactiva de custodia TEST. Delega toda la lógica en servicios.py."""

    def __init__(
        self,
        *,
        input_fn: Callable[[str], str] = input,
        secret_input_fn: Callable[[str], str] | None = None,
        output_fn: Callable[[str], None] = print,
        config_inicial: cfg_mod.ConfigCustodia | None = None,
        ruta_config_inicial: Path | None = None,
    ) -> None:
        self._input = input_fn
        self._secret_input = (
            secret_input_fn
            if secret_input_fn is not None
            else (_leer_secreto_consola if input_fn is input else input_fn)
        )
        self._out = output_fn
        self.config: cfg_mod.ConfigCustodia | None = config_inicial
        self.ruta_config: Path | None = ruta_config_inicial
        self.sesion: Custodia | None = None
        if (
            config_inicial is not None
            and config_inicial.es_operativo()
            and config_inicial.base.is_file()
            and config_inicial.diario.is_file()
        ):
            self.sesion = servicios.abrir_custodia(config_inicial)

    def cerrar(self) -> None:
        if self.sesion is not None:
            try:
                self.sesion.cerrar()
            except ErrorCustodia:
                pass
            self.sesion = None

    def _linea(self, texto: str = "") -> None:
        self._out(texto)

    def _pedir(self, mensaje: str, *, defecto: str | None = None) -> str:
        etiqueta = f"{mensaje} [{defecto}]: " if defecto is not None else f"{mensaje}: "
        valor = self._input(etiqueta).lstrip("\ufeff").strip()
        return valor if valor else (defecto or "")

    def _pedir_secreto(self, mensaje: str) -> str:
        return self._secret_input(f"{mensaje} (entrada oculta): ").lstrip("\ufeff").strip()

    def _confirmar(self, pregunta: str) -> bool:
        resp = self._input(f"{pregunta} [s/N]: ").lstrip("\ufeff").strip().casefold()
        return resp in ("s", "si", "sí")

    def _exigir_sesion(self) -> tuple[Custodia, cfg_mod.ConfigCustodia]:
        if self.sesion is None or self.config is None:
            raise ErrorCustodia(
                "No hay ninguna custodia abierta. Use la opción 1 para abrir o inicializar una custodia TEST."
            )
        return self.sesion, self.config

    def _seleccionar_de_lista(
        self,
        elementos: list[dict[str, Any]],
        clave_id: str,
        formateador: Callable[[dict[str, Any]], str],
        etiqueta: str,
        *,
        permitir_vacio: bool = False,
    ) -> str | None:
        if not elementos:
            self._linea(f"No hay {etiqueta} disponibles.")
            return None
        for idx, elem in enumerate(elementos, start=1):
            self._linea(f"  [{idx}] {formateador(elem)}")
        ayuda = "Número o ID (vacío para cancelar)" if not permitir_vacio else "Número o ID (vacío para omitir)"
        eleccion = self._pedir(ayuda)
        if not eleccion:
            return None
        if eleccion.isdigit():
            num = int(eleccion)
            if 1 <= num <= len(elementos):
                return str(elementos[num - 1][clave_id])
            raise ErrorCustodia("Número de selección fuera de rango.")
        coincidencias = [
            str(e[clave_id]) for e in elementos if str(e[clave_id]).startswith(eleccion)
        ]
        if len(coincidencias) == 1:
            return coincidencias[0]
        if len(coincidencias) > 1:
            raise ErrorCustodia("El prefijo coincide con varios registros; indique más caracteres o el número.")
        return eleccion

    def _mostrar_cabecera(self) -> None:
        estado = "ABIERTA" if self.sesion is not None else "SIN ABRIR"
        entorno_lbl = self.config.entorno if self.config is not None else cfg_mod.ENTORNO_TEST
        contrato_lbl = self.config.version_contrato if self.config is not None else cfg_mod.CONTRATO_VERSION
        ubicacion = str(self.config.base) if self.config is not None else "ninguna"
        self._linea("")
        self._linea("=" * 72)
        self._linea(f"GESTOR DE CUSTODIA TFG — {entorno_lbl}")
        self._linea("Entornos ficticios TEST / PREPRODUCCION | PRODUCCION bloqueada")
        self._linea("=" * 72)
        self._linea(f"Sesión: {estado} | Contrato: {contrato_lbl}")
        self._linea(f"Base activa: {ubicacion}")
        self._linea("-" * 72)
        self._linea(" 1. Abrir o inicializar custodia")
        self._linea(" 2. Gestión de participantes")
        self._linea(" 3. Gestión de parejas y episodios")
        self._linea(" 4. Invitaciones y consentimientos")
        self._linea(" 5. Recibir lote ficticio")
        self._linea(" 6. Panel de seguimiento")
        self._linea(" 7. Incidencias y revisiones")
        self._linea(" 8. Retiradas y propagaciones")
        self._linea(" 9. Procesar y exportar datasets")
        self._linea("10. Copias y restauración")
        self._linea("11. Consultar vigencia de una exportación")
        self._linea("12. Ayuda / diagnóstico")
        self._linea("13. Google Forms · TEST / PREPRODUCCION")
        self._linea("14. Entornos, preproducción y seguridad (P3-A)")
        self._linea(" 0. Salir")
        self._linea("-" * 72)

    def ejecutar(self) -> int:
        try:
            while True:
                self._mostrar_cabecera()
                try:
                    opcion = self._pedir("Seleccione una opción")
                except EOFError:
                    self._linea("Fin de entrada detectado. Cerrando sesión TEST.")
                    break
                if opcion == "0":
                    self._linea("Cerrando sesión y saliendo del gestor de custodia TEST.")
                    break
                acciones = {
                    "1": self._menu_sesion,
                    "2": self._menu_participantes,
                    "3": self._menu_parejas_episodios,
                    "4": self._menu_invitaciones_consentimientos,
                    "5": self._menu_recibir_lote,
                    "6": self._menu_panel,
                    "7": self._menu_incidencias,
                    "8": self._menu_retiradas,
                    "9": self._menu_exportar,
                    "10": self._menu_copias,
                    "11": self._menu_vigencia,
                    "12": self._menu_diagnostico,
                    "13": self._menu_google_forms_test,
                    "14": self._menu_entornos_seguridad,
                }
                handler = acciones.get(opcion)
                if handler is None:
                    self._linea("Opción no reconocida. Introduzca un número del 0 al 14.")
                    continue
                try:
                    handler()
                except ErrorCustodia as err:
                    self._linea(f"\n[AVISO DE CUSTODIA] {err}")
                except EOFError:
                    self._linea("\nFin de entrada detectado. Cerrando sesión TEST.")
                    break
                except KeyboardInterrupt:
                    self._linea(
                        "\nOperación interrumpida por el usuario. Si había pasos previos ya "
                        "confirmados (p. ej. inicialización o recepción de lote), esos cambios "
                        "persisten; consulte el panel (opción 6) o el diagnóstico (opción 12) "
                        "para verificar el estado actual."
                    )
                except Exception:
                    self._linea(
                        "\n[ERROR] No se pudo completar la operación. "
                        "Revise los datos introducidos o el diagnóstico (opción 12)."
                    )
        except KeyboardInterrupt:
            self._linea("\nInterrupción recibida. Cerrando sesión de custodia TEST.")
        finally:
            self.cerrar()
        return 0

    # --- Opción 1: Abrir o inicializar custodia ---

    def _menu_sesion(self) -> None:
        self._linea("\n--- 1. Abrir o inicializar custodia TEST ---")
        self._linea(" a. Inicializar nueva custodia TEST (asistente desde carpeta raíz externa)")
        self._linea(" b. Inicializar nueva custodia TEST (rutas individuales)")
        self._linea(" c. Abrir custodia TEST existente desde archivo JSON de configuración")
        self._linea(" d. Abrir custodia TEST existente indicando rutas")
        self._linea(" e. Ver plantilla de configuración sin datos ni claves")
        self._linea(" f. Cerrar sesión actual")
        self._linea(" 0. Volver")
        sub = self._pedir("Elija una acción").casefold()
        if sub in ("", "0"):
            return
        if sub == "a":
            self._asistente_inicializar_raiz()
        elif sub == "b":
            self._asistente_inicializar_individual()
        elif sub == "c":
            ruta = self._pedir("Ruta absoluta del archivo JSON de configuración TEST")
            if not ruta:
                return
            conf = cfg_mod.cargar_configuracion(ruta)
            self._abrir_y_activar(conf, Path(ruta).resolve())
        elif sub == "d":
            conf = self._pedir_rutas_config(nueva=False)
            if conf is None:
                return
            self._abrir_y_activar(conf, None)
        elif sub == "e":
            self._linea(_json_limpio(cfg_mod.plantilla_configuracion()))
        elif sub == "f":
            self.cerrar()
            self.config = None
            self.ruta_config = None
            self._linea("Sesión cerrada correctamente.")
        else:
            self._linea("Subopción no válida.")

    def _asistente_inicializar_raiz(self) -> None:
        self._linea("\nAsistente de nueva custodia TEST (carpeta raíz absoluta externa a Git y OneDrive).")
        entorno = self._pedir("Entorno de operación (solo se admite TEST)", defecto="TEST")
        cfg_mod.validar_entorno_test(entorno)
        raiz = self._pedir("Carpeta raíz externa nueva o preparada (p. ej. C:\\CustodiaTFG_TEST\\sesion_01)")
        if not raiz:
            self._linea("Operación cancelada.")
            return
        zona = self._pedir("Zona horaria (UTC / Europe/Madrid / Atlantic/Canary)", defecto="UTC")
        aviso = self._pedir("Versión de aviso TEST por defecto", defecto="TEST-1")
        usar_archivo_clave = self._confirmar("¿Usar archivo de clave externa dedicado de 32 bytes?")
        generar_clave = False
        if usar_archivo_clave:
            generar_clave = self._confirmar("¿Generar automáticamente una clave aleatoria nueva de 32 bytes?")
        conf = cfg_mod.construir_config_desde_raiz(
            raiz,
            usar_archivo_clave=usar_archivo_clave,
            zona_horaria=zona,
            version_aviso_defecto=aviso,
        )
        ruta_cfg = Path(raiz).resolve() / "config_custodia_test.json"
        self._linea("\nResumen de rutas separadas propuestas:")
        for k, v in conf.to_dict().items():
            self._linea(f"  {k}: {v}")
        self._linea(f"  archivo_config_json: {ruta_cfg}")
        if not self._confirmar("¿Inicializar esta custodia TEST?"):
            self._linea("Inicialización cancelada.")
            return
        res = servicios.inicializar_custodia(
            conf,
            generar_clave=generar_clave,
            ruta_config_json=ruta_cfg,
        )
        self._linea(f"\nCustodia TEST creada correctamente. Contrato: {res['version_contrato']}")
        self._linea(f"Configuración guardada en: {res['config_guardada_en']}")
        self._linea(res["aviso_seguridad"])
        self._abrir_y_activar(conf, ruta_cfg)

    def _pedir_rutas_config(self, *, nueva: bool) -> cfg_mod.ConfigCustodia | None:
        entorno = self._pedir("Entorno de operación (solo TEST)", defecto="TEST")
        cfg_mod.validar_entorno_test(entorno)
        base = self._pedir("Ruta absoluta de base SQLite principal")
        diario = self._pedir("Ruta absoluta del diario de protección (carpeta distinta, mismo volumen)")
        informes = self._pedir("Ruta absoluta de base SQLite de informes (carpeta distinta, mismo volumen)")
        clave = self._pedir("Ruta absoluta del archivo de clave de 32 bytes (vacío para usar TFG_CUSTODIA_HMAC_HEX)")
        copias = self._pedir("Directorio absoluto para copias firmadas")
        lotes = self._pedir("Directorio absoluto para lotes JSON ficticios")
        exportaciones = self._pedir("Directorio absoluto para exportaciones")
        if not all((base, diario, informes, copias, lotes, exportaciones)):
            self._linea("Faltan rutas obligatorias. Operación cancelada.")
            return None
        zona = self._pedir("Zona horaria (UTC / Europe/Madrid / Atlantic/Canary)", defecto="UTC")
        aviso = self._pedir("Versión de aviso TEST", defecto="TEST-1")
        return cfg_mod.ConfigCustodia(
            entorno="TEST",
            base=Path(base),
            diario=Path(diario),
            informes=Path(informes),
            archivo_clave=Path(clave) if clave else None,
            dir_copias=Path(copias),
            dir_lotes=Path(lotes),
            dir_exportaciones=Path(exportaciones),
            zona_horaria=zona,
            version_aviso_defecto=aviso,
        )

    def _asistente_inicializar_individual(self) -> None:
        conf = self._pedir_rutas_config(nueva=True)
        if conf is None:
            return
        generar_clave = False
        if conf.archivo_clave is not None and not conf.archivo_clave.exists():
            generar_clave = self._confirmar("El archivo de clave no existe. ¿Generar clave aleatoria de 32 bytes?")
        ruta_cfg_txt = self._pedir("Ruta externa donde guardar el JSON de configuración (vacío para omitir)")
        ruta_cfg = Path(ruta_cfg_txt) if ruta_cfg_txt else None
        if not self._confirmar("¿Confirmar inicialización de custodia TEST?"):
            self._linea("Cancelado.")
            return
        res = servicios.inicializar_custodia(conf, generar_clave=generar_clave, ruta_config_json=ruta_cfg)
        self._linea(f"\nCustodia TEST creada. Integridad OK: {res['integridad']['integridad_ok']}")
        self._abrir_y_activar(conf, ruta_cfg.resolve() if ruta_cfg else None)

    def _abrir_y_activar(self, conf: cfg_mod.ConfigCustodia, ruta_cfg: Path | None) -> None:
        nueva_sesion = servicios.abrir_custodia(conf)
        self.cerrar()
        self.sesion = nueva_sesion
        self.config = conf
        self.ruta_config = ruta_cfg
        est = consultas.estado_sesion(nueva_sesion)
        self._linea(
            f"\nSesión TEST abierta | Entorno: {conf.entorno} | Contrato: {conf.version_contrato} | "
            f"Integridad: {'OK' if est['integridad_ok'] else 'REVISAR'} | "
            f"Revisión: {est['revision']} | Secuencia diario: {est['secuencia_diario']}"
        )

    # --- Opción 2: Gestión de participantes ---

    def _menu_participantes(self) -> None:
        sesion, _ = self._exigir_sesion()
        self._linea("\n--- 2. Gestión de participantes (seudónimos, sin datos identificativos) ---")
        self._linea(" a. Dar de alta persona nueva y generar código personal")
        self._linea(" b. Reconocer persona existente mediante su código personal")
        self._linea(" c. Listar participantes registrados")
        self._linea(" 0. Volver")
        sub = self._pedir("Elija una acción").casefold()
        if sub in ("", "0"):
            return
        if sub == "a":
            if not self._confirmar("¿Dar de alta un nuevo participante ficticio TEST?"):
                return
            res = servicios.alta_participante(sesion)
            self._linea("\nAlta completada:")
            self._linea(f"  ID interno (seudónimo): {res['person_id']}")
            self._linea(f"  CÓDIGO PERSONAL (mostrar UNA vez): {res['codigo_personal']}")
            self._linea(f"  Nota: {res['nota_codigo_unico']}")
            self._linea(f"  Identidad: {res['aviso_identidad']}")
        elif sub == "b":
            codigo = self._pedir_secreto("Introduzca el código personal (P-XXXX-XXXX-XXXX-XXXX)")
            if not codigo:
                return
            det = servicios.reconocer_participante(sesion, codigo)
            self._linea("\nParticipante reconocido (NO se ha creado una segunda identidad):")
            self._linea(
                f"  ID interno: {det['person_id']} | Estado: {det['estado']} | "
                f"Rol fijado: {det['rol_fijado'] or 'sin asignar'} | Episodios: {len(det['episodios'])}"
            )
            for ep in det["episodios"]:
                self._linea(
                    f"    - Episodio {ep['relationship_id']} (rol {ep['role_hm']}) -> {ep['estado']}"
                )
            self._linea(f"  Aviso: {det['aviso_identidad']}")
        elif sub == "c":
            filas = servicios.listar_participantes(sesion)
            if not filas:
                self._linea("No hay participantes registrados todavía.")
                return
            self._linea(f"\nTotal de participantes: {len(filas)}")
            for idx, p in enumerate(filas, start=1):
                self._linea(
                    f"  [{idx}] {p['person_id']} | rol={p['rol_fijado'] or '-'} | "
                    f"episodios={p['num_episodios']} | estado={p['estado']}"
                )
        else:
            self._linea("Subopción no válida.")

    # --- Opción 3: Gestión de parejas y episodios ---

    def _menu_parejas_episodios(self) -> None:
        sesion, _ = self._exigir_sesion()
        self._linea("\n--- 3. Gestión de parejas y episodios (roles explícitos H/M · DEC-072) ---")
        self._linea(" a. Registrar nuevo episodio (vincular participante H y participante M)")
        self._linea(" b. Listar pares canónicos (y control Q14)")
        self._linea(" c. Listar episodios")
        self._linea(" d. Consultar detalle seguro de un episodio")
        self._linea(" 0. Volver")
        sub = self._pedir("Elija una acción").casefold()
        if sub in ("", "0"):
            return
        if sub == "a":
            participantes = servicios.listar_participantes(sesion)
            if len(participantes) < 2:
                raise ErrorCustodia("Se necesitan al menos dos participantes registrados para crear un episodio.")
            self._linea("\nSeleccione participante en posición H:")
            pid_h = self._seleccionar_de_lista(
                participantes,
                "person_id",
                lambda p: f"{p['person_id']} (rol={p['rol_fijado'] or '-'}, ep={p['num_episodios']}, {p['estado']})",
                "participantes",
            )
            if not pid_h:
                return
            self._linea("\nSeleccione participante en posición M:")
            pid_m = self._seleccionar_de_lista(
                participantes,
                "person_id",
                lambda p: f"{p['person_id']} (rol={p['rol_fijado'] or '-'}, ep={p['num_episodios']}, {p['estado']})",
                "participantes",
            )
            if not pid_m:
                return
            if not self._confirmar(f"¿Registrar episodio H={_corto(pid_h)} / M={_corto(pid_m)} y emitir invitaciones?"):
                return
            res = servicios.registrar_episodio(sesion, pid_h, pid_m)
            self._linea("\nEpisodio registrado:")
            self._linea(f"  ID de episodio: {res['relationship_id']}")
            self._linea(f"  ID de par:      {res['pair_id']} (episodios en par: {res['episodios_en_par']})")
            self._linea(f"  Estado actual:  {res['estado']}")
            if res["aviso_q14"]:
                self._linea(f"  [Q14] {res['aviso_q14']}")
            self._linea("  CÓDIGOS DE INVITACIÓN (se muestran UNA sola vez; entregar separados del enlace):")
            if self.config is not None and self.config.google_form_url:
                self._linea(f"  Enlace limpio del formulario TEST (sin código): {self.config.google_form_url}")
            self._linea(f"    - Rol H ({res['miembros']['H']}): {res['invitaciones_emitidas']['H']}")
            self._linea(f"    - Rol M ({res['miembros']['M']}): {res['invitaciones_emitidas']['M']}")
            self._linea(f"  Instrucciones: {res['instrucciones_entrega']}")
        elif sub == "b":
            pares = servicios.listar_pares(sesion)
            if not pares:
                self._linea("No hay pares registrados.")
                return
            for idx, par in enumerate(pares, start=1):
                marca = " [REVISION_Q14]" if par["en_q14"] else ""
                self._linea(
                    f"  [{idx}] par={par['pair_id']} | personas=({_corto(par['person_a_id'])}, "
                    f"{_corto(par['person_b_id'])}) | episodios={par['num_episodios']}{marca}"
                )
        elif sub == "c":
            eps = servicios.listar_episodios(sesion)
            if not eps:
                self._linea("No hay episodios registrados.")
                return
            for idx, ep in enumerate(eps, start=1):
                self._linea(
                    f"  [{idx}] {ep['relationship_id']} | estado={ep['estado']} | "
                    f"H={_corto(ep['miembro_h'])} M={_corto(ep['miembro_m'])} | "
                    f"envíos={ep['total_envios']} | inc_abiertas={ep['incidencias_abiertas']}"
                )
        elif sub == "d":
            self._consultar_episodio_interactivo(sesion)
        else:
            self._linea("Subopción no válida.")

    def _consultar_episodio_interactivo(self, sesion: Custodia) -> None:
        eps = servicios.listar_episodios(sesion)
        rid = self._seleccionar_de_lista(
            eps,
            "relationship_id",
            lambda e: f"{e['relationship_id']} | estado={e['estado']} | envíos={e['total_envios']}",
            "episodios",
        )
        if not rid:
            return
        det = servicios.consultar_episodio(sesion, rid)
        self._linea(f"\nDetalle seguro del episodio {det['relationship_id']}:")
        self._linea(
            f"  Par: {det['pair_id']} | Estado backend: {det['estado']} | "
            f"Q14: {'SÍ' if det['en_q14'] else 'NO'} | Retirado: {'SÍ' if det['retirado'] else 'NO'} | "
            f"Cuarentena: {'SÍ' if det['en_cuarentena'] else 'NO'}"
        )
        self._linea(f"  Nota: {det['nota_elegibilidad']}")
        for rol in ("H", "M"):
            m = det["miembros"][rol]
            self._linea(f"  Miembro {rol}: {m['person_id']} | envíos={m['total_envios']}")
            for inv in m["invitaciones"]:
                self._linea(
                    f"    - Invitación {inv['invitation_id']} | estado={inv['estado_invitacion']} | "
                    f"consentimiento={inv['estado_consentimiento']} (v={inv['version_consentimiento'] or '-'}) | "
                    f"envíos={inv['num_envios']}"
                )
        if det["incidencias"]:
            self._linea("  Incidencias asociadas:")
            for inc in det["incidencias"]:
                self._linea(
                    f"    - {inc['incident_id']} [{inc['tipo']}] estado={inc['estado']} | {inc['motivo_sanitizado']}"
                )
        if det["retiradas_que_afectan"]:
            self._linea("  Retiradas que bloquean este episodio:")
            for ret in det["retiradas_que_afectan"]:
                self._linea(
                    f"    - {ret['withdrawal_id']} alcance={ret['alcance']} persona={_corto(ret['person_id'])}"
                )

    # --- Opción 4: Invitaciones y consentimientos ---

    def _menu_invitaciones_consentimientos(self) -> None:
        sesion, config = self._exigir_sesion()
        self._linea("\n--- 4. Invitaciones y consentimientos ---")
        self._linea(" a. Listar invitaciones (sin revelar códigos)")
        self._linea(" b. Revocar invitación abierta")
        self._linea(" c. Reemitir invitación (tras revocación)")
        self._linea(" d. Consultar consentimientos por episodio o invitación")
        self._linea(" e. Simular consentimiento (SOLO_SIMULACION_TEST)")
        self._linea(" 0. Volver")
        sub = self._pedir("Elija una acción").casefold()
        if sub in ("", "0"):
            return
        if sub == "a":
            invs = servicios.listar_invitaciones(sesion)
            if not invs:
                self._linea("No hay invitaciones registradas.")
                return
            for idx, i in enumerate(invs, start=1):
                self._linea(
                    f"  [{idx}] inv={i['invitation_id']} | ep={_corto(i['relationship_id'])} | "
                    f"rol={i['role_hm']} | estado={i['estado_invitacion']} | "
                    f"consent={i['estado_consentimiento']} | envíos={i['num_envios']}"
                )
        elif sub == "b":
            vigentes = servicios.listar_invitaciones(sesion, solo_vigentes=True)
            inv_id = self._seleccionar_de_lista(
                vigentes,
                "invitation_id",
                lambda i: (
                    f"inv={i['invitation_id']} | ep={_corto(i['relationship_id'])} | "
                    f"rol={i['role_hm']} | persona={_corto(i['person_id'])}"
                ),
                "invitaciones vigentes",
            )
            if not inv_id:
                return
            if not self._confirmar(f"¿Revocar definitivamente la invitación {inv_id}?"):
                self._linea("Revocación cancelada.")
                return
            res = servicios.revocar_invitacion(sesion, invitation_id=inv_id, confirmada=True)
            self._linea(f"\n{res['aviso']}")
        elif sub == "c":
            eps = servicios.listar_episodios(sesion)
            rid = self._seleccionar_de_lista(
                eps,
                "relationship_id",
                lambda e: f"{e['relationship_id']} | estado={e['estado']} | H={_corto(e['miembro_h'])} M={_corto(e['miembro_m'])}",
                "episodios",
            )
            if not rid:
                return
            det = servicios.consultar_episodio(sesion, rid)
            rol = self._pedir("¿Para qué rol desea reemitir? (H/M)").upper()
            if rol not in ("H", "M"):
                raise ErrorCustodia("Debe indicar H o M.")
            pid = det["miembros"][rol]["person_id"]
            if not self._confirmar(f"¿Emitir una invitación nueva para rol {rol} en episodio {_corto(rid)}?"):
                return
            res = servicios.reemitir_invitacion(sesion, rid, pid, confirmada=True)
            self._linea("\nNueva invitación emitida (se muestra UNA sola vez; entregar separada del enlace):")
            if config.google_form_url:
                self._linea(f"  Enlace limpio del formulario TEST (sin código): {config.google_form_url}")
            self._linea(f"  Episodio: {res['relationship_id']} | Rol: {res['role_hm']}")
            self._linea(f"  NUEVO CÓDIGO DE INVITACIÓN: {res['codigo_invitacion']}")
            self._linea(f"  Nota: {res['nota_codigo_unico']}")
            self._linea(f"  Instrucciones: {res['instrucciones_entrega']}")
        elif sub == "d":
            ep_filtro = self._pedir("ID de episodio para filtrar (vacío para todos)") or None
            datos = servicios.consultar_consentimientos(sesion, episodio=ep_filtro)
            for idx, r in enumerate(datos["registros"], start=1):
                self._linea(
                    f"  [{idx}] ep={_corto(r['relationship_id'])} rol={r['role_hm']} "
                    f"inv={_corto(r['invitation_id'])} | estado={r['estado_consentimiento']} | "
                    f"version={r['version'] or '-'} | desde={r['desde_utc'] or '-'} | hasta={r['hasta_utc'] or 'abierta'}"
                )
            res_rec = datos["resumen_recepcion_no_vinculada"]
            self._linea(
                f"  Recepción no vinculada -> negativas: {res_rec['negativas_no_vinculadas']}, "
                f"insuficientes (SIN_EVIDENCIA): {res_rec['sin_evidencia_insuficiente']}, "
                f"rechazos de consentimiento: {res_rec['rechazos_consentimiento']}"
            )
        elif sub == "e":
            self._linea(
                "\n[ADVERTENCIA] SOLO_SIMULACION_TEST: esta acción no sustituye la evidencia "
                "real del formulario de Forms y solo existe para demostraciones en ensayo."
            )
            codigo = self._pedir_secreto("Código de invitación (XXXX-XXXX-XXXX)")
            if not codigo:
                return
            dec_txt = self._pedir("Decisión simulada (si/no)", defecto="si").casefold()
            if dec_txt not in ("si", "sí", "s", "no", "n"):
                raise ErrorCustodia("Indique 'si' o 'no'.")
            decision = dec_txt in ("si", "sí", "s")
            version = self._pedir("Versión de aviso TEST-*", defecto=config.version_aviso_defecto)
            desde = _leer_fecha_opcional(self._pedir("Fecha desde UTC ISO opcional (vacío=ahora)"))
            hasta = _leer_fecha_opcional(self._pedir("Fecha hasta UTC ISO opcional (vacío=abierta)"))
            if not self._confirmar("¿Confirma registrar esta SIMULACIÓN TEST de consentimiento?"):
                return
            res = servicios.simular_consentimiento_test(
                sesion,
                codigo,
                decision=decision,
                version=version,
                desde=desde,
                hasta=hasta,
                confirmada_simulacion_test=True,
            )
            self._linea(f"\nEvidencia simulada registrada: {res['evidence_id']} (decisión={res['decision']})")
            self._linea(res["aviso"])
        else:
            self._linea("Subopción no válida.")

    # --- Opción 5: Recibir lote ficticio ---

    def _seleccionar_lote_interactivo(self, config: cfg_mod.ConfigCustodia) -> Path | None:
        disponibles = sorted(config.dir_lotes.glob("*.json")) if config.dir_lotes.is_dir() else []
        if disponibles:
            self._linea(f"\nLotes JSON encontrados en {config.dir_lotes}:")
            for idx, p in enumerate(disponibles, start=1):
                self._linea(f"  [{idx}] {p.name}")
        eleccion = self._pedir("Número de la lista o ruta absoluta externa del lote JSON (vacío para cancelar)")
        if not eleccion:
            return None
        if eleccion.isdigit():
            num = int(eleccion)
            if 1 <= num <= len(disponibles):
                return disponibles[num - 1]
            raise ErrorCustodia("Número de lote fuera de rango.")
        return Path(eleccion)

    def _menu_recibir_lote(self) -> None:
        sesion, config = self._exigir_sesion()
        self._linea("\n--- 5. Recibir lote ficticio (Forms API TEST sin conexión a Google) ---")
        lote_path = self._seleccionar_lote_interactivo(config)
        if lote_path is None:
            return
        previa = servicios.inspeccionar_lote_test(lote_path)
        self._linea("\nValidación previa del lote TEST:")
        self._linea(
            f"  form_id={previa['form_id']} | aviso={previa['notice_version']} | "
            f"entorno={previa['entorno']} | perfil={previa['perfil']} | tz={previa['timezone']}"
        )
        self._linea(
            f"  páginas={previa['num_paginas']} | respuestas={previa['num_respuestas']} | "
            f"IDs únicos={previa['ids_unicos']} | marcas repetidas={'SÍ' if previa['respuestas_con_misma_marca_temporal'] else 'NO'}"
        )
        if not self._confirmar("¿Procesar e incorporar este lote ficticio mediante recibir_test?"):
            self._linea("Recepción cancelada.")
            return
        res = servicios.recibir_lote_test(sesion, config, lote_path)
        r = res["resumen"]
        self._linea("\nResumen de recepción TEST:")
        self._linea(
            f"  Leídas={r['leidas']} | Altas={r['altas']} | Repetidas={r['repetidas']} | "
            f"Pares concordantes={r['pares_concordantes']}"
        )
        self._linea(
            f"  Ediciones(cuarentena)={r['ediciones']} | Reenvíos={r['reenvios']} | "
            f"Negativas={r['negativas']} | Sin evidencia={r['sin_evidencia']}"
        )
        self._linea(
            f"  Códigos inválidos/revocados nuevos={res['codigos_invalidos_nuevos']} | "
            f"Revisión={r['revision']} | Sin recuerdo={r['sin_recuerdo']} | Omisiones={r['omisiones']}"
        )
        self._linea(
            f"  Incidencias nuevas={res['incidencias_nuevas_count']} | "
            f"Episodios afectados={len(res['episodios_afectados'])}"
        )
        for ep in res["episodios_afectados"]:
            self._linea(
                f"    - Episodio {ep['relationship_id']}: {ep['estado_anterior']} -> {ep['estado_actual']}"
            )

    # --- Opción 6: Panel de seguimiento ---

    def _menu_panel(self) -> None:
        sesion, config = self._exigir_sesion()
        p = servicios.panel_seguimiento(sesion, config)
        self._linea("\n--- 6. Panel de seguimiento (estados reales del backend) ---")
        self._linea(
            f"  Participantes: {p['participantes']} (retirada global: {p['participantes_retirados_globales']}) | "
            f"Pares: {p['pares']} (repetidos Q14: {p['pares_repetidos_q14']})"
        )
        self._linea(
            f"  Episodios totales: {p['episodios_total']} | "
            f"Con ambos informes: {p['episodios_con_ambos_informes']} | "
            f"Sin envíos: {p['episodios_pendientes_sin_envios']} | "
            f"Falta informe: {p['episodios_pendientes_falta_informe']}"
        )
        self._linea(
            f"  Candidatos condicionales: {p['episodios_candidatos_condicionales']} | "
            f"En revisión: {p['episodios_en_revision']} | "
            f"Revisión Q14: {p['episodios_revision_q14']} | Retirados: {p['episodios_retirados']}"
        )
        self._linea(
            f"  Invitaciones: total={p['invitaciones_total']} | válidas={p['invitaciones_validas']} | "
            f"revocadas={p['invitaciones_revocadas']} | cuarentena={p['invitaciones_en_cuarentena']}"
        )
        self._linea(
            f"  Respuestas historial: total={p['respuestas_recibidas_total']} | "
            f"aceptadas={p['respuestas_aceptadas']} | rechazadas={p['respuestas_rechazadas_total']} | "
            f"cuarentena(ediciones)={p['respuestas_en_cuarentena']} | pendientes est.={p['respuestas_pendientes_estimadas']}"
        )
        ult_sync = p.get("ultima_sincronizacion_google")
        if ult_sync is not None:
            self._linea(
                f"  Última sincronización Google TEST: #{ult_sync['sync_id']} [{ult_sync['estado']}] "
                f"({ult_sync['fecha_utc']}) | descargadas={ult_sync['descargadas']} | "
                f"aceptadas={ult_sync['aceptadas']} | repetidas={ult_sync['repetidas']} | "
                f"rechazadas={ult_sync['rechazadas']} | cuarentena={ult_sync['en_cuarentena']}"
            )
        self._linea(
            f"  Incidencias: activas={p['incidencias_activas']} | en revisión={p['incidencias_en_revision']} | "
            f"resueltas={p['incidencias_resueltas']} | Retiradas={p['retiradas_total']} "
            f"(propagaciones pendientes: {p['propagaciones_pendientes']})"
        )
        if p["exportaciones_conocidas"]:
            self._linea("  Exportaciones en carpeta configurada:")
            for exp in p["exportaciones_conocidas"]:
                marca = "VIGENTE" if exp["vigente"] else "INVALIDADA/NO VIGENTE"
                self._linea(
                    f"    - {exp['nombre']}: {marca} | estado={exp['estado_exportacion']} | "
                    f"elegibles={exp['elegibles_exportados']}"
                )
        self._linea(f"  Nota: {p['nota_diferencia_estados']}")
        if self._confirmar("¿Consultar detalle seguro de un episodio concreto?"):
            self._consultar_episodio_interactivo(sesion)

    # --- Opción 7: Incidencias y revisiones ---

    def _menu_incidencias(self) -> None:
        sesion, _ = self._exigir_sesion()
        self._linea("\n--- 7. Incidencias y revisiones ---")
        self._linea(" a. Listar incidencias (con filtro opcional por episodio o estado)")
        self._linea(" b. Registrar incidencia administrativa controlada")
        self._linea(" c. Actualizar o resolver incidencia administrativa")
        self._linea(" 0. Volver")
        sub = self._pedir("Elija una acción").casefold()
        if sub in ("", "0"):
            return
        if sub == "a":
            ep = self._pedir("Filtrar por ID de episodio (vacío=todos)") or None
            est = self._pedir("Filtrar por estado ACTIVA/EN_REVISION/RESUELTA (vacío=todos)") or None
            filas = servicios.listar_incidencias(sesion, episodio=ep, estado=est)
            if not filas:
                self._linea("No se encontraron incidencias con ese filtro.")
                return
            for idx, i in enumerate(filas, start=1):
                bloqueo = " [PENDIENTE_REGLA]" if i["bloqueo_pendiente_regla"] else ""
                self._linea(
                    f"  [{idx}] {i['incident_id']} | tipo={i['tipo']} | estado={i['estado']}{bloqueo} | "
                    f"ep={_corto(i['relationship_id'])} | {i['motivo_sanitizado']}"
                )
                for n in i["notas_administrativas"]:
                    self._linea(
                        f"      nota [{n['accion']}/{n['codigo_motivo']}]: {n['detalle_sanitizado'] or '-'}"
                    )
        elif sub == "b":
            self._linea(f"Tipos permitidos: {', '.join(consultas.TIPOS_INCIDENCIA)}")
            tipo = self._pedir("Tipo de incidencia", defecto="REVISION").upper()
            ref = self._pedir("Referencia estable del evento (sin PII ni códigos)")
            if not ref:
                return
            ep = self._pedir("ID de episodio asociado (vacío si es general)") or None
            self._linea(f"Motivos controlados: {', '.join(servicios.MOTIVOS_INCIDENCIA)}")
            motivo = self._pedir("Código de motivo controlado", defecto="INCIDENCIA_OPERATIVA_TEST").upper()
            nota = self._pedir("Anotación breve sanitizada (máx 160 chars, sin códigos ni PII, opcional)")
            if not self._confirmar("¿Confirmar registro de incidencia administrativa?"):
                return
            res = servicios.registrar_incidencia_administrativa(
                sesion,
                tipo=tipo,
                referencia_evento=ref,
                episodio=ep,
                codigo_motivo=motivo,
                nota_sanitizada=nota,
                confirmada=True,
            )
            aviso = "ya existía (idempotencia conservada)" if res["ya_existia"] else "creada"
            self._linea(f"\nIncidencia {res['incident_id']} {aviso}.")
        elif sub == "c":
            abiertas = [
                i for i in servicios.listar_incidencias(sesion) if i["estado"] != "RESUELTA"
            ]
            inc_id = self._seleccionar_de_lista(
                abiertas,
                "incident_id",
                lambda i: (
                    f"{i['incident_id']} | tipo={i['tipo']} | estado={i['estado']} | "
                    f"ep={_corto(i['relationship_id'])}"
                ),
                "incidencias abiertas",
            )
            if not inc_id:
                return
            nuevo = self._pedir("Nuevo estado (EN_REVISION / RESUELTA)").upper()
            self._linea(f"Motivos controlados: {', '.join(servicios.MOTIVOS_INCIDENCIA)}")
            motivo = self._pedir("Código de motivo controlado", defecto="VERIFICACION_ADMINISTRATIVA").upper()
            nota = self._pedir("Anotación breve sanitizada (sin códigos ni PII, opcional)")
            if not self._confirmar(f"¿Confirmar cambio de {inc_id} a {nuevo}?"):
                return
            res = servicios.actualizar_incidencia_administrativa(
                sesion,
                inc_id,
                nuevo,
                codigo_motivo=motivo,
                nota_sanitizada=nota,
                confirmada=True,
            )
            self._linea(f"\nIncidencia actualizada: {res['incidencia']['incident_id']} -> {res['incidencia']['estado']}")
            if res["aviso_bloqueo"]:
                self._linea(f"  [PROTECCIÓN] {res['aviso_bloqueo']}")
        else:
            self._linea("Subopción no válida.")

    # --- Opción 8: Retiradas y propagaciones ---

    def _menu_retiradas(self) -> None:
        sesion, config = self._exigir_sesion()
        self._linea("\n--- 8. Retiradas, propagación trazable y ciclo de vida (P3-C) ---")
        self._linea(" a. Registrar retirada de un episodio concreto (flujo clásico E1)")
        self._linea(" b. Registrar retirada global de una persona (flujo clásico E1)")
        self._linea(" c. Listar retiradas y destinos pendientes")
        self._linea(" d. Confirmar propagación ya comprobada en un destino (E1)")
        self._linea(" e. Ver procedimiento de propagación con Google Forms y copias")
        self._linea(" f. Verificar solicitante por código y previsualizar impacto completo (P3-C)")
        self._linea(" g. Registrar solicitud de retirada completa P3-C (6 destinos trazables)")
        self._linea(" h. Panel de solicitudes P3-C (ABIERTA/COMPLETA y matriz de destinos)")
        self._linea(" i. Registrar estado/evidencia de propagación P3-C (PENDIENTE/BLOQUEADO/EJECUTADO/VERIFICADO)")
        self._linea(" j. Localizar respuestas remotas Google Forms de una retirada (custodia restringida)")
        self._linea(" k. Exportaciones afectadas por linaje, regeneración limpia e inventario de ciclo de vida")
        self._linea(" 0. Volver")
        sub = self._pedir("Elija una acción").casefold()
        if sub in ("", "0"):
            return
        if sub in ("a", "b"):
            personas = servicios.listar_participantes(sesion)
            pid = self._seleccionar_de_lista(
                personas,
                "person_id",
                lambda p: f"{p['person_id']} | rol={p['rol_fijado'] or '-'} | ep={p['num_episodios']} | {p['estado']}",
                "participantes",
            )
            if not pid:
                return
            rid = None
            if sub == "a":
                det_p = consultas.detalle_participante(sesion, pid)
                rid = self._seleccionar_de_lista(
                    det_p["episodios"],
                    "relationship_id",
                    lambda e: f"{e['relationship_id']} | rol={e['role_hm']} | estado={e['estado']}",
                    "episodios del participante",
                )
                if not rid:
                    return
            previa = servicios.previsualizar_retirada(sesion, pid, episodio=rid)
            self._linea(f"\nPrevisualización de retirada ({previa['alcance']}):")
            self._linea(f"  Episodios que quedarán bloqueados ({len(previa['episodios_que_se_bloquearan'])}):")
            for e in previa["episodios_que_se_bloquearan"]:
                self._linea(f"    - {e['relationship_id']} (estado actual: {e['estado_actual']})")
            self._linea(f"  Destinos pendientes tras registro: {', '.join(previa['destinos_pendientes_tras_registro'])}")
            self._linea(f"  Aviso: {previa['aviso']}")
            if not self._confirmar("¿Ha comprobado la solicitud simulada y confirma registrar esta retirada?"):
                self._linea("Retirada cancelada.")
                return
            res = servicios.registrar_retirada(sesion, pid, episodio=rid, confirmada=True, config=config)
            self._linea(f"\nRetirada registrada: {res['withdrawal_id']}")
            self._linea(f"  Propagaciones confirmadas: {', '.join(res['propagaciones_confirmadas'])}")
            self._linea(f"  Propagaciones pendientes:  {', '.join(res['propagaciones_pendientes'])}")
            if res["exportaciones_no_vigentes_detectadas"]:
                self._linea(
                    f"  Exportaciones invalidadas detectadas: {len(res['exportaciones_no_vigentes_detectadas'])}"
                )
            self._linea(f"  Aviso: {res['aviso']}")
        elif sub == "c":
            rets = servicios.listar_retiradas(sesion)
            if not rets:
                self._linea("No hay retiradas registradas.")
                return
            for idx, r in enumerate(rets, start=1):
                self._linea(
                    f"  [{idx}] {r['withdrawal_id']} | alcance={r['alcance']} | "
                    f"persona={_corto(r['person_id'])} | confirmadas={','.join(r['propagaciones_confirmadas'])} | "
                    f"pendientes={','.join(r['propagaciones_pendientes']) or 'ninguna'}"
                )
        elif sub == "d":
            rets = [r for r in servicios.listar_retiradas(sesion) if r["propagaciones_pendientes"]]
            wid = self._seleccionar_de_lista(
                rets,
                "withdrawal_id",
                lambda r: (
                    f"{r['withdrawal_id']} | alcance={r['alcance']} | "
                    f"pendientes={','.join(r['propagaciones_pendientes'])}"
                ),
                "retiradas con propagaciones pendientes",
            )
            if not wid:
                return
            dest = self._pedir("Destino ya comprobado (RECEPCION / ANALISIS / EXPORTACIONES)").upper()
            if not self._confirmar(
                f"¿Declara haber verificado expresamente el efecto de la retirada en {dest}?"
            ):
                self._linea("Confirmación cancelada.")
                return
            res = servicios.confirmar_propagacion_retirada(
                sesion,
                wid,
                dest,
                verificada_manualmente=True,
            )
            self._linea(
                f"\nPropagación confirmada ({dest}). Pendientes: "
                f"{', '.join(res['propagaciones_pendientes']) or 'ninguna'}."
            )
            self._linea(res["aviso"])
        elif sub == "e":
            rets = servicios.listar_retiradas(sesion)
            wid = self._seleccionar_de_lista(
                rets,
                "withdrawal_id",
                lambda r: (
                    f"{r['withdrawal_id']} | alcance={r['alcance']} | "
                    f"pendientes={','.join(r['propagaciones_pendientes']) or 'ninguna'}"
                ),
                "retiradas registradas",
            )
            if not wid:
                return
            plan = servicios.plan_propagacion_retirada_google_test(sesion, config, wid)
            self._linea(f"\nProcedimiento de propagación de retirada {plan['withdrawal_id']} (TEST):")
            self._linea(f"  Limitación API REST: {plan['limitacion_api_rest']}")
            self._linea(f"  Lotes temporales Google en dir_lotes: {plan['lotes_temporales_google_detectados']}")
            for paso in plan["procedimiento_ensayo_p2"]:
                self._linea(f"  - [{paso['destino']} | {paso['estado']}] {paso['accion']}")
            self._linea(f"  Nota copias/P3: {plan['nota_copias_y_p3']}")
        elif sub == "f":
            codigo = self._pedir_secreto("Código personal (P-...) o código de invitación del solicitante")
            if not codigo:
                return
            ver = servicios.verificar_identidad_retirada_por_codigo(sesion, codigo)
            self._linea(
                f"\nSolicitante verificado ({ver['metodo_verificacion']}): person_id={ver['person_id']} | "
                f"episodios={ver['num_episodios']}"
            )
            ep_opt = self._pedir(
                "ID de episodio concreto (vacío=retirada GLOBAL)",
                defecto=ver.get("relationship_id_sugerido") or "",
            ) or None
            prev = servicios.previsualizar_retirada_p3c(sesion, ver["person_id"], episodio=ep_opt, config=config)
            self._linea(
                f"  Alcance: {prev['alcance']} | Episodios afectados: {prev['episodios_afectados_count']} | "
                f"Invitaciones abiertas a invalidar: {prev['invitaciones_abiertas_a_invalidar']} | "
                f"Informes afectados: {prev['informes_vinculados_afectados_count']}"
            )
            self._linea(
                f"  Exportaciones afectadas: {prev['exportaciones_afectadas_count']} | "
                f"Temporales a revisar: {len(prev['temporales_pendientes_revision'])} | "
                f"Copias existentes: {prev['copias_existentes_count']}"
            )
            self._linea(f"  Aviso: {prev['aviso']}")
        elif sub == "g":
            codigo = self._pedir_secreto("Código personal o de invitación del solicitante")
            if not codigo:
                return
            ver = servicios.verificar_identidad_retirada_por_codigo(sesion, codigo)
            ep_opt = self._pedir(
                "ID de episodio concreto (vacío=retirada GLOBAL)",
                defecto=ver.get("relationship_id_sugerido") or "",
            ) or None
            responsable = self._pedir("Responsable (rol/etiqueta sin PII)", defecto="CUSTODIO_TFG")
            prev = servicios.previsualizar_retirada_p3c(sesion, ver["person_id"], episodio=ep_opt, config=config)
            self._linea(
                f"\nImpacto P3-C ({prev['alcance']}): {prev['episodios_afectados_count']} episodio(s), "
                f"{prev['informes_vinculados_afectados_count']} informe(s), "
                f"{prev['exportaciones_afectadas_count']} exportación(es)."
            )
            if not self._confirmar("¿Confirmar registro de solicitud de retirada P3-C?"):
                self._linea("Operación cancelada.")
                return
            res = servicios.registrar_solicitud_retirada_p3c(
                sesion,
                ver["person_id"],
                episodio=ep_opt,
                config=config,
                responsable=responsable,
                confirmada=True,
            )
            self._linea(
                f"\nSolicitud {res['withdrawal_id']} | Estado: {res['estado_solicitud']} | "
                f"Destinos pendientes: {', '.join(res['destinos_pendientes']) or 'ninguno'}"
            )
            self._linea(f"  Aviso: {res['aviso']}")
        elif sub == "h":
            panel = servicios.panel_retiradas_p3c(sesion, config=config)
            self._linea(
                f"\nPanel P3-C de retiradas: total={panel['total_solicitudes']} | "
                f"ABIERTAS={panel['abiertas_count']} | COMPLETAS={panel['completas_count']}"
            )
            for sol in panel["solicitudes"]:
                self._linea(
                    f"  - {sol['withdrawal_id']} | {sol['estado_solicitud']} | {sol['alcance']} | "
                    f"pendientes={','.join(sol['destinos_pendientes']) or 'ninguno'}"
                )
                for dest, d_info in sol["destinos"].items():
                    self._linea(
                        f"      [{dest:<16}] {d_info['estado']:<10} | {d_info['tipo_tratamiento']} | "
                        f"{d_info['evidencia_sanitizada']}"
                    )
        elif sub == "i":
            panel = servicios.panel_retiradas_p3c(sesion, config=config)
            wid = self._seleccionar_de_lista(
                panel["solicitudes"],
                "withdrawal_id",
                lambda s: f"{s['withdrawal_id']} | {s['estado_solicitud']} | pend={','.join(s['destinos_pendientes']) or 'ninguno'}",
                "solicitudes de retirada",
            )
            if not wid:
                return
            dest = self._pedir("Destino (CUSTODIA/RECEPCION_GOOGLE/TEMPORALES/ANALISIS/EXPORTACIONES/COPIAS)").upper()
            est = self._pedir("Estado (PENDIENTE/BLOQUEADO/EJECUTADO/VERIFICADO)").upper()
            resp = self._pedir("Responsable (rol/etiqueta sin PII)", defecto="CUSTODIO_TFG")
            evid = self._pedir("Evidencia mínima sanitizada (sin PII ni códigos)")
            ver_ok = False
            if est == "VERIFICADO":
                ver_ok = self._confirmar("¿Declara haber verificado expresamente el resultado en ese destino?")
            res = servicios.registrar_propagacion_p3c(
                sesion,
                wid,
                dest,
                est,
                responsable=resp,
                evidencia=evid,
                verificada_explicitamente=ver_ok,
            )
            self._linea(
                f"\nActualizado {wid}: estado solicitud={res['estado_solicitud']} | "
                f"pendientes={', '.join(res['destinos_pendientes']) or 'ninguno'}"
            )
        elif sub == "j":
            panel = servicios.panel_retiradas_p3c(sesion, config=config)
            wid = self._seleccionar_de_lista(
                panel["solicitudes"],
                "withdrawal_id",
                lambda s: f"{s['withdrawal_id']} | {s['estado_solicitud']}",
                "solicitudes de retirada",
            )
            if not wid:
                return
            loc = servicios.localizar_respuestas_remotas_retirada(sesion, wid, config=config)
            self._linea(
                f"\nRespuestas remotas localizadas (custodia restringida): {len(loc['respuestas_localizadas'])} | "
                f"Sin correspondencia local: {loc['sin_correspondencia_local_count']}"
            )
            for item in loc["respuestas_localizadas"]:
                self._linea(
                    f"  - form={item['form_id']} | responseId={item['response_id']} | "
                    f"estado={item['estado_remoto']} | origen={item['origen_localizacion']}"
                )
            self._linea(f"  Copias remotas a revisar: {', '.join(loc['copias_remotas_a_revisar'])}")
        elif sub == "k":
            inv = servicios.inventario_ciclo_vida(sesion, config)
            self._linea(
                f"\nInventario de ciclo de vida ({inv['entorno']}): "
                f"lotes_tmp={len(inv['lotes_temporales_google'])} | "
                f"exportaciones={len(inv['exportaciones_e3'])} | copias={len(inv['copias'])}"
            )
            for e in inv["exportaciones_e3"]:
                self._linea(f"  - Exportación {e['nombre']}: vigente={e['vigente']}")
            prev_limp = servicios.previsualizar_limpieza_local(sesion, config)
            self._linea(f"  Candidatos locales a limpieza física controlada: {prev_limp['candidatos_count']}")
            if prev_limp["candidatos_count"] > 0 and self._confirmar("¿Ejecutar la limpieza local previsualizada?"):
                res_l = servicios.ejecutar_limpieza_local(sesion, config, confirmada=True)
                self._linea(f"  {res_l['aviso']}")
        else:
            self._linea("Subopción no válida.")

    # --- Opción 9: Procesar y exportar datasets ---

    def _menu_exportar(self) -> None:
        sesion, config = self._exigir_sesion()
        self._linea("\n--- 9. Procesar lote completo TEST y exportar datasets X/y ---")
        lote_path = self._seleccionar_lote_interactivo(config)
        if lote_path is None:
            return
        previa = servicios.inspeccionar_lote_test(lote_path)
        self._linea(
            f"  Lote válido: form_id={previa['form_id']} | aviso={previa['notice_version']} | "
            f"páginas={previa['num_paginas']} | respuestas={previa['num_respuestas']}"
        )
        nombre = self._pedir("Nombre para la nueva carpeta de salida (vacío=automático)") or None
        if not self._confirmar("¿Ejecutar flujo E3 completo (ejecutar_test) y verificar vigencia?"):
            self._linea("Exportación cancelada antes de procesar el lote.")
            return
        try:
            res = servicios.procesar_y_exportar_test(sesion, config, lote_path, nombre_salida=nombre)
        except ErrorCustodia as err:
            raise ErrorCustodia(
                f"{err}. Nota: si la recepción del lote ya se confirmó antes del fallo al exportar, "
                "los registros recibidos persisten y puede repetir el lote sin duplicar altas."
            ) from None
        r = res["resultado"]
        self._linea("\nExportación TEST finalizada:")
        self._linea(f"  Ruta de salida:       {res['directorio_salida']}")
        self._linea(f"  Estado publicación:   {r['estado']}")
        self._linea(f"  Vigencia (vigente_test): {'VIGENTE' if res['vigente'] else 'NO VIGENTE'}")
        self._linea(
            f"  Elegibles={r['elegibles']} | Componentes={r['componentes']} | Reserva={r['reserva']}"
        )
        self._linea(f"  Elegibilidad detalle: {res['resumen_control'].get('elegibilidad', {})}")
        for adv in res["advertencias"]:
            self._linea(f"  [ADVERTENCIA] {adv}")
        self._linea(f"  Contrato metodológico: {res['nota_metodologica']}")

    # --- Opción 10: Copias y restauración ---

    def _menu_copias(self) -> None:
        self._linea("\n--- 10. Copias de seguridad (E1 y completas cifradas P3-B) y restauración ---")
        self._linea(" a. Crear copia firmada de la base principal (Custodia.copia · alcance limitado solo E1)")
        self._linea(" b. Comprobar una copia firmada E1 existente")
        self._linea(" c. Restaurar copia firmada E1 hacia un destino nuevo")
        self._linea(" d. Recuperar archivo JSON de configuración para una base ya restaurada")
        self._linea(" e. Crear copia completa cifrada P3-B (base + diario + informes + config + manifiesto + sync)")
        self._linea(" f. Consultar inventario de copias, vigencia, última verificada y errores pendientes")
        self._linea(" g. Verificar una copia completa cifrada P3-B sin activarla")
        self._linea(" h. Simular restauración completa P3-B (sin cambios ni activación)")
        self._linea(" i. Restaurar copia completa cifrada P3-B hacia un destino nuevo y protegido")
        self._linea(" j. Custodia de clave HMAC: crear sobre cifrado (.tfgkey) o recuperar clave")
        self._linea(" k. Exportar estado de protección cifrado (.tfgprot) y testigo verificable (P3-B.1)")
        self._linea(" l. Inspección aislada de solo lectura de una copia .tfgbkp (sin activar ni exportar)")
        self._linea(" 0. Volver")
        sub = self._pedir("Elija una acción").casefold()
        if sub in ("", "0"):
            return
        if sub == "a":
            sesion, config = self._exigir_sesion()
            nombre = self._pedir("Nombre del archivo de copia .sqlite (vacío=automático)") or None
            if not self._confirmar("¿Generar copia firmada de la base principal?"):
                return
            res = servicios.crear_copia_base(sesion, config, nombre=nombre)
            self._linea(f"\nCopia creada: {res['archivo_copia']}")
            self._linea(f"Firma contigua: {res['archivo_firma']}")
            self._linea(f"Aviso: {res['aviso_alcance']}")
        elif sub in ("b", "c"):
            if self.config is None:
                raise ErrorCustodia("Cargue o abra primero la configuración de custodia (opción 1).")
            copias = sorted(self.config.dir_copias.glob("*.sqlite")) if self.config.dir_copias.is_dir() else []
            if copias:
                self._linea(f"\nCopias en {self.config.dir_copias}:")
                for idx, c in enumerate(copias, start=1):
                    self._linea(f"  [{idx}] {c.name}")
            eleccion = self._pedir("Número de la lista o ruta absoluta de la copia .sqlite")
            if not eleccion:
                return
            if eleccion.isdigit():
                num = int(eleccion)
                if 1 <= num <= len(copias):
                    ruta_copia = copias[num - 1]
                else:
                    raise ErrorCustodia("Número de copia fuera de rango.")
            else:
                ruta_copia = Path(eleccion)
            ver = servicios.verificar_copia_base(self.config, ruta_copia)
            self._linea("\nResultado de verificación de copia:")
            self._linea(
                f"  Firma HMAC: OK | Integridad SQLite: OK | "
                f"Rev copia/diario: {ver['revision_copia']}/{ver['revision_diario']} | "
                f"Seq copia/diario: {ver['secuencia_copia']}/{ver['secuencia_diario']}"
            )
            self._linea(
                f"  Eventos a reaplicar: {ver['eventos_proteccion_a_reaplicar']} | "
                f"Incluye E2: {'SÍ' if ver['incluye_recepcion_e2'] else 'NO'} | "
                f"Informes compatibles: {'SÍ' if ver['informes_compatible'] else 'NO'}"
            )
            self._linea(f"  Compatible para restaurar: {'SÍ' if ver['compatible_restauracion'] else 'NO'}")
            for m in ver["motivos_bloqueo"]:
                self._linea(f"  [BLOQUEO] {m}")
            self._linea(f"  Alcance: {ver['aviso_alcance']}")
            if sub == "c":
                if not ver["compatible_restauracion"]:
                    self._linea("Restauración bloqueada. Revise los motivos anteriores.")
                    return
                destino = self._pedir("Ruta absoluta NUEVA para la base restaurada (.sqlite)")
                if not destino:
                    return
                self._linea(
                    "Al confirmar se cerrará la sesión actual, se restaurará hacia el nuevo destino, "
                    "se reaplicarán retiradas/revocaciones del diario y se desactivará la generación anterior."
                )
                if not self._confirmar("¿Confirmar restauración hacia el destino nuevo?"):
                    self._linea("Restauración cancelada antes de activar ninguna generación.")
                    return
                conf_anterior = self.config
                ruta_cfg_anterior = self.ruta_config
                self.cerrar()
                try:
                    res = servicios.restaurar_copia_base(
                        conf_anterior,
                        ruta_copia,
                        destino,
                        confirmada=True,
                        ruta_config_actualizar=ruta_cfg_anterior,
                    )
                except BaseException:
                    try:
                        self._abrir_y_activar(conf_anterior, ruta_cfg_anterior)
                        self._linea(
                            "La restauración fue rechazada antes de activar una nueva generación; "
                            "se ha reabierto la custodia anterior."
                        )
                    except ErrorCustodia:
                        self._linea(
                            "No se pudo reabrir automáticamente la custodia anterior; "
                            "verifique el estado en el diagnóstico (opción 12)."
                        )
                    raise
                nueva_conf = cfg_mod.ConfigCustodia.from_dict(res["nueva_config"])
                ruta_activa = ruta_cfg_anterior if not res["config_pendiente"] else None
                self._abrir_y_activar(nueva_conf, ruta_activa)
                if res["config_pendiente"]:
                    self._linea("\n[RESTAURACIÓN CONFIRMADA · CONFIGURACIÓN PENDIENTE]")
                    self._linea(f"  Base ACTIVA actual: {res['base_activa']}")
                    self._linea("  Generación anterior: DESACTIVADA")
                    self._linea(f"  Motivo: {res['motivo_config_pendiente']}")
                    self._linea(
                        "  La sesión ya está abierta sobre el nuevo destino activo. "
                        "Puede guardar ahora la configuración en otra ruta externa .json "
                        "o recuperarla después con la opción 10 -> d."
                    )
                    ruta_alt = self._pedir(
                        "Ruta externa .json alternativa para guardar la configuración (vacío para omitir ahora)"
                    )
                    if ruta_alt:
                        rec_res = servicios.recuperar_configuracion_restaurada(
                            nueva_conf,
                            res["base_activa"],
                            ruta_alt,
                            confirmada=True,
                            sobrescribir=True,
                        )
                        self.ruta_config = Path(rec_res["config_guardada"])
                        self._linea(f"\n{rec_res['aviso']}")
                else:
                    self._linea(f"\n{res['aviso']}")
                self._linea(
                    f"  Retiradas vigentes: {res['retiradas_vigentes']} | "
                    f"Episodios retirados: {res['episodios_retirados']} | "
                    f"Invitaciones revocadas: {res['invitaciones_revocadas']}"
                )
        elif sub == "d":
            if self.config is None:
                ruta_ref = self._pedir("Ruta absoluta del archivo JSON de configuración anterior")
                if not ruta_ref:
                    return
                conf_ref = cfg_mod.cargar_configuracion(ruta_ref)
                ruta_defecto = str(Path(ruta_ref).resolve())
            else:
                conf_ref = self.config
                ruta_defecto = str(self.ruta_config) if self.ruta_config is not None else None
            base_act = self._pedir(
                "Ruta absoluta de la base SQLite restaurada ACTIVA",
                defecto=str(conf_ref.base),
            )
            if not base_act:
                return
            ruta_dest = self._pedir(
                "Ruta externa .json donde guardar la configuración recuperada",
                defecto=ruta_defecto,
            )
            if not ruta_dest:
                return
            if not self._confirmar("¿Verificar la base activa y guardar el archivo JSON de configuración?"):
                self._linea("Operación cancelada antes de escribir cambios.")
                return
            rec_res = servicios.recuperar_configuracion_restaurada(
                conf_ref,
                base_act,
                ruta_dest,
                confirmada=True,
                sobrescribir=True,
            )
            nueva_conf = cfg_mod.ConfigCustodia.from_dict(rec_res["nueva_config"])
            self._abrir_y_activar(nueva_conf, Path(rec_res["config_guardada"]))
            self._linea(f"\n{rec_res['aviso']}")
        elif sub == "e":
            sesion, config = self._exigir_sesion()
            ruta_clave_copia = self._pedir(
                "Ruta externa de la clave de cifrado de copias (.key, separada del paquete)"
            )
            if not ruta_clave_copia:
                return
            clave_p = Path(ruta_clave_copia)
            if not clave_p.exists():
                if self._confirmar("La clave de copias no existe todavía. ¿Generar nueva clave de 256 bits en esa ruta?"):
                    gen = servicios.generar_clave_copia_completa(clave_p, config=config)
                    self._linea(
                        f"Clave de copias creada: {gen['ruta_clave_copia']} "
                        f"(huella {gen['huella_clave_copia_sha256'][:16]}…)"
                    )
                else:
                    return
            nombre = self._pedir("Nombre del paquete .tfgbkp (vacío=automático sin datos personales)") or None
            if not self._confirmar("¿Crear copia completa cifrada coordinada (AES-256-GCM)?"):
                return
            res = servicios.crear_copia_completa(sesion, config, clave_p, nombre=nombre)
            self._linea(f"\nCopia completa creada: {res['archivo_copia']}")
            self._linea(
                f"  Algoritmo: {res['algoritmo_cifrado']} ({res['backend_cifrado']}) | "
                f"Rev: {res['revision']} | Seq diario: {res['secuencia_diario']} | "
                f"Incluye E2: {'SÍ' if res['incluye_informes'] else 'NO'} ({res['informes_aceptados']} informes)"
            )
            self._linea(
                f"  Incluye manifiesto: {'SÍ' if res['incluye_manifiesto'] else 'NO'} | "
                f"Excluye HMAC en claro: SÍ | Excluye OAuth: SÍ"
            )
            self._linea(f"  SHA-256 paquete: {res['sha256_paquete']}")
            self._linea(f"  Aviso: {res['aviso_alcance']}")
        elif sub == "f":
            if self.config is None:
                raise ErrorCustodia("Cargue o abra primero la configuración de custodia (opción 1).")
            inv = servicios.consultar_inventario_copias(self.config)
            self._linea(f"\nInventario de copias en {inv['dir_copias']} ({inv['entorno']} · {inv['instancia_id'] or 'legado'}):")
            self._linea(
                f"  Copias completas cifradas P3-B: {inv['copias_completas_count']} | "
                f"Copias E1 limitadas: {inv['copias_e1_limitadas_count']}"
            )
            for idx, c in enumerate(inv["copias_completas"], start=1):
                estado_c = c.get("fecha_utc", "cabecera inválida") if c.get("cabecera_valida") else "CABECERA_INVALIDA"
                self._linea(f"  [P3-B #{idx}] {c['nombre']} | {estado_c} | {c['tamano_bytes']} B")
            for idx, c in enumerate(inv["copias_e1_limitadas"], start=1):
                self._linea(
                    f"  [E1   #{idx}] {c['nombre']} | solo base principal | "
                    f".mac={'SÍ' if c['tiene_firma_mac'] else 'NO'}"
                )
            ult_ver = inv.get("ultima_copia_verificada")
            if ult_ver:
                self._linea(
                    f"  Última copia verificada: {ult_ver.get('nombre')} "
                    f"({ult_ver.get('estado_verificacion')} · {ult_ver.get('verificada_utc')})"
                )
            else:
                self._linea("  Última copia verificada: ninguna registrada aún.")
            pend = inv.get("errores_recuperacion_pendientes", [])
            if pend:
                self._linea(f"  [ATENCIÓN] Errores de recuperación pendientes: {len(pend)}")
                for err_p in pend:
                    self._linea(f"    - Base activa: {err_p.get('base_activa')} | Config pendiente: {err_p.get('ruta_config_pendiente')}")
                    self._linea(f"      Motivo: {err_p.get('motivo')}")
            else:
                self._linea("  Errores de recuperación pendientes: 0")
        elif sub in ("g", "h", "i"):
            paqs = (
                sorted(self.config.dir_copias.glob("*.tfgbkp"))
                if (self.config is not None and self.config.dir_copias.is_dir())
                else []
            )
            if paqs:
                self._linea(f"\nCopias completas en {self.config.dir_copias}:")
                for idx, p in enumerate(paqs, start=1):
                    self._linea(f"  [{idx}] {p.name}")
            eleccion = self._pedir("Número de la lista o ruta absoluta del paquete .tfgbkp")
            if not eleccion:
                return
            if eleccion.isdigit() and paqs:
                num = int(eleccion)
                if 1 <= num <= len(paqs):
                    ruta_paq = paqs[num - 1]
                else:
                    raise ErrorCustodia("Número de copia completa fuera de rango.")
            else:
                ruta_paq = Path(eleccion)
            ruta_clave_copia = self._pedir("Ruta externa de la clave de cifrado de copias (.key)")
            if not ruta_clave_copia:
                return
            ruta_hmac_opt = None
            if self.config is None:
                ruta_hmac_opt = self._pedir("Ruta externa de la clave HMAC recuperada (vacío si usa TFG_CUSTODIA_CLAVE)") or None
            ext_prot_str = self._pedir(
                "Ruta de estado de protección cifrado (.tfgprot) o diario externo (vacío=diario vigente de config)"
            ) or None
            estado_prot_opt = None
            diario_ref_opt = None
            if ext_prot_str:
                if ext_prot_str.casefold().endswith(".tfgprot"):
                    estado_prot_opt = ext_prot_str
                else:
                    diario_ref_opt = ext_prot_str
            testigo_opt = None
            if (self.config is None or not self.config.diario.is_file()) or ext_prot_str:
                testigo_opt = self._pedir("Ruta del testigo de integridad (.json; no acredita actualidad sin diario vigente)") or None

            if sub == "g":
                ver = servicios.verificar_copia_completa(
                    self.config,
                    ruta_paq,
                    ruta_clave_copia,
                    archivo_clave_hmac=ruta_hmac_opt,
                    diario_referencia=diario_ref_opt,
                    estado_proteccion_cifrado=estado_prot_opt,
                    testigo_proteccion=testigo_opt,
                )
                self._linea("\nVerificación de copia completa cifrada P3-B:")
                self._linea(
                    f"  AEAD: OK | Componentes: OK | 3 bases: OK | Firmas E2: OK ({ver['informes_validados']} informes)"
                )
                self._linea(
                    f"  Entorno: {ver['entorno']} ({ver['instancia_id'] or 'legado'}) | "
                    f"Rev copia/diario: {ver['revision_copia']}/{ver['revision_diario_vigente']} | "
                    f"Seq copia/diario: {ver['secuencia_copia']}/{ver['secuencia_diario_vigente']}"
                )
                self._linea(
                    f"  Diario vigente acreditado: {'SÍ' if ver['diario_vigente_acreditado'] else 'NO'} "
                    f"({ver['origen_diario_acreditado']}) | "
                    f"Eventos posteriores a reaplicar: {ver['eventos_proteccion_posteriores_count']}"
                )
                self._linea(f"  Compatible para restaurar: {'SÍ' if ver['compatible_restauracion'] else 'NO'}")
                for m in ver["motivos_bloqueo"]:
                    self._linea(f"  [BLOQUEO] {m}")
            else:
                raiz_dest = self._pedir("Carpeta raíz NUEVA y vacía para la custodia restaurada")
                if not raiz_dest:
                    return
                reconstruir = self._confirmar("¿Reconstruir en alojamiento nuevo (diario independiente en el nuevo destino)?")
                transferir = False
                if reconstruir and self.config is not None and (self.config.diario.is_file() or self.config.base.is_file()):
                    transferir = self._confirmar(
                        "El alojamiento original sigue disponible. ¿Realizar transferencia controlada de generación (desactivando la base original)?"
                    )
                sim = servicios.simular_restauracion_completa(
                    self.config,
                    ruta_paq,
                    ruta_clave_copia,
                    raiz_dest,
                    archivo_clave_hmac=ruta_hmac_opt,
                    diario_referencia=diario_ref_opt,
                    estado_proteccion_cifrado=estado_prot_opt,
                    testigo_proteccion=testigo_opt,
                    reconstruir_alojamiento_nuevo=reconstruir,
                    transferir_desde_original=transferir,
                )
                self._linea(f"\nSimulación de restauración completa ({sim['modo_restauracion']}):")
                self._linea(
                    f"  Estado: {sim['estado_simulacion']} | "
                    f"Eventos de protección a reaplicar: {sim['eventos_proteccion_a_reaplicar']}"
                )
                self._linea(f"  Configuración propuesta: {sim['ruta_config_propuesta']}")
                self._linea(f"  Nota OAuth: {sim['nota_oauth']}")
                for m in sim["motivos_bloqueo"]:
                    self._linea(f"  [BLOQUEO] {m}")
                if sub == "i":
                    if not sim["compatible_restauracion"]:
                        self._linea("Restauración bloqueada. Revise los motivos anteriores.")
                        return
                    if not self._confirmar("¿Confirmar la restauración completa cifrada y activar la nueva generación?"):
                        self._linea("Restauración cancelada antes de activar ninguna generación.")
                        return
                    conf_anterior = self.config
                    ruta_cfg_anterior = self.ruta_config
                    self.cerrar()
                    try:
                        res = servicios.restaurar_copia_completa(
                            conf_anterior,
                            ruta_paq,
                            ruta_clave_copia,
                            raiz_dest,
                            confirmada=True,
                            archivo_clave_hmac=ruta_hmac_opt,
                            diario_referencia=diario_ref_opt,
                            estado_proteccion_cifrado=estado_prot_opt,
                            testigo_proteccion=testigo_opt,
                            reconstruir_alojamiento_nuevo=reconstruir,
                            transferir_desde_original=transferir,
                        )
                    except BaseException:
                        if conf_anterior is not None:
                            try:
                                self._abrir_y_activar(conf_anterior, ruta_cfg_anterior)
                                self._linea("La restauración falló antes de activar; se reabrió la custodia anterior.")
                            except ErrorCustodia:
                                self._linea("Revise el estado de custodia en la opción 12.")
                        raise
                    nueva_conf = cfg_mod.ConfigCustodia.from_dict(res["nueva_config"])
                    ruta_activa = Path(res["config_actualizada"]) if res["config_actualizada"] else None
                    self._abrir_y_activar(nueva_conf, ruta_activa)
                    self._linea(f"\n{res['aviso']}")
                    self._linea(
                        f"  Base activa: {res['base_activa']} | Estado gen. anterior: {res['estado_generacion_anterior']} | "
                        f"Retiradas vigentes: {res['retiradas_vigentes']} | Invitaciones revocadas: {res['invitaciones_revocadas']}"
                    )
        elif sub == "j":
            self._linea("\nCustodia cifrada de clave HMAC (.tfgkey · Scrypt + AES-256-GCM):")
            self._linea(" 1. Envolver clave HMAC actual en un sobre cifrado de recuperación offline")
            self._linea(" 2. Recuperar clave HMAC desde un sobre cifrado (.tfgkey)")
            sub_k = self._pedir("Elija 1 o 2 (vacío para cancelar)")
            if sub_k == "1":
                if self.config is None:
                    raise ErrorCustodia("Cargue o abra primero la configuración de custodia (opción 1).")
                ruta_sobre = self._pedir("Ruta externa de salida para el sobre .tfgkey (separada de copias y custodia)")
                if not ruta_sobre:
                    return
                f1 = self._pedir_secreto("Frase de custodia fuerte (mínimo 16 caracteres)")
                f2 = self._pedir_secreto("Confirme la frase de custodia")
                if f1 != f2:
                    raise ErrorCustodia("Las frases de custodia no coinciden.")
                if not self._confirmar("¿Crear el sobre cifrado de recuperación HMAC?"):
                    return
                res_k = servicios.envolver_clave_hmac_para_custodia(self.config, ruta_sobre, f1, confirmada=True)
                self._linea(f"\nSobre cifrado creado: {res_k['archivo_sobre']}")
                self._linea(f"  Huella pública HMAC (SHA-256): {res_k['huella_clave_hmac_sha256']}")
                self._linea(f"  Aviso: {res_k['aviso']}")
            elif sub_k == "2":
                ruta_sobre = self._pedir("Ruta del sobre cifrado .tfgkey")
                ruta_clave_out = self._pedir("Ruta privada de salida para la clave HMAC recuperada")
                if not ruta_sobre or not ruta_clave_out:
                    return
                frase = self._pedir_secreto("Frase de custodia del sobre")
                if not self._confirmar("¿Recuperar la clave HMAC en el archivo privado indicado?"):
                    return
                res_r = servicios.recuperar_clave_hmac_desde_sobre(
                    ruta_sobre,
                    ruta_clave_out,
                    frase,
                    confirmada=True,
                )
                self._linea(f"\nClave HMAC recuperada en: {res_r['ruta_clave_hmac']}")
                self._linea(f"  Entorno: {res_r['entorno']} ({res_r['instancia_id'] or 'legado'})")
                self._linea(f"  Huella pública HMAC: {res_r['huella_clave_hmac_sha256']}")
        elif sub == "k":
            sesion, config = self._exigir_sesion()
            ruta_clave_copia = self._pedir("Ruta externa de la clave de cifrado de copias (.key)")
            ruta_prot = self._pedir("Ruta externa de salida para el estado de protección cifrado (.tfgprot)")
            ruta_test = self._pedir("Ruta en canal independiente para el testigo verificable (.json)") or None
            if not ruta_clave_copia or not ruta_prot:
                return
            res_p = servicios.exportar_estado_proteccion_cifrado(
                sesion,
                config,
                ruta_clave_copia,
                ruta_prot,
                ruta_testigo_salida=ruta_test,
            )
            self._linea(f"\nEstado de protección cifrado exportado: {res_p['ruta_estado_proteccion']}")
            self._linea(
                f"  Rev: {res_p['revision']} | Seq diario: {res_p['secuencia_diario']} | "
                f"SHA-256: {res_p['sha256_paquete_proteccion']}"
            )
            if res_p["ruta_testigo"]:
                self._linea(f"  Testigo independiente: {res_p['ruta_testigo']}")
            self._linea(f"  Aviso: {res_p['aviso']}")
        elif sub == "l":
            ruta_paq = self._pedir("Ruta del paquete .tfgbkp a inspeccionar de forma aislada")
            ruta_clave_copia = self._pedir("Ruta externa de la clave de cifrado de copias (.key)")
            if not ruta_paq or not ruta_clave_copia:
                return
            ruta_hmac_opt = None
            if self.config is None:
                ruta_hmac_opt = self._pedir("Ruta externa de la clave HMAC (vacío si usa TFG_CUSTODIA_CLAVE)") or None
            ins = servicios.inspeccionar_copia_aislada(
                ruta_paq,
                ruta_clave_copia,
                archivo_clave_hmac=ruta_hmac_opt,
                config=self.config,
            )
            self._linea(f"\nInspección aislada de solo lectura ({ins['modo_operacion']}):")
            self._linea(
                f"  Entorno: {ins['entorno']} ({ins['instancia_id'] or 'legado'}) | "
                f"Fecha copia: {ins['fecha_copia_utc']} | Rev: {ins['revision_copia']} | Seq: {ins['secuencia_copia']}"
            )
            self._linea(f"  Conteos en fecha de copia: {ins['conteos_en_fecha_copia']}")
            self._linea("  Activación permitida: NO | Exportación permitida: NO")
            self._linea(f"  Aviso: {ins['aviso']}")
        else:
            self._linea("Subopción no válida.")

    # --- Opción 11: Consultar vigencia de una exportación ---

    def _menu_vigencia(self) -> None:
        sesion, config = self._exigir_sesion()
        self._linea("\n--- 11. Consultar vigencia de una exportación (vigente_test) ---")
        dirs = (
            [d for d in sorted(config.dir_exportaciones.iterdir()) if d.is_dir()]
            if config.dir_exportaciones.is_dir()
            else []
        )
        if dirs:
            self._linea(f"Exportaciones en {config.dir_exportaciones}:")
            for idx, d in enumerate(dirs, start=1):
                self._linea(f"  [{idx}] {d.name}")
        eleccion = self._pedir("Número de la lista o ruta absoluta del directorio de exportación")
        if not eleccion:
            return
        if eleccion.isdigit():
            num = int(eleccion)
            if 1 <= num <= len(dirs):
                ruta = dirs[num - 1]
            else:
                raise ErrorCustodia("Número fuera de rango.")
        else:
            ruta = Path(eleccion)
        res = servicios.consultar_vigencia_exportacion(
            sesion,
            ruta,
            entorno_esperado=config.entorno,
            config=config,
        )
        self._linea(f"\nEstado de vigencia: {res['estado_vigencia']}")
        self._linea(f"  Directorio: {res['directorio']}")
        self._linea(f"  Motivo:     {res['motivo']}")
        if res["resumen_control"]:
            rc = res["resumen_control"]
            self._linea(
                f"  Resumen paquete -> estado={rc.get('estado')} | n={rc.get('n')} | "
                f"componentes={rc.get('componentes')} | objetivo={rc.get('objetivo')} | "
                f"q_sem={rc.get('q_sem')} | ratified={rc.get('ratified')}"
            )

    # --- Opción 12: Ayuda / diagnóstico ---

    def _menu_diagnostico(self) -> None:
        diag = servicios.diagnostico_sesion(self.sesion, self.config)
        self._linea("\n--- 12. Ayuda y diagnóstico del gestor TEST ---")
        self._linea(
            f"  Entorno: {diag['entorno']} | Producción habilitada: {diag['produccion_habilitada']} | "
            f"Conexión Google: {diag['conexion_google_habilitada']}"
        )
        self._linea(
            f"  Contrato: {diag['version_contrato']} | Python: {diag['python_version']} | "
            f"SQLite: {diag['sqlite_version']} | Sesión abierta: {diag['sesion_abierta']}"
        )
        if "ubicaciones" in diag:
            self._linea("  Ubicaciones (sin mostrar secretos):")
            for k, v in diag["ubicaciones"].items():
                self._linea(f"    - {k}: {v}")
        if "integridad_custodia" in diag:
            ic = diag["integridad_custodia"]
            self._linea(
                f"  Integridad SQLite: {'OK' if ic['integridad_ok'] else 'ERROR'} | "
                f"Revisión: {ic['revision']} | Secuencia diario: {ic['secuencia_diario']} | "
                f"E2 inicializada: {ic['recepcion_e2_inicializada']}"
            )
        self._linea("  Límites y advertencias de seguridad:")
        for adv in diag["advertencias_seguridad"]:
            self._linea(f"    * {adv}")

    # --- Opción 13: Google Forms · TEST (P2.06 / P2.07) ---

    def _pedir_rutas_google_opcionales(
        self, config: cfg_mod.ConfigCustodia, *, necesita_manifiesto: bool = True
    ) -> tuple[Path, Path, Path | None, str | None]:
        cred_def = str(config.google_ruta_credenciales) if config.google_ruta_credenciales else None
        tok_def = str(config.google_ruta_token) if config.google_ruta_token else None
        man_def = str(config.google_ruta_manifiesto) if config.google_ruta_manifiesto else None
        cred_txt = self._pedir("Ruta externa de credenciales OAuth (.json)", defecto=cred_def)
        tok_txt = self._pedir("Ruta externa del token OAuth (.json)", defecto=tok_def)
        if not cred_txt or not tok_txt:
            raise ErrorCustodia("Debe indicar las rutas externas de credenciales y token OAuth.")
        man_path: Path | None = None
        if necesita_manifiesto:
            man_txt = self._pedir("Ruta del manifiesto congelado v2.0 (.json)", defecto=man_def)
            if not man_txt:
                raise ErrorCustodia("Debe indicar la ruta del manifiesto congelado del formulario TEST.")
            man_path = Path(man_txt)
        return Path(cred_txt), Path(tok_txt), man_path, config.google_form_id

    def _menu_google_forms_test(self) -> None:
        sesion, config = self._exigir_sesion()
        self._linea("\n--- 13. Google Forms · TEST ---")
        self._linea(" a. Comprobar conexión y estado de autorización")
        self._linea(" b. Verificar el formulario y su manifiesto")
        self._linea(" c. Consultar el estado de sincronización")
        self._linea(" d. Recibir nuevas respuestas")
        self._linea(" e. Revisar incidencias y reconciliar respuestas")
        self._linea(" f. Consultar los resultados agregados de la importación")
        self._linea(" g. Configurar referencias externas Google Forms TEST")
        self._linea(" h. Purgar lotes temporales locales de sincronización")
        self._linea(" i. Sincronizar y exportar datasets X/y (Google -> E1+E2 -> E3)")
        self._linea(" 0. Volver")
        sub = self._pedir("Elija una acción").casefold()
        if sub in ("", "0"):
            return

        if sub == "a":
            cred, tok, _, fid_cfg = self._pedir_rutas_google_opcionales(config, necesita_manifiesto=False)
            fid = self._pedir("formId TEST para probar lectura (vacío=solo diagnóstico local)", defecto=fid_cfg or "")
            probar = bool(fid)
            res = servicios.diagnosticar_google_forms_test(
                cred,
                tok,
                form_id=fid or None,
                probar_lectura=probar,
            )
            self._linea("\nEstado de credenciales y autorización Google Forms TEST:")
            self._linea(
                f"  Credenciales válidas: {'SÍ' if res['credenciales_validas'] else 'NO'} | "
                f"Token presente: {'SÍ' if res['token_presente'] else 'NO'} | "
                f"Token válido: {'SÍ' if res['token_valido'] else 'NO'} | "
                f"Requiere reautorización: {'SÍ' if res['requiere_reautorizacion'] else 'NO'}"
            )
            if res.get("scopes_token"):
                self._linea(f"  Scopes concedidos: {', '.join(res['scopes_token'])}")
            if "prueba_lectura" in res:
                pl = res["prueba_lectura"]
                if pl.get("conexion_ok"):
                    self._linea(
                        f"  Lectura real OK -> {pl.get('alias_instancia')} ({pl.get('form_id')}): "
                        f"{pl.get('preguntas_detectadas')} preguntas, {pl.get('secciones_detectadas')} secciones."
                    )
                else:
                    self._linea(f"  Lectura real BLOQUEADA/ERROR -> {pl.get('motivo')}")
            for adv in res.get("advertencias", []):
                self._linea(f"  [AVISO] {adv}")

        elif sub == "b":
            cred, tok, man, _ = self._pedir_rutas_google_opcionales(config, necesita_manifiesto=True)
            assert man is not None
            res = servicios.verificar_formulario_google_test(cred, tok, man)
            self._linea(f"\nVerificación estructural: {'VÁLIDO' if res['valido'] else 'BLOQUEADO (CAMBIOS DETECTADOS)'}")
            self._linea(f"  formId: {res['form_id']} | Aviso: {res['notice_version']} | Registro: {res['estado_registro']}")
            self._linea(f"  Huella esperada:  {res['huella_esperada']}")
            self._linea(f"  Huella observada: {res['huella_observada']}")
            self._linea(f"  Diferencias: {res['num_diferencias']} | {res['resumen']}")
            for diff in res["diferencias"][:10]:
                self._linea(f"    - [{diff['codigo']}] {diff['elemento']}: {diff['detalle']}")

        elif sub == "c":
            est = servicios.estado_sincronizacion_google_test(sesion, config)
            self._linea("\nEstado de sincronización Google Forms TEST:")
            self._linea(
                f"  Sincronizaciones registradas: {est['sincronizaciones_registradas']} "
                f"(OK={est['exitosas']}, fallidas={est['fallidas']}) | "
                f"Revisiones en forms_control: {est['revisiones_en_forms_control']}"
            )
            cfg_g = est.get("configuracion_google", {})
            if cfg_g:
                self._linea(
                    f"  Configuración -> formId={cfg_g['form_id'] or '-'} | "
                    f"credenciales={'OK' if cfg_g['credenciales_presentes'] else 'FALTA'} | "
                    f"token={'OK' if cfg_g['token_presente'] else 'FALTA'} | "
                    f"manifiesto={'OK' if cfg_g['manifiesto_presente'] else 'FALTA'} | "
                    f"retención lotes={cfg_g['retencion_lote_horas']}h "
                    f"(temporales actuales={cfg_g['lotes_temporales_actuales']})"
                )
            ult = est["ultima_sincronizacion"]
            if ult is not None:
                self._linea(
                    f"  Última sincronización #{ult['sync_id']} [{ult['estado']}] ({ult['fecha_utc']}): "
                    f"páginas={ult['paginas']} | descargadas={ult['descargadas']} | "
                    f"aceptadas={ult['aceptadas']} | repetidas={ult['repetidas']} | "
                    f"rechazadas={ult['rechazadas']} | cuarentena={ult['en_cuarentena']} | "
                    f"ausentes_inesperadas={ult['ausentes_inesperadas']} | "
                    f"ausentes_retiradas={ult['ausentes_retiradas']}"
                )
                self._linea(f"  Detalle: {ult['detalle_sanitizado']}")

        elif sub == "d":
            cred, tok, man, _ = self._pedir_rutas_google_opcionales(config, necesita_manifiesto=True)
            assert man is not None
            conservar = self._confirmar(
                f"¿Conservar lote temporal protegido en dir_lotes (retención {config.google_retencion_lote_horas}h)?"
            )
            if not self._confirmar("¿Verificar estructura y descargar respuestas nuevas desde Google Forms TEST?"):
                self._linea("Sincronización cancelada.")
                return
            res = servicios.sincronizar_google_forms_test(
                sesion,
                config,
                cred,
                tok,
                man,
                conservar_lote_temporal=conservar,
            )
            r = res["resumen"]
            rec = res["reconciliacion_ausencias"]
            self._linea(f"\nSincronización Google Forms TEST #{res['sync_id']} completada:")
            self._linea(
                f"  formId={res['form_id']} | páginas={res['num_paginas_descargadas']} | "
                f"huella={_corto(res['huella_verificada'])}"
            )
            self._linea(
                f"  Descargadas={r['leidas']} | Aceptadas={r['altas']} | Repetidas={r['repetidas']} | "
                f"Rechazadas={res['rechazadas_en_esta_sync']} | Cuarentena(ediciones)={r['ediciones']} | "
                f"Pares concordantes={r['pares_concordantes']}"
            )
            self._linea(
                f"  Reconciliación completa -> ausentes inesperadas={rec['ausentes_inesperadas_count']} | "
                f"ausentes tras retirada={rec['ausentes_retiradas_count']} | "
                f"incidencias nuevas={res['incidencias_nuevas_count']}"
            )
            if res["lote_guardado"]:
                self._linea(f"  Lote temporal protegido guardado en: {res['lote_guardado']}")

        elif sub == "e":
            ejecutar_sync = self._confirmar("¿Ejecutar una descarga completa nueva antes de reconciliar?")
            cred = tok = man = None
            if ejecutar_sync:
                cred, tok, man, _ = self._pedir_rutas_google_opcionales(config, necesita_manifiesto=True)
            res = servicios.reconciliar_google_forms_test(
                sesion,
                config,
                ejecutar_sincronizacion=ejecutar_sync,
                ruta_credenciales=cred,
                ruta_token=tok,
                ruta_manifiesto=man,
            )
            self._linea("\nRevisión de incidencias y reconciliación Google Forms TEST:")
            self._linea(
                f"  Incidencias abiertas: {res['incidencias_abiertas_total']} "
                f"({res['incidencias_abiertas_por_tipo'] or 'ninguna'})"
            )
            self._linea(
                f"  Episodios en cuarentena: {len(res['episodios_en_cuarentena'])} | "
                f"Episodios Q14: {len(res['episodios_en_q14'])} | "
                f"Retiradas con propagación pendiente: {len(res['retiradas_con_propagacion_pendiente'])}"
            )
            for inc in res["incidencias_abiertas"][:15]:
                self._linea(
                    f"    - {inc['incident_id']} [{inc['tipo']}/{inc['estado']}] "
                    f"ep={_corto(inc['relationship_id'])} | {inc['motivo_sanitizado']}"
                )
            for regla in res["reglas_reconciliacion"]:
                self._linea(f"  * {regla}")

        elif sub == "f":
            agg = servicios.resultados_agregados_google_test(sesion, config)
            desg = agg["respuestas_rechazadas_desglose"]
            self._linea("\nResultados agregados de importación (sin contenido íntimo ni códigos):")
            self._linea(
                f"  Última descarga: descargadas={agg['descargadas_ultima_sync']} | "
                f"repetidas={agg['repetidas_ultima_sync']} | "
                f"ausentes_inesperadas={agg['ausentes_inesperadas_ultima_sync']} | "
                f"ausentes_retiradas={agg['ausentes_retiradas_ultima_sync']}"
            )
            self._linea(
                f"  Acumulado historial: total={agg['respuestas_en_historial_total']} | "
                f"aceptadas={agg['respuestas_aceptadas']} | "
                f"rechazadas={agg['respuestas_rechazadas_total']} | "
                f"cuarentena(ediciones)={agg['respuestas_en_cuarentena_ediciones']}"
            )
            self._linea(
                f"  Desglose rechazos: cod_inválido={desg['codigos_invalidos']} | "
                f"negativas={desg['negativas_no_vinculadas']} | sin_evidencia={desg['sin_evidencia']} | "
                f"consentimiento={desg['consentimiento_incompatible']} | reenvíos={desg['reenvios_invitacion_usada']} | "
                f"formato={desg['formato_invalido']} | revisión={desg['revision_datos']}"
            )
            self._linea(
                f"  Episodios: total={agg['episodios_total']} | con ambos informes={agg['episodios_con_ambos_informes']} | "
                f"candidatos condicionales={agg['episodios_candidatos_condicionales']} | "
                f"pendientes={agg['episodios_pendientes_total']} "
                f"(sin envíos={agg['episodios_pendientes_sin_envios']}, falta informe={agg['episodios_pendientes_falta_informe']})"
            )
            self._linea(
                f"  Bloqueados/revisión: revisión={agg['episodios_en_revision']} | "
                f"Q14={agg['episodios_revision_q14']} | retirados={agg['episodios_retirados']}"
            )

        elif sub == "g":
            self._linea("\nConfigurar referencias externas Google Forms TEST (nunca tokens incrustados):")
            fid = self._pedir("formId TEST autorizado", defecto=config.google_form_id or "") or None
            furl = self._pedir("URL limpia del formulario TEST (sin código/prefill)", defecto=config.google_form_url or "") or None
            cred = self._pedir(
                "Ruta externa de credenciales OAuth (.json)",
                defecto=str(config.google_ruta_credenciales) if config.google_ruta_credenciales else "",
            ) or None
            tok = self._pedir(
                "Ruta externa del archivo token OAuth (.json)",
                defecto=str(config.google_ruta_token) if config.google_ruta_token else "",
            ) or None
            man = self._pedir(
                "Ruta del manifiesto congelado v2.0 (.json)",
                defecto=str(config.google_ruta_manifiesto) if config.google_ruta_manifiesto else "",
            ) or None
            ret_txt = self._pedir(
                "Retención máxima de lotes temporales en horas (0=no conservar, 1..168)",
                defecto=str(config.google_retencion_lote_horas),
            )
            try:
                ret_h = int(ret_txt)
            except ValueError:
                raise ErrorCustodia("La retención en horas debe ser un entero entre 0 y 168.") from None
            nueva_cfg, guardada = servicios.configurar_google_forms_test(
                config,
                google_form_id=fid,
                google_form_url=furl,
                google_ruta_credenciales=cred,
                google_ruta_token=tok,
                google_ruta_manifiesto=man,
                google_retencion_lote_horas=ret_h,
                ruta_config_json=self.ruta_config,
            )
            self.config = nueva_cfg
            self._linea("Referencias externas Google Forms TEST actualizadas.")
            if guardada is not None:
                self._linea(f"Configuración guardada en: {guardada}")

        elif sub == "h":
            forzar = self._confirmar("¿Eliminar TODOS los lotes temporales Google (no solo los vencidos)?")
            purga = cfg_mod.purgar_lotes_temporales_google(config, forzar_todos=forzar)
            self._linea(
                f"\nPurga completada (retención={purga['retencion_horas']}h): "
                f"eliminados={purga['eliminados_count']} | conservados={purga['conservados_count']}."
            )
        elif sub == "i":
            cred, tok, man, _ = self._pedir_rutas_google_opcionales(config, necesita_manifiesto=True)
            assert man is not None
            nombre = self._pedir("Nombre para la nueva carpeta de salida (vacío=automático)") or None
            if not self._confirmar(
                "¿Sincronizar Google Forms TEST y exportar datasets X/y/particiones sin intervención manual?"
            ):
                self._linea("Operación cancelada.")
                return
            res = servicios.exportar_desde_google_forms_test(
                sesion,
                config,
                cred,
                tok,
                man,
                nombre_salida=nombre,
            )
            self._linea("\nExportación conectada Google Forms TEST -> E3 finalizada:")
            self._linea(f"  Salida:      {res['directorio_salida']}")
            self._linea(
                f"  Estado:      {res['estado_publicacion']} | "
                f"Vigencia: {'VIGENTE' if res['vigente'] else 'NO VIGENTE'}"
            )
            self._linea(
                f"  Elegibles:   {res['elegibles']} | Componentes: {res['componentes']} | "
                f"Reserva: {res['reserva']}"
            )
        else:
            self._linea("Subopción no válida.")

    # --- Opción 14: Entornos, preproducción y diagnóstico de seguridad Windows (P3-A) ---

    def _mostrar_resumen_diagnostico_p3a(self, diag: dict[str, Any]) -> None:
        self._linea(
            "\nDiagnóstico de entorno y seguridad Windows (solo lectura, sin cambios en el equipo):"
        )
        self._linea(
            f"  Entorno: {diag['entorno']} | Instancia: {diag.get('instancia_id') or '-'} | "
            f"Producción habilitada: {'SÍ' if diag['produccion_habilitada'] else 'NO (BLOQUEADA)'}"
        )
        self._linea(
            f"  Veredictos -> Seguridad Windows: {diag['veredicto_seguridad_windows']} | "
            f"Carpetas NTFS: {diag['veredicto_carpetas_ntfs']} | "
            f"Volúmenes/Cifrado: {diag['veredicto_volumenes_y_cifrado']} | "
            f"Secretos: {diag['veredicto_secretos']} | "
            f"Producción: {diag['veredicto_produccion']}"
        )
        cnt = diag["resumen_conteos"]
        self._linea(
            f"  Carpetas sensibles ({cnt['carpetas_total']}): APTO={cnt['carpetas_apto']}, "
            f"BLOQUEADO={cnt['carpetas_bloqueado']}, NO_VERIFICABLE={cnt['carpetas_no_verificable']}"
        )
        for c in diag["carpetas_sensibles"]:
            self._linea(
                f"    - {c['nombre']}: [{c['veredicto']}] propietario={c['propietario_estado']} | "
                f"terceros={'SÍ' if c['acceso_no_autorizado'] else 'NO'}"
            )
        self._linea(
            f"  Volúmenes ({cnt['volumenes_total']}): APTO={cnt['volumenes_apto']}, "
            f"BLOQUEADO={cnt['volumenes_bloqueado']}, NO_VERIFICABLE={cnt['volumenes_no_verificable']}"
        )
        for v in diag["volumenes"]:
            self._linea(
                f"    - {v['volumen']} ({v['tipo_unidad']}/{v['sistema_archivos']}): "
                f"cifrado={v['estado_cifrado']} -> [{v['veredicto']}]"
            )
        sec = diag["secretos"]
        self._linea(
            f"  Secretos -> HMAC [{sec['clave_hmac']['veredicto']}] "
            f"(huella={sec['clave_hmac'].get('huella_publica_sha256') or '-'}) | "
            f"OAuth [{sec['oauth']['veredicto']}] | rotación automática: DESHABILITADA"
        )
        self._linea("  Motivos por los que PRODUCCION permanece bloqueada:")
        for motivo in diag["motivos_bloqueo_produccion"]:
            self._linea(f"    * {motivo}")

    def _menu_entornos_seguridad(self) -> None:
        self._linea("\n--- 14. Entornos, preproducción y seguridad Windows (P3-A) ---")
        self._linea(" a. Diagnóstico de entorno, seguridad Windows y bloqueo de producción")
        self._linea(" b. Preparar instancia vacía de PREPRODUCCION (datos ficticios)")
        self._linea(" c. Comprobar aislamiento entre dos configuraciones (p. ej. TEST vs PREPRODUCCION)")
        self._linea(" d. Ver plantillas sin secretos (TEST / PREPRODUCCION / PRODUCCION bloqueada)")
        self._linea(" e. Ver política de custodia, recuperación y sustitución de claves HMAC")
        self._linea(" 0. Volver")
        sub = self._pedir("Elija una acción").casefold()
        if sub in ("", "0"):
            return
        if sub == "a":
            conf_obj = self.config
            ses_obj = self.sesion
            if conf_obj is None:
                ruta_cfg = self._pedir("Ruta absoluta del archivo JSON de configuración (TEST/PREPRODUCCION/PRODUCCION)")
                if not ruta_cfg:
                    return
                conf_obj = cfg_mod.cargar_configuracion(ruta_cfg)
                ses_obj = None
            ruta_comp = self._pedir("Ruta JSON opcional de otro entorno para verificar aislamiento (vacío=omitir)")
            otras = (cfg_mod.cargar_configuracion(ruta_comp),) if ruta_comp else ()
            ruta_req = self._pedir("Ruta JSON opcional de requisitos institucionales (vacío=todos pendientes)") or None
            diag = servicios.diagnosticar_entorno_y_seguridad(
                conf_obj,
                sesion=ses_obj,
                otras_configs=otras,
                ruta_requisitos_institucionales=ruta_req,
            )
            self._mostrar_resumen_diagnostico_p3a(diag)
        elif sub == "b":
            self._linea(
                "\nPreparación de instancia vacía PREPRODUCCION (reproduce condiciones de producción "
                "con datos 100 % ficticios; nunca migra datos desde TEST)."
            )
            raiz = self._pedir("Carpeta raíz externa nueva para PREPRODUCCION")
            if not raiz:
                return
            inst_id = self._pedir("Identificador de instancia PREPRODUCCION", defecto="preprod-ensayo-01")
            zona = self._pedir("Zona horaria (UTC / Europe/Madrid / Atlantic/Canary)", defecto="Europe/Madrid")
            aviso = self._pedir("Versión de aviso PREPROD-*", defecto="PREPROD-FORM-A-V1")
            ref_txt = self._pedir("Ruta JSON de instancia TEST existente para verificar aislamiento (vacío=omitir)")
            refs = (cfg_mod.cargar_configuracion(ref_txt),) if ref_txt else ()
            if not self._confirmar("¿Crear esta instancia PREPRODUCCION vacía con clave HMAC exclusiva?"):
                self._linea("Preparación cancelada.")
                return
            res = servicios.preparar_preproduccion(
                raiz,
                instancia_id=inst_id,
                zona_horaria=zona,
                version_aviso_defecto=aviso,
                configs_referencia_aislamiento=refs,
            )
            self._linea(f"\nInstancia PREPRODUCCION preparada vacía: {res['instancia_id']}")
            self._linea(f"  Configuración guardada en: {res['config_guardada_en']}")
            self._mostrar_resumen_diagnostico_p3a(res["diagnostico_seguridad"])
            if self._confirmar("¿Abrir ahora esta instancia PREPRODUCCION en la sesión actual?"):
                conf_pre = cfg_mod.cargar_configuracion(res["config_guardada_en"])
                self._abrir_y_activar(conf_pre, Path(res["config_guardada_en"]))
        elif sub == "c":
            ruta_a = self._pedir("Ruta absoluta de la primera configuración JSON (p. ej. TEST)")
            ruta_b = self._pedir("Ruta absoluta de la segunda configuración JSON (p. ej. PREPRODUCCION o PRODUCCION)")
            if not ruta_a or not ruta_b:
                return
            res = servicios.comprobar_aislamiento_configuraciones(
                cfg_mod.cargar_configuracion(ruta_a),
                cfg_mod.cargar_configuracion(ruta_b),
            )
            self._linea(
                f"\nAislamiento {res['entorno_a']} vs {res['entorno_b']}: "
                f"{'AISLADAS (OK)' if res['aisladas'] else 'CONFLICTOS DETECTADOS'}"
            )
            for c in res["conflictos"]:
                self._linea(f"  [CONFLICTO] {c}")
        elif sub == "d":
            tipo = self._pedir("Plantilla a mostrar (TEST / PREPRODUCCION / PRODUCCION)", defecto="PREPRODUCCION").upper()
            if tipo == "TEST":
                self._linea(_json_limpio(cfg_mod.plantilla_configuracion()))
            elif tipo == "PREPRODUCCION":
                self._linea(_json_limpio(cfg_mod.plantilla_configuracion_preproduccion()))
            elif tipo == "PRODUCCION":
                self._linea(_json_limpio(cfg_mod.plantilla_configuracion_produccion()))
            else:
                self._linea("Entorno no reconocido (use TEST, PREPRODUCCION o PRODUCCION).")
        elif sub == "e":
            self._linea(_json_limpio(seguridad.politica_recuperacion_y_sustitucion_claves()))
        else:
            self._linea("Subopción no válida.")


# ---------------------------------------------------------------------------
# Subcomandos CLI equivalentes (reutilizan exactamente servicios.py)
# ---------------------------------------------------------------------------


class _ParserSanitizado(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.exit(2, "Argumentos CLI incorrectos. Consulte --help.\n")


def _leer_codigo_stdin_o_prompt(usar_stdin: bool, etiqueta: str) -> str:
    if usar_stdin:
        linea = sys.stdin.readline().lstrip("\ufeff").strip()
        if not linea:
            raise ErrorCustodia("No se recibió ningún código por entrada estándar.")
        return linea
    valor = _leer_secreto_consola(f"{etiqueta} (entrada oculta): ").lstrip("\ufeff").strip()
    if not valor:
        raise ErrorCustodia("No se proporcionó ningún código.")
    return valor


def _emitir_resultado(datos: Any, *, como_json: bool) -> None:
    if como_json:
        print(_json_limpio(datos))
        return
    if isinstance(datos, list):
        if not datos:
            print("(sin registros)")
            return
        for idx, item in enumerate(datos, start=1):
            print(f"[{idx}] {json.dumps(item, ensure_ascii=False, default=str)}")
    elif isinstance(datos, dict):
        for k, v in datos.items():
            if isinstance(v, (dict, list)):
                print(f"{k}: {json.dumps(v, ensure_ascii=False, default=str)}")
            else:
                print(f"{k}: {v}")
    else:
        print(datos)


def _construir_parser() -> argparse.ArgumentParser:
    parser = _ParserSanitizado(
        prog="python -m tfg.custodia.gestor",
        description=(
            "Gestor operativo de custodia TFG en entorno exclusivo TEST. "
            "Sin argumentos abre el menú interactivo en español."
        ),
    )
    parser.add_argument("--config", type=Path, help="Archivo JSON externo de configuración TEST (para modo menú)")
    sub = parser.add_subparsers(dest="comando")

    # menu
    p_menu = sub.add_parser("menu", help="Abrir el menú interactivo en español")
    p_menu.add_argument("--config", type=Path, help="Archivo JSON externo de configuración TEST")

    # plantilla
    p_plant = sub.add_parser("plantilla", help="Mostrar la plantilla JSON de configuración sin secretos")
    p_plant.add_argument(
        "--entorno",
        default="TEST",
        choices=("TEST", "PREPRODUCCION", "PRODUCCION"),
        help="Entorno de la plantilla (por defecto TEST)",
    )
    p_plant.add_argument("--json", action="store_true", dest="como_json")

    # init
    p_init = sub.add_parser("init", help="Inicializar una custodia vacía nueva (TEST o PREPRODUCCION)")
    p_init.add_argument("--entorno", default="TEST", help="TEST o PREPRODUCCION (PRODUCCION se rechaza)")
    p_init.add_argument("--instancia-id", help="Identificador único de instancia (obligatorio en PREPRODUCCION)")
    p_init.add_argument("--raiz", type=Path, help="Carpeta raíz externa para crear subcarpetas separadas")
    p_init.add_argument("--base", type=Path)
    p_init.add_argument("--diario", type=Path)
    p_init.add_argument("--informes", type=Path)
    p_init.add_argument("--archivo-clave", type=Path)
    p_init.add_argument("--sin-archivo-clave", action="store_true", help="Usar variable TFG_CUSTODIA_HMAC_HEX (solo TEST)")
    p_init.add_argument("--copias", type=Path)
    p_init.add_argument("--lotes", type=Path)
    p_init.add_argument("--exportaciones", type=Path)
    p_init.add_argument("--temporales", type=Path, help="Carpeta dedicada para archivos temporales protegidos")
    p_init.add_argument("--zona-horaria", default="UTC")
    p_init.add_argument("--version-aviso", help="Versión de aviso (TEST-* o PREPROD-*)")
    p_init.add_argument("--generar-clave", action="store_true", help="Crear clave aleatoria nueva de 32 bytes")
    p_init.add_argument("--config-salida", type=Path, help="Guardar configuración JSON externa en esta ruta")
    p_init.add_argument("--json", action="store_true", dest="como_json")

    def _add_common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--config", type=Path, required=True, help="Archivo JSON externo de configuración TEST")
        p.add_argument("--json", action="store_true", dest="como_json")

    # diagnostico
    p_diag = sub.add_parser("diagnostico", help="Mostrar diagnóstico de integridad y entorno TEST")
    _add_common(p_diag)

    # participante
    p_part = sub.add_parser("participante", help="Gestión de participantes seudónimos")
    sp_part = p_part.add_subparsers(dest="accion", required=True)
    p_pa = sp_part.add_parser("alta", help="Dar de alta un participante nuevo")
    _add_common(p_pa)
    p_pr = sp_part.add_parser("reconocer", help="Reconocer participante por código personal (sin duplicar)")
    _add_common(p_pr)
    p_pr.add_argument("--codigo-stdin", action="store_true", help="Leer el código personal desde stdin")
    p_pl = sp_part.add_parser("listar", help="Listar participantes registrados")
    _add_common(p_pl)

    # par
    p_par = sub.add_parser("par", help="Consultar pares canónicos")
    sp_par = p_par.add_subparsers(dest="accion", required=True)
    p_par_l = sp_par.add_parser("listar", help="Listar pares y estado Q14")
    _add_common(p_par_l)

    # episodio
    p_ep = sub.add_parser("episodio", help="Gestión de episodios H/M")
    sp_ep = p_ep.add_subparsers(dest="accion", required=True)
    p_ep_c = sp_ep.add_parser("crear", help="Registrar nuevo episodio con posiciones explícitas H/M")
    _add_common(p_ep_c)
    p_ep_c.add_argument("--h", required=True, dest="person_h_id", help="person_id en posición H")
    p_ep_c.add_argument("--m", required=True, dest="person_m_id", help="person_id en posición M")
    p_ep_l = sp_ep.add_parser("listar", help="Listar episodios")
    _add_common(p_ep_l)
    p_ep_d = sp_ep.add_parser("detalle", help="Detalle seguro de un episodio sin códigos ni respuestas")
    _add_common(p_ep_d)
    p_ep_d.add_argument("--episodio", required=True)

    # invitacion
    p_inv = sub.add_parser("invitacion", help="Gestión de invitaciones")
    sp_inv = p_inv.add_subparsers(dest="accion", required=True)
    p_inv_l = sp_inv.add_parser("listar", help="Listar invitaciones sin revelar códigos")
    _add_common(p_inv_l)
    p_inv_l.add_argument("--episodio")
    p_inv_l.add_argument("--solo-vigentes", action="store_true")
    p_inv_r = sp_inv.add_parser("revocar", help="Revocar invitación por ID o por código desde stdin")
    _add_common(p_inv_r)
    p_inv_r.add_argument("--invitation-id")
    p_inv_r.add_argument("--codigo-stdin", action="store_true")
    p_inv_r.add_argument("--confirmar", action="store_true")
    p_inv_e = sp_inv.add_parser("reemitir", help="Reemitir invitación tras revocación")
    _add_common(p_inv_e)
    p_inv_e.add_argument("--episodio", required=True)
    p_inv_e.add_argument("--persona", required=True)
    p_inv_e.add_argument("--confirmar", action="store_true")

    # consentimiento
    p_cons = sub.add_parser("consentimiento", help="Consulta y simulación TEST de consentimientos")
    sp_cons = p_cons.add_subparsers(dest="accion", required=True)
    p_cons_c = sp_cons.add_parser("consultar", help="Consultar consentimientos")
    _add_common(p_cons_c)
    p_cons_c.add_argument("--episodio")
    p_cons_c.add_argument("--invitation-id")
    p_cons_s = sp_cons.add_parser("simular-test", help="Simular consentimiento (SOLO_SIMULACION_TEST)")
    _add_common(p_cons_s)
    p_cons_s.add_argument("--codigo-stdin", action="store_true")
    p_cons_s.add_argument("--decision", choices=("si", "no"), required=True)
    p_cons_s.add_argument("--version", required=True)
    p_cons_s.add_argument("--desde")
    p_cons_s.add_argument("--hasta")
    p_cons_s.add_argument("--confirmar-simulacion-test", action="store_true")

    # lote
    p_lote = sub.add_parser("lote", help="Inspección y recepción de lotes ficticios TEST")
    sp_lote = p_lote.add_subparsers(dest="accion", required=True)
    p_lote_i = sp_lote.add_parser("inspeccionar", help="Validar manifiesto y estructura de un lote JSON")
    p_lote_i.add_argument("--lote", type=Path, required=True)
    p_lote_i.add_argument("--json", action="store_true", dest="como_json")
    p_lote_r = sp_lote.add_parser("recibir", help="Recibir lote ficticio con recibir_test")
    _add_common(p_lote_r)
    p_lote_r.add_argument("--lote", type=Path, required=True)

    # panel
    p_panel = sub.add_parser("panel", help="Panel de seguimiento agregado")
    _add_common(p_panel)

    # incidencia
    p_inc = sub.add_parser("incidencia", help="Gestión controlada de incidencias")
    sp_inc = p_inc.add_subparsers(dest="accion", required=True)
    p_inc_l = sp_inc.add_parser("listar", help="Listar incidencias")
    _add_common(p_inc_l)
    p_inc_l.add_argument("--episodio")
    p_inc_l.add_argument("--estado")
    p_inc_r = sp_inc.add_parser("registrar", help="Registrar incidencia administrativa")
    _add_common(p_inc_r)
    p_inc_r.add_argument("--tipo", required=True)
    p_inc_r.add_argument("--referencia", required=True)
    p_inc_r.add_argument("--episodio")
    p_inc_r.add_argument("--motivo", default="INCIDENCIA_OPERATIVA_TEST")
    p_inc_r.add_argument("--nota", default="")
    p_inc_r.add_argument("--confirmar", action="store_true")
    p_inc_a = sp_inc.add_parser("actualizar", help="Actualizar estado de una incidencia")
    _add_common(p_inc_a)
    p_inc_a.add_argument("--incident-id", required=True)
    p_inc_a.add_argument("--estado", required=True)
    p_inc_a.add_argument("--motivo", required=True)
    p_inc_a.add_argument("--nota", default="")
    p_inc_a.add_argument("--confirmar", action="store_true")

    # retirada
    p_ret = sub.add_parser("retirada", help="Retiradas lógicas y propagaciones")
    sp_ret = p_ret.add_subparsers(dest="accion", required=True)
    p_ret_p = sp_ret.add_parser("previsualizar", help="Previsualizar episodios afectados")
    _add_common(p_ret_p)
    p_ret_p.add_argument("--persona", required=True)
    p_ret_p.add_argument("--episodio")
    p_ret_r = sp_ret.add_parser("registrar", help="Registrar retirada previa confirmación")
    _add_common(p_ret_r)
    p_ret_r.add_argument("--persona", required=True)
    p_ret_r.add_argument("--episodio")
    p_ret_r.add_argument("--confirmar", action="store_true")
    p_ret_c = sp_ret.add_parser("confirmar-propagacion", help="Confirmar propagación verificada")
    _add_common(p_ret_c)
    p_ret_c.add_argument("--retirada", required=True)
    p_ret_c.add_argument("--destino", required=True)
    p_ret_c.add_argument("--verificada", action="store_true")
    p_ret_l = sp_ret.add_parser("listar", help="Listar retiradas")
    _add_common(p_ret_l)
    p_ret_pg = sp_ret.add_parser("plan-google", help="Consultar procedimiento P2.07 de retirada con Google Forms")
    _add_common(p_ret_pg)
    p_ret_pg.add_argument("--retirada", required=True)
    # P3-C: flujo ampliado de retirada trazable, propagación 6 destinos, Google remoto y regeneración
    p_ret_vc = sp_ret.add_parser("verificar-codigo", help="Verificar solicitante por código personal o de invitación (sin PII)")
    _add_common(p_ret_vc)
    p_ret_vc.add_argument("--codigo-stdin", action="store_true")
    p_ret_ep3 = sp_ret.add_parser("registrar-p3c", help="Registrar solicitud trazable P3-C (invalida invitaciones y abre 6 destinos)")
    _add_common(p_ret_ep3)
    p_ret_ep3.add_argument("--persona", required=True)
    p_ret_ep3.add_argument("--episodio")
    p_ret_ep3.add_argument("--responsable", default="CUSTODIO_TFG")
    p_ret_ep3.add_argument("--confirmar", action="store_true")
    p_ret_est = sp_ret.add_parser("estado", help="Consultar panel o estado detallado ABIERTA/COMPLETA de retiradas P3-C")
    _add_common(p_ret_est)
    p_ret_est.add_argument("--retirada")
    p_ret_prop = sp_ret.add_parser("propagar", help="Registrar estado y evidencia de propagación P3-C por destino")
    _add_common(p_ret_prop)
    p_ret_prop.add_argument("--retirada", required=True)
    p_ret_prop.add_argument("--destino", required=True)
    p_ret_prop.add_argument("--estado", required=True)
    p_ret_prop.add_argument("--responsable", required=True)
    p_ret_prop.add_argument("--evidencia", required=True)
    p_ret_prop.add_argument("--tipo-tratamiento")
    p_ret_prop.add_argument("--verificada", action="store_true")
    p_ret_gl = sp_ret.add_parser("google-localizar", help="Localizar responseId remotos de una retirada (uso restringido custodia)")
    _add_common(p_ret_gl)
    p_ret_gl.add_argument("--retirada", required=True)
    p_ret_gv = sp_ret.add_parser("google-verificar", help="Verificar retirada con barrido OAuth real de solo lectura y checklist de copias")
    _add_common(p_ret_gv)
    p_ret_gv.add_argument("--retirada", required=True)
    p_ret_gv.add_argument("--responsable", required=True)
    p_ret_gv.add_argument("--evidencia", required=True, help="Evidencia sanitizada de actuación manual previamente autorizada")
    p_ret_gv.add_argument("--forms-revisado", action="store_true")
    p_ret_gv.add_argument("--sheets-revisado", action="store_true")
    p_ret_gv.add_argument("--drive-revisado", action="store_true")
    p_ret_gv.add_argument("--papelera-revisada", action="store_true")
    p_ret_gv.add_argument("--confirmar", action="store_true")
    p_ret_ea = sp_ret.add_parser("exportaciones-afectadas", help="Detectar por linaje exportaciones afectadas por una retirada")
    _add_common(p_ret_ea)
    p_ret_ea.add_argument("--retirada", required=True)
    p_ret_ea.add_argument("--form-id")
    p_ret_reg = sp_ret.add_parser("regenerar-exportacion", help="Regenerar dataset limpio excluyendo datos retirados y registrar reemplazo")
    _add_common(p_ret_reg)
    p_ret_reg.add_argument("--retirada", required=True)
    p_ret_reg.add_argument("--lote", type=Path, required=True)
    p_ret_reg.add_argument("--nombre")
    p_ret_reg.add_argument("--responsable", default="CUSTODIO_TFG")
    p_ret_reg.add_argument("--confirmar", action="store_true")

    # ciclo-vida (P3-C: política de conservación, inventario y limpieza local confirmada)
    p_cv = sub.add_parser("ciclo-vida", help="Conservación parametrizable, inventario y tratamiento local (P3-C)")
    sp_cv = p_cv.add_subparsers(dest="accion", required=True)
    p_cv_inv = sp_cv.add_parser("inventario", help="Inventario de lotes, informes, exportaciones, copias y futuros modelos")
    _add_common(p_cv_inv)
    p_cv_inv.add_argument("--politica", type=Path)
    p_cv_inv.add_argument("--dir-modelos", type=Path)
    p_cv_prev = sp_cv.add_parser("previsualizar-limpieza", help="Previsualizar eliminación física local controlada")
    _add_common(p_cv_prev)
    p_cv_prev.add_argument("--politica", type=Path)
    p_cv_exec = sp_cv.add_parser("ejecutar-limpieza", help="Ejecutar limpieza local con confirmación explícita")
    _add_common(p_cv_exec)
    p_cv_exec.add_argument("--politica", type=Path)
    p_cv_exec.add_argument("--confirmar", action="store_true")

    # exportar
    p_exp = sub.add_parser("exportar", help="Procesar lote completo TEST y exportar datasets X/y")
    _add_common(p_exp)
    p_exp.add_argument("--lote", type=Path, required=True)
    p_exp.add_argument("--destino", type=Path)
    p_exp.add_argument("--nombre")

    # vigencia
    p_vig = sub.add_parser("vigencia", help="Comprobar vigencia de una exportación con vigente_test")
    _add_common(p_vig)
    p_vig.add_argument("--directorio", type=Path, required=True)

    # copia
    p_cop = sub.add_parser(
        "copia",
        help="Copias de seguridad (E1 base principal y P3-B copias completas cifradas) y restauración",
    )
    sp_cop = p_cop.add_subparsers(dest="accion", required=True)
    p_cop_c = sp_cop.add_parser("crear", help="Crear copia firmada de la base principal (alcance limitado solo E1)")
    _add_common(p_cop_c)
    p_cop_c.add_argument("--destino", type=Path)
    p_cop_c.add_argument("--nombre")
    p_cop_v = sp_cop.add_parser("verificar", help="Verificar copia firmada E1 y compatibilidad")
    _add_common(p_cop_v)
    p_cop_v.add_argument("--copia", type=Path, required=True)
    p_cop_r = sp_cop.add_parser("restaurar", help="Restaurar copia E1 hacia destino nuevo")
    _add_common(p_cop_r)
    p_cop_r.add_argument("--copia", type=Path, required=True)
    p_cop_r.add_argument("--destino-nuevo", type=Path, required=True)
    p_cop_r.add_argument("--confirmar", action="store_true")
    p_cop_r.add_argument("--actualizar-config", action="store_true")
    p_cop_r.add_argument(
        "--config-destino",
        type=Path,
        help="Ruta externa .json alternativa donde guardar la configuración actualizada",
    )
    p_cop_rec = sp_cop.add_parser(
        "recuperar-config",
        help="Verificar una base ya restaurada contra el diario y guardar su JSON de configuración",
    )
    _add_common(p_cop_rec)
    p_cop_rec.add_argument("--base-activa", type=Path, required=True)
    p_cop_rec.add_argument("--diario-activo", type=Path)
    p_cop_rec.add_argument("--informes-activos", type=Path)
    p_cop_rec.add_argument("--raiz-restaurada", type=Path)
    p_cop_rec.add_argument("--config-salida", type=Path, help="Ruta destino .json (por defecto --config)")
    p_cop_rec.add_argument("--confirmar", action="store_true")

    # P3-B: Copias completas cifradas, inventario, verificación, simulación, restauración y sobres HMAC
    p_cop_gk = sp_cop.add_parser(
        "generar-clave-copia",
        help="Generar clave independiente de 256 bits para cifrado de copias completas P3-B",
    )
    p_cop_gk.add_argument("--salida", type=Path, required=True)
    p_cop_gk.add_argument("--config", type=Path)
    p_cop_gk.add_argument("--json", action="store_true", dest="como_json")

    p_cop_cc = sp_cop.add_parser(
        "completa-crear",
        help="Crear copia completa cifrada coordinada P3-B (AES-256-GCM)",
    )
    _add_common(p_cop_cc)
    p_cop_cc.add_argument("--clave-copia", type=Path, required=True)
    p_cop_cc.add_argument("--destino", type=Path)
    p_cop_cc.add_argument("--nombre")

    p_cop_ci = sp_cop.add_parser(
        "completa-inventario",
        help="Consultar inventario de copias, vigencia, última verificada y errores de recuperación pendientes",
    )
    _add_common(p_cop_ci)
    p_cop_ci.add_argument("--paquete", type=Path)
    p_cop_ci.add_argument("--clave-copia", type=Path)

    p_cop_cv = sp_cop.add_parser(
        "completa-verificar",
        help="Verificar copia completa cifrada P3-B (AEAD, componentes, 3 bases, firmas E2 y diario acreditado) sin activar",
    )
    p_cop_cv.add_argument("--config", type=Path)
    p_cop_cv.add_argument("--paquete", type=Path, required=True)
    p_cop_cv.add_argument("--clave-copia", type=Path, required=True)
    p_cop_cv.add_argument("--clave-hmac", type=Path)
    p_cop_cv.add_argument("--diario-referencia", type=Path)
    p_cop_cv.add_argument("--estado-proteccion", type=Path, help="Paquete cifrado .tfgprot del estado de protección")
    p_cop_cv.add_argument("--testigo-proteccion", type=Path, help="Testigo independiente verificable (.json)")
    p_cop_cv.add_argument("--json", action="store_true", dest="como_json")

    p_cop_ci_ais = sp_cop.add_parser(
        "completa-inspeccionar",
        help="Inspección aislada de solo lectura de una copia .tfgbkp sin activar generación ni exportar datos",
    )
    p_cop_ci_ais.add_argument("--config", type=Path)
    p_cop_ci_ais.add_argument("--paquete", type=Path, required=True)
    p_cop_ci_ais.add_argument("--clave-copia", type=Path, required=True)
    p_cop_ci_ais.add_argument("--clave-hmac", type=Path)
    p_cop_ci_ais.add_argument("--json", action="store_true", dest="como_json")

    p_cop_ep = sp_cop.add_parser(
        "estado-proteccion-exportar",
        help="Exportar estado de protección cifrado independiente (.tfgprot) y testigo verificable (.json)",
    )
    _add_common(p_cop_ep)
    p_cop_ep.add_argument("--clave-copia", type=Path, required=True)
    p_cop_ep.add_argument("--salida", type=Path, required=True)
    p_cop_ep.add_argument("--testigo-salida", type=Path)
    p_cop_ep.add_argument("--testigo-anterior", type=Path)

    p_cop_cs = sp_cop.add_parser(
        "completa-simular",
        help="Simular restauración completa P3-B en un destino nuevo sin aplicar cambios",
    )
    p_cop_cs.add_argument("--config", type=Path)
    p_cop_cs.add_argument("--paquete", type=Path, required=True)
    p_cop_cs.add_argument("--clave-copia", type=Path, required=True)
    p_cop_cs.add_argument("--raiz-destino", type=Path, required=True)
    p_cop_cs.add_argument("--clave-hmac", type=Path)
    p_cop_cs.add_argument("--diario-referencia", type=Path)
    p_cop_cs.add_argument("--estado-proteccion", type=Path)
    p_cop_cs.add_argument("--testigo-proteccion", type=Path)
    p_cop_cs.add_argument("--reconstruir-alojamiento", action="store_true")
    p_cop_cs.add_argument(
        "--transferir-generacion",
        action="store_true",
        help="Transferencia controlada cuando el alojamiento original sigue activo (desactiva la instancia original)",
    )
    p_cop_cs.add_argument("--config-salida", type=Path)
    p_cop_cs.add_argument("--sobrescribir-config", action="store_true")
    p_cop_cs.add_argument("--json", action="store_true", dest="como_json")

    p_cop_cr = sp_cop.add_parser(
        "completa-restaurar",
        help="Restaurar copia completa cifrada P3-B hacia un destino nuevo y protegido con confirmación",
    )
    p_cop_cr.add_argument("--config", type=Path)
    p_cop_cr.add_argument("--paquete", type=Path, required=True)
    p_cop_cr.add_argument("--clave-copia", type=Path, required=True)
    p_cop_cr.add_argument("--raiz-destino", type=Path, required=True)
    p_cop_cr.add_argument("--clave-hmac", type=Path)
    p_cop_cr.add_argument("--diario-referencia", type=Path)
    p_cop_cr.add_argument("--estado-proteccion", type=Path)
    p_cop_cr.add_argument("--testigo-proteccion", type=Path)
    p_cop_cr.add_argument("--reconstruir-alojamiento", action="store_true")
    p_cop_cr.add_argument(
        "--transferir-generacion",
        action="store_true",
        help="Transferencia controlada cuando el alojamiento original sigue activo (desactiva la instancia original)",
    )
    p_cop_cr.add_argument("--config-salida", type=Path)
    p_cop_cr.add_argument("--sobrescribir-config", action="store_true")
    p_cop_cr.add_argument("--confirmar", action="store_true")
    p_cop_cr.add_argument("--json", action="store_true", dest="como_json")

    p_cop_ke = sp_cop.add_parser(
        "clave-hmac-envolver",
        help="Crear sobre cifrado (.tfgkey, Scrypt+AES-256-GCM) para custodia offline de la clave HMAC",
    )
    p_cop_ke.add_argument("--config", type=Path, required=True)
    p_cop_ke.add_argument("--sobre-salida", type=Path, required=True)
    p_cop_ke.add_argument("--frase-stdin", action="store_true")
    p_cop_ke.add_argument("--confirmar", action="store_true")
    p_cop_ke.add_argument("--json", action="store_true", dest="como_json")

    p_cop_kr = sp_cop.add_parser(
        "clave-hmac-recuperar",
        help="Recuperar la clave HMAC original desde un sobre cifrado (.tfgkey)",
    )
    p_cop_kr.add_argument("--sobre", type=Path, required=True)
    p_cop_kr.add_argument("--clave-salida", type=Path, required=True)
    p_cop_kr.add_argument("--frase-stdin", action="store_true")
    p_cop_kr.add_argument("--huella-esperada")
    p_cop_kr.add_argument("--entorno-esperado")
    p_cop_kr.add_argument("--confirmar", action="store_true")
    p_cop_kr.add_argument("--json", action="store_true", dest="como_json")

    # formulario (P2.03: manifiesto congelado y verificación estructural)
    p_form = sub.add_parser("formulario", help="Manifiesto congelado y verificación de Google Forms A (TEST)")
    sp_form = p_form.add_subparsers(dest="accion", required=True)
    p_form_reg = sp_form.add_parser("registro", help="Mostrar instancias Google Forms autorizadas/bloqueadas en TEST")
    p_form_reg.add_argument("--registry", type=Path)
    p_form_reg.add_argument("--json", action="store_true", dest="como_json")
    p_form_cong = sp_form.add_parser("congelar", help="Congelar manifiesto v2.0 desde un JSON forms.get")
    p_form_cong.add_argument("--form", type=Path, required=True)
    p_form_cong.add_argument("--notice-version", required=True)
    p_form_cong.add_argument("--output", type=Path, required=True)
    p_form_cong.add_argument("--timezone", default="Europe/Madrid", choices=("Europe/Madrid", "Atlantic/Canary", "UTC"))
    p_form_cong.add_argument("--revisado-por", default="Equipo TFG")
    p_form_cong.add_argument("--evidencia", default="Congelación P2.03 desde forms.get")
    p_form_cong.add_argument("--registry", type=Path)
    p_form_cong.add_argument("--sobrescribir", action="store_true")
    p_form_cong.add_argument("--json", action="store_true", dest="como_json")
    p_form_ver = sp_form.add_parser("verificar", help="Verificar estructura forms.get contra manifiesto congelado")
    p_form_ver.add_argument("--form", type=Path, required=True)
    p_form_ver.add_argument("--manifest", type=Path, required=True)
    p_form_ver.add_argument("--registry", type=Path)
    p_form_ver.add_argument("--json", action="store_true", dest="como_json")

    # google (P2.04 / P2.05: OAuth de escritorio, diagnóstico y sincronización manual TEST)
    p_goo = sub.add_parser("google", help="Acceso autenticado de solo lectura a Google Forms API (TEST)")
    sp_goo = p_goo.add_subparsers(dest="accion", required=True)

    p_goo_auth = sp_goo.add_parser("autorizar", help="Autorizar OAuth de escritorio (solo lectura Forms)")
    p_goo_auth.add_argument("--credenciales", type=Path, required=True)
    p_goo_auth.add_argument("--token", type=Path, required=True)
    p_goo_auth.add_argument("--sin-navegador", action="store_true")
    p_goo_auth.add_argument("--json", action="store_true", dest="como_json")

    p_goo_diag = sp_goo.add_parser("diagnostico", help="Diagnosticar credenciales/token y probar lectura TEST")
    p_goo_diag.add_argument("--credenciales", type=Path, required=True)
    p_goo_diag.add_argument("--token", type=Path, required=True)
    p_goo_diag.add_argument("--form-id")
    p_goo_diag.add_argument("--probar-lectura", action="store_true")
    p_goo_diag.add_argument("--registry", type=Path)
    p_goo_diag.add_argument("--json", action="store_true", dest="como_json")

    p_goo_cong = sp_goo.add_parser("congelar-manifiesto", help="Descargar forms.get real y congelar manifiesto v2.0")
    p_goo_cong.add_argument("--credenciales", type=Path, required=True)
    p_goo_cong.add_argument("--token", type=Path, required=True)
    p_goo_cong.add_argument("--form-id", required=True)
    p_goo_cong.add_argument("--notice-version", required=True)
    p_goo_cong.add_argument("--output", type=Path, required=True)
    p_goo_cong.add_argument("--guardar-form", type=Path)
    p_goo_cong.add_argument("--timezone", default="Europe/Madrid", choices=("Europe/Madrid", "Atlantic/Canary", "UTC"))
    p_goo_cong.add_argument("--revisado-por", default="Equipo TFG")
    p_goo_cong.add_argument("--evidencia", default="Captura autenticada forms.get en P2")
    p_goo_cong.add_argument("--registry", type=Path)
    p_goo_cong.add_argument("--sobrescribir", action="store_true")
    p_goo_cong.add_argument("--json", action="store_true", dest="como_json")

    p_goo_ver = sp_goo.add_parser("verificar-formulario", help="Contrastar formulario vivo en Google contra manifiesto")
    p_goo_ver.add_argument("--credenciales", type=Path, required=True)
    p_goo_ver.add_argument("--token", type=Path, required=True)
    p_goo_ver.add_argument("--manifest", type=Path, required=True)
    p_goo_ver.add_argument("--registry", type=Path)
    p_goo_ver.add_argument("--json", action="store_true", dest="como_json")

    p_goo_sync = sp_goo.add_parser("sincronizar", help="Sincronización manual completa Google Forms TEST -> E1+E2")
    _add_common(p_goo_sync)
    p_goo_sync.add_argument("--credenciales", type=Path)
    p_goo_sync.add_argument("--token", type=Path)
    p_goo_sync.add_argument("--manifest", type=Path)
    p_goo_sync.add_argument("--guardar-lote", type=Path)
    p_goo_sync.add_argument("--conservar-lote-temporal", action="store_true")
    p_goo_sync.add_argument("--registry", type=Path)

    p_goo_est = sp_goo.add_parser("estado", help="Consultar estado e historial de sincronización Google Forms TEST")
    _add_common(p_goo_est)
    p_goo_est.add_argument("--limite", type=int, default=10)

    p_goo_res = sp_goo.add_parser("resultados", help="Consultar resultados agregados de importación (sin PII)")
    _add_common(p_goo_res)

    p_goo_rec = sp_goo.add_parser("reconciliar", help="Revisar incidencias y reconciliar respuestas Google Forms TEST")
    _add_common(p_goo_rec)
    p_goo_rec.add_argument("--sincronizar", action="store_true")
    p_goo_rec.add_argument("--credenciales", type=Path)
    p_goo_rec.add_argument("--token", type=Path)
    p_goo_rec.add_argument("--manifest", type=Path)
    p_goo_rec.add_argument("--registry", type=Path)

    p_goo_purga = sp_goo.add_parser("purgar-lotes", help="Purgar lotes temporales de sincronización Google")
    _add_common(p_goo_purga)
    p_goo_purga.add_argument("--todos", action="store_true")

    p_goo_exp = sp_goo.add_parser("exportar", help="Sincronizar Google Forms TEST y exportar datasets X/y (E3)")
    _add_common(p_goo_exp)
    p_goo_exp.add_argument("--credenciales", type=Path)
    p_goo_exp.add_argument("--token", type=Path)
    p_goo_exp.add_argument("--manifest", type=Path)
    p_goo_exp.add_argument("--destino", type=Path)
    p_goo_exp.add_argument("--nombre")
    p_goo_exp.add_argument("--registry", type=Path)

    # entorno (P3-A: separación de entornos, preparación de preproducción y diagnóstico de seguridad Windows)
    p_ent = sub.add_parser(
        "entorno",
        help="Diagnóstico de entorno/seguridad Windows, preparación de PREPRODUCCION y comprobación de aislamiento (P3-A)",
    )
    sp_ent = p_ent.add_subparsers(dest="accion", required=True)

    p_ent_diag = sp_ent.add_parser(
        "diagnosticar",
        help="Ejecutar diagnóstico de seguridad Windows, secretos y bloqueo de producción (solo lectura)",
    )
    p_ent_diag.add_argument("--config", type=Path, required=True, help="Archivo JSON de configuración (TEST, PREPRODUCCION o PRODUCCION)")
    p_ent_diag.add_argument(
        "--comparar-con",
        type=Path,
        action="append",
        default=[],
        help="Otra configuración JSON contra la que verificar aislamiento estricto",
    )
    p_ent_diag.add_argument(
        "--requisitos",
        type=Path,
        help="Archivo JSON opcional de trazabilidad de requisitos institucionales",
    )
    p_ent_diag.add_argument("--json", action="store_true", dest="como_json")

    p_ent_pre = sp_ent.add_parser(
        "preparar-preproduccion",
        help="Inicializar una instancia PREPRODUCCION vacía y aislada con clave exclusiva y diagnóstico de seguridad",
    )
    p_ent_pre.add_argument("--raiz", type=Path, required=True, help="Carpeta raíz externa nueva para PREPRODUCCION")
    p_ent_pre.add_argument("--instancia-id", default="preprod-ensayo-01")
    p_ent_pre.add_argument("--zona-horaria", default="Europe/Madrid")
    p_ent_pre.add_argument("--version-aviso", default="PREPROD-FORM-A-V1")
    p_ent_pre.add_argument("--google-form-id")
    p_ent_pre.add_argument("--google-form-url")
    p_ent_pre.add_argument("--google-credenciales", type=Path)
    p_ent_pre.add_argument("--google-token", type=Path)
    p_ent_pre.add_argument("--google-manifiesto", type=Path)
    p_ent_pre.add_argument("--google-project-id")
    p_ent_pre.add_argument("--retencion-lote-horas", type=int, default=0)
    p_ent_pre.add_argument("--config-salida", type=Path)
    p_ent_pre.add_argument("--comparar-con", type=Path, action="append", default=[])
    p_ent_pre.add_argument("--requisitos", type=Path)
    p_ent_pre.add_argument("--json", action="store_true", dest="como_json")

    p_ent_ais = sp_ent.add_parser(
        "comprobar-aislamiento",
        help="Verificar aislamiento estricto entre dos configuraciones de custodia",
    )
    p_ent_ais.add_argument("--config-a", type=Path, required=True)
    p_ent_ais.add_argument("--config-b", type=Path, required=True)
    p_ent_ais.add_argument("--json", action="store_true", dest="como_json")

    p_ent_pol = sp_ent.add_parser(
        "politica-claves",
        help="Mostrar la política documentada de custodia, recuperación y sustitución de claves HMAC",
    )
    p_ent_pol.add_argument("--json", action="store_true", dest="como_json")

    # demo
    p_demo = sub.add_parser("demo", help="Ejecutar demostración integral ficticia en carpeta externa")
    p_demo.add_argument("--raiz", type=Path, required=True, help="Carpeta externa nueva para la demo")
    p_demo.add_argument("--json", action="store_true", dest="como_json")

    return parser


def _ejecutar_cli(args: argparse.Namespace) -> int:
    cmd = args.comando
    if cmd in (None, "menu"):
        conf = None
        ruta_cfg = getattr(args, "config", None)
        if ruta_cfg is not None:
            conf = cfg_mod.cargar_configuracion(ruta_cfg)
            ruta_cfg = ruta_cfg.resolve()
        menu = MenuCustodia(config_inicial=conf, ruta_config_inicial=ruta_cfg)
        return menu.ejecutar()

    como_json = bool(getattr(args, "como_json", False))

    if cmd == "plantilla":
        ent_p = getattr(args, "entorno", "TEST")
        if ent_p == "PREPRODUCCION":
            datos_p = cfg_mod.plantilla_configuracion_preproduccion()
        elif ent_p == "PRODUCCION":
            datos_p = cfg_mod.plantilla_configuracion_produccion()
        else:
            datos_p = cfg_mod.plantilla_configuracion()
        _emitir_resultado(datos_p, como_json=como_json)
        return 0

    if cmd == "entorno":
        if args.accion == "politica-claves":
            _emitir_resultado(seguridad.politica_recuperacion_y_sustitucion_claves(), como_json=como_json)
            return 0
        if args.accion == "comprobar-aislamiento":
            ca = cfg_mod.cargar_configuracion(args.config_a)
            cb = cfg_mod.cargar_configuracion(args.config_b)
            res = servicios.comprobar_aislamiento_configuraciones(ca, cb)
            _emitir_resultado(res, como_json=como_json)
            return 0 if res["aisladas"] else 1
        if args.accion == "preparar-preproduccion":
            refs = [cfg_mod.cargar_configuracion(p) for p in args.comparar_con]
            res = servicios.preparar_preproduccion(
                args.raiz,
                instancia_id=args.instancia_id,
                zona_horaria=args.zona_horaria,
                version_aviso_defecto=args.version_aviso,
                google_form_id=args.google_form_id,
                google_form_url=args.google_form_url,
                google_ruta_credenciales=args.google_credenciales,
                google_ruta_token=args.google_token,
                google_ruta_manifiesto=args.google_manifiesto,
                google_retencion_lote_horas=args.retencion_lote_horas,
                google_project_id=args.google_project_id,
                ruta_config_json=args.config_salida,
                configs_referencia_aislamiento=refs,
                ruta_requisitos_institucionales=args.requisitos,
            )
            _emitir_resultado(res, como_json=como_json)
            return 0
        # diagnosticar (solo lectura; funciona con TEST, PREPRODUCCION y perfil PRODUCCION bloqueado)
        conf_d = cfg_mod.cargar_configuracion(args.config)
        otras_d = [cfg_mod.cargar_configuracion(p) for p in args.comparar_con]
        if conf_d.es_operativo() and conf_d.base.is_file() and conf_d.diario.is_file():
            try:
                with servicios.abrir_custodia(conf_d) as ses_d:
                    res = servicios.diagnosticar_entorno_y_seguridad(
                        conf_d,
                        sesion=ses_d,
                        otras_configs=otras_d,
                        ruta_requisitos_institucionales=args.requisitos,
                    )
            except ErrorCustodia:
                res = servicios.diagnosticar_entorno_y_seguridad(
                    conf_d,
                    sesion=None,
                    otras_configs=otras_d,
                    ruta_requisitos_institucionales=args.requisitos,
                )
        else:
            res = servicios.diagnosticar_entorno_y_seguridad(
                conf_d,
                sesion=None,
                otras_configs=otras_d,
                ruta_requisitos_institucionales=args.requisitos,
            )
        _emitir_resultado(res, como_json=como_json)
        return 0

    if cmd == "demo":
        res = demo_test.ejecutar_demostracion_completa(args.raiz)
        _emitir_resultado(res, como_json=como_json)
        return 0

    if cmd == "lote" and args.accion == "inspeccionar":
        res = servicios.inspeccionar_lote_test(args.lote)
        _emitir_resultado(res, como_json=como_json)
        return 0

    if cmd == "formulario":
        if args.accion == "registro":
            res = servicios.consultar_registro_formularios_test(args.registry)
            _emitir_resultado(res, como_json=como_json)
            return 0
        if args.accion == "congelar":
            res = servicios.congelar_manifiesto_formulario_test(
                args.form,
                args.output,
                notice_version=args.notice_version,
                timezone_str=args.timezone,
                revisado_por=args.revisado_por,
                evidencia_revision=args.evidencia,
                registry_path=args.registry,
                sobrescribir=args.sobrescribir,
            )
            _emitir_resultado(res, como_json=como_json)
            return 0
        res = servicios.verificar_formulario_manifiesto_test(
            args.form,
            args.manifest,
            registry_path=args.registry,
        )
        _emitir_resultado(res, como_json=como_json)
        return 0 if res["valido"] else 1

    if cmd == "google" and args.accion not in ("sincronizar", "estado", "resultados", "reconciliar", "purgar-lotes", "exportar"):
        if args.accion == "autorizar":
            res = servicios.autorizar_google_forms_test(
                args.credenciales,
                args.token,
                abrir_navegador=not args.sin_navegador,
            )
            _emitir_resultado(res, como_json=como_json)
            return 0
        if args.accion == "diagnostico":
            res = servicios.diagnosticar_google_forms_test(
                args.credenciales,
                args.token,
                form_id=args.form_id,
                probar_lectura=args.probar_lectura,
                registry_path=args.registry,
            )
            _emitir_resultado(res, como_json=como_json)
            ok = res["credenciales_validas"] and res["token_valido"] and (
                not args.probar_lectura or res.get("prueba_lectura", {}).get("conexion_ok") is True
            )
            return 0 if ok else 1
        if args.accion == "congelar-manifiesto":
            res = servicios.congelar_manifiesto_desde_google_test(
                args.credenciales,
                args.token,
                args.form_id,
                args.notice_version,
                args.output,
                timezone_str=args.timezone,
                revisado_por=args.revisado_por,
                evidencia_revision=args.evidencia,
                registry_path=args.registry,
                sobrescribir=args.sobrescribir,
                guardar_form_json=args.guardar_form,
            )
            _emitir_resultado(res, como_json=como_json)
            return 0
        res = servicios.verificar_formulario_google_test(
            args.credenciales,
            args.token,
            args.manifest,
            registry_path=args.registry,
        )
        _emitir_resultado(res, como_json=como_json)
        return 0 if res["valido"] else 1

    if cmd == "init":
        ent_init = cfg_mod.validar_entorno_operativo(args.entorno)
        aviso_init = args.version_aviso or ("TEST-1" if ent_init == cfg_mod.ENTORNO_TEST else "PREPROD-FORM-A-V1")
        if args.raiz is not None:
            conf = cfg_mod.construir_config_desde_raiz(
                args.raiz,
                entorno=ent_init,
                instancia_id=args.instancia_id,
                usar_archivo_clave=not args.sin_archivo_clave,
                zona_horaria=args.zona_horaria,
                version_aviso_defecto=aviso_init,
            )
            nombre_cfg = "config_custodia_test.json" if ent_init == cfg_mod.ENTORNO_TEST else "config_custodia_preproduccion.json"
            ruta_cfg = args.config_salida or (Path(args.raiz).resolve() / nombre_cfg)
        else:
            if not all((args.base, args.diario, args.informes, args.copias, args.lotes, args.exportaciones)):
                raise ErrorCustodia(
                    "Indique --raiz o bien todas las rutas (--base, --diario, --informes, --copias, --lotes, --exportaciones)."
                )
            conf = cfg_mod.ConfigCustodia(
                entorno=ent_init,
                instancia_id=args.instancia_id,
                base=args.base,
                diario=args.diario,
                informes=args.informes,
                archivo_clave=None if args.sin_archivo_clave else args.archivo_clave,
                dir_copias=args.copias,
                dir_lotes=args.lotes,
                dir_exportaciones=args.exportaciones,
                dir_temporales=args.temporales,
                zona_horaria=args.zona_horaria,
                version_aviso_defecto=aviso_init,
            )
            ruta_cfg = args.config_salida
        res = servicios.inicializar_custodia(
            conf,
            generar_clave=args.generar_clave,
            ruta_config_json=ruta_cfg,
        )
        _emitir_resultado(res, como_json=como_json)
        return 0

    # Comandos P3-B de copia que pueden operar sin --config (p. ej. reconstrucción total tras pérdida del host)
    if cmd == "copia" and args.accion == "generar-clave-copia":
        conf_opt = cfg_mod.cargar_configuracion(args.config) if args.config is not None else None
        res = servicios.generar_clave_copia_completa(args.salida, config=conf_opt)
        _emitir_resultado(res, como_json=como_json)
        return 0

    if cmd == "copia" and args.accion == "clave-hmac-envolver":
        conf_env = cfg_mod.cargar_configuracion(args.config)
        frase = _leer_codigo_stdin_o_prompt(args.frase_stdin, "Frase de custodia HMAC")
        res = servicios.envolver_clave_hmac_para_custodia(
            conf_env,
            args.sobre_salida,
            frase,
            confirmada=args.confirmar,
        )
        _emitir_resultado(res, como_json=como_json)
        return 0

    if cmd == "copia" and args.accion == "clave-hmac-recuperar":
        frase = _leer_codigo_stdin_o_prompt(args.frase_stdin, "Frase de custodia del sobre .tfgkey")
        res = servicios.recuperar_clave_hmac_desde_sobre(
            args.sobre,
            args.clave_salida,
            frase,
            huella_esperada=args.huella_esperada,
            entorno_esperado=args.entorno_esperado,
            confirmada=args.confirmar,
        )
        _emitir_resultado(res, como_json=como_json)
        return 0

    if cmd == "copia" and args.accion == "completa-inspeccionar":
        conf_opt = cfg_mod.cargar_configuracion(args.config) if args.config is not None else None
        res = servicios.inspeccionar_copia_aislada(
            args.paquete,
            args.clave_copia,
            archivo_clave_hmac=args.clave_hmac,
            config=conf_opt,
        )
        _emitir_resultado(res, como_json=como_json)
        return 0

    if cmd == "copia" and args.accion in ("completa-verificar", "completa-simular", "completa-restaurar"):
        conf_opt = cfg_mod.cargar_configuracion(args.config) if args.config is not None else None
        if args.accion == "completa-verificar":
            res = servicios.verificar_copia_completa(
                conf_opt,
                args.paquete,
                args.clave_copia,
                archivo_clave_hmac=args.clave_hmac,
                diario_referencia=args.diario_referencia,
                estado_proteccion_cifrado=args.estado_proteccion,
                testigo_proteccion=args.testigo_proteccion,
            )
            _emitir_resultado(res, como_json=como_json)
            return 0 if res["compatible_restauracion"] else 2
        if args.accion == "completa-simular":
            res = servicios.simular_restauracion_completa(
                conf_opt,
                args.paquete,
                args.clave_copia,
                args.raiz_destino,
                archivo_clave_hmac=args.clave_hmac,
                diario_referencia=args.diario_referencia,
                estado_proteccion_cifrado=args.estado_proteccion,
                testigo_proteccion=args.testigo_proteccion,
                reconstruir_alojamiento_nuevo=args.reconstruir_alojamiento,
                transferir_desde_original=args.transferir_generacion,
                ruta_config_salida=args.config_salida,
                sobrescribir_config=args.sobrescribir_config,
            )
            _emitir_resultado(res, como_json=como_json)
            return 0 if res["compatible_restauracion"] else 2
        res = servicios.restaurar_copia_completa(
            conf_opt,
            args.paquete,
            args.clave_copia,
            args.raiz_destino,
            confirmada=args.confirmar,
            archivo_clave_hmac=args.clave_hmac,
            diario_referencia=args.diario_referencia,
            estado_proteccion_cifrado=args.estado_proteccion,
            testigo_proteccion=args.testigo_proteccion,
            reconstruir_alojamiento_nuevo=args.reconstruir_alojamiento,
            transferir_desde_original=args.transferir_generacion,
            ruta_config_salida=args.config_salida,
            sobrescribir_config=args.sobrescribir_config,
        )
        _emitir_resultado(res, como_json=como_json)
        if res.get("config_pendiente"):
            print(f"AVISO: {res['aviso']}", file=sys.stderr)
            return 3
        return 0

    conf = cfg_mod.cargar_configuracion(args.config)

    if cmd == "copia" and args.accion == "completa-inventario":
        res = servicios.consultar_inventario_copias(
            conf,
            ruta_paquete=args.paquete,
            ruta_clave_copia=args.clave_copia,
        )
        _emitir_resultado(res, como_json=como_json)
        return 0

    if cmd == "copia" and args.accion == "verificar":
        res = servicios.verificar_copia_base(conf, args.copia)
        _emitir_resultado(res, como_json=como_json)
        return 0

    if cmd == "copia" and args.accion == "restaurar":
        ruta_cfg_act = (
            args.config_destino
            if args.config_destino is not None
            else (args.config.resolve() if args.actualizar_config else None)
        )
        res = servicios.restaurar_copia_base(
            conf,
            args.copia,
            args.destino_nuevo,
            confirmada=args.confirmar,
            ruta_config_actualizar=ruta_cfg_act,
        )
        _emitir_resultado(res, como_json=como_json)
        if res.get("config_pendiente"):
            print(
                f"AVISO: {res['aviso']}",
                file=sys.stderr,
            )
            return 3
        return 0

    if cmd == "copia" and args.accion == "recuperar-config":
        ruta_salida = args.config_salida if args.config_salida is not None else args.config.resolve()
        res = servicios.recuperar_configuracion_restaurada(
            conf,
            args.base_activa,
            ruta_salida,
            confirmada=args.confirmar,
            sobrescribir=True,
            diario_activo=args.diario_activo,
            informes_activos=args.informes_activos,
            raiz_restaurada=args.raiz_restaurada,
        )
        _emitir_resultado(res, como_json=como_json)
        return 0

    with servicios.abrir_custodia(conf) as sesion:
        if cmd == "diagnostico":
            res = servicios.diagnostico_sesion(sesion, conf)
        elif cmd == "participante":
            if args.accion == "alta":
                res = servicios.alta_participante(sesion)
            elif args.accion == "reconocer":
                codigo = _leer_codigo_stdin_o_prompt(args.codigo_stdin, "Código personal")
                res = servicios.reconocer_participante(sesion, codigo)
            else:
                res = servicios.listar_participantes(sesion)
        elif cmd == "par":
            res = servicios.listar_pares(sesion)
        elif cmd == "episodio":
            if args.accion == "crear":
                res = servicios.registrar_episodio(sesion, args.person_h_id, args.person_m_id)
            elif args.accion == "listar":
                res = servicios.listar_episodios(sesion)
            else:
                res = servicios.consultar_episodio(sesion, args.episodio)
        elif cmd == "invitacion":
            if args.accion == "listar":
                res = servicios.listar_invitaciones(
                    sesion,
                    episodio=args.episodio,
                    solo_vigentes=args.solo_vigentes,
                )
            elif args.accion == "revocar":
                codigo = (
                    _leer_codigo_stdin_o_prompt(True, "Código de invitación")
                    if args.codigo_stdin
                    else None
                )
                res = servicios.revocar_invitacion(
                    sesion,
                    invitation_id=args.invitation_id,
                    codigo=codigo,
                    confirmada=args.confirmar,
                )
            else:
                res = servicios.reemitir_invitacion(
                    sesion,
                    args.episodio,
                    args.persona,
                    confirmada=args.confirmar,
                )
        elif cmd == "consentimiento":
            if args.accion == "consultar":
                res = servicios.consultar_consentimientos(
                    sesion,
                    episodio=args.episodio,
                    invitation_id=args.invitation_id,
                )
            else:
                codigo = _leer_codigo_stdin_o_prompt(args.codigo_stdin, "Código de invitación")
                res = servicios.simular_consentimiento_test(
                    sesion,
                    codigo,
                    decision=args.decision == "si",
                    version=args.version,
                    desde=_leer_fecha_opcional(args.desde or ""),
                    hasta=_leer_fecha_opcional(args.hasta or ""),
                    confirmada_simulacion_test=args.confirmar_simulacion_test,
                    entorno=conf.entorno,
                )
        elif cmd == "lote":
            res = servicios.recibir_lote_test(sesion, conf, args.lote)
        elif cmd == "google":
            if args.accion == "sincronizar":
                res = servicios.sincronizar_google_forms_test(
                    sesion,
                    conf,
                    args.credenciales,
                    args.token,
                    args.manifest,
                    guardar_lote=args.guardar_lote,
                    conservar_lote_temporal=args.conservar_lote_temporal,
                    registry_path=args.registry,
                )
            elif args.accion == "estado":
                res = servicios.estado_sincronizacion_google_test(sesion, conf, limite=args.limite)
            elif args.accion == "resultados":
                res = servicios.resultados_agregados_google_test(sesion, conf)
            elif args.accion == "reconciliar":
                res = servicios.reconciliar_google_forms_test(
                    sesion,
                    conf,
                    ejecutar_sincronizacion=args.sincronizar,
                    ruta_credenciales=args.credenciales,
                    ruta_token=args.token,
                    ruta_manifiesto=args.manifest,
                    registry_path=args.registry,
                )
            elif args.accion == "exportar":
                res = servicios.exportar_desde_google_forms_test(
                    sesion,
                    conf,
                    args.credenciales,
                    args.token,
                    args.manifest,
                    destino=args.destino,
                    nombre_salida=args.nombre,
                    registry_path=args.registry,
                )
            else:
                res = cfg_mod.purgar_lotes_temporales_google(conf, forzar_todos=args.todos)
        elif cmd == "panel":
            res = servicios.panel_seguimiento(sesion, conf)
        elif cmd == "incidencia":
            if args.accion == "listar":
                res = servicios.listar_incidencias(
                    sesion,
                    episodio=args.episodio,
                    estado=args.estado,
                )
            elif args.accion == "registrar":
                res = servicios.registrar_incidencia_administrativa(
                    sesion,
                    tipo=args.tipo,
                    referencia_evento=args.referencia,
                    episodio=args.episodio,
                    codigo_motivo=args.motivo,
                    nota_sanitizada=args.nota,
                    confirmada=args.confirmar,
                )
            else:
                res = servicios.actualizar_incidencia_administrativa(
                    sesion,
                    args.incident_id,
                    args.estado,
                    codigo_motivo=args.motivo,
                    nota_sanitizada=args.nota,
                    confirmada=args.confirmar,
                )
        elif cmd == "retirada":
            if args.accion == "previsualizar":
                res = servicios.previsualizar_retirada(sesion, args.persona, episodio=args.episodio)
            elif args.accion == "registrar":
                res = servicios.registrar_retirada(
                    sesion,
                    args.persona,
                    episodio=args.episodio,
                    confirmada=args.confirmar,
                    config=conf,
                )
            elif args.accion == "confirmar-propagacion":
                res = servicios.confirmar_propagacion_retirada(
                    sesion,
                    args.retirada,
                    args.destino,
                    verificada_manualmente=args.verificada,
                )
            elif args.accion == "plan-google":
                res = servicios.plan_propagacion_retirada_google_test(sesion, conf, args.retirada)
            elif args.accion == "verificar-codigo":
                codigo = _leer_codigo_stdin_o_prompt(args.codigo_stdin, "Código personal o de invitación")
                res = servicios.verificar_identidad_retirada_por_codigo(sesion, codigo)
            elif args.accion == "registrar-p3c":
                res = servicios.registrar_solicitud_retirada_p3c(
                    sesion,
                    args.persona,
                    episodio=args.episodio,
                    config=conf,
                    responsable=args.responsable,
                    confirmada=args.confirmar,
                )
            elif args.accion == "estado":
                if args.retirada:
                    res = servicios.consultar_estado_retirada_p3c(sesion, args.retirada, config=conf)
                else:
                    res = servicios.panel_retiradas_p3c(sesion, config=conf)
            elif args.accion == "propagar":
                res = servicios.registrar_propagacion_p3c(
                    sesion,
                    args.retirada,
                    args.destino,
                    args.estado,
                    responsable=args.responsable,
                    evidencia=args.evidencia,
                    tipo_tratamiento=args.tipo_tratamiento,
                    verificada_explicitamente=args.verificada,
                )
            elif args.accion == "google-localizar":
                res = servicios.localizar_respuestas_remotas_retirada(sesion, args.retirada, config=conf)
            elif args.accion == "google-verificar":
                res = servicios.verificar_retirada_google_p3c1(
                    sesion, conf, args.retirada, responsable=args.responsable,
                    evidencia_manual=args.evidencia, confirmada=args.confirmar,
                    copias_remotas_verificadas={
                        "GOOGLE_FORMS_RESPUESTAS": args.forms_revisado,
                        "GOOGLE_SHEETS_NO_VINCULADA_O_DEPURADA": args.sheets_revisado,
                        "GOOGLE_DRIVE_EXPORTACIONES_O_COPIAS": args.drive_revisado,
                        "GOOGLE_PAPELERA_Y_VERSIONES_REMOTAS": args.papelera_revisada,
                    },
                )
            elif args.accion == "exportaciones-afectadas":
                res = servicios.detectar_exportaciones_afectadas(
                    sesion, conf, args.retirada, form_id=args.form_id
                )
            elif args.accion == "regenerar-exportacion":
                res = servicios.regenerar_exportacion_sin_retirados(
                    sesion,
                    conf,
                    args.retirada,
                    args.lote,
                    responsable=args.responsable,
                    nombre_salida=args.nombre,
                    confirmada=args.confirmar,
                )
            else:
                res = servicios.listar_retiradas(sesion)
        elif cmd == "ciclo-vida":
            if args.accion == "inventario":
                res = servicios.inventario_ciclo_vida(
                    sesion,
                    conf,
                    ruta_politica=args.politica,
                    dir_artefactos_modelos=args.dir_modelos,
                )
            elif args.accion == "previsualizar-limpieza":
                res = servicios.previsualizar_limpieza_local(sesion, conf, ruta_politica=args.politica)
            else:
                res = servicios.ejecutar_limpieza_local(
                    sesion,
                    conf,
                    confirmada=args.confirmar,
                    ruta_politica=args.politica,
                )
        elif cmd == "exportar":
            res = servicios.procesar_y_exportar_test(
                sesion,
                conf,
                args.lote,
                destino=args.destino,
                nombre_salida=args.nombre,
            )
        elif cmd == "vigencia":
            res = servicios.consultar_vigencia_exportacion(
                sesion,
                args.directorio,
                entorno_esperado=conf.entorno,
                config=conf,
            )
        elif cmd == "copia":
            if args.accion == "completa-crear":
                res = servicios.crear_copia_completa(
                    sesion,
                    conf,
                    args.clave_copia,
                    destino=args.destino,
                    nombre=args.nombre,
                )
            elif args.accion == "estado-proteccion-exportar":
                res = servicios.exportar_estado_proteccion_cifrado(
                    sesion,
                    conf,
                    args.clave_copia,
                    args.salida,
                    ruta_testigo_salida=args.testigo_salida,
                    ruta_testigo_anterior=args.testigo_anterior,
                )
            else:
                res = servicios.crear_copia_base(
                    sesion,
                    conf,
                    destino=args.destino,
                    nombre=args.nombre,
                )
        else:
            raise ErrorCustodia("Subcomando no reconocido.")
    _emitir_resultado(res, como_json=como_json)
    if cmd == "retirada" and args.accion == "google-verificar" and res.get("estado_destino") != "VERIFICADO":
        return 2
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _construir_parser()
    args = parser.parse_args(argv)
    try:
        return _ejecutar_cli(args)
    except ErrorCustodia as err:
        print(f"Error de custodia TEST: {err}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Operación cancelada por el usuario.", file=sys.stderr)
        return 130
    except Exception:
        print("No se pudo completar la operación solicitada en el gestor TEST.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
