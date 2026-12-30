# Historial cronológico del Roadmap (octubre–diciembre 2026)

Este documento conserva íntegros los cortes y notas operativas anteriores que aparecían apilados en `docs/01_gestion_y_alcance/ROADMAP.md` antes de su consolidación documental del 30-12-2026. Para el estado vigente y las prioridades actuales, consultar [ROADMAP.md](../../01_gestion_y_alcance/ROADMAP.md).

---

## Hitos técnicos consolidados (27–30 diciembre 2026)

- **30-12-2026 (P4 + R1):** cerrado el ensayo operativo `P4` en entorno `TEST` ficticio sobre Formulario A v1.2 (OAuth solo lectura en `TEST`, `X` de `6 × 49` → `5 × 49` tras retirada de E1, 6 destinos `VERIFICADO`, copia completa `.tfgbkp`, bloqueo sin diario vigente y restauración de nueva generación) y consolidada la documentación maestra `R1` en `docs/04_formulario_y_custodia/`. Batería verificada en ese corte: 314 pruebas y 15 subpruebas. Producción bloqueada.
- **28-12-2026 (Entregas E1–E3 + Bloque P1/P2/P3 + `DEC-071`–`073`):** custodia persistente SQLite + diario HMAC (`store.py`), recepción incremental (`recepcion.py`, `forms_api.py`), flujo `Forms → X/y` (`flujo_test.py`, `matriz_hm.py`), gestor operativo CLI/menú (`gestor.py`), adopción de redacción variada principal (`DEC-071`), criterio de parejas heterosexuales `H`/`M` (`DEC-072`) y jerarquía provisional de $Q$ (`M05_025` principal, `M01` baseline, `PLS-SEM` exploratorio, `DEC-073`).
- **27-12-2026 (`F4.01` / `DEC-070`):** consolidación del repositorio Git limpio y copia privada en GitHub (`antonioywilly-del/tfg-compatibilidad-relacional`), endurecimiento de `.gitignore`, aislamiento de la CLI sintética legada `v0.1` e integración del contrato `v0.2-hm` en `src/tfg/` (`107 passed, 15 subtests passed`). Sincronización del espacio de Notion al corte del 27-12-2026.

## Evolución de F1 y F2 (octubre–diciembre 2026)

- **19–26 dic (`DEC-069` y ensayos `v043`):** solicitud ética conjunta A+B preparada (A: 250–400 relaciones; B visual independiente: 40–80 personas, 1 foto, escala 1–5, borrado al cierre); QA del piloto de Forms A (19-12) y ensayos sintéticos `T10`–`T12.9.10` de custodia, vinculación H/M, AFC ordinal en R/`lavaan` y sensibilidad de 20 variantes `M01`–`M10`.
- **13–18 dic (`DEC-056`–`068`):** EIPD, RAT y aviso por capas (13-12); construcción incremental del piloto de Forms A `S00`–`S19` sin `S18` (`DEC-068`); código personal permanente sin correo (`DEC-059`/`060`); selección de RAS-7 Moral 2008 (`DEC-066`) y sustitución de la ventana fija de 30 días por valoración global de toda la relación (`DEC-067`).
- **03–12 dic (`DEC-047`–`055`):** diseño MVP con ECR-12 (`DEC-047`), prototipo SEM ordinal experimental (`DEC-048`), estructura H/M de 232 columnas (`DEC-049`), especificación SEM diádica H/M (`DEC-050`), banco teórico PLS-SEM (`DEC-051`–`053`), estructura piloto Forms (`DEC-054`), plan de predicción PLS-SEM (`DEC-055`) y ampliación bibliográfica a 75 referencias (76 al añadir Moral 2008).
- **23 nov – 02 dic (`DEC-032`–`046`):** incorporación del acta del tutor (TIPI-SPA 10, duración mínima 3 meses, ruptura ≤ 12 meses, T0 anterior al inicio, una observación por par, vía SEM), confirmación de mayoría de edad 18+ y ámbito España (`DEC-044`/`045`), preparación del expediente UMA inicial (24-11), protocolos `F1.18`–`F1.20` (25-11 a 01-12) y confirmación del calendario 2026–27 (`DEC-046`).
- **15 oct – 02 nov (`DEC-028`–`031`):** adopción del anteproyecto presentado V2.1 (296 horas en 10 fases), auditoría bibliográfica inicial (42 referencias), síntesis de Estado del Arte (`F1.10`), comparaciones de escalas (`F1.02`–`F1.04`), matriz de constructos (`F1.01`), comparativa de agregaciones `Q` (`F1.05`), propuesta temporal inicial (`F1.06`) y materiales de reunión con tutor (26-10).
- **27 sep (`ITERATION_001`):** infraestructura sintética inicial `v0.1` (`N=300`, 5 folds por componentes, 4 modelos × 9 variantes = 180 ajustes OOF).
