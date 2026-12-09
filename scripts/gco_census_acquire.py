import requests, re, json, pathlib, concurrent.futures
from bs4 import BeautifulSoup
from urllib.parse import urljoin
base='https://censusindia.gov.in/nada/index.php/catalog/'
def download(i):
 u=base+str(i)
 r=requests.get(u,timeout=90);r.raise_for_status()
 soup=BeautifulSoup(r.text,'html.parser')
 links=[urljoin(r.url,a['href']) for a in soup.select('a[href]') if '/download/' in a['href'] and '.xlsx' in a['href'].lower()]
 if not links: raise RuntimeError('No workbook: '+u)
 link=links[0]; b=requests.get(link,timeout=180);b.raise_for_status()
 assert b.content[:2]==b'PK',link
 pathlib.Path(f'census-input/{i}.xlsx').write_bytes(b.content)
 return {'catalog':u,'download':link}
pathlib.Path('census-input').mkdir(exist_ok=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 sources=list(pool.map(download,range(6659,6685)))
pathlib.Path('census-input/sources.json').write_text(json.dumps(sources))
import openpyxl
for p in sorted(pathlib.Path('census-input').glob('*.xlsx')):
 w=openpyxl.load_workbook(p,read_only=True,data_only=True)
 print(p.name,[(s.title,s.max_row,s.max_column) for s in w])
 for s in w:
  print(list(s.iter_rows(min_row=1,max_row=3,values_only=True)))
