"""V8.6 build: original bilingual study briefs and source discovery only.
Never import raw records, publish Pages, or change legacy public refs.
"""
from pathlib import Path
import argparse, json, re, html
from gco_build_v85_candidate import build as v85, EXPECTED as BASE, FONT_DIR

ROOT=Path(__file__).resolve().parents[1]
REG=ROOT/'release/gco-v86-source-register.json'
BRIEFS=ROOT/'release/gco-v86-research-briefs.json'
NEW={'research.html','source-clearance.html','administrative-integration.html','v86.css','v86.js'}
EXPECTED=BASE|NEW
def e(x):return html.escape(str(x),quote=True)
def bi(a,b,tag='span'):
    return f'<{tag} data-copy="en" lang="en">{e(a)}</{tag}><{tag} data-copy="gu" lang="gu">{e(b)}</{tag}>'
def page(title,desc,body):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'; font-src 'self'; form-action 'none'; object-src 'none'; base-uri 'none'; frame-src 'none'; worker-src 'none'"><title>{e(title[0])} | GCO V8.6 preview</title><link rel="stylesheet" href="candidate.css"><link rel="stylesheet" href="v86.css"><link rel="stylesheet" href="gco-attribution.css"><script defer src="candidate.js"></script><script defer src="v86.js"></script><script defer src="gco-attribution.js"></script></head><body><header class="v86-hero"><div><button type="button" id="lang" class="v86-switch" aria-label="Change language / ભાષા બદલો">ગુજરાતી</button><h1>{bi(*title)}</h1><p>{bi(*desc)}</p></div></header><main class="v86-main">{body}</main><footer>Gujarat Carbon Observatory · V8.6 · {bi("Study preview, not deployed or approved","અભ્યાસ પૂર્વદર્શન; પ્રકાશિત કે મંજૂર નથી")}</footer></body></html>'''
def links(ids,sources):
    return '<ul class="v86-refs">'+''.join(f'<li><a href="{e(sources[i]["url"])}" rel="noopener noreferrer" target="_blank">{bi(*sources[i]["title"])} · {e(sources[i]["edition"])}</a></li>' for i in ids)+'</ul>'
def filterbox(en,gu):
    return f'<label class="v86-label" for="v86-search">{bi(en,gu)}</label><input type="search" id="v86-search" autocomplete="off" spellcheck="false"><p id="v86-count" aria-live="polite"></p>'
def research(chapters,sources):
    s='<p class="v86-notice">'+bi('Original study briefs for each of the 20 research themes. These do not replace the complete historical research manuscripts; full chapters and datasets remain under review.','20 સંશોધન વિષય માટે મૂળ અભ્યાસ સાર. આ સંપૂર્ણ ઐતિહાસિક હસ્તપ્રતોનું સ્થાન લેતા નથી; સંપૂર્ણ પ્રકરણો અને ડેટાની તપાસ ચાલુ છે.')+'</p>'+filterbox('Search the chapter briefs','પ્રકરણ સાર શોધો')+'<section class="v86-grid" id="v86-items">'
    for c in chapters:
        s+=f'<article class="v86-card" data-item data-chapter="{c["chapter"]}"><h2>{c["chapter"]:02d} · {bi(*c["title"])}</h2><p>{bi(*c["brief"])}</p><aside><strong>{bi("Evidence check","પુરાવાની તપાસ")}</strong><p>{bi(*c["check"])}</p></aside><h3>{bi("Read at source","મૂળ સ્ત્રોત વાંચો")}</h3>{links(c["references"],sources)}</article>'
    return page(("Research library","સંશોધન પુસ્તકાલય"),("Twenty original bilingual study briefs; find the source and the evidence needed for deeper research.","વીસ મૂળ દ્વિભાષી અભ્યાસ સાર; વધુ સંશોધન માટે સ્ત્રોત અને જરૂરી પુરાવા શોધો."),s+'</section>')
