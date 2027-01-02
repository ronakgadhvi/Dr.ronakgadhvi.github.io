"""Browser checks using only fictional geometry and values; never transfer private atlas data to CI."""
from pathlib import Path
import argparse, functools, hashlib, http.server, io, json, threading, zipfile, re
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--screenshots',type=Path);a=p.parse_args()
root=a.output.resolve()
rect=lambda x,y,w,h:f'M{x},{y}L{x+w},{y}L{x+w},{y+h}L{x},{y+h}Z'
A=rect(30,30,80,80);B=rect(150,30,80,80)
rows=[[101,'Alpha','Demo Coast','Demo Taluka',100,[20,0,0,60,0,0,0,10,0,10,0],A],[102,'Beta','Demo Inland','Demo Taluka 2',80,[30,0,0,40,0,0,0,10,0,0,0],B]]
D={'Demo Coast':A,'Demo Inland':B};T={'Demo Coast':{'Demo Taluka':A},'Demo Inland':{'Demo Taluka 2':B}}
C={'villages':{'Demo Coast':[[101,'Alpha','Demo Taluka',100,10,A,0.1,{'ndz':7}]]},'regulatory':{'Demo Coast':[['ndz',rect(40,40,30,30)],['ia',rect(60,60,20,20)]]},'districts':{'Demo Coast':A},'area_by_district':[{'district':'Demo Coast','category':'ndz','union_area_ha':'7'}],'mangrove_overlap':[]}
j=lambda x:json.dumps(x,separators=(',',':'))
files={'index.html':('const R='+j(rows)+'; const labels=[]; const DIST='+j(D)+';const TAL='+j(T)+';const originalRender=render;').encode(),'GCO_Phase8D1D4G_Coastal_GeoAtlas.html':('const DATA='+j(C)+';\nconst $=x=>x;').encode()}
loader=(root/'classic-loader.js').read_text()
for name,b in files.items():
 pattern=r"(path:'"+re.escape(name)+r"',size:)\d+(,sha:')([0-9a-f]+)(')"
 loader,n=re.subn(pattern,lambda m:m[1]+str(len(b))+m[2]+hashlib.sha256(b).hexdigest()+m[4],loader);assert n==1
buf=io.BytesIO()
with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
 for k,v in files.items():z.writestr(k,v)
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)));threading.Thread(target=srv.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{srv.server_port}/';checks=0
def check(v,msg):
 global checks
 assert v,msg;checks+=1
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(args=['--no-sandbox'])
  for width in (360,768,1440):
   page=browser.new_page(viewport={'width':width,'height':950});errors=[];reqs=[]
   page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
   page.on('request',lambda r:reqs.append(r.url))
   page.route('**/*',lambda r:r.fulfill(status=200,content_type='application/javascript',body=loader) if r.request.url==base+'classic-loader.js' else r.continue_() if r.request.url.startswith(base) else r.abort())
   page.goto(base+'open-geoatlas.html',wait_until='networkidle');check(page.locator('#classic-workspace').is_hidden(),'archive gate')
   n=len(reqs);page.locator('#classic-file').set_input_files({'name':'fixture.zip','mimeType':'application/zip','buffer':buf.getvalue()})
   page.wait_for_function("document.querySelectorAll('#classic-polygons path').length===2")
   check(page.locator('#classic-map').is_visible(),'map visible');check(page.locator('#classic-polygons path').count()==2,'state polygon count')
   check(page.locator('#classic-polygons path').first.get_attribute('fill')!=page.locator('#classic-polygons path').nth(1).get_attribute('fill'),'distinct district colours')
   # Keyboard click semantics also work for the SVG region, independent of shape centroids.
   page.locator('#classic-polygons path[data-region="Demo Coast"]').press('Enter')
   check(page.locator('#classic-district').input_value()=='Demo Coast','district click')
   page.locator('#classic-polygons path[data-region="Demo Taluka"]').press('Enter')
   check(page.locator('#classic-taluka').input_value()=='Demo Taluka','taluka click')
   page.locator('#classic-polygons path[data-code="101"]').press('Enter')
   check(page.locator('#classic-detail-title').inner_text()=='Alpha','village click')
   check(page.locator('.classic-donut-plot').is_visible(),'donut present');check('60 ha' in page.locator('#classic-composition').inner_text(),'land cover value')
   check('not available' in page.locator('#classic-ownership').inner_text(),'tenure not invented')
   page.locator('#mode-coast').click();check(page.locator('#classic-regulatory path').count()==2,'original overlay classes')
   check('7 ha' in page.locator('#classic-coast-detail').inner_text(),'intersection shown')
   page.locator('[data-reg="ndz"]').uncheck();check(page.locator('#classic-regulatory path[data-layer="ndz"]').count()==0,'NDZ toggle')
   page.locator('#classic-district').select_option('Demo Inland');check(page.locator('#classic-regulatory path').count()==0,'no invented CRZ')
   page.locator('#classic-search').fill('101');page.locator('#classic-find').click();check(page.locator('#classic-detail-title').inner_text()=='Alpha','LGD search')
   check(page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'no horizontal overflow')
   check(len(reqs)==n,'no network after selecting file');check(page.evaluate('localStorage.length===0&&sessionStorage.length===0'),'no persistent browser storage')
   if a.screenshots:
    a.screenshots.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(a.screenshots/f'{width}-fictional-classic-atlas.png'))
   check(not errors,str(errors));page.locator('#classic-clear').click();page.wait_for_function("document.querySelector('#classic-workspace').hidden")
   page.goto(base+'coastal-geoatlas.html',wait_until='networkidle');page.locator('#classic-file').set_input_files({'name':'fixture.zip','mimeType':'application/zip','buffer':buf.getvalue()});page.wait_for_function("document.querySelector('#mode-coast').getAttribute('aria-pressed')==='true'");check(page.locator('#coast-filters').is_visible(),'coastal direct route')
   page.close()
  browser.close()
finally:srv.shutdown()
print(json.dumps({'status':'PASS','fictional_browser_checks':checks}))
