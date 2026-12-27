"""Archive the verified 35 works in four user-requested quadrant folders."""
import csv
import hashlib
import importlib.util
import json
import re
import shutil
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DEST=ROOT/'aqa_quadrants/papers'
DATE='2026-10-15'
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,str(HERE/'vendor'))
from pypdf import PdfReader

spec=importlib.util.spec_from_file_location('paper_library',Path('C:/Users/24246/.codex/skills/curate-research-papers/scripts/paper_library.py'))
library=importlib.util.module_from_spec(spec)
spec.loader.exec_module(library)

def normalize(value):
    return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKC',str(value)).casefold())

QUADRANTS={
    'Q1':'Q1_无任务专用训练_评分排名',
    'Q2':'Q2_有任务专用训练_评分排名',
    'Q3':'Q3_有任务专用训练_诊断反馈',
    'Q4':'Q4_无任务专用训练_诊断反馈',
}
CCF={
    'CVPR':('CVPR','A','人工智能 A 类会议；第七版 PDF 第57页'),
    'ECCV':('ECCV','B','人工智能 B 类会议；第七版 PDF 第58页'),
    'AAAI':('AAAI','A','人工智能 A 类会议；第七版 PDF 第57页'),
    'NeurIPS':('NeurIPS','A','人工智能 A 类会议；第七版 PDF 第57页'),
    'NeurIPS-Datasets-and-Benchmarks':('NeurIPS','A','NeurIPS正式Datasets and Benchmarks论文集，非Workshop；第七版 PDF 第57页'),
    'IJCAI':('IJCAI','B','按当前第七版人工智能 B 类标注；第七版 PDF 第58页；不使用旧版A类'),
    'ICML':('ICML','A','人工智能 A 类会议；第七版 PDF 第57页'),
    'ACCV':('ACCV','C','人工智能 C 类会议；第七版 PDF 第59页'),
    'TIP':('TIP','A','计算机图形学与多媒体 A 类期刊；第七版 PDF 第44页'),
    'CVIU':('CVIU','B','人工智能 B 类期刊；第七版 PDF 第52页'),
    'The Visual Computer':('TVC','C','计算机图形学与多媒体 C 类期刊；第七版 PDF 第46页'),
    'IET Computer Vision':('IET-CVI','C','人工智能 C 类期刊；第七版 PDF 第54页'),
    'CHI':('CHI','A','人机交互与普适计算 A 类会议；第七版 PDF 第64页'),
    'WACV':('WACV','非CCF','WACV未列入当前第七版目录'),
    'Sensors':('Sensors','非CCF','Sensors未列入当前第七版目录'),
    'PLOS ONE':('PLOS-ONE','非CCF','PLOS ONE未列入当前第七版目录'),
    'CVPRW-SAUAFG':('CVPRW-SAUAFG','非CCF','Workshop不继承CVPR主会等级，依据CCF第七版发布说明'),
    'CVPRW-CVsports':('CVPRW-CVsports','非CCF','Workshop不继承CVPR主会等级，依据CCF第七版发布说明'),
    'arXiv':('arXiv','未评级','预印本，无已核实正式发表venue，暂不分配CCF等级'),
    'OpenReview-submission':('OpenReview-submission','待核实','投稿决定及首次公开年份未核实，不继承ICLR等级'),
}

with (ROOT/'aqa_quadrants/classified_papers.csv').open(encoding='utf-8-sig',newline='') as stream:
    source_rows=list(csv.DictReader(stream))
original={r['paper_id']:r for r in source_rows}
configs=defaultdict(list)
for row in source_rows:
    configs[row['paper_id']].append(row)
verified={}
for name in ('verified_q1_q4.json','verified_q2.json','verified_q3.json'):
    data=json.loads((HERE/name).read_text(encoding='utf-8-sig'))
    for paper in data:
        if paper['paper_id'] in verified:
            raise ValueError('Duplicate verified ID: '+paper['paper_id'])
        verified[paper['paper_id']]=paper
assert set(original)==set(verified), (set(original)-set(verified),set(verified)-set(original))
assert len(verified)==35 and len(source_rows)==38
cache_records=json.loads((HERE/'cache_records.json').read_text(encoding='utf-8'))

