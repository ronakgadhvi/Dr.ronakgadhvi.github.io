"""V8.6 allowlisted assets, licence evidence, deterministic derivation and script checks."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import argparse, hashlib, re, subprocess, json

FONT_HASHES={'NotoSansGujarati-Regular.ttf':'4468a3a24516831874fb4a867b760a22257944584e478d32a97e3c4d4bfc6400','NotoSansGujarati-Bold.ttf':'db2b642c28b021da8cb0f3463bf41376549c850aa718ca863ec3ff5d5df0f2f7','OFL.txt':'0a779413f9d3807a46f67b369b8d0530e3bffeab13c4f11d8cff852253a114a6'}
PAGES={'index.html','learn.html','calculators.html','project-roadmap.html','documentation-toolkit.html','about.html','data-rights.html','download-rights.html','availability.html','research.html','source-clearance.html','administrative-integration.html','visual-intelligence.html','thematic-intelligence.html','spatial-explorer.html','open-geoatlas.html','coastal-geoatlas.html'}
EXPECTED=PAGES|{'candidate.css','candidate.js','gco.css','gco-attribution.css','gco-attribution.js','carbon-academy-data.js','project-roadmap-data.js','documentation-toolkit-data.js','v86.css','v86.js','visual-intelligence.js','thematic-intelligence.js','local-map-core.js','local-atlas.js','local-atlas-loader.js','local-atlas.css','classic-atlas.css','classic-atlas.js','classic-loader.js'}|set(FONT_HASHES)
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.refs=[];self.ids=[];self.js=[];self.capture=False;self.parts=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a:self.ids.append(a["id"])
        for k in ('href','src','action','data'):
            if k in a:self.refs.append((tag,a[k]))
        if tag=='script' and 'src' not in a:self.capture=True;self.parts=[]
    def handle_data(self,data):
        if self.capture:self.parts.append(data)
    def handle_endtag(self,tag):
        if tag=='script' and self.capture:self.capture=False;self.js.append(''.join(self.parts))
def run(output):
    out=Path(output).resolve();manifest=json.loads((Path(__file__).resolve().parent.parent/'review/gco-v810-allowlist.json').read_text())
    expected=manifest['files'];assert {p.name for p in out.iterdir()}==set(expected)
    assert len(expected)==81 and len(manifest['educationalPages'])==17 and len(manifest['heldRoutes'])==42
    assert manifest['publicationApproved'] and not manifest['professionalAccessEnabled'] and not manifest['privateDataIncluded']
    for name,digest in expected.items(): assert hashlib.sha256((out/name).read_bytes()).hexdigest()==digest,name
    refs=0;checks=0
    for name in sorted(expected):
        p=out/name
        if name in FONT_HASHES:
            assert hashlib.sha256(p.read_bytes()).hexdigest()==FONT_HASHES[name];continue
        s=p.read_text()
        if p.suffix=='.html':
            assert "connect-src 'none'" in s and 'no-referrer' in s
            assert ('content="index,follow"' if name in manifest['educationalPages'] else 'content="noindex,nofollow"') in s
            if name in manifest['educationalPages']:assert "form-action 'none'" in s and '<script defer src="candidate.js"></script>' in s
            else:assert 'Module under review' in s and '<script' not in s and 'index.html' in s
            h=Parser();h.feed(s)
            for tag,url in h.refs:
                if url.startswith('#'):
                    assert url[1:] in h.ids,(name,url,"missing local fragment")
                    refs+=1;continue
                r=urlsplit(url)
                if r.scheme:assert tag=='a' and r.scheme=='https',(name,tag,url)
                else:
                    assert not r.path.startswith('/') and (out/r.path).is_file(),(name,tag,url)
                    if r.fragment:
                        target=Parser();target.feed((out/r.path).read_text())
                        assert r.fragment in target.ids,(name,url,"missing destination fragment")
                refs+=1
            for script in h.js:subprocess.run(['node','--check','-'],input=script,text=True,check=True,capture_output=True);checks+=1
        elif p.suffix=='.js':
            subprocess.run(['node','--check',str(p)],check=True,capture_output=True);checks+=1
        elif p.suffix=='.css':
            for url in re.findall(r'url\(["\']?([^)"\']+)',s):
                assert url in FONT_HASHES,(name,url)
    assert set(expected)==EXPECTED|set(manifest['heldRoutes'])
    assert not any(p.name.startswith('gco-private-') or p.suffix.lower() in {'.zip','.geojson','.shp','.rar','.json'} for p in out.iterdir())
    local=(out/'spatial-explorer.html').read_text()
    assert 'id="atlas-file" type="file"' in local and "script-src 'self';" in local
    assert 'local-atlas-loader.js' in local and 'local-map-core.js' in local
    loader=(out/'local-atlas-loader.js').read_text()
    assert 'crypto.subtle.digest' in loader and 'JSON.parse' in loader and 'DecompressionStream' in loader
    assert not re.search(r'\beval\s*\(|new Function\s*\(',loader)
    assert 'id="local-atlas" hidden' in local and 'id="local-session" hidden' in local
    for i in range(1,21):
        anchor=f"chapter-{i:02}"
        research=(out/'research.html').read_text()
        assert f'id="{anchor}"' in research and f'href="#{anchor}"' in research, anchor
        legacy=(out/f'{anchor}.html').read_text()
        for href in (f'research.html#{anchor}',f'research.html?lang=gu#{anchor}'):
            assert f'href="{href}"' in legacy,(anchor,href)
    assert (out/'research.html').read_text().count('class="gco-brief-links"')==20
    assert all('href="index.html"' in (out/n).read_text() for n in manifest['heldRoutes'])
    thematic=(out/'thematic-intelligence.html').read_text()
    assert thematic.count('data-csr-district=')==34
    values=re.findall(r'data-csr="([0-9.]+)"',thematic)
    assert len(values)==28 and abs(sum(map(float,values))+103.67-2707.54)<0.01
    assert thematic.count('data-record-status="missing"')==5 and thematic.count('data-record-status="new"')==1
    assert all(v in thematic for v in ['74.086','4,549.10','56,723.11','9.704','14.926','1,164.06','2,340.62','−36.39','2024-25 (p)'])
    assert all(f'id="{v}"' in thematic for v in ['population','csr','energy','agriculture','coastal','carbon','evidence-scope'])
    assert 'SIL'  in (out/'OFL.txt').read_text()
    assert 'Resource URL:' in (out/'gco-attribution.js').read_text()
    assert 'સમૂહ ગ્રામ પંચાયત' in (out/'index.html').read_text()
    assert 'id="download"' not in (out/'documentation-toolkit.html').read_text()
    assert 'id="print"' in (out/'documentation-toolkit.html').read_text()
    assert 'Contact channel pending' in (out/'about.html').read_text()
    assert 'તમારી જમીન' in (out/'index.html').read_text()
    assert (out/'research.html').read_text().count('data-chapter=')==20
    assert (out/'source-clearance.html').read_text().count('data-status=')==21
    assert (out/'administrative-integration.html').read_text().count('data-gp=')==4
    assert 'fictional' in (out/'administrative-integration.html').read_text().lower()
    assert not any(re.search(r'\b(?:fetch|XMLHttpRequest|sendBeacon|localStorage|sessionStorage|indexedDB|WebSocket)\s*[.(\[]',p.read_text()) for p in out.iterdir() if p.suffix in ('.html','.js'))
    from xml.etree import ElementTree as ET
    ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
    urls={e.text for e in ET.parse(out.parent/'sitemap.xml').findall('s:url/s:loc',ns)}
    base='https://ronakgadhvi.github.io/Dr.ronakgadhvi.github.io/'
    assert urls=={base}|{base+'carbon-observatory/'+n for n in manifest['educationalPages']}
    assert all(x in (out.parent/'_config.yml').read_text() for x in ['- scripts','- tests','- review'])
    for p in out.glob('*.html'):
        assert not re.search(r'<(?:iframe|object|embed|form)\b',p.read_text(),re.I),p.name
    print(json.dumps({'status':'PASS','files':len(expected),'htmlReferences':refs,'javascriptChecks':checks,'fontHashesVerified':3,'rawDataAssets':0,'hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);run(p.parse_args().output)
