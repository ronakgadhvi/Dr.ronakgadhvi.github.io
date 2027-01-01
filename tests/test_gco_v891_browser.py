#!/usr/bin/env python3
"""Synthetic offline-browser regression test; no real government data in CI."""
import argparse,json,shutil,tempfile,threading,http.server,functools,os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
ATLAS=ROOT/'private-atlas/v891' if (ROOT/'private-atlas/v891').is_dir() else ROOT/'atlas'
def data():
    ds=[{'id':'1','en':'Demo North','gu':'કાલ્પનિક ઉત્તર'},{'id':'2','en':'Demo South','gu':'','displayGu':'કાલ્પનિક દક્ષિણ','displayGuSource':'https://example.invalid/fictional'}]
    ts=[{'id':'10','district':'1','en':'Demo A','gu':'કાલ્પનિક A'},{'id':'20','district':'2','en':'Demo B','gu':''},{'id':'30','district':'2','en':'Demo empty','gu':''}]
    vs=[{'id':str(i),'district':'1' if i<=3 else '2','taluka':'10' if i<=3 else '20','en':name,'gu':gu,'status':'Inhabitant','census2011':''} for i,name,gu in [(100,'Alpha','આલ્ફા'),(101,'Beta',''),(102,'Gamma',''),(103,'Delta',''),(104,'Epsilon','')]]
    def s(n,valid=False,strict=False):return {'features':n,'valid':valid,'strict':strict}
    ev={}
    for r,k,a,b in [(vs[0],'strict',s(1,True,True),s(1,True,True)),(vs[1],'review',s(1,True),s(0)),(vs[2],'candidate',s(0),s(0)),(vs[3],'invalid',s(1),s(0)),(vs[4],'unmatched',s(0),s(0))]:ev[r['id']]={'status':k,'soi':a,'nwdp':b,'previousCandidate':k=='candidate','coastalCandidateCount':1 if k=='candidate' else 0,'coastalSameParentCount':0}
    gps=[{'id':'500','en':'Demo Group','gu':'સમૂહ'},{'id':'501','en':'Demo Single','gu':''}]
    d={'districts':ds,'talukas':ts,'villages':vs,'gps':gps,'blocks':[],'gpLinks':{'100':['500'],'101':['500','501']},'blockLinks':{},'evidence':ev,'counts':{k:1 for k in ('strict','review','candidate','invalid','unmatched')},'groupCount':1,'publicationApproved':False}
    def poly(i,x):return {'id':str(i),'polys':[[[[x,0],[x+90,0],[x+90,100],[x,100],[x,0]]]]}
    return d,[poly(100,0),poly(101,100)],[poly(100,0)]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--screenshots',type=Path);a=ap.parse_args();checks=0
    with tempfile.TemporaryDirectory() as temp:
        p=Path(temp); sub=p/'administrative-atlas';sub.mkdir()
        (p/'index.html').write_text('<!doctype html><title>Demo home</title><a href="administrative-atlas/index.html">Open</a>')
        for n in ('index.html','atlas.js','atlas.css','map-core.js'):shutil.copy(ATLAS/n,sub/n)
        for n in ('NotoSansGujarati-Regular.ttf','NotoSansGujarati-Bold.ttf'):
            options=[ROOT/'release/gco-v85-fonts'/n,ROOT.parent/'v86/preview'/n]
            for f in options:
                if f.exists():shutil.copyfile(f,sub/n);break
        for name,var,val in zip(('gco-private-data.js','gco-private-soi.js','gco-private-nwdp.js'),('GCO_PRIVATE_DATA','GCO_PRIVATE_SOI','GCO_PRIVATE_NWDP'),data()):(sub/name).write_text('window.'+var+'='+json.dumps(val)+';')
        server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=temp));threading.Thread(target=server.serve_forever,daemon=True).start()
        origin=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as pw:
                args={'args':['--no-sandbox']}
                if os.getenv('CHROMIUM_PATH'):args['executable_path']=os.environ['CHROMIUM_PATH']
                b=pw.chromium.launch(**args)
                for width in [360,768,1440]:
                    page=b.new_page(viewport={'width':width,'height':900})
                    errors=[];external=[]
                    page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None);page.on('request',lambda r:external.append(r.url) if not r.url.startswith((origin+'/', 'file:','data:')) else None)
                    page.goto(origin+'/administrative-atlas/');page.wait_for_load_state('networkidle')
                    assert page.locator('.metric').count()==5;checks+=1
                    assert page.locator('.status-card').count()==5;checks+=1
                    assert page.locator('#villageList button').count()==5;checks+=1
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');checks+=1
                    # Check that real browser canvas actually rendered synthetic polygon pixels.
                    assert page.locator('#map').evaluate('''c=>{let a=c.getContext("2d").getImageData(0,0,c.width,c.height).data;for(let i=0;i<a.length;i+=4)if(a[i]===118&&a[i+1]===173&&a[i+2]===139&&a[i+3]===255)return true;return false}''');checks+=1
                    page.click('#zoomIn');assert '1.5' in page.locator('#zoomLevel').inner_text();checks+=1
                    page.click('#zoomOut');assert '1.0' in page.locator('#zoomLevel').inner_text();checks+=1
                    page.click('#zoomIn');page.click('#fitMap');assert '1.0' in page.locator('#zoomLevel').inner_text();checks+=1
                    assert not page.locator('#focusVillage').is_enabled();checks+=1
                    # Ground hit testing in a rendered known interior pixel of the fictional green polygon.
                    for _ in range(3):
                        box=page.locator('#map').bounding_box()
                        xy=page.locator('#map').evaluate('''c=>{const w=c.width,h=c.height,a=c.getContext("2d").getImageData(0,0,w,h).data;for(let y=Math.floor(h/2);y<h-6;y++){for(let x=Math.floor(w/8);x<Math.floor(w*.49);x++){const i=4*(y*w+x);if(a[i]===118&&a[i+1]===173&&a[i+2]===139&&a[i+3]===255)return {x:x/w,y:y/h}}}return null}''')
                        assert xy is not None;checks+=1
                        page.locator('#map').click(position={'x':xy['x']*box['width'],'y':xy['y']*box['height']})
                    assert 'Alpha' in page.locator('#detail').inner_text();checks+=1
                    assert page.locator('#focusVillage').is_enabled();checks+=1
                    page.click('#focusVillage');assert 'Alpha' in page.locator('#mapContext').inner_text();checks+=1
                    page.click('#reset')
                    page.select_option('#district','2');page.select_option('#taluka','30');assert page.locator('#listCount').inner_text().startswith('0');checks+=1
                    page.click('#reset');page.fill('#search','102');page.locator('#villageList button').click();assert 'NCSCM' in page.locator('#detail').inner_text();checks+=1
                    assert 'no renderable polygon' in page.locator('#mapSelection').inner_text();checks+=1
                    page.click('#reset');page.fill('#search','100');page.locator('#villageList button').click();assert 'Demo Group' in page.locator('#detail').inner_text();checks+=1
                    page.locator('#detail button').click();assert 'Group Gram Panchayat candidate' in page.locator('#detail').inner_text();checks+=1
                    assert page.locator('#detail button').count()==2;checks+=1
                    page.locator('#detail button').filter(has_text='Beta').click();assert 'Beta' in page.locator('#detail').inner_text();checks+=1
                    page.select_option('#mapSource','nwdp');assert 'no renderable polygon' in page.locator('#mapSelection').inner_text();checks+=1
                    page.click('#lang');assert page.locator('html').get_attribute('lang')=='gu' and 'મૂળ અંગ્રેજી' in page.locator('#detail').inner_text();checks+=1
                    assert 'કાલ્પનિક દક્ષિણ' in page.locator('#district').inner_text();checks+=1
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');checks+=1
                    if a.screenshots:a.screenshots.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(a.screenshots/f'{width}-gu.png'),full_page=True)
                    page.click('#reset');page.click('#lang');page.locator('.status-card[data-state=unmatched]').click();assert page.locator('#villageList button').count()==1;checks+=1
                    page.click('#reset');page.fill('#search','આલ્ફા');assert page.locator('#villageList button').count()==1;checks+=1
                    page.click('#reset');page.select_option('#mode','gp');page.select_option('#filter','group');assert page.locator('#villageList button').count()==1;checks+=1
                    page.goto((sub/'index.html').as_uri()+'?lang=gu');page.wait_for_load_state('networkidle');assert page.locator('.metric').count()==5 and page.locator('html').get_attribute('lang')=='gu';checks+=1
                    assert not errors and not external,(errors,external);checks+=2
                    page.close()
                b.close()
        finally:server.shutdown()
    print(json.dumps({'result':'PASS','syntheticOnly':True,'assertions':checks,'viewports':[360,768,1440],'externalRequests':0,'browserErrors':0}))
if __name__=='__main__':main()
