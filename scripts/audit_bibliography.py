"""Inventario no destructivo y extracción para revisión bibliográfica local."""
from pathlib import Path
from collections import defaultdict
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tmp" / "bibliography_review"

def audit():
    from pypdf import PdfReader
    OUT.mkdir(parents=True, exist_ok=True)
    files = []
    groups = defaultdict(list)
    initial = not (OUT/"local_inventory.json").exists()
    for index, path in enumerate(sorted((ROOT / "Bibliografía").rglob("*.pdf")), 1):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        reader = PdfReader(path)
        texts = [page.extract_text() or "" for page in reader.pages]
        key = f"{'LOCAL' if initial else 'CURRENT'}-{index:02d}"
        extracted = OUT / f"{key}.txt"
        extracted.write_text("\n\n".join(f"=== PAGE {i} ===\n{text}" for i,text in enumerate(texts,1)), encoding="utf-8")
        record = {"id":key,"path":str(path.relative_to(ROOT)),"sha256":digest,
                  "pages":len(reader.pages),"text_path":str(extracted.relative_to(ROOT)),
                  "doi_candidates":sorted(set(re.findall(r"10\.\d{4,9}/[^\s<>]+", " ".join(texts))))[:12],
                  "first_page":texts[0] if texts else ""}
        files.append(record)
        groups[digest].append(record["path"])
    result={"files":files,"byte_duplicates":[g for g in groups.values() if len(g)>1]}
    # El primer inventario fija los IDs de los originales de esta revisión.
    # Las inspecciones posteriores nunca lo sobreescriben con otra numeración.
    snapshot = OUT / ("current_inventory.json" if (OUT/"local_inventory.json").exists() else "local_inventory.json")
    snapshot.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8",errors="replace")
    result=audit()
    for record in result["files"]:
        print(json.dumps({k:record[k] for k in ("id","path","pages","sha256","doi_candidates")},ensure_ascii=False))
        print(record["first_page"][:4800])
    print("BYTE_DUPLICATES",result["byte_duplicates"])
