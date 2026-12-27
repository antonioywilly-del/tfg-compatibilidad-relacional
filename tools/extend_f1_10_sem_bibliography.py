"""Append-only bibliographic integration of the requested F1.10 extension."""
from pathlib import Path
import hashlib
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/bibliography/f1_10_sem_20261207"
SOURCE = ROOT / "docs/bibliography/SEM_PLS_SOURCES_2026-12-07.json"
STAMP = "2026-12-07"

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def preserve(path):
    target = OUT / "local_before" / path.relative_to(ROOT)
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)

def prefix_after_title(path, note, marker):
    text = path.read_text(encoding="utf-8-sig")
    if marker in text:
        return
    preserve(path)
    title, rest = text.split("\n", 1)
    path.write_text(title + "\n\n" + note + "\n" + rest, encoding="utf-8")

def append_once(path, text, marker):
    previous = path.read_text(encoding="utf-8-sig")
    if marker in previous:
        return
    preserve(path)
    path.write_text(previous.rstrip() + "\n\n" + text.rstrip() + "\n", encoding="utf-8")

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    refs = read_json(SOURCE)["records"]
    sync = read_json(OUT / "NOTION_SYNC.json")
    by_id = {r["id"]: r for r in sync["references"]}
    catalog_path = ROOT / "docs/bibliography/catalog.json"
    preserve(catalog_path)
    baseline = read_json(OUT / "local_before/docs/bibliography/catalog.json")
    catalog = read_json(catalog_path)
    old_ids = {r["id"] for r in catalog["records"]}
    old_dois = {r.get("doi", "").lower() for r in catalog["records"] if r.get("doi")}
    for r in refs:
        if r["id"] in old_ids:
            target = next(x for x in catalog["records"] if x["id"] == r["id"])
            target["cited_in_memory"] = True
            target["memory_section"] = sync["chapter_url"]
            target["citation_status"] = "Citada en el borrador F1.10; no implica lectura íntegra o revisión del tutor"
            continue
        assert r["doi"].lower() not in old_dois, r["doi"]
        folder = ROOT / "MANUAL/Bibliografía/01. Principal" / r["theme"]
        folder.mkdir(parents=True, exist_ok=True)
        name = f"{r['id']}_{r['year']}.url"
        path = folder / name
        assert path.resolve().is_relative_to((ROOT / "MANUAL/Bibliografía").resolve())
        path.write_text("[InternetShortcut]\nURL=" + r["url"] + "\n", encoding="utf-8")
        record = dict(r)
        record.update(notion_url=by_id[r["id"]]["notion_url"], origin="Ampliación F1.10,07-12-2026",
                      priority="Alta", review_status="Leyendo", classification="Referencia metodológica",
                      folder=str(folder.relative_to(ROOT)).replace("\\", "/"),
                      path=str(path.relative_to(ROOT)).replace("\\", "/"),
                      file_status="Enlace local .url; consulta online focal documentada, sin PDF descargado por esta entrega",
                      cited_in_memory=True, memory_section=sync["chapter_url"],
                      citation_status="Citada en el borrador F1.10; no implica lectura íntegra o revisión del tutor",
                      notes=f"Idea: {r['method']}\n\nAplicación: {r['application']}\n\nLímite: {r['limitations']}\n\nLectura efectiva: {r['evidence']}")
        catalog["records"].append(record)
        old_ids.add(r["id"]); old_dois.add(r["doi"].lower())
    if not any(u.get("date") == STAMP and u.get("report", "").endswith("SEM_PLS_UPDATE_2026-12-07.md") for u in catalog["updates"]):
        catalog["updates"].append(dict(date=STAMP, reason="Ampliación solicitada de F1.10: SEM, APIM, DRSA, PLS y selección de ítems", added=9,
                                       live_catalog_count=len(catalog["records"]), report="docs/bibliography/SEM_PLS_UPDATE_2026-12-07.md",
                                       preserve_original_notes_and_review_statuses=True, systematic_review=False))
    write_json(catalog_path, catalog)

    # Current resolution of moved library files, without rewriting historical records.
    resolutions = []
    for r in baseline["records"]:
        old = r.get("path")
        if not old:
            continue
        candidates = [ROOT / old, ROOT / "MANUAL" / old]
        found = next((p for p in candidates if p.exists()), None)
        resolutions.append(dict(id=r["id"], historical_path=old,
                                resolved_path=str(found.relative_to(ROOT)).replace("\\", "/") if found else None,
                                sha256_matches=(hashlib.sha256(found.read_bytes()).hexdigest() == r["sha256"])
                                if found and r.get("sha256") else None))
    write_json(OUT / "PATH_RESOLUTION.json", resolutions)

    notes = ["# Lecturas focales de la ampliación SEM/PLS de F1.10", "", "7 de diciembre de2026. Estados anteriores conservados; no lectura íntegra atribuida al investigador ni réplica.", ""]
    refs_md = ["## Ampliación F1.10 — SEM y PLS, 07-12-2026", "", "Nueve obras nuevas, sin duplicar las66 fichas previas: catálogo vigente75. Los enlaces .url se guardan en la biblioteca actual `MANUAL/Bibliografía`; no se atribuyen PDF descargados o lecturas íntegras. La correspondencia local/Notion y las notas se guardan en `docs/bibliography/f1_10_sem_20261207/`.", ""]
    for r in refs:
        url = by_id[r["id"]]["notion_url"]
        notes += [f"## {r['id']} — {r['title']}", "", f"{r['authors']} ({r['year']}). {r['venue']}.", "", f"[Fuente primaria]({r['url']}) · [DOI](https://doi.org/{r['doi']}) · [Ficha Notion]({url}).", "", f"**Idea:** {r['method']}", "", f"**Aplicación:** {r['application']}", "", f"**Límite:** {r['limitations']}", "", f"**Consulta efectiva:** {r['evidence']}", ""]
        refs_md.append(f"- **{r['id']}** {r['authors']} ({r['year']}). *{r['title']}*. [Fuente primaria]({r['url']}) · [DOI](https://doi.org/{r['doi']}) · [Ficha Notion]({url}). Consulta focal y límites en el registro de lectura.")
    (OUT / "READING_NOTES.md").write_text("\n".join(notes), encoding="utf-8")
    append_once(ROOT / "docs/REFERENCES.md", "\n".join(refs_md), "## Ampliación F1.10 — SEM y PLS, 07-12-2026")

    expansion = (ROOT / "docs/bibliography/SEM_PLS_UPDATE_2026-12-07.md").read_text(encoding="utf-8")
    body = expansion[expansion.index("## 16."):]
    main_path = ROOT / "docs/bibliography/STATE_OF_THE_ART.md"
    text = main_path.read_text(encoding="utf-8-sig")
    if "## 16. Qué cambia al incorporar ecuaciones estructurales" not in text:
        preserve(main_path)
        text = text.replace("## Referencias del corpus utilizadas", body + "\n\n## Referencias del corpus histórico utilizadas", 1)
        main_path.write_text(text, encoding="utf-8")
    prefix_after_title(main_path, "**Ampliación vigente — 07-12-2026:** se incorporan medida/SEM diádico, APIM, DRSA y PLS-SEM candidato en §§16–24, con decisiones DEC-047–051 y nueve referencias nuevas. Se conserva el cuerpo23-10 como historial; catálogo actual75. El capítulo sigue Borrador, sin modelo PLS diseñado, Q ratificado o datos reales. [Detalle y cobertura](SEM_PLS_UPDATE_2026-12-07.md).", "**Ampliación vigente — 07-12-2026:**")
    prefix_after_title(ROOT / "docs/bibliography/METHODOLOGY_AND_PRIORITIES.md", "**Vigencia posterior — 07-12-2026:** las recomendaciones del15-10 que siguen son históricas. DEC-035–051 precisan TIPI10/ECR12/RAS7, satisfacción bilateral, prototipos SEM y candidatos PLS sin modelo diseñado. Para la situación actual consultar [síntesis ampliada](SEM_PLS_UPDATE_2026-12-07.md), DECISIONS y PROJECT_SCOPE; no reactivar BFI/CSI o agregaciones históricas por esta página.", "**Vigencia posterior — 07-12-2026:**")
    prefix_after_title(ROOT / "docs/bibliography/AUDIT.md", "**Ampliación bibliográfica — 07-12-2026:** catálogo vigente75, con9 adiciones SEM/PLS y66 fichas previas conservadas. La auditoría original de42 referencias sigue como historial. [Cobertura y límites nuevos](SEM_PLS_UPDATE_2026-12-07.md); biblioteca actual en `MANUAL/Bibliografía`, resolución no destructiva en `f1_10_sem_20261207/PATH_RESOLUTION.json`.", "**Ampliación bibliográfica — 07-12-2026:**")
    coverage = """## Ampliación de cobertura — 07-12-2026

| Afirmación / decisión | Fuentes | Cobertura y límite | Apartado |
| --- | --- | --- | --- |
| Medida y estructura son trabajos distintos. | F110SEM-01,07 | Resumen primario/ejemplos de herramienta; no valida el target. |16 |
| Bloques, factores y compuestos no son equivalentes; contenido antes de depuración. | F110SEM-03,06; PTB-02 | Capítulo/texto focal y protocolo previo; sin validar banco propio. |17,20,21 |
| APIM e invarianza respetan roles y ordinalidad. | N12, F118-01/02 | Fuentes existentes reutilizadas; aplicación H/M es propuesta del proyecto. |18 |
| DRSA contrasta hipótesis específicas de semejanza. | F110SEM-02 | Resumen institucional y documentación previa; no efecto de semejanza observado. |19 |
| PLS, PLSc y OrdPLSc requieren supuestos distintos. | F110SEM-03/04/08/09 | Lectura focal y contrapunto crítico; no elección de algoritmo. |20 |
| HTMT no es filtro único de validez. | F110SEM-05 | Definición y discusión focal; no bootstrap aplicado al TFG. |21 |
| Potencia y predicción se estudian con el diseño concreto. | PTB-06, F118-03, N28 | Antecedentes existentes; ninguna recuperación/potencia nueva. |21,22 |
| DEC-047–051 distinguen acuerdos de propuestas. | Conversación del investigador, DECISIONS y documentos canónicos | Procedencia primaria del proyecto, no conclusión atribuida a artículos. |23,24 |

Consulta dirigida, no revisión sistemática o lectura íntegra de todas las fuentes. Nueve fichas nuevas con DOI/nota/estado; los66 registros anteriores y sus estados personales se conservan. Véanse `f1_10_sem_20261207/READING_NOTES.md` y `SEM_PLS_SOURCES_2026-12-07.json`.
"""
    append_once(ROOT / "docs/bibliography/STATE_OF_THE_ART_COVERAGE.md", coverage, "## Ampliación de cobertura — 07-12-2026")
    for d in sync["decisions"]:
        prefix_after_title(ROOT / "docs/DECISIONS.md", f"**Sincronización {d['repo']} — 07-12-2026:** incorporada la [ficha Notion]({d['notion_url']}) que faltaba. La numeración Notion `{d['notion_title'].split(' — ')[0]}` conserva su propia secuencia; no renumera el ID local ni confirma validaciones pendientes.", f"**Sincronización {d['repo']} — 07-12-2026:**")
    prefix_after_title(ROOT / "docs/ROADMAP.md", "**F1.10 ampliada — 07-12-2026:** [síntesis SEM/PLS](bibliography/SEM_PLS_UPDATE_2026-12-07.md), decisiones DEC-047–051 consolidadas y9 referencias nuevas en catálogo/Notion (75). F1.10 completa esta ampliación documental; capítulo Borrador y validación científica pendientes. Se conserva la restricción de no diseñar todavía PLS-SEM, sin tareas/bases nuevas, horas reales o cambios de las296 previstas.", "**F1.10 ampliada — 07-12-2026:**")
    sync_path = ROOT / "docs/bibliography/notion_sync.json"
    preserve(sync_path)
    n = read_json(sync_path)
    n["f1_10_sem_20261207"] = {"date": STAMP, "references": sync["references"], "decisions": sync["decisions"], "catalog_count":len(catalog["records"])}
    write_json(sync_path, n)
    report = dict(catalog_count=len(catalog["records"]), references_added=9,
                  baseline_records_preserved=all(next(x for x in catalog["records"] if x["id"]==r["id"])==r for r in baseline["records"]),
                  source_library_files_modified=False, local_link_files=9,
                  resolved_historical_paths=sum(r["resolved_path"] is not None for r in resolutions),
                  unresolved_historical_paths=[r["id"] for r in resolutions if r["resolved_path"] is None],
                  hash_mismatches=[r["id"] for r in resolutions if r["sha256_matches"] is False])
    assert len(catalog["records"]) == 75
    assert report["baseline_records_preserved"] and not report["hash_mismatches"]
    assert len({r["id"] for r in catalog["records"]}) == 75
    dois = [r["doi"].lower() for r in catalog["records"] if r.get("doi")]
    assert len(dois) == len(set(dois))
    write_json(OUT / "LOCAL_CHECK.json", report)
    print(json.dumps(report, ensure_ascii=False))

if __name__ == "__main__":
    main()
