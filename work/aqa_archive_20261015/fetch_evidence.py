from pathlib import Path
import sys
import json
import re
from concurrent.futures import ThreadPoolExecutor
import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'vendor'))
from pypdf import PdfReader
sys.stdout.reconfigure(encoding='utf-8')

def ccf():
    url='https://scdm-shu.github.io/ccf/2026-CCF-Ranking.pdf'
    r=requests.get(url,timeout=40)
    r.raise_for_status()
    if not r.content.startswith(b'%PDF-'):
        raise ValueError('CCF mirror did not return a PDF')
    path=HERE/'ccf_2026_reference.pdf'
    path.write_bytes(r.content)
    reader=PdfReader(path)
    pages=[page.extract_text() or '' for page in reader.pages]
    (HERE/'ccf_2026_reference.txt').write_text('\n\n'.join(f'=== PDF PAGE {i+1} ===\n{text}' for i,text in enumerate(pages)),encoding='utf-8')
    print(json.dumps({'ccf_mirror_url':url,'pages':len(pages),'saved':str(path)},ensure_ascii=False),flush=True)

def efa():
    url='https://doi.org/10.1109/TIP.2026.3700882'
    try:
        r=requests.get(url,timeout=40)
        result={'requested_url':url,'status_code':r.status_code,'final_url':r.url,'citation_metadata':re.findall(r'<meta[^>]+(?:citation_|dc\.)[^>]+>',r.text,re.I)[:30]}
    except Exception as exc:
        result={'requested_url':url,'error':str(exc)}
    (HERE/'efa_doi_check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False),flush=True)

with ThreadPoolExecutor(max_workers=2) as pool:
    results=list(pool.map(lambda f:f(),[ccf,efa]))
