import csv
import hashlib
import json
import re
import sys
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE / 'vendor'))
from pypdf import PdfReader

def norm(text):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKC', text).casefold())

def inspect(path):
    record = {'path': str(path), 'relative_path': str(path.relative_to(ROOT)), 'bytes': path.stat().st_size}
    try:
        with path.open('rb') as stream:
            record['valid_header'] = stream.read(5) == b'%PDF-'
        reader = PdfReader(path, strict=False)
        record['pages'] = len(reader.pages)
        record['metadata_title'] = str((reader.metadata or {}).get('/Title', '')).encode('utf-8', 'replace').decode('utf-8')
        record['first_page'] = (reader.pages[0].extract_text() or '')[:18000].encode('utf-8', 'replace').decode('utf-8')
        record['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        record['error'] = ''
    except Exception as exc:
        record['error'] = f'{type(exc).__name__}: {exc}'
    return record

paths = sorted(p for p in ROOT.rglob('*.pdf') if 'work' not in p.relative_to(ROOT).parts and 'aqa_quadrants' not in p.relative_to(ROOT).parts)
with ThreadPoolExecutor(max_workers=5) as pool:
    inventory = list(pool.map(inspect, paths))
(HERE / 'local_pdf_inventory.json').write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding='utf-8')
with (ROOT / 'aqa_quadrants' / 'classified_papers.csv').open(encoding='utf-8-sig', newline='') as stream:
    papers = {p['paper_id']: p for p in csv.DictReader(stream)}
matches = []
for paper_id, paper in papers.items():
    target = norm(paper['title'])
    candidates = []
    for item in inventory:
        if item.get('error') or not item.get('valid_header'):
            continue
        filename = norm(Path(item['path']).stem)
        head = norm(item['first_page'])
        metadata = norm(item['metadata_title'])
        exact = target in head or target in metadata
        score = SequenceMatcher(None, target, filename).ratio()
        if target in filename or filename in target:
            score = 1.0
        if exact or score >= 0.67:
            candidates.append({'path': item['path'], 'score': round(score, 4), 'title_in_first_page': target in head, 'title_in_metadata': target in metadata, 'pages': item['pages'], 'sha256': item['sha256'], 'first_page_excerpt': item['first_page'][:900]})
    candidates.sort(key=lambda c: (c['title_in_first_page'], c['title_in_metadata'], c['score']), reverse=True)
    matches.append({'paper_id': paper_id, 'title': paper['title'], 'candidates': candidates[:4]})
(HERE / 'local_matches.json').write_text(json.dumps(matches, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'pdfs_inspected': len(inventory), 'invalid': sum(bool(x.get('error')) for x in inventory), 'exact_title_matches': sum(any(c['title_in_first_page'] or c['title_in_metadata'] for c in x['candidates']) for x in matches)}, ensure_ascii=False))
for item in matches:
    best = item['candidates'][0] if item['candidates'] else None
    print(item['paper_id'], json.dumps(best and {k:best[k] for k in ('path','score','title_in_first_page','title_in_metadata','pages')}, ensure_ascii=False))