ccf_evidence={
    'edition':'CCF第七版（2026-03-31发布，2026-04-09勘误）',
    'checked_on':DATE,
    'official_announcement':'https://www.ccf.org.cn/Academic_Evaluation/By_category/',
    'document_mirror':'https://scdm-shu.github.io/ccf/2026-CCF-Ranking.pdf',
    'document_sha256':hashlib.sha256((HERE/'ccf_2026_reference.pdf').read_bytes()).hexdigest(),
    'retrieval_note':'官方发布说明可由浏览检索读取，终端官方网页返回浏览器验证；等级逐项核对公开镜像承载的2026年CCF原始目录PDF。',
    'rank_basis':'使用当前目录的venue等级，不声称是论文发表当年的历史等级；非CCF表示未收录或Workshop，未评级表示预印本；非质量评价。',
    'venue_mapping':{k:{'filename_venue':v[0],'ccf_level':v[1],'basis':v[2]} for k,v in CCF.items()},
}
DEST.mkdir(parents=True,exist_ok=True)
(DEST/'CCF等级核验依据.json').write_text(json.dumps(ccf_evidence,ensure_ascii=False,indent=2),encoding='utf-8')

def target_name(paper):
    title=library.sanitize_component(paper['title'],160)
    return f"{paper['year']}_{paper['venue']}_{paper['ccf_level']}_{title}.pdf"

# The bundled deterministic archiver is reused; only its name formatter is adapted
# to the user's explicitly requested extra CCF component.
library.target_name=target_name

papers=[]
archive_results=[]
for paper_id,old in original.items():
    item=dict(verified[paper_id])
    item['doi']=item.get('doi') or ''
    label,ccf,note=CCF[item['venue']]
    item.update({'venue':label,'ccf_level':ccf,'ccf_note':note,'aliases':[old['title'],old['short_name']],
                 'source_url':item['source_urls'][0] if item['source_urls'] else old['primary_url'],
                 'url':'','quadrants':sorted({c['quadrant'] for c in configs[paper_id]}),
                 'original_title':old['title'],'original_year':old['year'],'original_venue':old['venue'],
                 'original_publication_status':old['publication_status']})
    cached=HERE/'pdf_cache'/(paper_id+'.pdf')
    record=cache_records[paper_id]
    result={'paper_id':paper_id,'title':item['title'],'year':item['year'],'venue':label,'venue_full':item['venue_full'],
            'ccf_level':ccf,'ccf_note':note,'doi':item.get('doi',''),'publication_date':item.get('publication_date',''),
            'publication_status':item['publication_status'],'quadrants':item['quadrants'],
            'source_kind':record['source_kind'],'download_url':record.get('source_url',''),
            'reused_from':record.get('source_path',''),'source_urls':item['source_urls'],
            'notes':item.get('notes',''),'paths':[],'sha256':'','pages':0,'bytes':0,'status':'unresolved',
            'attempts':record.get('attempts',[]),'configurations':[{k:c[k] for k in ('quadrant','variant','short_name','task_specific_training','classification_evidence','scope_caveat')} for c in configs[paper_id]]}
    if cached.exists():
        ok,reason=library.is_pdf(cached,10000)
        if not ok:
            raise ValueError(f'{paper_id}: {reason}')
        reader=PdfReader(cached,strict=False)
        first=(reader.pages[0].extract_text() or '')
        if normalize(item['title']) not in normalize(first):
            raise ValueError('First-page title does not match: '+paper_id)
        digest=library.sha256(cached)
        if digest != record['sha256']:
            raise ValueError('Cache hash changed: '+paper_id)
        version=re.search(r'arXiv\s*:\s*(\d{4}\.\d{4,5}(?:v\d+)?)',first,re.I)
        result.update({'sha256':digest,'pages':len(reader.pages),'bytes':cached.stat().st_size,
                       'status':'reused' if record['source_kind']=='reused_local' else 'downloaded',
                       'pdf_version':('arXiv:'+version.group(1)) if version else ('作者公开预印本' if 'arxiv.org/pdf/' in result['download_url'] else '已核对标题的本地/公开版本')})
        for quadrant in item['quadrants']:
            directory=DEST/QUADRANTS[quadrant]
            directory.mkdir(exist_ok=True)
            target=directory/target_name(item)
            if len(str(target))>=260:
                raise ValueError('Windows path too long: '+str(target))
            if target.exists():
                if library.sha256(target)!=digest:
                    raise FileExistsError('Preserving different existing file: '+str(target))
            else:
                temporary=target.with_suffix('.copy.part')
                shutil.copy2(cached,temporary)
                temporary.replace(target)
            if library.sha256(target)!=digest:
                raise ValueError('Copied file hash mismatch: '+str(target))
            result['paths'].append(str(target.relative_to(DEST)).replace('\\','/'))
    else:
        result['failure_reason']='OpenReview公开PDF端点HTTP403，论坛要求浏览器验证；公开API亦403，未找到可核实的目标稿合法替代下载源。'
        item['notes']=(item.get('notes','')+' '+result['failure_reason']).strip()
    final_notes={
        'fu2025qaqa':'正式Sensors开放获取版；2025-11-24发表，已从MDPI官方静态CDN取得20页PDF。',
        'freitas2026vlm':'正式CVPRW/SAUAFG 2026论文；复用本地公开版本。评分/排名配置归Q1，错误诊断配置归Q4。Workshop不继承CVPR主会等级。',
        'hou2025interpretable':'正式The Visual Computer 2025版，2025-07-17在线，41:11463–11478；复用用户已有16页PDF。原分类仅对质量评估阶段作条件归类。',
        'velesaca2026diving':'arXiv预印本，2026-09-16首稿；原始VLM直接评分与另行拟合的集成回归分别归Q1/Q2，不等同于全流程训练自由。',
        'wang2026taichi':'2026年正式卷20(1):e70053，首次在线2025-12-29；复用本地已验证的19页期刊PDF。',
        'xu2026moake':'已核实ECCV 2026正式Springer章节，2026-09-10在线，pp.294–312，DOI 10.1007/978-3-032-37369-4_16；归档作者公开arXiv本。',
        'zhao2022posefeedback':'会议届次ACCV 2022，Springer正式出版2023-03-02；文件名使用2023。归档CVF开放获取的会议版17页PDF。',
        'panchal2024qevd':'NeurIPS 2024 Datasets and Benchmarks正式论文集，非Workshop；复用本地公开会议PDF。',
        'li2026techcoach':'正式AAAI 2026，2026-03-14发表；首次arXiv为2024。复用本地已核对标题的21页公开版本。',
        'bianchi2026profvlm':'正式CVIU 268 (2026):104749；作者公开arXiv v4，首次预印本2025，正式发表年份2026。机构仓储端点403后从arXiv合法取得。',
        'qi2025explainable':'原表发表状态已更新：IEEE TIP 35 (2026):6371–6384，DOI 10.1109/TIP.2026.3700882。归档作者公开预印本；首次arXiv为2025。DOI解析到IEEE document/11559220，IEEE内容页读取受限；卷页与DOI由PubMed出版元数据及作者来源核对。',
        'rai2026learning':'原表发表状态已更新：ECCV 2026正式Springer章节，2026-09-11在线，DOI 10.1007/978-3-032-37211-6_21；归档作者公开arXiv本。',
        'dong2026botfeedback':'arXiv预印本，2026-10-03首稿；Q3为可选微调配置，Q4为零样本主配置，跨目录各存一份。',
        'zheng2026fitaqa':'arXiv预印本，2026-08-09首稿；复用本地已有公开版本，并非声明已更新到官网最新修订版。',
    }
    if paper_id in final_notes:
        item['notes']=result['notes']=final_notes[paper_id]
    papers.append(item)
    archive_results.append(result)

