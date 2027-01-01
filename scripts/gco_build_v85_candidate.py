"""V8.5 visual and bilingual refinement of the V8.4 isolated candidate.

Never publishes Pages, loads external data, or processes visitor records.
The two unmodified Gujarati font files have embedded OFL 1.1 notices.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import hashlib
import re
import shutil
from gco_build_public_candidate import build as v844, FILES as V844_FILES

ROOT=Path(__file__).resolve().parents[1]
FONT_DIR=ROOT/'release/gco-v85-fonts'
FONTS={
 'NotoSansGujarati-Regular.ttf':'4468a3a24516831874fb4a867b760a22257944584e478d32a97e3c4d4bfc6400',
 'NotoSansGujarati-Bold.ttf':'db2b642c28b021da8cb0f3463bf41376549c850aa718ca863ec3ff5d5df0f2f7',
 'OFL.txt':'0a779413f9d3807a46f67b369b8d0530e3bffeab13c4f11d8cff852253a114a6',
}
EXPECTED=V844_FILES|set(FONTS)
VERSION='V8.5 isolated candidate (not deployed)'

CSS=r"""
/* GCO V8.5: local Gujarati shaping, high contrast, predictable focus and shared navigation. */
@font-face{font-family:GCOGujarati;src:url("NotoSansGujarati-Regular.ttf") format("truetype");font-style:normal;font-weight:400;font-display:swap;unicode-range:U+0A80-0AFF,U+200C-200D,U+25CC}
@font-face{font-family:GCOGujarati;src:url("NotoSansGujarati-Bold.ttf") format("truetype");font-style:normal;font-weight:700;font-display:swap;unicode-range:U+0A80-0AFF,U+200C-200D,U+25CC}
:root{color-scheme:light;--gco-ink:#183c31;--gco-forest:#123d30;--gco-accent:#17634e;--gco-leaf:#dbead2;--gco-surface:#f4f7f0;--gco-border:#d2ded0}
body,input,button,select,textarea{font-family:GCOGujarati,system-ui,sans-serif!important}
body{background:var(--gco-surface)!important}
a,button,input,select,textarea{touch-action:manipulation}
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid #b68121!important;outline-offset:3px}
.gco-skip{position:absolute;top:4px;left:4px;z-index:10;background:#fff;color:#143b2f;padding:12px;border-radius:6px;transform:translateY(-150%)}
.gco-skip:focus{transform:none}
.gco-preview-note{background:#f5e9cc;color:#493b20;font-size:13px;line-height:1.6;padding:8px 14px;letter-spacing:.01em}
.gco-site-nav{background:#fff;border-bottom:1px solid #d2ded0;padding:14px max(4%,calc((100% - 1160px)/2));display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.gco-site-brand{display:flex;align-items:center;gap:11px;text-decoration:none;color:#183c31;min-width:0}
.gco-site-mark{display:grid;place-items:center;flex:0 0 44px;width:44px;height:44px;background:#164d3d;color:#fff;border-radius:13px;font-weight:800;font-size:12px;letter-spacing:.04em}
.gco-site-brand strong{display:block;font-size:15px;line-height:1.35}
.gco-site-brand small{display:block;font-size:12px;color:#54685c;line-height:1.5}
.gco-site-links{display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin-left:auto}
.gco-site-links a{font-size:13px;line-height:1.5;display:block;padding:8px 11px;text-decoration:none;color:#234b3a;border-radius:8px;border:1px solid transparent}
.gco-site-links a[aria-current="page"]{color:#153b2c;background:#e1eddc;border-color:#cadbc4;font-weight:700}
.gco-site-links a:hover{background:#edf4eb}
header a.gco-held-link,header a[href^="availability.html"]{color:#f5d7a6!important;text-decoration:underline dotted!important}
header nav{gap:8px 16px!important}
header nav a{font-size:15px}
.gco-language-choice .gco-language-caption{color:#405947;font-size:12px;line-height:1.5}
.gco-language-choice{display:flex;gap:5px;flex-wrap:wrap;align-items:center}
.gco-language-choice button{background:#fff;color:#234b3a;border:1px solid #bacabb;border-radius:7px;padding:6px 10px;font-size:13px;cursor:pointer}
.gco-language-choice button[aria-pressed="true"]{background:#164d3d;color:white;border-color:#164d3d}
.gco-home-header{background:linear-gradient(110deg,#123d30,#1b5b43)!important;color:white;padding:clamp(25px,6vw,74px) max(5%,calc((100% - 1150px)/2))!important}
.gco-home-header h1{font-size:clamp(36px,6vw,68px);line-height:1.12;letter-spacing:-.04em;max-width:850px;margin:18px 0 10px}
.gco-home-header .gu-heading{font-size:clamp(24px,3.5vw,37px);line-height:1.55;color:#cfe7c8;margin:0 0 16px;letter-spacing:0}
.gco-home-header p{max-width:740px;font-size:clamp(16px,2vw,19px);line-height:1.7;margin:8px 0;color:#edf4e9}
.gco-home-header .cta{background:#d5ecb9!important;color:#17392a!important;font-weight:750;display:inline-block;margin:22px 8px 0 0;text-decoration:none}
.gco-home-header .gco-secondary{display:inline-block;margin-top:14px;color:#fff;text-underline-offset:4px}
.gco-home-main{max-width:1150px!important;margin:auto!important;padding:30px max(4%,16px)!important}
.gco-home-main h2{font-size:clamp(21px,3vw,30px);line-height:1.45;color:#1c4433}
.gco-home-main .gco-modules{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.gco-home-main .gco-module{background:#fff;border:1px solid #cfdccd;border-top:4px solid #318264;border-radius:15px;margin:0;padding:25px;min-width:0;display:flex;flex-direction:column}
.gco-home-main .gco-module:nth-child(2){border-top-color:#197a83}
.gco-home-main .gco-module:nth-child(3){border-top-color:#aa7629}
.gco-home-main .gco-module:nth-child(4){border-top-color:#615594}
.gco-home-main .gco-module h3{font-size:clamp(18px,2.3vw,25px);line-height:1.35;margin:12px 0 0}
.gco-home-main .gco-module h3 span{display:block;font-size:.76em;color:#376a48;margin-top:5px;line-height:1.55}
.gco-home-main .gco-module p{margin:8px 0;color:#3e594c}
.gco-home-main .module-number{font-size:42px;line-height:1;font-weight:800;color:#17634e;letter-spacing:-.05em}
.gco-home-main .gco-module .gco-module-link{display:inline-block;margin-top:auto;padding-top:15px;color:#17634e;font-weight:750;text-underline-offset:4px}
.gco-home-main .gco-hold{background:#eef1e7;border:1px solid #c7d4c2;border-left:5px solid #94712b;border-radius:13px;padding:24px;margin-top:27px}
.gco-home-main .gco-hold h2{margin:0 0 10px}
.gco-home-main .gco-hold p{margin:8px 0;color:#314a3b}
.gco-held-link{color:#78552b!important;text-decoration:underline dotted}
.gco-cite-panel{overflow-wrap:anywhere}
[lang="gu"]{letter-spacing:0}
@media(max-width:720px){.gco-site-nav{padding:12px 4%;gap:10px}.gco-site-links{margin-left:0;flex-basis:100%;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px}.gco-site-links a{padding:7px 5px;font-size:12px;line-height:1.35;text-align:center;min-height:44px;overflow-wrap:anywhere}.gco-site-links a span{display:block}.gco-site-links a span[lang="gu"]{font-size:11px}.gco-language-choice{margin-top:0}.gco-preview-note{font-size:12px}.gco-home-main .gco-modules{grid-template-columns:1fr;gap:12px}.gco-home-main .gco-module{padding:19px}.gco-home-header h1{letter-spacing:-.02em}}
@media print{.gco-site-nav,.gco-preview-note,.gco-skip{display:none!important}}
"""

JS=r"""'use strict';
document.addEventListener('DOMContentLoaded',()=>{
 const body=document.body, main=document.querySelector('main');
 const current=location.pathname.split('/').pop()||'index.html';
 const nativeSwitch=document.getElementById('lang');
 let preferred=new URLSearchParams(location.search).get('lang')==='gu'?'gu':'en';
 const links=[
 ['index.html','Home','મુખ્ય પૃષ્ઠ'],['learn.html','Academy','અકાદમી'],
 ['calculators.html','Calculators','ગણતરીઓ'],['project-roadmap.html','Project roadmap','પ્રોજેક્ટ માર્ગ'],
 ['documentation-toolkit.html','Worksheets','કાર્યપત્રકો'],['data-rights.html','Rights & privacy','હકો અને ગોપનીયતા'],
 ['about.html','About','પરિચય']
 ];
 const b=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n};
 const notice=b('p','gco-preview-note','Educational preview · release not approved / શૈક્ષણિક પૂર્વદર્શન · પ્રકાશનની મંજૂરી બાકી');
 const navigation=b('nav','gco-site-nav');navigation.setAttribute('aria-label','GCO navigation / GCO વિભાગો');
 const brand=b('a','gco-site-brand');brand.href='index.html';brand.dataset.file='index.html';
 const symbol=b('span','gco-site-mark','GCO');symbol.setAttribute('aria-hidden','true');
 const brandText=b('span');brandText.append(b('strong','','Gujarat Carbon Observatory'),b('small','','ગુજરાત કાર્બન ઓબ્ઝર્વેટરી'));brandText.lastChild.lang='gu';
 brand.append(symbol,brandText);navigation.append(brand);
 const group=b('div','gco-site-links');for(const [f,en,gu] of links){const a=b('a');const enText=b('span','',en);enText.lang='en';const guText=b('span','',gu);guText.lang='gu';a.append(enText,document.createTextNode(' '),guText);a.href=f;a.dataset.file=f;if(f===current)a.setAttribute('aria-current','page');group.append(a)}navigation.append(group);
 const choices=b('div','gco-language-choice');
 if(!nativeSwitch){choices.setAttribute('aria-label','Tool language / સાધનની ભાષા');choices.append(b('span','gco-language-caption','Tool language / સાધનની ભાષા'));
 for(const [code,label] of [['en','English'],['gu','ગુજરાતી']]){const button=b('button','',label);button.type='button';button.dataset.lang=code;button.lang=code;button.title='Choose language for the learning tools / અભ્યાસ સાધનોની ભાષા પસંદ કરો';button.addEventListener('click',()=>{preferred=code;updateNav();});choices.append(button)}navigation.append(choices)}
 // Keep language in links only. No client-side storage, visitor data or query forwarding.
 function updateNav(){
   if(nativeSwitch)preferred=document.documentElement.lang==='gu'?'gu':'en';
   for(const a of navigation.querySelectorAll('a[data-file]')){const target=a.dataset.file+(preferred==='gu'?'?lang=gu':'');if(a.getAttribute('href')!==target)a.href=target}
   for(const button of choices.querySelectorAll('button'))button.setAttribute('aria-pressed',String(button.dataset.lang===preferred));
   for(const a of document.querySelectorAll('a[href^="availability.html"]'))a.classList.add('gco-held-link');
   for(const a of document.querySelectorAll('[data-gco-module]')){const target=a.dataset.gcoModule+(preferred==='gu'?'?lang=gu':'');if(a.getAttribute('href')!==target)a.href=target}
 }
 body.prepend(notice,navigation);
 if(main){if(!main.id)main.id='gco-main';main.tabIndex=-1;const skip=b('a','gco-skip','Skip to content / મુખ્ય સામગ્રી પર જાઓ');skip.href='#'+main.id;body.prepend(skip)}
 updateNav();
 new MutationObserver(updateNav).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
 new MutationObserver(updateNav).observe(body,{childList:true,subtree:true});
});"""

def home(old):
    pre=old.split('<body>',1)[0]+'<body>'
    tail=old.split('<footer>',1)[1]
    h='''<header class="gco-home-header"><h1>Understand carbon. Prepare better projects.</h1><p class="gu-heading" lang="gu">કાર્બન સમજો. વધુ સારા પ્રોજેક્ટ તૈયાર કરો.</p><p>GCO helps farmers, researchers, students and project teams understand carbon science and plan responsibly in Gujarat.</p><p lang="gu">GCO ગુજરાતના ખેડૂતો, સંશોધકો, વિદ્યાર્થીઓ અને પ્રોજેક્ટ ટીમોને કાર્બન વિજ્ઞાન સમજવા તથા જવાબદારીપૂર્વક આયોજન કરવામાં મદદ કરે છે.</p><a class="cta" data-gco-module="learn.html" href="learn.html">Start learning / શીખવાનું શરૂ કરો</a><a class="gco-secondary" href="#tools">Explore the tools / સાધનો જુઓ</a></header>
<main class="gco-home-main"><h2 id="tools">Learning and project preparation / <span lang="gu">અભ્યાસ અને પ્રોજેક્ટ પૂર્વતૈયારી</span></h2><div class="gco-modules">'''
    cards=[
        ('learn.html','12','Carbon Academy','કાર્બન અકાદમી','Lessons on climate, carbon markets and evidence, with knowledge checks.','જલવાયુ, કાર્બન બજાર અને પુરાવા અંગે જ્ઞાન ચકાસણી સાથેના પાઠ.'),
        ('calculators.html','7','Carbon calculators','કાર્બન ગણતરી સાધનો','Transparent illustrative calculations with units and assumptions.','એકમો અને ધારણાઓ સાથે પારદર્શક ઉદાહરણરૂપ ગણતરીઓ.'),
        ('project-roadmap.html','13','Project pathways','પ્રોજેક્ટ માર્ગો','Activity-specific guidance across nine preparation stages.','નવ પૂર્વતૈયારી તબક્કામાં પ્રવૃત્તિ-વિશિષ્ટ માર્ગદર્શન.'),
        ('documentation-toolkit.html','8','Blank worksheets','ખાલી કાર્યપત્રકો','51 preparation prompts with attributed text and print exports.','ઉલ્લેખિત લખાણ અને છાપેલી નિકાસ સાથે 51 પૂર્વતૈયારી મુદ્દા.'),
    ]
    for file,n,en,gu,p,g in cards:
        h+=f'<article class="gco-module"><strong class="module-number">{n}</strong><h3>{en}<span lang="gu">{gu}</span></h3><p>{p}</p><p lang="gu">{g}</p><a class="gco-module-link" data-gco-module="{file}" href="{file}">Open / ખોલો →</a></article>'
    h+='''</div><section class="gco-hold"><h2>Atlas and evidence under review / <span lang="gu">નકશા અને પુરાવાની તપાસ ચાલુ છે</span></h2><p>District, taluka, village and Group Gram Panchayat geography, registry records, finance and decision-support data are not available in this preview. Source rights and validation must be resolved before they are restored.</p><p lang="gu">આ પૂર્વદર્શનમાં જિલ્લા, તાલુકા, ગામ અને સમૂહ ગ્રામ પંચાયતની ભૂગોળ, રજિસ્ટ્રી રેકોર્ડ, નાણાં અને નિર્ણય સહાયના ડેટા ઉપલબ્ધ નથી. પુનઃસ્થાપન પહેલાં સ્ત્રોતના હકો અને ચકાસણી પૂર્ણ કરવી જરૂરી છે.</p><a href="availability.html">View availability / ઉપલબ્ધતા જુઓ</a></section></main>'''
    return pre+h+'<footer>'+tail

def build(source, manifest, fonts, output):
    output=Path(output).resolve()
    if output.exists() and any(output.iterdir()):raise ValueError('Output must be empty')
    if Path(source).resolve()==output or Path(source).resolve() in output.parents or '.git' in output.parts:raise ValueError('Unsafe output')
    with TemporaryDirectory() as tmp:
        raw=v844(source,manifest,Path(tmp)/'preview')
        raw['index.html']=home(raw['index.html'])
        for name in ['about.html','data-rights.html','download-rights.html','availability.html']:
            raw[name]=re.sub(r'<header><nav>.*?</nav>', '<header>',raw[name],count=1,flags=re.S)
        raw['candidate.css']+=CSS
        raw['candidate.js']=JS
        raw['data-rights.html']=raw['data-rights.html'].replace('</main>','<section><h2>Gujarati typography / <span lang="gu">ગુજરાતી અક્ષરરચના</span></h2><p>This package contains unmodified Noto Sans Gujarati Regular and Bold v2.001, Copyright 2019 Google Inc., under SIL OFL 1.1. They are served locally, without a third-party font request.</p><p lang="gu">આ પેકેજમાં SIL OFL 1.1 હેઠળ મૂળ, અપરિવર્તિત Noto Sans Gujarati Regular અને Bold v2.001 છે. અક્ષરરચના સ્થાનિક રીતે ઉપલબ્ધ છે; બાહ્ય ફૉન્ટ વિનંતી થતી નથી.</p><a href="OFL.txt">Font licence / ફૉન્ટ લાઇસન્સ</a></section></main>')
        a=raw['gco-attribution.js'].replace('V8.4.4 isolated candidate (not deployed)',VERSION)
        a=a.replace("const page=BASE+safe;", "const page=BASE+safe; // Intended publication URL; candidate has not been published.")
        a=a.replace("VERSION+'. '+page+' (accessed '", "VERSION+'. Intended publication location (not yet live): '+page+' (prepared '")
        a=a.replace("source_rights_policy:BASE+'data-rights.html'", "source_rights_policy:'Bundled candidate: data-rights.html (not a production clearance)'")
        a=a.replace("'documentation-toolkit.html':[", "'calculators.html':['IPCC 2006 inventory guidelines: https://www.ipcc-nggip.iges.or.jp/public/2006gl/','Illustrative GCO calculations; not approved crediting methodologies.'],\n    'learn.html':['Original GCO explanations; each lesson provides its own linked reference list.'],\n    'project-roadmap.html':['Original GCO activity-preparation guide; not an official approval or registration process.'],\n    'documentation-toolkit.html':[")
        raw['gco-attribution.js']=a
        output.mkdir(parents=True,exist_ok=True)
        for name,data in raw.items():(output/name).write_text(data,encoding='utf-8')
        for name,digest in FONTS.items():
            p=Path(fonts)/name
            if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:raise ValueError('Font or licence checksum changed: '+name)
            shutil.copyfile(p,output/name)
    assert {p.name for p in output.iterdir()}==EXPECTED
    print(f'V8.5 preview: {len(EXPECTED)} allowlisted files; unmodified licensed local fonts; no deployment')
    return output
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=Path,default=ROOT/'carbon-observatory')
    p.add_argument('--manifest',type=Path,default=ROOT/'release/gco-v843-review-final.json')
    p.add_argument('--fonts',type=Path,default=FONT_DIR)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();build(a.source,a.manifest,a.fonts,a.output)
