"""V8.11 actual browser and bilingual/visual checks. Never targets live Pages."""
import argparse
import os
import functools
import http.server
import importlib.util
import json
import re
import tempfile
import threading
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

from playwright.sync_api import sync_playwright

def run(output,screenshots):
    screenshots=Path(screenshots);screenshots.mkdir(parents=True,exist_ok=True)
    output=Path(output).resolve()
    all_pages=sorted(output.glob('*.html'))
    pages=[p for p in all_pages if 'candidate.js' in p.read_text()]
    held=[p for p in all_pages if p not in pages]
    assert len(pages)==14 and len(held)==45
    assert len(list(output.iterdir()))==74
    assert not any(p.suffix not in ('.html','.css','.js','.ttf','.txt') for p in output.iterdir())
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
            if not href:continue
            if href.startswith('#'):
                check(page.locator('[id='+json.dumps(href[1:])+']').count()==1,'missing current fragment: '+href)
                continue
            p=urlsplit(href)
            if p.scheme:
                check(p.scheme=='https','external link not HTTPS: '+href)
            else:
                check(not p.path.startswith('/') and (output/p.path).is_file(),'missing local link: '+href)
                if p.fragment:
                    check(re.search(r'\bid=[\"\']'+re.escape(p.fragment)+r'[\"\']',(output/p.path).read_text()) is not None,'missing target fragment: '+href)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(args=['--no-sandbox'], **({'executable_path':os.environ['GCO_CHROMIUM']} if os.environ.get('GCO_CHROMIUM') else {}))
            for w in (360,768,1440):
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
                    check(page.locator('meta[name=robots]').get_attribute('content')=='index,follow','public education indexing policy missing')
                    check(page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),f'{path.name}: horizontal overflow {w}')
                    check(page.evaluate('localStorage.length===0 && sessionStorage.length===0'), 'unexpected browser storage')
                    check(not ctx.cookies(),'unexpected cookies')
                    check(page.locator('.gco-site-nav').count()==1,'shared navigation missing')
                    check(page.locator('.gco-site-links a').count()==13,'shared module links missing')
                    check(page.locator('.gco-site-brand').get_attribute('href').startswith('index.html'),'GCO brand home missing')
                    check(page.locator('.gco-skip').count()==1,'skip link missing')
                    check(page.locator('.gco-site-links a[aria-current="page"]').count() == (1 if path.name in ('index.html','learn.html','calculators.html','project-roadmap.html','documentation-toolkit.html','data-rights.html','about.html','research.html','source-clearance.html','administrative-integration.html','availability.html','visual-intelligence.html','thematic-intelligence.html') else 0),'active navigation missing')
                    loaded=page.evaluate("async()=>{await document.fonts.ready;let a=await document.fonts.load('400 16px GCOGujarati','ગુજરાતી');let b=await document.fonts.load('700 16px GCOGujarati','ગુજરાતી');return a.length>0&&b.length>0&&a.every(x=>x.status==='loaded')&&b.every(x=>x.status==='loaded')}")
                    check(loaded,'Gujarati font did not load')
                    if w in (360,1440):page.screenshot(path=str(screenshots/f'{w}-{path.stem}-en.png'),full_page=path.name=='index.html',animations='disabled')
                    validate_links(page)
                for path in held:
                    page.goto(base+path.name,wait_until='load')
                    check(page.locator('h1').inner_text().startswith('Module under review'),'held route not marked')
                    check(page.locator('script').count()==0,'held route has scripts')
                    for dest in ('index.html','learn.html','research.html','source-clearance.html'):
                        check(page.locator('a[href='+json.dumps(dest)+']').count()>0,'held route missing GCO link: '+dest)
                    if path.stem.startswith('chapter-'):
                        for dest in ('research.html#'+path.stem,'research.html?lang=gu#'+path.stem):
                            check(page.locator('a[href='+json.dumps(dest)+']').count()==1,'chapter handoff missing: '+dest)
                    check(page.locator('meta[name=robots]').get_attribute('content')=='noindex,nofollow','held route must not be indexed')
                    check(page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),'held route overflow')
                    validate_links(page)
                page.goto(base+'visual-intelligence.html')
                check(page.locator('#district-rows tr:visible').count()==34,'district rows missing')
                check(page.locator('#district-map [data-point]').count()==34,'district map points missing')
                check('19,205' in page.locator('#district-status').inner_text(),'state total mismatch')
                page.locator('#district-search').fill('Sabarkantha')
                check(page.locator('#district-rows tr:visible').count()==1,'district alias search')
                check('723' in page.locator('#district-status').inner_text(),'Sabarkantha count')
                page.locator('#district-map [data-point]').click()
                check('723' in page.locator('#district-detail').inner_text(),'map drilldown')
                page.locator('#district-reset').click()
                page.locator('#district-search').fill('સાબરકાંઠા')
                check(page.locator('#district-rows tr:visible').count()==1,'Gujarati search')
                page.locator('#district-reset').click()
                page.locator('#district-select').select_option('Vav-Tharad')
                check('418' in page.locator('#district-detail').inner_text(),'Vav-Tharad selected')
                page.locator('#district-reset').click()
                page.locator('#district-sort').select_option('desc')
                check(page.locator('#district-rows tr').first.get_attribute('data-district')=='Kachchh','district sort')
                page.locator('#visual-theme').select_option('forest')
                check(page.locator('#forest').is_visible() and not page.locator('#districts').is_visible(),'theme filter')
                page.locator('#visual-theme').select_option('all')
                check(page.locator('#districts').is_visible() and page.locator('#wetland').is_visible(),'reset theme')
                check(page.locator('#official-maps a[href^="https://stategisportal.nic.in"]').count()==1,'official GIS link missing')
                check(page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),'dashboard overflow')
                validate_links(page)
                if w in (360,1440):page.screenshot(path=str(screenshots/f'{w}-visual-dashboard.png'),full_page=True,animations='disabled')
                page.goto(base+'thematic-intelligence.html')
                check(page.locator('[data-sector]:visible').count()==6,'thematic panel coverage')
                check(page.locator('#csr-rows tr:visible').count()==34 and page.locator('#csr-map [data-csr-point]').count()==34,'CSR district coverage')
                check('28 with values' in page.locator('#csr-status').inner_text(),'reported CSR count')
                check('2,603.87' in page.locator('#csr-status').inner_text(),'historical district subtotal')
                page.locator('#csr-search').fill('Sabarkantha')
                check(page.locator('#csr-rows tr:visible').count()==1 and '13.37' in page.locator('#csr-status').inner_text(),'CSR English alias search')
                page.locator('#csr-map [data-csr-point]').click()
                check('13.37' in page.locator('#csr-detail').inner_text(),'CSR point drilldown')
                page.locator('#csr-reset').click()
                page.locator('#csr-search').fill('સાબરકાંઠા')
                check(page.locator('#csr-rows tr:visible').count()==1,'CSR Gujarati search')
                page.locator('#csr-reset').click()
                page.locator('#csr-district').select_option('Vav-Tharad')
                check('Not separately reported' in page.locator('#csr-detail').inner_text() and 'No reported amount' in page.locator('#csr-status').inner_text(),'historical Vav-Tharad missing handling')
                page.locator('#csr-reset').click()
                page.locator('#csr-district').select_option('Arvalli')
                check('not zero' in page.locator('#csr-detail').inner_text(),'CSR dash must not equal zero')
                page.locator('#csr-reset').click()
                page.locator('#csr-sort').select_option('desc')
                check(page.locator('#csr-rows tr').first.get_attribute('data-csr-district')=='Ahmedabad','CSR rank sorting')
                page.locator('#csr-vintage').select_option('recent')
                check(page.locator('[data-csr-vintage="recent"] .thematic-year').count()==5 and not page.locator('[data-csr-vintage="historic"]').is_visible(),'CSR vintage filter')
                page.locator('#csr-vintage').select_option('historic')
                check(page.locator('[data-csr-vintage="historic"] .thematic-year').count()==10 and not page.locator('[data-csr-vintage="recent"]').is_visible(),'historical ten-year filter')
                page.locator('#csr-vintage').select_option('both')
                page.locator('#sector-filter').select_option('energy')
                check(page.locator('[data-sector]:visible').count()==1 and page.locator('#energy').is_visible(),'sector filter')
                page.locator('#energy-view').select_option('mix')
                check(page.locator('[data-energy]:visible').count()==1,'energy subfilter')
                page.locator('#energy-view').select_option('all')
                page.locator('#thematic-reset').click()
                page.locator('#agri-view').select_option('net')
                check(page.locator('[data-agri]:visible').count()==1,'agricultural indicator filter')
                page.locator('#agri-view').select_option('all')
                page.locator('#coast-region').select_option('navsari')
                check(page.locator('[data-coast]:visible').count()==1 and '60.3%' in page.locator('[data-coast="navsari"]').inner_text(),'coastal study filter')
                page.locator('#coast-region').select_option('all')
                page.locator('#carbon-type').select_option('mangrove')
                check(page.locator('[data-carbon]:visible').count()==1 and 'BM FR05.001' in page.locator('[data-carbon="mangrove"]').inner_text(),'carbon method activity filter')
                page.locator('#carbon-type').select_option('all')
                check(page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),'thematic dashboard overflow')
                check(not ctx.cookies() and page.evaluate('localStorage.length===0 && sessionStorage.length===0'),'unexpected thematic storage')
                validate_links(page)
                if w in (360,1440):page.screenshot(path=str(screenshots/f'{w}-thematic-dashboard.png'),full_page=True,animations='disabled')
                page.goto(base+'availability.html')
                check(page.locator('.gco-access-grid a').count()==9,'access directory count')
                check(page.locator('.gco-site-nav a[data-file="availability.html"].gco-held-link').count()==0,'available navigation mislabeled')
                page.locator('.gco-language-choice button[data-lang="gu"]').click()
                check(page.locator('.gco-access-grid a').first.get_attribute('href')=='learn.html?lang=gu','availability Gujarati handoff failed')
                check(page.locator('text=Not available. No sign-up').count()==1,'paid hold missing')
                page.goto(base+'index.html')
                page.locator('.gco-language-choice button[data-lang="gu"]').click()
                check(page.locator('.gco-site-links a[data-file="learn.html"]').get_attribute('href')=='learn.html?lang=gu','navigation language preference lost')
                page.locator('.gco-site-links a[data-file="learn.html"]').click()
                page.wait_for_url('**/learn.html?lang=gu')
                page.wait_for_function("document.documentElement.lang==='gu'")
                check(page.locator('html').get_attribute('lang')=='gu','Gujarati navigation handoff failed')
                page.locator('#lang').click()
                check(page.locator('html').get_attribute('lang')=='en','English navigation toggle failed')
                check(page.locator('#steps button').count()==12,'academy count')
                check(page.locator('#research').get_attribute('href')=='research.html','Academy research link misdirected')
                for i in range(12):
                    page.locator('#steps button').nth(i).click()
                    check(page.locator('#lessonTitle').inner_text().strip(),'lesson missing')
                    check(page.locator('#internal a').count()>0,'lesson GCO link missing')
                    check(page.locator('#internal a[href^="availability.html"]').count()==0,'generic availability misdirection')
                    check(page.locator('#options button').count()>=2,'quiz missing')
                    page.locator('#options button').first.click()
                    check(page.locator('#feedback').inner_text().strip(),'quiz feedback missing')
                    validate_links(page)
                page.locator('#lang').click()
                check(page.locator('html').get_attribute('lang')=='gu','academy Gujarati toggle')
                check(re.search('[\u0a80-\u0aff]',page.locator('#lessonTitle').inner_text()),'Gujarati lesson title')
                for i in range(12):
                    page.locator('#steps button').nth(i).click()
                    for selector in ('#lessonTitle','#lessonIntro','#lessonDetail','#example','#question'):
                        check(re.search('[\u0a80-\u0aff]',page.locator(selector).inner_text()),f'Gujarati lesson {i+1} missing {selector}')
                    page.locator('#options button').first.click()
                    check(re.search('[\u0a80-\u0aff]',page.locator('#feedback').inner_text()),'Gujarati feedback missing')
                if w in (360,1440):
                    page.locator('#steps button').first.click()
                    page.screenshot(path=str(screenshots/f'{w}-learn-gu.png'),animations='disabled')
                check(page.locator('.gco-site-links a[data-file="project-roadmap.html"]').get_attribute('href')=='project-roadmap.html?lang=gu','module language handoff lost')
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
                for value in page.locator('#path option').evaluate_all('(els)=>els.map(e=>e.value)'):
                    page.locator('#path').select_option(value)
                    for i in range(9):
                        page.locator('#steps button').nth(i).click()
                        check(re.search('[\u0a80-\u0aff]',page.locator('#stageTitle').inner_text()),'Gujarati stage missing')
                        check(page.locator('#checks input').count()>0,'activity-stage checklist missing')
                if w in (360,1440):
                    page.locator('#steps button').first.click()
                    page.screenshot(path=str(screenshots/f'{w}-project-roadmap-gu.png'),animations='disabled')
                page.locator('#toolkit').click()
                page.wait_for_load_state('networkidle')
                check(page.url.startswith(base+'documentation-toolkit.html'),'roadmap toolkit handoff')
                check(page.locator('#docList button').count()==8,'worksheet count')
                check('51' in page.locator('#docCount').inner_text(),'prompt count')
                check(page.locator('html').get_attribute('lang')=='gu','roadmap toolkit Gujarati handoff')
                for i in range(8):
                    page.locator('#docList button').nth(i).click()
                    check(re.search('[\u0a80-\u0aff]',page.locator('#preview').inner_text()),'Gujarati worksheet preview blank')
                if w in (360,1440):
                    page.locator('#docList button').first.click()
                    page.screenshot(path=str(screenshots/f'{w}-documentation-toolkit-gu.png'),animations='disabled')
                page.locator('#exportScope').select_option('all')
                page.locator('#exportLang').select_option('gu')
                check(page.locator('#download').count()==0,'non-PDF download exposed')
                check(page.locator('#print').count()==1,'PDF print missing')
                page.evaluate("window.print=()=>{window.__printTriggered=true}")
                page.locator('#print').click()
                check(page.evaluate('window.__printTriggered===true'),'PDF print action missing')
                page.emulate_media(media='print')
                check(page.locator('.gco-print-mark').is_visible(),'print watermark missing')
                check(not page.locator('.gco-print-top').is_visible() and not page.locator('.gco-print-bottom').is_visible(),'fixed print metadata overlaps')
                check(page.locator('#printReport .print-citation').count()==8,'in-flow citations missing')
                check(page.locator('#printReport .print-doc').count()==8,'PDF worksheet pack incomplete')
                pdf=page.pdf(path=str(screenshots/f'{w}-worksheet-pack.pdf'),format='A4',print_background=True)
                check(pdf.startswith(b'%PDF') and len(pdf)>10000,'PDF generation failed')
                from pypdf import PdfReader
                reader=PdfReader(str(screenshots/f'{w}-worksheet-pack.pdf'))
                check(len(reader.pages)>=8,'PDF pages missing')
                extracted=' '.join(pg.extract_text() or '' for pg in reader.pages)
                check('V8.13 public educational edition' in extracted,'PDF citation version absent')
                for pg in reader.pages:
                    check('GCO' in (pg.extract_text() or ''),'PDF page missing brand mark')
                page.emulate_media(media='screen')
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
                page.locator('#steps button').nth(4).click()
                page.locator('#internal a[href^="district-atlas.html"]').click()
                check(page.url.startswith(base+'district-atlas.html'),'held atlas link not isolated')
                page.wait_for_load_state('networkidle')
                # Regression of the three newly restored original modules.
                page.goto(base+'research.html?lang=gu')
                page.wait_for_load_state('networkidle')
                page.wait_for_function("document.documentElement.lang==='gu'")
                check(page.locator('[data-chapter]:visible').count()==20,'brief count')
                for i in range(1,21):
                    anchor=f'chapter-{i:02}'
                    card=page.locator('#'+anchor)
                    check(card.count()==1,'chapter anchor missing '+anchor)
                    links=card.locator('.gco-brief-links ul a')
                    check(links.count()>=2,'chapter internal links missing '+anchor)
                    check(all(parse_qs(urlsplit(href).query).get('lang')==['gu'] for href in links.evaluate_all('(els)=>els.map(e=>e.getAttribute("href"))')),'chapter Gujarati handoff missing '+anchor)
                check(page.locator('#chapter-index a').count()==20,'chapter index incomplete')
                page.locator('#chapter-index summary').click()
                page.locator('#chapter-index a[href="#chapter-11"]').click()
                check(page.url.endswith('#chapter-11'),'chapter index navigation failed')
                check(page.locator('#chapter-11').is_visible(),'chapter target hidden')
                validate_links(page)
                check(re.search('[\u0a80-\u0aff]',page.locator('[data-chapter] h2').first.inner_text()),'Gujarati chapter title missing')
                if w in (360,1440):page.screenshot(path=str(screenshots/f'{w}-research-gu.png'),animations='disabled')
                page.locator('#lang').click()
                check(page.locator('html').get_attribute('lang')=='en','research toggle')
                page.locator('#v86-search').fill('Gujarat district carbon atlas')
                check(page.locator('[data-chapter]:visible').count()==1,'research filter')
                page.locator('#v86-search').fill('no match xyz')
                check(page.locator('[data-chapter]:visible').count()==0,'research empty state')
                page.locator('#chapter-index a[href="#chapter-11"]').click()
                check(page.locator('#chapter-11').is_visible(),'filtered chapter index failed')
                # Click the actual legacy link and ensure language and fragment are honored.
                for i in range(1,21):
                    anchor=f'chapter-{i:02}'
                    page.goto(base+anchor+'.html')
                    dest='research.html?lang=gu#'+anchor if w==360 else 'research.html#'+anchor
                    page.locator('a[href='+json.dumps(dest)+']').click()
                    page.wait_for_url(base+dest)
                    page.wait_for_function("document.documentElement.lang==="+json.dumps('gu' if w==360 else 'en'))
                    check(page.locator('#'+anchor).is_visible(),'legacy chapter destination missing '+anchor)
                    check(page.locator('html').get_attribute('lang')==('gu' if w==360 else 'en'),'legacy chapter language mismatch '+anchor)
                
                page.goto(base+'source-clearance.html?lang=gu')
                page.wait_for_load_state('networkidle')
                page.wait_for_function("document.documentElement.lang==='gu'")
                check(page.locator('[data-item]:visible').count()==21,'source count')
                check(re.search('[\u0a80-\u0aff]',page.locator('[data-item] h2').first.inner_text()),'Gujarati source title missing')
                if w in (360,1440):page.screenshot(path=str(screenshots/f'{w}-sources-gu.png'),animations='disabled')
                page.locator('#v86-status').select_option('candidate')
                check(page.locator('[data-item]:visible').count()==9,'candidate filter')
                page.locator('#v86-status').select_option('reference')
                check(page.locator('[data-item]:visible').count()==12,'reference filter')
                page.locator('#v86-status').select_option('all')
                page.locator('#v86-search').fill('Berkeley')
                check(page.locator('[data-item]:visible').count()==1,'source search')
                page.goto(base+'administrative-integration.html?lang=gu')
                page.wait_for_load_state('networkidle')
                page.wait_for_function("document.documentElement.lang==='gu'")
                check(page.locator('[data-gp]:visible').count()==4,'synthetic village count')
                if w in (360,1440):page.screenshot(path=str(screenshots/f'{w}-administrative-gu.png'),animations='disabled')
                for f,n in [('1',2),('2',2),('3',0),('none',1),('all',4)]:
                    page.locator('#gp-filter').select_option(f)
                    check(page.locator('[data-gp]:visible').count()==n,'synthetic GP filter '+f)
                check(page.evaluate('localStorage.length===0 && sessionStorage.length===0'),'new modules storage')
                check(not ctx.cookies(),'new modules cookies')
                validate_links(page)
                page.wait_for_load_state('networkidle')
                ctx.close()
            browser.close()
        check(not errors,'browser errors: '+str(errors))
        check(not failed,'failed requests: '+str(failed))
        check(all(u.startswith(base) for u in requests),'external runtime request detected')
        print(json.dumps({'result':'PASS','pages':len(all_pages),'heldRoutes':len(held),'viewports':[360,768,1440],'assertions':assertions,'browserErrors':len(errors),'failedRequests':len(failed),'externalRuntimeRequests':len([r for r in requests if not r.startswith(base)])},indent=2))
    finally:server.shutdown()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--screenshots',required=True,type=Path)
    a=parser.parse_args();run(a.output,a.screenshots)