manifest={'title':'AQA四象限35篇论文归档','report_source':str(ROOT/'aqa_quadrants/review_zh.md'),
          'ccf_edition':ccf_evidence['edition'],'ccf_source':ccf_evidence['official_announcement'],
          'ccf_checked_at':DATE,'papers':papers}
(HERE/'papers_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')

for quadrant,directory in QUADRANTS.items():
    qmanifest={**manifest,'title':f'{quadrant}论文归档','papers':[p for p in papers if quadrant in p['quadrants']]}
    qpath=HERE/(quadrant+'_manifest.json')
    qpath.write_text(json.dumps(qmanifest,ensure_ascii=False,indent=2),encoding='utf-8')
    saved_argv=sys.argv
    try:
        sys.argv=['paper_library.py','--manifest',str(qpath),'--destination',str(DEST/directory),'--markdown',str(DEST/directory/'论文清单.md')]
        code=library.main()
        if code not in (0,2):
            raise RuntimeError(f'Bundled archiver returned {code}')
    finally:
        sys.argv=saved_argv
    # Correct the bundled catalog's generic 'existing' labels after prefilling,
    # and include all user-agreed CCF labels in its level summary.
    catalog=DEST/directory/'论文清单.md'
    text=catalog.read_text(encoding='utf-8')
    for r in archive_results:
        if quadrant not in r['quadrants'] or not r['paths']:
            continue
        filename=Path(r['paths'][0]).name
        status='本地复用' if r['status']=='reused' else '新下载'
        text='\n'.join(line.replace('| 已有 |',f'| {status} |') if f'`{filename}`' in line else line for line in text.split('\n'))
    prefix=text.split('## CCF 等级汇总')[0].rstrip()
    levels=Counter(p['ccf_level'] for p in qmanifest['papers'])
    new_summary=['','', '## CCF 等级汇总','','| CCF 等级 | 论文数量 |','|---|---:|']
    for level in ('A','B','C','非CCF','未评级','待核实'):
        if levels[level]:
            new_summary.append(f'| {level} | {levels[level]} |')
    new_summary.append(f"| **合计** | **{len(qmanifest['papers'])}** |")
    if quadrant=='Q1':
        new_summary += ['','## 未取得论文','','- MED-ACDTW：目标OpenReview投稿PDF端点返回HTTP403，未找到可核实的合法替代来源；详见上级目录的失败报告。']
    catalog.write_text(prefix+'\n'.join(new_summary)+'\n',encoding='utf-8')