def source_page(reg):
    statuses={'candidate':('Replacement lead — not imported','બદલીનો સંભવિત સ્ત્રોત — આયાત નથી'),'reference':('Reference only','માત્ર સંદર્ભ')}
    s='<p class="v86-notice">'+bi('Source-level evidence checked 1 January 2027. No downloaded data or geometry in these cards; no asset cleared for publication or paid access.','1 જાન્યુઆરી 2027ના રોજ સ્ત્રોત સ્તરનો પુરાવો તપાસ્યો. આ કાર્ડમાં ડાઉનલોડ કરેલો ડેટા કે ભૂમિતિ નથી; પ્રકાશન અથવા ચૂકવણીયુક્ત ઉપયોગ માટે કોઈ સામગ્રી મંજૂર નથી.')+'</p>'
    s+=filterbox('Find a source by subject or publisher','વિષય કે પ્રકાશક પ્રમાણે સ્ત્રોત શોધો')+'<label for="v86-status">'+bi('Source type','સ્ત્રોત પ્રકાર')+'</label><select id="v86-status"><option value="all">All / બધા</option><option value="candidate">Replacement leads / સંભવિત બદલી</option><option value="reference">References / સંદર્ભો</option></select><section class="v86-grid" id="v86-items">'
    for row in reg['sources']:
        s+=f'<article class="v86-card" data-item data-status="{e(row["status"])}"><span class="v86-state">{bi(*statuses[row["status"]])}</span><h2>{bi(*row["title"])}</h2><p class="v86-meta">{e(row["publisher"])} · {e(row["edition"])}</p><p>{bi(*row["use"])}</p><p><strong>{bi("Licence evidence","લાઇસન્સ પુરાવો")}:</strong> {bi(row["licence"],row["licenceGu"])}</p><aside><strong>{bi("Before importing","આયાત પહેલાં")}</strong><p>{bi(row["gate"],row["gateGu"])}</p></aside><a href="{e(row["url"])}" rel="noopener noreferrer" target="_blank">{bi("Original publisher / catalogue","મૂળ પ્રકાશક / કેટલોગ")} ↗</a></article>'
    return page(("Source and evidence navigator","સ્ત્રોત અને પુરાવા માર્ગદર્શિકા"),("Find official data and scientific references, and see what still needs checking.","અધિકૃત ડેટા અને વૈજ્ઞાનિક સંદર્ભ શોધો તથા બાકી તપાસ જુઓ."),s+'</section>')
