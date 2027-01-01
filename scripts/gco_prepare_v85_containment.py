"""Generate a proposed, NON-DEPLOYING current-tree containment replacement.

Input: validated V8.5 educational candidate, pinned main sitemap and plan.
Output: only new GCO files plus filtered sitemap, never touches existing main.
Git history, branch visibility, private retention and final release are separate decisions.
"""
from pathlib import Path
from urllib.parse import urlsplit
import argparse, hashlib, json, shutil
import xml.etree.ElementTree as ET
from gco_build_v85_candidate import EXPECTED

ROOT=Path(__file__).resolve().parents[1]
NOTICE='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; font-src 'self'; connect-src 'none'; form-action 'none'; object-src 'none'; base-uri 'none'"><title>GCO module under review | Gujarat Carbon Observatory</title><link rel="stylesheet" href="gco.css"><link rel="stylesheet" href="candidate.css"></head><body><header><nav><a href="index.html">GCO home / મુખ્ય પૃષ્ઠ</a><a href="data-rights.html">Data rights / ડેટાના હકો</a></nav><h1>Module under review<span class="gu-heading" lang="gu">વિભાગની તપાસ ચાલુ છે</span></h1></header><main><section><p>This module's records, maps or supporting material are not included in the isolated educational candidate. It is held pending source-rights and evidence review. No data download or paid access is offered.</p><p lang="gu">આ વિભાગના રેકોર્ડ, નકશા અથવા સહાયક સામગ્રી અલગ શૈક્ષણિક પૂર્વદર્શનમાં સામેલ નથી. સ્ત્રોતના હકો અને પુરાવાની તપાસ બાકી હોવાથી વિભાગ સ્થગિત છે. અહીં ડેટા ડાઉનલોડ અથવા ચૂકવણીવાળો પ્રવેશ ઉપલબ્ધ નથી.</p><p><a class="cta" href="index.html">Return to available tools / ઉપલબ્ધ સાધનો પર પાછા જાઓ</a></p></section></main></body></html>'''
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def build(preview,sitemap,plan_path,output):
    preview=Path(preview).resolve();output=Path(output).resolve()
    if output.exists() and any(output.iterdir()):raise ValueError('Output must be empty')
    if '.git' in output.parts or output==preview or preview in output.parents:raise ValueError('Unsafe output')
    plan=json.loads(Path(plan_path).read_text())
    assert plan['releaseHold']['productionMergeAllowed'] is False
    assert plan['releaseHold']['historyRewriteAllowed'] is False
    assert {p.name for p in preview.iterdir()}==EXPECTED
    original=Path(sitemap).read_bytes()
    if blob(original)!=plan['preservation']['sitemapBlob']:raise ValueError('Main sitemap changed')
    site=output/'carbon-observatory';site.mkdir(parents=True)
    for filename in EXPECTED:shutil.copyfile(preview/filename,site/filename)
    for filename in plan['legacyHtmlPaths']:
        assert Path(filename).name==filename and filename.endswith('.html') and filename not in EXPECTED
        (site/filename).write_text(NOTICE,encoding='utf-8')
    ns='http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('',ns)
    root=ET.fromstring(original)
    removed=0;kept=[]
    for url in list(root):
        loc=url.find('{'+ns+'}loc')
        if loc is not None and '/carbon-observatory/' in urlsplit(loc.text).path:
            root.remove(url);removed+=1
        elif loc is not None:kept.append(loc.text)
    ET.ElementTree(root).write(output/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    assert {p.name for p in site.iterdir()}==EXPECTED|set(plan['legacyHtmlPaths'])
    assert all(not p.name.endswith(('.json','.geojson','.csv','.geojsonl','.docx','.zip','.png')) for p in site.iterdir())
    print(json.dumps({'status':'PREPARED_NOT_DEPLOYED','gcoFiles':len(list(site.iterdir())),'workingCandidateFiles':len(EXPECTED),'heldRouteNotices':len(plan['legacyHtmlPaths']),'gcoSitemapEntriesRemoved':removed,'personalSitemapEntriesPreserved':len(kept),'legacyWorkflowRemovalsProposed':len(plan['legacyWorkflowPaths'])},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--preview',type=Path,required=True);p.add_argument('--sitemap',type=Path,required=True)
    p.add_argument('--plan',type=Path,default=ROOT/'release/gco-v85-containment-plan.json')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();build(a.preview,a.sitemap,a.plan,a.output)
