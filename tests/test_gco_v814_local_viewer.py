"""Fictional ZIP browser integration: never load actual private atlas into CI."""
import argparse,functools,http.server,threading,hashlib,io,zipfile,json,re
from pathlib import Path
from playwright.sync_api import sync_playwright
def data():
    ds=[{'id':'1','en':'Fictional North','gu':'કાલ્પનિક ઉત્તર'},{'id':'2','en':'Fictional South','gu':'','displayGu':'કાલ્પનિક દક્ષિણ','displayGuSource':'https://example.invalid/fictional'}]
    ts=[{'id':'10','district':'1','en':'Demo A','gu':'કાલ્પનિક A'},{'id':'20','district':'2','en':'Demo B','gu':''}]
    vs=[{'id':'100','district':'1','taluka':'10','en':'Alpha','gu':'આલ્ફા','status':'Inhabitant','census2011':''},{'id':'101','district':'1','taluka':'10','en':'Beta','gu':'','status':'Inhabitant','census2011':''},{'id':'102','district':'2','taluka':'20','en':'Gamma','gu':'','status':'Forest','census2011':''}]
    def s(n,valid=False,strict=False):return {'features':n,'valid':valid,'strict':strict}
    ev={r['id']:{'status':k,'soi':a,'nwdp':b,'previousCandidate':False,'coastalCandidateCount':0,'coastalSameParentCount':0}for r,k,a,b in [(vs[0],'strict',s(1,True,True),s(1,True,True)),(vs[1],'review',s(1,True),s(0)),(vs[2],'unmatched',s(0),s(0))]}
    gps=[{'id':'500','en':'Demo Group','gu':'સમૂહ'}]
    d={'districts':ds,'talukas':ts,'villages':vs,'gps':gps,'blocks':[],'gpLinks':{'100':['500'],'101':['500']},'blockLinks':{},'evidence':ev,'counts':{'strict':1,'review':1,'invalid':0,'candidate':0,'unmatched':1},'groupCount':1,'publicationApproved':False}
    def poly(i,x):return {'id':str(i),'polys':[[[[x,0],[x+90,0],[x+90,100],[x,100],[x,0]]]]}
    return d,[poly(100,0),poly(101,100)],[poly(100,0)]
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--screenshots',type=Path);a=ap.parse_args()
    root=a.output.resolve();loader=(root/'local-atlas-loader.js').read_text();out=io.BytesIO()
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name,key,val in zip(('data','soi','nwdp'),('DATA','SOI','NWDP'),data()):
            path='administrative-atlas/gco-private-'+name+'.js'
            raw=('window.GCO_PRIVATE_'+key+' = '+json.dumps(val)+';\n').encode()
            z.writestr(path,raw)
            pat=rf"(path:'{re.escape(path)}',size:)\d+(,sha:')[a-f0-9]{{64}}"
            loader,n=re.subn(pat,lambda m:m[1]+str(len(raw))+m[2]+hashlib.sha256(raw).hexdigest(),loader)
            assert n==1
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}/'
    checks=0
    def check(x,msg):
        nonlocal checks
        assert x,msg;checks+=1
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(args=['--no-sandbox'])
            for width in (360,768,1440):
                page=b.new_page(viewport={'width':width,'height':950});errors=[];reqs=[]
                page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
                page.on('request',lambda r:reqs.append((r.method,r.url)))
                page.route('**/*',lambda r:r.fulfill(status=200,content_type='application/javascript',body=loader) if r.request.url==base+'local-atlas-loader.js' else r.continue_() if r.request.url.startswith(base) else r.abort())
                page.goto(base+'spatial-explorer.html',wait_until='networkidle')
                check(page.locator('#local-atlas').is_hidden(),'gate closed')
                n=len(reqs)
                page.locator('#atlas-file').set_input_files({'name':'fictional.zip','mimeType':'application/zip','buffer':out.getvalue()})
                page.wait_for_function("document.querySelector('#local-atlas').hidden===false && document.querySelector('#district').options.length===3")
                check(page.locator('#local-access').is_hidden(),'file gate disappeared')
                check(page.locator('#map').is_visible(),'canvas visible')
                check(page.locator('#villageList button').count()==3,'fictional records available')
                page.locator('#mapPalette').select_option('evidence')
                check(page.locator('#map').evaluate('''c=>{const a=c.getContext("2d").getImageData(0,0,c.width,c.height).data;for(let i=0;i<a.length;i+=4)if(a[i]===113&&a[i+1]===183&&a[i+2]===160&&a[i+3]===255)return true;return false}'''),'actual green polygon pixels')
                page.locator('#zoomIn').click();check('1.5' in page.locator('#zoomLevel').inner_text(),'zoom')
                page.locator('#fitMap').click()
                # Three clicks in a known polygon's interior perform district→taluka→village drilldown.
                for stage in range(3):
                    box=page.locator('#map').bounding_box()
                    xy=page.locator('#map').evaluate('''c=>{const w=c.width,h=c.height,a=c.getContext("2d").getImageData(0,0,w,h).data;let sx=0,sy=0,n=0;for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=4*(y*w+x);if(a[i]===113&&a[i+1]===183&&a[i+2]===160&&a[i+3]===255){sx+=x;sy+=y;n++}}return n?{x:sx/n/w,y:sy/n/h}:null}''')
                    check(xy is not None,'fictional interior')
                    pos={'x':xy['x']*box['width'],'y':xy['y']*box['height']}
                    page.locator('#map').hover(position=pos)
                    check('Alpha' in page.locator('#tip').inner_text(),f'polygon hover stage {stage}: '+page.locator('#tip').inner_text())
                    page.locator('#map').click(position=pos)
                    expected=['Fictional North','Demo A','Alpha'][stage]
                    check(expected in page.locator('#mapContext').inner_text(),f'polygon stage {stage}: '+page.locator('#mapContext').inner_text())
                check('Alpha' in page.locator('#detail').inner_text(),'polygon drilldown')
                page.locator('#focusVillage').click();check('Alpha' in page.locator('#mapContext').inner_text(),'focused village')
                page.locator('#detail button').click();check('Group Gram Panchayat candidate' in page.locator('#detail').inner_text(),'group relationship')
                page.locator('#detail button').filter(has_text='Beta').click()
                page.locator('#mapSource').select_option('nwdp');check('no renderable polygon' in page.locator('#mapSelection').inner_text(),'source-specific absence')
                page.locator('#lang').click();check(page.locator('html').get_attribute('lang')=='gu','Gujarati mode')
                check(page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),'no layout overflow')
                check(len(reqs)==n,'local import caused network activity')
                check(page.evaluate('localStorage.length===0&&sessionStorage.length===0') and not page.context.cookies(),'no storage or cookies')
                if a.screenshots:
                    a.screenshots.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(a.screenshots/f'{width}-fictional-local-viewer.png'))
                page.locator('#clear-atlas').click();page.wait_for_function("document.querySelector('#local-atlas').hidden===true")
                check(page.locator('#atlas-file').is_visible(),'clear restores file gate')
                check(not errors,str(errors));page.close()
            b.close()
    finally:server.shutdown()
    print(json.dumps({'status':'PASS','assertions':checks,'fixture':'fictional ZIP, real browser canvas, no private data','widths':[360,768,1440]}))
if __name__=='__main__':main()