def admin():
    s='''<section class="v86-notice">'''+bi('Illustrative relationship exercise only. All labels A–D and 1–3 are fictional; no Gujarat record, geometry or legal group status is represented.','માત્ર ઉદાહરણરૂપ સંબંધ અભ્યાસ. A–D તથા 1–3 બધા કાલ્પનિક છે; ગુજરાતનો રેકોર્ડ, ભૂમિતિ કે કાનૂની સમૂહ દરજ્જો દર્શાવાતો નથી.')+'''</section><section class="v86-card v86-admin">
<h2>'''+bi('Village and Panchayat are different units','ગામ અને પંચાયત જુદા એકમ છે')+'''</h2><p>'''+bi('In a relationship table, preserve each distinct village–Panchayat pair. A village with several links is still one village. A Panchayat linked to several villages is a grouping candidate, not a formally notified Group Gram Panchayat.','સંબંધ કોષ્ટકમાં દરેક અલગ ગામ–પંચાયત જોડ સાચવો. એકથી વધુ જોડાણ ધરાવતું ગામ એક જ ગામ છે. અનેક ગામ સાથે જોડાયેલી પંચાયત સમૂહની સંભવિત નોંધ છે, અધિકૃત રીતે જાહેર સમૂહ ગ્રામ પંચાયત નહીં.')+'''</p><div class="v86-metrics"><div><strong>4</strong>'''+bi('Fictional villages','કાલ્પનિક ગામ')+'''</div><div><strong>3</strong>'''+bi('Fictional Panchayats','કાલ્પનિક પંચાયત')+'''</div><div><strong>4</strong>'''+bi('Distinct links','અલગ જોડાણ')+'''</div><div><strong>1</strong>'''+bi('Village with multiple links','એકથી વધુ જોડાણવાળું ગામ')+'''</div></div><label for="gp-filter">'''+bi('Filter Panchayat','પંચાયત ફિલ્ટર')+'''</label><select id="gp-filter"><option value="all">All / બધા</option><option value="1">GP 1</option><option value="2">GP 2</option><option value="3">GP 3</option><option value="none">No link / જોડાણ નથી</option></select><p id="gp-count" aria-live="polite"></p><div class="v86-table"><table><thead><tr><th>'''+bi('Village','ગામ')+'''</th><th>'''+bi('Recorded links','નોંધાયેલ જોડાણ')+'''</th></tr></thead><tbody><tr data-gp="1"><td>A</td><td>GP 1</td></tr><tr data-gp="1 2"><td>B</td><td>GP 1 · GP 2</td></tr><tr data-gp="2"><td>C</td><td>GP 2</td></tr><tr data-gp="none"><td>D</td><td>'''+bi('Unknown / no recorded link','અજ્ઞાત / જોડાણ નોંધાયેલ નથી')+'''</td></tr></tbody></table></div><p>'''+bi('GP 3 has no linked village in this example. GP 1 and GP 2 each link to two villages; the unique villages with links are A, B and C, not four.','આ ઉદાહરણમાં GP 3 સાથે કોઈ ગામ જોડાયેલું નથી. GP 1 અને GP 2 દરેક બે ગામ સાથે જોડાય છે; જોડાયેલાં અનન્ય ગામ A, B અને C છે, ચાર નથી.')+'''</p></section><section class="v86-card"><h2>'''+bi('For the actual Gujarat atlas','વાસ્તવિક ગુજરાત એટલસ માટે')+'''</h2><p>'''+bi('The archive-to-directory discrepancy, current codes, official notifications, polygon validity, boundary licence and spatial accuracy must be reconciled before public GIS is restored.','આર્કાઇવ અને ડિરેક્ટરી વચ્ચેનો તફાવત, હાલના કોડ, અધિકૃત જાહેરનામાં, પોલિગોન માન્યતા, સીમા લાઇસન્સ અને ભૂસ્થાનિક ચોકસાઈ જાહેર GIS પુનઃસ્થાપિત કરતાં પહેલાં તપાસવી જરૂરી છે.')+'''</p><a href="source-clearance.html">'''+bi('Open the source navigator','સ્ત્રોત માર્ગદર્શિકા ખોલો')+'''</a></section>'''
    return page(("Administrative intelligence","વહીવટી માહિતી"),("Learn the revenue village–Gram Panchayat relationship before using the atlas.","એટલસ વાપરતાં પહેલાં મહેસૂલી ગામ–ગ્રામ પંચાયતનો સંબંધ સમજો."),s)

