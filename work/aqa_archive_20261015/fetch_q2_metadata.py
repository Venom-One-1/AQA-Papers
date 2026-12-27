import concurrent.futures, html, json, pathlib, re, urllib.request

ROOT = pathlib.Path(__file__).parent
URLS = {
 'xu2022finediving':'https://openaccess.thecvf.com/content/CVPR2022/html/Xu_FineDiving_A_Fine-Grained_Dataset_for_Procedure-Aware_Action_Quality_Assessment_CVPR_2022_paper.html',
 'zhang2023logo':'https://openaccess.thecvf.com/content/CVPR2023/html/Zhang_LOGO_A_Long-Form_Video_Dataset_for_Group_Action_Quality_Assessment_CVPR_2023_paper.html',
 'xu2024fineparser':'https://openaccess.thecvf.com/content/CVPR2024/html/Xu_FineParser_A_Fine-grained_Spatio-temporal_Action_Parser_for_Human-centric_Action_Quality_Assessment_CVPR_2024_paper.html',
 'dadashzadeh2024pecop':'https://openaccess.thecvf.com/content/WACV2024/html/Dadashzadeh_PECoP_Parameter_Efficient_Continual_Pretraining_for_Action_Quality_Assessment_WACV_2024_paper.html',
 'xu2025languageguided':'https://openaccess.thecvf.com/content/CVPR2025/html/Xu_Language-Guided_Audio-Visual_Learning_for_Long-Term_Sports_Assessment_CVPR_2025_paper.html',
 'bai2022action':'https://www.ecva.net/papers/eccv_2022/papers_ECCV/html/6093_ECCV_2022_paper.php',
 'majeedi2024rica2':'https://www.ecva.net/papers/eccv_2024/papers_ECCV/html/8001_ECCV_2024_paper.php',
 'zhou2024magr':'https://www.ecva.net/papers/eccv_2024/papers_ECCV/html/1775_ECCV_2024_paper.php',
}
def fetch(item):
 key,url=item
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=40) as response:
   body=response.read().decode('utf-8')
  (ROOT/(key+'_source.html')).write_text(body,encoding='utf-8')
  meta=dict((html.unescape(k),html.unescape(v)) for k,v in re.findall(r'<meta name="([^"]+)" content="([^"]*)"',body))
  links=[(html.unescape(u),re.sub('<[^>]+>','',text).strip()) for u,text in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',body,re.S)]
  return dict(paper_id=key,url=url,meta=meta,links=links)
 except Exception as exc:return dict(paper_id=key,url=url,error=str(exc))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  rows=list(pool.map(fetch,URLS.items()))
 (ROOT/'q2_primary_metadata.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 for row in rows:
  print(row['paper_id'],json.dumps({k:v for k,v in row.items() if k not in ['paper_id','url']},ensure_ascii=True))
