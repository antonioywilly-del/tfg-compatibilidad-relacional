"""Consulta metadatos públicos en Crossref sin inferir evidencia científica."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from difflib import SequenceMatcher
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'tmp'/'bibliography_review'

def normalized(text):
    return re.sub(r'[^a-z0-9]+','',unicodedata.normalize('NFKD',text).encode('ascii','ignore').decode().lower())

def fetch(record):
    if record.get('doi'):
        url='https://api.crossref.org/works/'+urllib.parse.quote(record['doi'],safe='/')
    else:
        url='https://api.crossref.org/works?'+urllib.parse.urlencode({'query.bibliographic':record['title'],'rows':3})
    try:
        request=urllib.request.Request(url,headers={'User-Agent':'TFG-Bibliography-Review/1.0 (academic local audit)'})
        with urllib.request.urlopen(request,timeout=40) as response:
            data=json.load(response)['message']
        if 'items' in data:
            options=data['items']
            data=max(options,key=lambda x:SequenceMatcher(None,normalized(record['title']),normalized(' '.join(x.get('title',[])))).ratio())
        title=' '.join(data.get('title',[]))
        similarity=SequenceMatcher(None,normalized(record['title']),normalized(title)).ratio()
        verified=similarity>=.80
        return record['key'],{'metadata_verified':verified,'title_similarity':similarity,'metadata_url':url,'record':data}
    except Exception as error:
        return record['key'],{'metadata_verified':False,'metadata_url':url,'error':str(error)}

def main():
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    records=json.loads((OUT/'search_candidates.json').read_text(encoding='utf-8-sig'))
    path=OUT/'crossref_metadata.json'
    results=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    todo=[r for r in records if r.get('doi') and (r['key'] not in results or results[r['key']].get('error') or results[r['key']].get('record',{}).get('DOI','').lower()!=r['doi'].lower())]
    for record in todo:
            key,result=fetch(record);results[key]=result
            path.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
            data=result.get('record',{})
            print(key,result['metadata_verified'],data.get('DOI'),data.get('title'),result.get('error',''),flush=True)
            time.sleep(1.5)

if __name__=='__main__':main()
