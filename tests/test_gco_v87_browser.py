#!/usr/bin/env python3
"""Only fictional fixture data; never use a real private input in CI."""
from pathlib import Path
import argparse, json, shutil, tempfile, threading, http.server, functools
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'private-atlas' if (ROOT/'private-atlas').exists() else ROOT/'atlas'
def fixture():
    districts=[{'id':'1','en':'Fictional North','gu':'કાલ્પનિક ઉત્તર'},{'id':'2','en':'Fictional South','gu':'કાલ્પનિક દક્ષિણ'}]
    talukas=[{'id':'10','district':'1','en':'Demo Taluka A','gu':'તાલુકો A'},{'id':'20','district':'2','en':'Demo Taluka B','gu':''}]
    villages=[{'id':str(i),'district':str(1 if i<4 else 2),'taluka':str(10 if i<4 else 20),'en':n,'gu':'','status':'Fictional'} for i,n in [(1,'Demo Alpha'),(2,'Demo Beta'),(3,'Demo Gamma'),(4,'Demo Delta')]]
    crosswalk=[{'id':str(i),'category':c,'soi_features':0 if i==3 else 1,'parent_basis':[['direct','direct']]} for i,c in [(1,'strict'),(2,'review'),(3,'no_exact_id'),(4,'strict')]]
    polys=[{'id':str(i),'polys':[[[[x,y],[x+80,y],[x+80,y+100],[x,y+100],[x,y]]]]} for i,x,y in [(1,0,100),(2,85,100),(4,0,0)]]
    return {'districts':districts,'talukas':talukas,'villages':villages,'gps':[{'id':'100','en':'Demo Parish','gu':''},{'id':'101','en':'Demo Council','gu':''}],'blocks':[{'id':'300','en':'Demo Block','gu':''}],'gpLinks':{'1':['100'],'2':['100','101']},'blockLinks':{'1':['300']},'crosswalk':crosswalk,'polygons':polys,'districtCoverage':[{'district':'1','lgd_unique_villages':3,'strict':1,'exact_id':2,'no_exact_id':1},{'district':'2','lgd_unique_villages':1,'strict':1,'exact_id':1,'no_exact_id':0}],'metrics':{'district_unique_codes':2,'subdistrict_unique_codes':2,'distinct_village_codes':4,'gp_unique_codes':2},'publicationApproved':False}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--screenshots',type=Path);a=ap.parse_args();checks=0
    with tempfile.TemporaryDirectory() as temp:
        p=Path(temp)
        for n in ['index.html','atlas.css','atlas.js']:shutil.copy(P/n,p/n)
        # Use licensed existing repo fonts if available; local test uses previous private preview.
        options=[ROOT/'release/gco-v85-fonts',ROOT/'release/public-candidate-v86',ROOT/'carbon-observatory',ROOT.parent/'v86/preview']
        for n in ['NotoSansGujarati-Regular.ttf','NotoSansGujarati-Bold.ttf']:
            matches=[q/n for q in options if (q/n).exists()]
            if not matches:matches=list(ROOT.glob('**/'+n))
            if matches:shutil.copy(matches[0],p/n)
        (p/'gco-private-data.js').write_text('window.GCO_PRIVATE_DATA='+json.dumps(fixture())+';')
        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self,*a):pass
        srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=temp));threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:
            with sync_playwright() as pw:
                b=pw.chromium.launch(args=['--no-sandbox'])
                for width in [360,768,1440]:
                    page=b.new_page(viewport={'width':width,'height':900})
                    errors=[];failed=[];external=[]
                    page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None);page.on('requestfailed',lambda r:failed.append(r.url));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:',f'http://127.0.0.1:{srv.server_port}/')) else None)
                    page.goto(f'http://127.0.0.1:{srv.server_port}/');page.wait_for_load_state('networkidle')
                    assert page.locator('.metric').count()==4;checks+=1
                    assert page.locator('#district option').count()==3;checks+=1
                    assert page.locator('#villageList button').count()==4;checks+=1
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');checks+=1
                    assert page.locator('#map').evaluate("(c)=>{let a=c.getContext('2d').getImageData(0,0,c.width,c.height).data;return Array.from(a.filter((_,i)=>i%4===3)).some(x=>x>0)}");checks+=1
                    if a.screenshots:a.screenshots.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(a.screenshots/f'{width}-en.png'),full_page=True)
                    page.select_option('#district','1');assert page.locator('#villageList button').count()==3;checks+=1
                    page.select_option('#taluka','10');page.fill('#search','2');assert page.locator('#villageList button').count()==1;checks+=1
                    page.locator('#villageList button').click();assert 'group candidate' in page.locator('#detail').inner_text();checks+=1
                    assert 'Demo Beta' in page.locator('#detail').inner_text();checks+=1
                    page.click('#lang');assert page.locator('html').get_attribute('lang')=='gu';checks+=1
                    assert 'મૂળ અંગ્રેજી' in page.locator('#detail').inner_text();checks+=1
                    if a.screenshots:page.screenshot(path=str(a.screenshots/f'{width}-gu.png'),full_page=True)
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');checks+=1
                    page.click('#reset');assert page.locator('#villageList button').count()==4;checks+=1
                    page.wait_for_load_state('networkidle')
                    # Switch to the local file route too, checking actual offline loading.
                    page.goto((p/'index.html').as_uri());page.wait_for_load_state('networkidle');assert page.locator('.metric').count()==4;checks+=1
                    assert not errors and not failed and not external,(errors,failed,external);checks+=3
                    page.close()
                b.close()
        finally:srv.shutdown()
    print(json.dumps({'result':'PASS','fictional_fixture_only':True,'assertions':checks,'viewports':[360,768,1440],'browserErrors':0,'externalRequests':0}))
if __name__=='__main__':main()
