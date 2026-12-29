import re
import unittest
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]/"carbon-observatory"
ASSET=re.compile(r"\.(?:csv|tsv|json|geojson|docx|xlsx|xls|pdf|zip|kml|kmz|txt|tif|tiff|shp|gpkg|png|svg|jpg|jpeg|webp)(?:[?#].*)?$", re.I)
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.scripts=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='a' and a.get('href'):self.links.append(a['href'])
        if tag=='script' and a.get('src'):self.scripts.append(a['src'])
class TestGCO(unittest.TestCase):
    def test_all_html_uses_attribution_and_holds_local_raw_file_anchors(self):
        for path in sorted(ROOT.rglob('*.html')):
            with self.subTest(path=path.name):
                p=Page(); p.feed(path.read_text(encoding='utf-8'))
                self.assertIn('gco-attribution.js',p.scripts)
                self.assertIn('gco-attribution.css',path.read_text(encoding='utf-8'))
                for link in p.links:
                    if not re.match(r'^(?:[a-z][a-z0-9+.-]*:|//|#)',link,re.I):
                        self.assertFalse(ASSET.search(urlsplit(link).path), f'Unreviewed direct file link: {link}')
    def test_only_export_helper_creates_download_blob(self):
        for p in list(ROOT.rglob('*.html'))+list(ROOT.rglob('*.js')):
            if p.name=='gco-attribution.js':continue
            with self.subTest(path=p.name):
                self.assertNotRegex(p.read_text(encoding='utf-8'),r"new\s+Blob\s*\(|URL\.createObjectURL\s*\(|\.download\s*=")
if __name__=='__main__':unittest.main()