unique_hashes={r['sha256'] for r in archive_results if r['sha256']}
if len(unique_hashes)!=sum(r['status']!='unresolved' for r in archive_results):
    raise ValueError('Different papers have identical PDF content')
expected_paths=[DEST/path for r in archive_results for path in r['paths']]
actual_paths=list(DEST.rglob('*.pdf'))
assert set(expected_paths)==set(actual_paths), 'Unexpected or missing archived PDFs'
for path in actual_paths:
    ok,reason=library.is_pdf(path,10000)
    if not ok:
        raise ValueError(str(path)+': '+reason)

summary={'checked_on':DATE,'unique_requested':35,'configuration_requested':38,'unique_available':len(unique_hashes),
         'reused_unique':sum(r['status']=='reused' for r in archive_results),
         'downloaded_unique':sum(r['status']=='downloaded' for r in archive_results),
         'unresolved_unique':sum(r['status']=='unresolved' for r in archive_results),
         'archived_pdf_copies':len(actual_paths),'intentional_cross_quadrant_duplicate_groups':sum(len(r['paths'])>1 for r in archive_results),
         'quadrants':{q:{'requested':sum(q in r['quadrants'] for r in archive_results),'pdfs':sum(q in r['quadrants'] and bool(r['paths']) for r in archive_results)} for q in QUADRANTS},
         'all_pdf_headers_valid':True,'all_pdfs_parseable':True,'all_first_page_titles_match':True,'all_copy_hashes_match':True}
