"""Smoke and isolation gates for V8.4.4; run against local output, not live Pages."""
import argparse
import functools
import http.server
import importlib.util
import json
import re
import tempfile
import threading
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

def run(output):
    output=Path(output).resolve()
    pages=sorted(output.glob('*.html'))
    assert len(pages)==9
    assert len(list(output.iterdir()))==17
    assert not any(p.suffix not in ('.html','.css','.js') for p in output.iterdir())
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(output)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/'
    errors=[]; requests=[]; failed=[]; assertions=0
    def check(x,msg):
        nonlocal assertions
        assert x,msg
        assertions+=1
    def validate_links(page):
        for href in page.locator('a[href],link[href],script[src]').evaluate_all('(els)=>els.map(e=>e.getAttribute("href")||e.getAttribute("src"))'):
            if not href or href.startswith('#'):continue
            p=urlsplit(href)
            if p.scheme:
                check(p.scheme=='https','external link not HTTPS: '+href)
            else:
                check(not p.path.startswith('/') and (output/p.path).is_file(),'missing local link: '+href)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(args=['--no-sandbox'])
            for w in (390,1440):
                ctx=browser.new_context(viewport={'width':w,'height':900},accept_downloads=True)
                page=ctx.new_page()
                page.on('pageerror',lambda e: errors.append(str(e)))
                page.on('console',lambda m: errors.append(m.text) if m.type=='error' else None)
                page.on('request',lambda r: requests.append(r.url))
                page.on('requestfailed',lambda r:failed.append((r.url,r.failure)))
                def on_response(r):
                    if r.status>=400:failed.append((r.url,r.status))
                page.on('response',on_response)
                # Route allowlist denies any runtime connection beyond the test server.
                page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
                for path in pages:
                    page.goto(base+path.name)
                    page.wait_for_load_state('networkidle')
                    check(page.locator('.gco-preview-note').count()==1,'missing preview marker')
                    check(page.locator('#gco-cite-panel').count()==1,'missing attribution')
                    check(page.locator('meta[name=robots]').get_attribute('content')=='noindex,nofollow','noindex missing')
                    check(page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),f'{path.name}: horizontal overflow {w}')
                    check(page.evaluate('localStorage.length===0 && sessionStorage.length===0'), 'unexpected browser storage')
                    check(not ctx.cookies(),'unexpected cookies')
                    validate_links(page)
                page.goto(base+'learn.html')
                check(page.locator('#steps button').count()==12,'academy count')
                for i in range(12):
                    page.locator('#steps button').nth(i).click()
                    check(page.locator('#lessonTitle').inner_text().strip(),'lesson missing')
                    check(page.locator('#options button').count()>=2,'quiz missing')
                    page.locator('#options button').first.click()
                    check(page.locator('#feedback').inner_text().strip(),'quiz feedback missing')
                    validate_links(page)
                page.locator('#lang').click()
                check(page.locator('html').get_attribute('lang')=='gu','academy Gujarati toggle')
                check(re.search('[\u0a80-\u0aff]',page.locator('#lessonTitle').inner_text()),'Gujarati lesson title')
                page.goto(base+'project-roadmap.html?district=123&village=999')
                check(page.locator('#path option').count()==13,'pathway count')
                check(page.locator('#steps button').count()==9,'stage count')
                check('123' not in page.locator('#context').inner_text(),'held location context exposed')
                for i in range(9):
                    page.locator('#steps button').nth(i).click()
                    check(page.locator('#checks input').count()>0,'checklist empty')
                    page.locator('#checks input').first.check()
                    validate_links(page)
                page.locator('#lang').click()
                check(page.locator('html').get_attribute('lang')=='gu','roadmap Gujarati toggle')
                page.locator('#toolkit').click()
                page.wait_for_load_state('networkidle')
                check(page.url.startswith(base+'documentation-toolkit.html'),'roadmap toolkit handoff')
                check(page.locator('#docList button').count()==8,'worksheet count')
                check('51' in page.locator('#docCount').inner_text(),'prompt count')
                for i in range(8):
                    page.locator('#docList button').nth(i).click()
                    check(page.locator('#preview').inner_text().strip(),'worksheet blank')
                page.locator('#exportScope').select_option('all')
                page.locator('#exportLang').select_option('gu')
                with page.expect_download() as d:
                    page.locator('#download').click()
                download=d.value
                content=Path(download.path()).read_text(encoding='utf-8')
                check('Gujarat Carbon Observatory' in content,'download attribution missing')
                check('V8.4.4 isolated candidate' in content,'download version missing')
                check(re.search('[\u0a80-\u0aff]',content),'download Gujarati missing')
                check('not certification' in content,'download limitation missing')
                page.goto(base+'calculators.html')
                check(page.locator('.tool').count()==7,'calculator count')
                expected=[8616.67,8000,5600,3900,25000,5000,6900]
                for i,v in enumerate(expected):
                    s=page.locator('.tool output').nth(i).inner_text()
                    num=float(re.match(r'[-\d,.]+',s)[0].replace(',',''))
                    check(abs(num-v)<0.011,'calculator output: '+s)
                page.locator('.tool input').first.fill('-1')
                check('Enter valid' in page.locator('.tool output').first.inner_text(),'invalid input not rejected')
                page.locator('.tool button').first.click()
                check('Enter valid' not in page.locator('.tool output').first.inner_text(),'reset failed')
                page.locator('#filter').select_option('Industry')
                check(page.locator('.tool:visible').count()==3,'category filter failed')
                page.goto(base+'learn.html')
                page.locator('a[href^="availability.html"]').first.click()
                check(page.url.startswith(base+'availability.html'),'held link not isolated')
                ctx.close()
            browser.close()
        check(not errors,'browser errors: '+str(errors))
        check(not failed,'failed requests: '+str(failed))
        check(all(u.startswith(base) for u in requests),'external runtime request detected')
        print(json.dumps({'result':'PASS','pages':len(pages),'viewports':[390,1440],'assertions':assertions,'browserErrors':len(errors),'failedRequests':len(failed),'externalRuntimeRequests':len([r for r in requests if not r.startswith(base)])},indent=2))
    finally:server.shutdown()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',required=True,type=Path)
    run(parser.parse_args().output)
