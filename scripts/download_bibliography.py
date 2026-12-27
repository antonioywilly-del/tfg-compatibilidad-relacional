"""Descarga fuentes públicas curadas; no sortea acceso ni modifica originales."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import BytesIO
import hashlib
import json
import sys
import urllib.request
from pypdf import PdfReader
try:
    import truststore
    truststore.inject_into_ssl()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'tmp' / 'bibliography_review'
SOURCES = {
 'N01':['https://escholarship.org/content/qt1mv7f02n/qt1mv7f02n.pdf'],
 'N02':['https://journals.sagepub.com/doi/pdf/10.1177/0956797617714580'],
 'N03':['https://journals.sagepub.com/doi/pdf/10.1177/1529100612436522'],
 'N06':['https://www.colby.edu/wp-content/uploads/2013/08/Soto_John_2017b.pdf'],
 'N07':['https://www.web-research-design.net/PDF/FHV%26B2011.pdf'],
 'N10':['https://bpb-us-w2.wpmucdn.com/voices.uchicago.edu/dist/f/3051/files/2021/02/TodorovPorter_PS2014.pdf'],
 'N11':['https://journal.psych.ac.cn/xlkxjz/CN/article/downloadArticleFile.do?attachType=PDF&id=2121'],
 'N12':['https://davidakenny.net/doc/apimpats.pdf'],
 'N13':['https://compass.onlinelibrary.wiley.com/doi/pdf/10.1111/j.1751-9004.2010.00303.x'],
 'N16':['https://openaccess.thecvf.com/content_cvpr_2016/papers/He_Deep_Residual_Learning_CVPR_2016_paper.pdf'],
 'N17':['https://arxiv.org/pdf/1411.1792'],
 'N18':['https://arxiv.org/pdf/2207.08815'],
 'N19':['https://arxiv.org/pdf/1705.09406'],
 'N21':['https://www.math.utoronto.ca/mccann/1855/KuhnNRL55.pdf'],
 'N23':['https://iqua.ece.toronto.edu/baochun/ece1771f/papers/Gale-Shapley-1962.pdf'],
 'N24':['https://link.springer.com/content/pdf/10.1007/BF00339943.pdf'],
 'N25':['https://link.springer.com/content/pdf/10.1007/BF02278710.pdf'],
 'N26':['https://www.biom.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf/at_download/file'],
 'N27':['https://arxiv.org/pdf/1706.07581'],
 'N28':['https://www.jmlr.org/papers/volume11/cawley10a/cawley10a.pdf'],
 'N29':['https://arxiv.org/pdf/2207.07048'],
 'N30':['https://dl.acm.org/doi/pdf/10.1145/3394486.3403226'],
 'N31':['https://proceedings.mlr.press/v81/buolamwini18a/buolamwini18a.pdf'],
 'N32':['https://arxiv.org/pdf/1810.03993'],
 'N33':['https://arxiv.org/pdf/1803.09010'],
 'N34':['https://arxiv.org/pdf/1908.09635'],
 'N35':['https://arxiv.org/pdf/2306.00403'],
}

def download(key, urls):
    errors=[]
    for url in urls:
        try:
            request=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Academic bibliography review)'})
            with urllib.request.urlopen(request,timeout=35) as response:
                data=response.read(35_000_001)
                final_url=response.url
            if len(data)>35_000_000 or not data.lstrip().startswith(b'%PDF'):
                raise ValueError('Respuesta no PDF o tamaño excesivo')
            reader=PdfReader(BytesIO(data))
            texts=[p.extract_text() or '' for p in reader.pages]
            (OUT/f'{key}.pdf').write_bytes(data)
            (OUT/f'{key}.txt').write_text('\n\n'.join(f'=== PAGE {i} ===\n{t}' for i,t in enumerate(texts,1)),encoding='utf-8')
            return key, {'status':'downloaded_unreviewed','source_url':url,'final_url':final_url,'sha256':hashlib.sha256(data).hexdigest(),'pages':len(texts),'first_page':texts[0][:9000],'errors':errors}
        except Exception as error:
            errors.append({'url':url,'error':str(error)})
    return key, {'status':'pending_download','errors':errors}

def main():
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    path=OUT/'downloads.json'
    results=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    todo=[(k,v) for k,v in SOURCES.items() if results.get(k,{}).get('status')!='downloaded_unreviewed']
    with ThreadPoolExecutor(max_workers=2) as pool:
        for future in as_completed([pool.submit(download,*item) for item in todo]):
            key,result=future.result(); results[key]=result
            path.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
            print(key,result['status'],result.get('pages'),result.get('errors'),flush=True)

if __name__=='__main__':main()