(DEST/'archive_manifest.json').write_text(json.dumps({'summary':summary,'ccf':ccf_evidence,'papers':archive_results},ensure_ascii=False,indent=2),encoding='utf-8')
csv_fields=['paper_id','title','year','publication_date','venue','venue_full','ccf_level','publication_status','quadrants','status','source_kind','pdf_version','paths','pages','bytes','sha256','doi','download_url','reused_from','source_urls','notes','failure_reason']
with (DEST/'论文归档清单.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    writer=csv.DictWriter(stream,fieldnames=csv_fields)
    writer.writeheader()
    for r in archive_results:
        writer.writerow({k:('; '.join(r[k]) if isinstance(r.get(k),list) else r.get(k,'')) for k in csv_fields})
with (DEST/'配置与归档路径.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    writer=csv.DictWriter(stream,fieldnames=['paper_id','quadrant','variant','short_name','pdf_path','status'])
    writer.writeheader()
    for r in archive_results:
        for conf in r['configurations']:
            q=conf['quadrant']
            path=next((p for p in r['paths'] if p.startswith(QUADRANTS[q]+'/')),'')
            writer.writerow({'paper_id':r['paper_id'],'quadrant':q,'variant':conf['variant'],'short_name':conf['short_name'],'pdf_path':path,'status':r['status']})

def esc(value):
    return str(value or '').replace('|',r'\|').replace('\n',' ')

lines=['# AQA四象限论文归档','',f'整理与核验日期：{DATE}（Asia/Shanghai）。原分类调研截止日期：2026-10-13。','',
       f"请求35篇独立论文、38个方法/配置；已取得{summary['unique_available']}篇（本地复用{summary['reused_unique']}篇，新下载{summary['downloaded_unique']}篇），未取得{summary['unresolved_unique']}篇。四类目录共保存{summary['archived_pdf_copies']}份PDF。",'',
       '## 分类目录','', '| 象限 | 目录 | 目标配置数 | 已归档PDF数 |','|---|---|---:|---:|']
for q,directory in QUADRANTS.items():
    lines.append(f"| {q} | [{directory}]({quote(directory)}/) | {summary['quadrants'][q]['requested']} | {summary['quadrants'][q]['pdfs']} |")
lines += ['', '## 文件命名与核验口径','',
          '- 文件名：`发表年份_期刊或会议简称_CCF等级_论文名字.pdf`；非法字符替换，完整标题保存在清单。',
          '- 采用正式发表信息命名；下载的PDF可能是作者公开预印本，具体版本、来源及原文件位置见CSV/JSON。已有本地原文件保留。',
          '- RICA2、MAGR首次正式在线年份2024，Springer印刷/版权引用可能为2025；本次使用2024。TaiChi-AQA按正式卷期2026命名，首次在线2025-12-29。3D Pose Based Feedback按Springer正式出版2023命名，会议届次为ACCV 2022。',
          '- EFA更新为TIP 2026，MoAKE与Consistent Temporal Grounding更新为ECCV 2026正式发表；原分类表不改，差异在本清单记录。',
          f"- CCF等级依据[官方第七版发布说明]({ccf_evidence['official_announcement']})及[2026年原始目录PDF公开镜像]({ccf_evidence['document_mirror']})逐项核对，核验日期{DATE}。当前目录IJCAI为B；Workshop不继承主会等级。非CCF表示未收录/Workshop，未评级表示预印本。", 
          '- 同一论文跨象限各存一份：VLM评分/诊断、Olympic Diving VLM直接评分/集成回归、BoT-Feedback微调/零样本。三组相同SHA-256为有意归档副本；不同论文之间无重复哈希。',
          '- 全部成功项通过PDF头、最小大小、解析页数、第一页标题、SHA-256和复制一致性检查。',
          '', '## 35篇独立论文清单','', '| 序号 | 论文 | 发表年份 / venue / CCF | 分类 | 状态 | PDF |','|---:|---|---|---|---|---|']
for i,r in enumerate(archive_results,1):
    title=f"[{esc(r['title'])}]({r['source_urls'][0]})" if r['source_urls'] else esc(r['title'])
    links='<br>'.join(f"[{Path(p).parent.name.split('_')[0]} PDF]({quote(p)})" for p in r['paths']) or '未取得'
    status={'reused':'本地复用','downloaded':'新下载','unresolved':'未取得'}[r['status']]
    lines.append(f"| {i} | {title} | {r['year']} / {r['venue']} / {r['ccf_level']} | {', '.join(r['quadrants'])} | {status} | {links} |")
lines += ['', '## 未取得论文','']
for r in archive_results:
    if r['status']=='unresolved':
        lines += [f"- **{r['title']}**（{', '.join(r['quadrants'])}，MED-ACDTW）：{r['failure_reason']}",
                  f"  原文：[OpenReview]({r['source_urls'][1]})。最终录用决定、首次公开年份仍待核实。"]
lines += ['', '## 清单文件','',
          '- `论文归档清单.csv`：35篇论文的发表信息、CCF等级、状态、版本、路径、来源及哈希。',
          '- `配置与归档路径.csv`：38个配置与对应PDF路径。',
          '- `archive_manifest.json`：完整核验、下载尝试及分类依据。',
          '- `未下载成功论文.md`：失败项及可阅读的相关旧稿说明。',
          '- `CCF等级核验依据.json`：目录版本、逐venue判定与原始PDF哈希。','']
(DEST/'README.md').write_text('\n'.join(lines),encoding='utf-8')

failures=['# 未下载成功论文','',f'检查日期：{DATE}。35篇独立论文中，34篇已取得，1篇未取得。','']
for r in archive_results:
    if r['status']!='unresolved':
        continue
    failures += [f"## {r['title']}",'',f"- 简称：MED-ACDTW；分类：{', '.join(r['quadrants'])}。",
                 '- 状态：公开投稿稿件，最终决定与首次公开的日历年份未核实。',
                 f"- 原文页面：{r['source_urls'][1]}",f"- 原因：{r['failure_reason']}",'- 已尝试的PDF下载地址：']
    unique_attempts={ (attempt['url'],attempt['error']):attempt for attempt in r['attempts'] }
    for attempt in unique_attempts.values():
        failures.append(f"  - {attempt['url']} — {attempt['error']}")
    failures += ['', '检索还发现高度相关的旧稿 **Unlabeled Action Quality Assessment Based on Multi-dimensinoal Adaptive Constrained Dynamic Time Warping**（[arXiv:2410.14161](https://arxiv.org/abs/2410.14161)），本地 `2024` 目录已有PDF。方法和部分实验结果高度一致，但未找到明确的版本关联证据，因此未将旧稿改成目标新标题，也未计为成功取得。','']
(DEST/'未下载成功论文.md').write_text('\n'.join(failures),encoding='utf-8')
(HERE/'final_validation.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
