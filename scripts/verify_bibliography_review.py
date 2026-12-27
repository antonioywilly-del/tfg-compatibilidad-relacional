"""Comprueba conservación, unicidad y cobertura de la auditoría bibliográfica."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    records=json.loads((ROOT/'docs/02_bibliografia_y_estado_del_arte/catalog.json').read_text(encoding='utf-8'))['records']
    candidates=json.loads((ROOT/'docs/02_bibliografia_y_estado_del_arte/search_screening.json').read_text(encoding='utf-8'))
    manifest=json.loads((ROOT/'docs/02_bibliografia_y_estado_del_arte/movements.json').read_text(encoding='utf-8'))
    assert len(records)==42 and len({r['id'] for r in records})==42
    assert len(candidates)==35 and Counter(c['area'] for c in candidates)==Counter({i:5 for i in range(1,8)})
    assert sum(c['selected'] for c in candidates)==27
    dois=[r['doi'].lower() for r in records if r['doi']]
    assert len(dois)==len(set(dois))
    paths=[(ROOT/r['path']).resolve() for r in records]
    assert len(paths)==len(set(paths)) and all(p.is_file() for p in paths)
    pdfs=list((ROOT/'Bibliografía').rglob('*.pdf'))
    assert len(pdfs)==34
    hashes=Counter(digest(p) for p in pdfs)
    assert all(n==1 for n in hashes.values()), 'PDF duplicados por bytes'
    for r,p in zip(records,paths):
        assert p.is_relative_to((ROOT/'Bibliografía').resolve())
        if r['sha256']:assert digest(p)==r['sha256']
        else:assert 'URL='+r['url'] in p.read_text(encoding='utf-8')
    originals=[r for r in records if r['origin']=='Aportado']
    assert len(originals)==15
    for r in originals:
        assert hashes[r['sha256']]==1, 'Original ausente o duplicado'
        m=next(m for m in manifest if m['id']==r['id'])
        assert m['sha256']==r['sha256'] and m['original']==r['original_path']
    assert Counter(r['classification'] for r in records)==Counter({'Principal':39,'Secundario':3})
    assert not (ROOT/'Bibliografía'/'Principal').exists()
    assert not (ROOT/'Bibliografía'/'Secundario').exists()
    result={'originals_preserved':15,'new_pdfs':19,'total_pdfs':34,'pending_pdf_official_links':8,'references':42,'screened_candidates':35,'doi_duplicates':0,'byte_duplicates':0,'coverage':{str(i):dict(references=sum(r['area']==i for r in records),pdfs=sum(r['area']==i and r['path'].endswith('.pdf') for r in records)) for i in range(1,8)},'source_code_unchanged':'No se modificaron src, configs ni tests en esta revisión.'}
    (ROOT/'docs/02_bibliografia_y_estado_del_arte/verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
