import csv
import hashlib
import importlib.util
import json
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE / 'vendor'))
from pypdf import PdfReader

skill_script = Path('C:/Users/24246/.codex/skills/curate-research-papers/scripts/paper_library.py')
spec = importlib.util.spec_from_file_location('paper_library', skill_script)
library = importlib.util.module_from_spec(spec)
spec.loader.exec_module(library)
CACHE = HERE / 'pdf_cache'
CACHE.mkdir(exist_ok=True)

with (ROOT / 'aqa_quadrants/classified_papers.csv').open(encoding='utf-8-sig', newline='') as stream:
    rows = list(csv.DictReader(stream))
papers = {p['paper_id']: p for p in rows}
matches = {p['paper_id']:p for p in json.loads((HERE/'local_matches.json').read_text(encoding='utf-8'))}
records = json.loads((HERE/'cache_records.json').read_text(encoding='utf-8')) if (HERE/'cache_records.json').exists() else {}

def pdf_check(path):
    ok, reason = library.is_pdf(path, 10000)
    if not ok:
        raise ValueError(reason)
    reader = PdfReader(path, strict=False)
    if not reader.pages:
        raise ValueError('PDF has no pages')
    text = (reader.pages[0].extract_text() or '').encode('utf-8','replace').decode('utf-8')
    return {'pages':len(reader.pages), 'first_page':text[:16000], 'sha256':library.sha256(path), 'bytes':path.stat().st_size}

def urls_for(paper):
    urls = []
    for p in (paper['primary_url'], paper['publication_url']):
        if not p:
            continue
        if 'arxiv.org/' in p:
            m = re.search(r'(\d{4}\.\d{4,5})(v\d+)?',p)
            if m:
                urls.append('https://arxiv.org/pdf/' + m.group(1))
        elif p.endswith('.pdf') or '/article/download/' in p or 'openreview.net/pdf?' in p:
            urls.append(p)
        elif 'openaccess.thecvf.com/' in p and p.endswith('_paper.html'):
            urls.append(p.replace('/html/','/papers/').removesuffix('.html') + '.pdf')
        elif 'ijcai.org/proceedings/' in p:
            urls.append(p + '.pdf')
    special = {
        'fu2025qaqa':['https://www.mdpi.com/1424-8220/25/23/7160/pdf'],
        'xing2025llmfms':['https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0313707&type=printable'],
        'bianchi2026profvlm':['https://iris.unitn.it/retrieve/b4982daa-1416-4c36-bfaf-e7d4a6dc4919/CVIU_2026.pdf'],
    }
    urls = special.get(paper['paper_id'],[]) + urls
    for name in ('verified_q1_q4.json','verified_q2.json','verified_q3.json'):
        path = HERE/name
        if path.exists():
            try:
                for verified in json.loads(path.read_text(encoding='utf-8-sig')):
                    if verified['paper_id'] == paper['paper_id']:
                        urls = verified.get('pdf_urls',[]) + urls
            except (ValueError, TypeError):
                pass
    return list(dict.fromkeys(urls))

jobs = []
for paper_id, paper in papers.items():
    target = CACHE / (paper_id + '.pdf')
    if target.exists():
        try:
            details = pdf_check(target)
            records.setdefault(paper_id, {'source_kind':'cache'})
            records[paper_id].update(details)
            continue
        except Exception as exc:
            print('INVALID_CACHE',paper_id,str(exc),flush=True)
    candidate = next((c for c in matches[paper_id]['candidates'] if c.get('title_in_first_page') or c.get('title_in_metadata')),None)
    if candidate and paper_id != 'zeng2024multimodal':
        shutil.copy2(candidate['path'], target)
        records[paper_id] = {'source_kind':'reused_local','source_path':candidate['path'], **pdf_check(target)}
        print('REUSED',paper_id,flush=True)
    else:
        jobs.append((paper_id,paper,target))

def fetch(job):
    paper_id,paper,target = job
    attempts = []
    for url in urls_for(paper):
        temp,error = library.download_pdf(url,CACHE,10000)
        if error:
            attempts.append({'url':url,'error':error})
            continue
        try:
            details=pdf_check(temp)
            temp.replace(target)
            return paper_id, {'source_kind':'downloaded','source_url':url,'attempts':attempts, **details}
        except Exception as exc:
            temp.unlink(missing_ok=True)
            attempts.append({'url':url,'error':f'{type(exc).__name__}: {exc}'})
    return paper_id, {'source_kind':'unresolved','attempts':attempts,'reason':'No public PDF URL available' if not attempts else 'All available public PDF URLs failed'}

with ThreadPoolExecutor(max_workers=5) as pool:
    futures=[pool.submit(fetch,job) for job in jobs]
    for future in as_completed(futures):
        paper_id,result=future.result()
        old_attempts=records.get(paper_id,{}).get('attempts',[])
        if old_attempts:
            result['attempts']=old_attempts+result.get('attempts',[])
        records[paper_id]=result
        (HERE/'cache_records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
        print(result['source_kind'].upper(),paper_id,result.get('pages',''),flush=True)

(HERE/'cache_records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'valid_unique_pdfs':sum((CACHE/(p+'.pdf')).exists() for p in papers), 'total_unique_papers':len(papers), 'unresolved':[p for p in papers if not (CACHE/(p+'.pdf')).exists()]},ensure_ascii=False),flush=True)
