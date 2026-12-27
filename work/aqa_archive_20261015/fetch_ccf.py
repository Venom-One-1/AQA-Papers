from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin
import requests

ROOT = Path(__file__).resolve().parent
URL = 'https://www.ccf.org.cn/Academic_Evaluation/By_category/'
response = requests.get(URL, timeout=40)
response.raise_for_status()
response.encoding = 'utf-8'
(ROOT / 'ccf_official.html').write_text(response.text, encoding='utf-8')

class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == 'a' and data.get('href'):
            url = urljoin(URL, data['href'])
            if '.pdf' in url.lower() or '/Academic_Evaluation/' in url:
                print(url)

Links().feed(response.text)