CSS='''html[lang=en] [data-copy=gu],html[lang=gu] [data-copy=en],[hidden]{display:none!important}
.v86-hero{background:#17483b;color:white;padding:42px max(5%,calc((100% - 1120px)/2))}.v86-hero h1{font-size:clamp(26px,4vw,49px);margin:14px 0 8px;line-height:1.35}.v86-hero p{font-size:18px;line-height:1.65;max-width:760px}.v86-switch{background:#e8f2db;color:#184533;border:0;padding:9px 15px;border-radius:8px;font-weight:700;cursor:pointer}.v86-main{max-width:1100px;margin:auto;padding:24px 4%;font-size:16px;line-height:1.7}.v86-main a{color:#165a43;font-weight:650;overflow-wrap:anywhere}.v86-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:17px}.v86-card,.v86-notice{background:white;border:1px solid #d0ddcd;border-radius:13px;padding:23px;min-width:0;margin-bottom:12px}.v86-card h2{font-size:22px;color:#17483b;line-height:1.4;margin:8px 0}.v86-card h3{font-size:15px;margin:16px 0 3px}.v86-card p{margin:8px 0}.v86-card aside{padding:13px 15px;margin:12px 0;background:#f3f6ed;border-left:4px solid #698b55;border-radius:4px}.v86-state{display:inline-block;background:#edf1dc;color:#435727;padding:4px 9px;font-size:13px;border-radius:5px}.v86-meta{font-size:13px;color:#51685a}.v86-notice{border-left:5px solid #b17b20;background:#fff5de;color:#583d1b}.v86-main label{display:block;font-weight:650;margin:11px 0 5px}.v86-main input,.v86-main select{display:block;width:100%;max-width:600px;box-sizing:border-box;padding:10px 12px;border:1px solid #afc0af;border-radius:7px;background:white;color:#193f32;font-size:16px}.v86-refs{padding-left:21px;font-size:14px}.v86-metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px;margin:20px 0}.v86-metrics div{padding:12px;background:#edf3e8;border-radius:9px;line-height:1.4}.v86-metrics strong{display:block;font-size:32px;color:#1b5e44}.v86-metrics span{font-size:13px}.v86-table{overflow-x:auto}.v86-table table{width:100%;border-collapse:collapse}.v86-table td,.v86-table th{border-bottom:1px solid #d9e4d7;padding:10px;text-align:left}.v86-table th{background:#e9f1e7}.v86-main footer{color:#234635}
@media(max-width:720px){.v86-grid{grid-template-columns:1fr}.v86-card{padding:17px}.v86-hero{padding:24px 5%}.v86-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.v86-main{padding:18px 4%}}
@media print{.v86-switch,.v86-main input,.v86-main select{display:none}.v86-card{break-inside:avoid}.v86-grid{display:block}}
'''
JS="""'use strict';
document.addEventListener('DOMContentLoaded',()=>{
 let gu=new URLSearchParams(location.search).get('lang')==='gu';
 const button=document.querySelector('#lang'),q=document.querySelector('#v86-search'),status=document.querySelector('#v86-status'),count=document.querySelector('#v86-count'),gp=document.querySelector('#gp-filter'),gpc=document.querySelector('#gp-count');
 const items=[...document.querySelectorAll('[data-item]')];
 function redraw(){
  document.documentElement.lang=gu?'gu':'en'; if(button)button.textContent=gu?'English':'ગુજરાતી';
  if(q){let n=0;const needle=q.value.trim().toLocaleLowerCase();for(const it of items){it.hidden=!(it.textContent.toLocaleLowerCase().includes(needle)&&(!status||status.value==='all'||status.value===it.dataset.status));if(!it.hidden)n++}count.textContent=gu?n+' / '+items.length+' નોંધો':n+' of '+items.length+' entries'}
  if(gp){let n=0;for(const row of document.querySelectorAll('[data-gp]')){row.hidden=gp.value!=='all'&&!row.dataset.gp.split(' ').includes(gp.value);if(!row.hidden)n++}gpc.textContent=gu?n+' કાલ્પનિક ગામ દર્શાવ્યાં':n+' fictional village rows shown'}
 }
 if(button)button.addEventListener('click',()=>{gu=!gu;redraw()});
 if(q)q.addEventListener('input',redraw);if(status)status.addEventListener('change',redraw);if(gp)gp.addEventListener('change',redraw);
 redraw();
});"""
def build(source,manifest,fonts,output,register=REG,briefs=BRIEFS):
    output=Path(output)
    reg=json.loads(Path(register).read_text()); chapters=json.loads(Path(briefs).read_text())['chapters']
    sources={s['id']:s for s in reg['sources']}
    assert sum(x['count'] for x in reg['groups'])==330 and len(reg['groups'])==21
    assert len(reg['programmes'])==43 and len({x['name'] for x in reg['programmes']})==43
    assert not reg['releaseApproved'] and reg['rawAssetsCleared']==0
    assert all(not x['rawPublish'] and not x['professionalPublish'] and not x['bytesRetrieved'] for x in sources.values())
    assert [x['chapter'] for x in chapters]==list(range(1,21))
    assert all(set(c['references'])<=sources.keys() for c in chapters)
    v85(source,manifest,fonts,output)
    for name,content in {'research.html':research(chapters,sources),'source-clearance.html':source_page(reg),'administrative-integration.html':admin(),'v86.css':CSS,'v86.js':JS}.items():
        (output/name).write_text(content,encoding='utf-8')
    p=output/'candidate.js';x=p.read_text().replace("['documentation-toolkit.html','Worksheets','કાર્યપત્રકો'],","['documentation-toolkit.html','Worksheets','કાર્યપત્રકો'],['research.html','Research','સંશોધન'],['source-clearance.html','Sources','સ્ત્રોતો'],['administrative-integration.html','Administration','વહીવટ'],");p.write_text(x)
    p=output/'index.html';x=p.read_text();cards='<section><h2>Research and evidence / સંશોધન અને પુરાવા</h2><div class="gco-modules">'
    for f,en,gu,desc,dgu in [('research.html','Research library','સંશોધન પુસ્તકાલય','20 original chapter study briefs.','20 મૂળ પ્રકરણ અભ્યાસ સાર.'),('source-clearance.html','Source navigator','સ્ત્રોત માર્ગદર્શિકા','21 checked source pages; no imported datasets.','21 તપાસેલા સ્ત્રોત પાના; ડેટા આયાત નથી.'),('administrative-integration.html','Administrative intelligence','વહીવટી માહિતી','Fictional village–Panchayat relationship exercise.','કાલ્પનિક ગામ–પંચાયત સંબંધ અભ્યાસ.')]:
        cards+=f'<article class="gco-module"><h3>{en}<span lang="gu">{gu}</span></h3><p>{desc}</p><p lang="gu">{dgu}</p><a class="gco-module-link" data-gco-module="{f}" href="{f}">Open / ખોલો →</a></article>'
    x=x.replace('<section class="gco-hold">',cards+'</div></section><section class="gco-hold">',1);p.write_text(x)
    p=output/'data-rights.html';x=p.read_text().replace('</main>','<section><h2>Research and source discovery / સંશોધન અને સ્ત્રોત શોધ</h2><p>V8.6 adds original study briefs, a reference-only source navigator and a fictional administrative exercise. No external data rows or GIS geometry have been restored. / V8.6માં મૂળ અભ્યાસ સાર, માત્ર સંદર્ભની માર્ગદર્શિકા અને કાલ્પનિક વહીવટી અભ્યાસ છે. બાહ્ય ડેટા કે GIS ભૂમિતિ પુનઃસ્થાપિત નથી.</p><a href="source-clearance.html">Source navigator / સ્ત્રોત માર્ગદર્શિકા</a></section></main>');p.write_text(x)
    p=output/'gco-attribution.js';x=p.read_text().replace('V8.5 isolated candidate (not deployed)','V8.6 isolated research candidate (not deployed)');p.write_text(x)
    # Point legacy guide links to the new review page only, not legacy assets.
    assert {p.name for p in output.iterdir()}==EXPECTED
    print(f'V8.6: {len(EXPECTED)} files, 20 briefs, {len(sources)} sources, fictional administrative exercise; no source records or deployment')
    return output
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=ROOT/'carbon-observatory');p.add_argument('--manifest',type=Path,default=ROOT/'release/gco-v843-review-final.json');p.add_argument('--fonts',type=Path,default=FONT_DIR);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();build(a.source,a.manifest,a.fonts,a.output)
