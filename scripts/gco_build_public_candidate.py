"""V8.4.4 isolated educational preview. Not a Pages deployment or rights approval."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "release/gco-v843-review-final.json"
SOURCE = ROOT / "carbon-observatory"
PAGES = {"index.html", "learn.html", "calculators.html", "project-roadmap.html",
         "documentation-toolkit.html", "about.html", "data-rights.html", "download-rights.html", "availability.html"}
COPIED = {"learn.html", "calculators.html", "project-roadmap.html", "documentation-toolkit.html",
          "carbon-academy-data.js", "project-roadmap-data.js", "documentation-toolkit-data.js",
          "gco-attribution.js", "gco-attribution.css", "gco.css"}
FILES = PAGES | COPIED | {"candidate.css", "candidate.js"}
CSP = "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'; font-src 'self'; form-action 'none'; object-src 'none'; base-uri 'none'; frame-src 'none'; worker-src 'none'"
META = '<meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="' + CSP + '">'
LABEL = "Educational preview · release not approved / શૈક્ષણિક પૂર્વદર્શન · પ્રકાશનની મંજૂરી બાકી"
def blob(content):
    return hashlib.sha1(b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest()

def pinned(source, manifest):
    approved = {r["path"]:r for r in manifest["entries"] if r["decision"] == "isolated-preview-derivative"}
    assert set(approved) == COPIED, "unexpected preview source allowlist"
    result = {}
    for name, entry in approved.items():
        data = (source / name).read_bytes()
        if blob(data) != entry["currentBlob"]:
            raise ValueError("Source changed: " + name)
        result[name] = data.decode("utf-8")
    return result

def replaces(s, old, new):
    if old not in s:
        raise ValueError("Expected source fragment missing: " + old[:100])
    return s.replace(old,new)

def local_links(s):
    # Only filenames previously present in the educational modules; no legacy fallback.
    # External reference URLs are left unchanged; canonical and personal URLs removed separately.
    return re.sub(r'(?<![A-Za-z0-9_./-])([A-Za-z0-9_-]+\.html)\b',
                  lambda m:m[0] if m[0] in PAGES else "availability.html", s)

def page(s):
    s = re.sub(r'<link\s+rel="canonical"[^>]*>', '', s, flags=re.I)
    s = re.sub(r'<meta\s+name="robots"[^>]*>', '', s, flags=re.I)
    if "<head>" in s:
        s=s.replace("<head>", "<head>"+META, 1)
    else:
        s=s.replace('<html lang="en">','<html lang="en"><head>'+META,1)
        s=s.replace('<header>','</head><body><header>',1).replace('</html>','</body></html>',1)
    s=s.replace('</head>','<link rel="stylesheet" href="candidate.css"><script defer src="candidate.js"></script></head>',1)
    return local_links(s)

def shell(title, gu, body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{META}<title>{title} | Gujarat Carbon Observatory</title><link rel="stylesheet" href="gco.css"><link rel="stylesheet" href="gco-attribution.css"><link rel="stylesheet" href="candidate.css"><script src="gco-attribution.js"></script><script defer src="candidate.js"></script></head><body><header><nav><a href="index.html">GCO home / મુખ્ય પૃષ્ઠ</a><a href="learn.html">Learn / શીખો</a><a href="data-rights.html">Rights / હકો</a></nav><h1>{title}<span class="gu-heading" lang="gu">{gu}</span></h1></header><main>{body}</main><footer>Gujarat Carbon Observatory · Independent education / સ્વતંત્ર શૈક્ષણિક પ્રયાસ</footer></body></html>"""

def bi(en,gu):
    return f'<p>{en}</p><p lang="gu">{gu}</p>'

def sec(en,gu,content):
    return f'<section><h2>{en} / <span lang="gu">{gu}</span></h2>{content}</section>'

def home():
    cards=[
        ("learn.html","Carbon Academy","કાર્બન અકાદમી","12 lessons with knowledge checks","જ્ઞાન ચકાસણી સાથે 12 પાઠ","12"),
        ("calculators.html","Calculation laboratory","ગણતરી પ્રયોગશાળા","7 illustrative, transparent calculations","7 ઉદાહરણરૂપ પારદર્શક ગણતરીઓ","7"),
        ("project-roadmap.html","Project development","પ્રોજેક્ટ વિકાસ","13 activities across 9 preparation stages","9 પૂર્વતૈયારી તબક્કામાં 13 પ્રવૃત્તિઓ","13"),
        ("documentation-toolkit.html","Documentation toolkit","દસ્તાવેજ સાધનસંગ્રહ","8 blank worksheets with 51 preparation prompts","51 પૂર્વતૈયારી મુદ્દાઓ સાથે 8 ખાલી કાર્યપત્રકો","8"),
    ]
    content='<div class="gco-hero">'+bi("Learn carbon science and prepare projects responsibly in Gujarat.","ગુજરાતમાં કાર્બન વિજ્ઞાન શીખો અને જવાબદારીપૂર્વક પ્રોજેક્ટ તૈયાર કરો.")+'<a class="cta" href="learn.html">Start learning / શીખવાનું શરૂ કરો</a></div><div class="grid">'
    for href,en,gu,desc,gd,n in cards:
        content+=f'<article class="gco-module"><strong class="module-number">{n}</strong><h2><a href="{href}">{en} / <span lang="gu">{gu}</span></a></h2>{bi(desc,gd)}<a href="{href}">Open / ખોલો →</a></article>'
    content+='</div>'+sec("Atlas and evidence","નકશા અને પુરાવા",bi("District, taluka, village and Group Gram Panchayat mapping, registry evidence, finance and advanced decision support remain under source-rights and validation review. No map or project count is presented as verified here.","જિલ્લા, તાલુકા, ગામ અને સમૂહ ગ્રામ પંચાયતના નકશા, રજિસ્ટ્રી પુરાવા, નાણાં અને અદ્યતન નિર્ણય સહાય માટે સ્ત્રોતના હકો તથા ચકાસણી બાકી છે. અહીં કોઈ નકશો કે પ્રોજેક્ટની સંખ્યા ચકાસાયેલ તરીકે રજૂ કરવામાં આવતી નથી.")+'<a href="availability.html">Module availability / વિભાગોની ઉપલબ્ધતા</a>')
    content+= '<p><a href="about.html">About and corrections / પરિચય અને સુધારા</a> · <a href="data-rights.html">Sources, privacy and rights / સ્ત્રોત, ગોપનીયતા અને હકો</a></p>'
    return shell("Gujarat Carbon Observatory","ગુજરાત કાર્બન ઓબ્ઝર્વેટરી",content)

def support_pages():
    rights=sec("Public educational scope","જાહેર શૈક્ષણિક વ્યાપ",bi("This isolated candidate contains GCO-authored lessons, calculators and blank preparation tools only. It is not permission to release the full observatory. Original source references are provided as links; external datasets, geometry and documents are not redistributed.","આ અલગ પૂર્વદર્શન માત્ર GCOના મૂળ પાઠ, ગણતરીઓ અને ખાલી પૂર્વતૈયારી સાધનો ધરાવે છે. આ સંપૂર્ણ ઓબ્ઝર્વેટરી પ્રકાશિત કરવાની મંજૂરી નથી. મૂળ સ્ત્રોતના સંદર્ભ લિંક દ્વારા છે; બાહ્ય ડેટાસેટ, ભૂમિતિ કે દસ્તાવેજોનું પુનર્વિતરણ થતું નથી."))
    rights+=sec("Privacy and professional access","ગોપનીયતા અને વ્યાવસાયિક પ્રવેશ",bi("There is no account, payment, enquiry form, project upload, analytics, cookie or browser-storage feature in these candidate tools. The hosting provider may retain normal access logs. Do not provide personal, land or financial documents. External links are governed by their providers. Professional access is not available; it requires secure hosting and asset-specific rights before any launch. Paying for access does not grant redistribution rights.","આ પૂર્વદર્શન સાધનોમાં ખાતું, ચૂકવણી, પૂછપરછ ફોર્મ, પ્રોજેક્ટ અપલોડ, વિશ્લેષણ ટ્રેકિંગ, કૂકી કે બ્રાઉઝર સંગ્રહની સુવિધા નથી. હોસ્ટિંગ પ્રદાતા સામાન્ય પ્રવેશ લોગ રાખી શકે છે. વ્યક્તિગત, જમીન કે નાણાકીય દસ્તાવેજો આપશો નહીં. બાહ્ય લિંક તેના પ્રદાતાની શરતોને આધીન છે. વ્યાવસાયિક પ્રવેશ ઉપલબ્ધ નથી; શરૂ કરતાં પહેલાં સુરક્ષિત હોસ્ટિંગ અને દરેક સામગ્રીના હકો જરૂરી છે. ચૂકવણીથી પુનર્વિતરણના હકો મળતા નથી."))
    rights+=sec("Sources and limitations","સ્ત્રોત અને મર્યાદાઓ",bi("Reference links are starting points, not official translations or endorsements. The tools do not determine legal eligibility, registration, future revenues or verified credits.","સંદર્ભ લિંક પ્રારંભિક માર્ગદર્શન માટે છે, અધિકૃત અનુવાદ કે સમર્થન નથી. સાધનો કાનૂની યોગ્યતા, નોંધણી, ભાવિ આવક અથવા ચકાસાયેલ ક્રેડિટ નક્કી કરતા નથી.")+'<ul><li><a href="https://www.ipcc-nggip.iges.or.jp/public/2006gl/">IPCC inventory guidelines</a></li><li><a href="https://beeindia.gov.in/">Bureau of Energy Efficiency</a></li><li><a href="https://moef.gov.in/">Ministry of Environment, Forest and Climate Change</a></li></ul>')
    availability=sec("Not included in this candidate","આ પૂર્વદર્શનમાં સામેલ નથી",bi("The requested module is not in the isolated preview. It may depend on records, maps, external documentation, or other material that has not completed review. It is not available for download or paid access here.","માગેલ વિભાગ આ અલગ પૂર્વદર્શનમાં નથી. તે એવા રેકોર્ડ, નકશા, બાહ્ય દસ્તાવેજો કે અન્ય સામગ્રી પર આધારિત હોઈ શકે છે, જેની તપાસ પૂર્ણ નથી. અહીં તે ડાઉનલોડ કે ચૂકવણીવાળા પ્રવેશ માટે ઉપલબ્ધ નથી.")+'<a class="cta" href="index.html">Return to available tools / ઉપલબ્ધ સાધનો પર પાછા જાઓ</a>')
    about=sec("Independent research and education","સ્વતંત્ર સંશોધન અને શિક્ષણ",bi("GCO provides educational explanations and preparation guidance. No government, employer, registry or funding institution endorsement is implied. Use original source evidence and competent independent review before project decisions.","GCO શૈક્ષણિક સમજૂતી અને પૂર્વતૈયારી માર્ગદર્શન આપે છે. કોઈ સરકાર, નિયોક્તા, રજિસ્ટ્રી કે ભંડોળ સંસ્થાનું સમર્થન સૂચવાતું નથી. પ્રોજેક્ટના નિર્ણય પહેલાં મૂળ સ્ત્રોતના પુરાવા અને લાયક સ્વતંત્ર સમીક્ષા કરો."))
    about+=sec("Corrections","સુધારા",bi("A dedicated non-personal contact channel is not yet configured. Public GitHub issue reports must not include confidential, personal, land or financial information.","સમર્પિત બિનવ્યક્તિગત સંપર્ક માધ્યમ હજુ ગોઠવાયેલ નથી. જાહેર GitHub અહેવાલમાં ગોપનીય, વ્યક્તિગત, જમીન કે નાણાકીય માહિતી ન આપશો.")+'<a href="https://github.com/ronakgadhvi/Dr.ronakgadhvi.github.io/issues/new?title=GCO%20correction" rel="noopener noreferrer">Report a public correction / જાહેર સુધારો જણાવો</a>')
    downloads=sec("Permitted candidate exports","પૂર્વદર્શનમાંથી ઉપલબ્ધ નિકાસ",bi("Blank GCO worksheet text and print copies carry attribution, source context, version and limitations. Keep these notices with the material. No external data downloads are enabled. A watermark is attribution, not access control.","GCOના ખાલી કાર્યપત્રક લખાણ અને છાપેલી નકલમાં ઉલ્લેખ, સ્ત્રોત સંદર્ભ, આવૃત્તિ અને મર્યાદાઓ છે. આ સૂચનાઓ સામગ્રી સાથે જાળવો. બાહ્ય ડેટા ડાઉનલોડ સક્રિય નથી. વોટરમાર્ક ઉલ્લેખ છે, પ્રવેશ નિયંત્રણ નથી.")+'<a class="cta" href="documentation-toolkit.html">Blank worksheets / ખાલી કાર્યપત્રકો</a>')
    return {"about.html":shell("About and corrections","પરિચય અને સુધારા",about),
            "data-rights.html":shell("Data rights and privacy","ડેટાના હકો અને ગોપનીયતા",rights),
            "download-rights.html":shell("Download and attribution policy","ડાઉનલોડ અને ઉલ્લેખ નીતિ",downloads),
            "availability.html":shell("Module under review","વિભાગની તપાસ ચાલુ છે",availability)}

# Translated calculator interface and explanations, preserving seven original formulas.
CALC_TRANSLATIONS = [
 ("બાયોમાસ કાર્બન સંગ્રહ","વિસ્તાર × બાયોમાસ × કાર્બન અંશ × 44/12. હાલનો સંગ્રહ, ક્રેડિટ નહીં.",["વિસ્તાર (ha)","સૂકો બાયોમાસ (t/ha)","કાર્બન અંશ (%)"]),
 ("પ્રકૃતિ આધારિત ઉત્સર્જન ઘટાડો","વિસ્તાર × ધારેલ વાર્ષિક ચોખ્ખો ઘટાડો × વર્ષ. સ્થિર દરનું ઉદાહરણ, ચકાસાયેલ ક્રેડિટ નહીં.",["વિસ્તાર (ha)","ચોખ્ખો ઘટાડો (tCO₂e/ha/year)","વર્ષ"]),
 ("વેચાણયોગ્ય ક્રેડિટનું ઉદાહરણ","ઘટાડો × ધારેલ જારી અંશ × વેચાણ અંશ. રજિસ્ટ્રીની આગાહી નહીં.",["ચોખ્ખો ઘટાડો (tCO₂e)","જારી અંશ (%)","વેચાણ અંશ (%)"]),
 ("જમીનનો કાર્બનિક કાર્બન સંગ્રહ","વિસ્તાર × ઊંડાઈ × જથ્થાની ઘનતા × SOC (%) × (1 − જાડા કણોનો અંશ). સરખામણીમાં સમાન જમીન દળ જરૂરી હોઈ શકે.",["વિસ્તાર (ha)","ઊંડાઈ (cm)","જથ્થાની ઘનતા (g/cm³)","SOC (%)","જાડા કણોનો આયતન અંશ (%)"]),
 ("ઔદ્યોગિક ઉત્સર્જન તીવ્રતા ઘટાડો","ઉત્પાદન × (આધારરેખા − વાસ્તવિક). ઋણ પરિણામ ઉત્સર્જન વધ્યું તે દર્શાવે છે.",["ઉત્પાદન (units)","આધારરેખા તીવ્રતા (tCO₂e/unit)","વાસ્તવિક તીવ્રતા (tCO₂e/unit)"]),
 ("ઔદ્યોગિક લક્ષ્યથી વધુ સુધારો","ઉત્પાદન × (લક્ષ્ય − વાસ્તવિક). CCTS પ્રમાણપત્રની હકદારીનો નિર્ણય નહીં.",["ઉત્પાદન (units)","લક્ષ્ય તીવ્રતા (tCO₂e/unit)","વાસ્તવિક તીવ્રતા (tCO₂e/unit)"]),
 ("પુનઃપ્રાપ્ય વીજળીથી ટાળેલ ઉત્સર્જન","વીજળી × આધારરેખા ગુણાંક − પ્રોજેક્ટ ઉત્સર્જન. લાગુ પદ્ધતિ અને ચકાસાયેલ ગુણાંક વાપરો.",["ચોખ્ખી વીજળી (MWh)","આધારરેખા ગુણાંક (tCO₂e/MWh)","પ્રોજેક્ટ ઉત્સર્જન (tCO₂e)"]),
]
def calculators(s):
    s=replaces(s,'<a href="../">Personal website</a>','')
    s=replaces(s,'>GCO home</a>','>GCO home / મુખ્ય પૃષ્ઠ</a>')
    s=replaces(s,'>Dashboard</a>','>Dashboard / ડેશબોર્ડ</a>')
    s=replaces(s,'>Research</a>','>Research / સંશોધન</a>')
    s=replaces(s,'Carbon-income calculators have been retired.','Carbon-income calculators have been retired. / કાર્બન આવક ગણતરીઓ બંધ કરવામાં આવી છે.')
    s=replaces(s,'>Disclaimer and corrections</a>','>Disclaimer and corrections / મર્યાદાઓ અને સુધારા</a>')
    s=replaces(s,'12 transparent scenario tools','7 transparent scenario tools / 7 પારદર્શક ઉદાહરણ ગણતરીઓ')
    s=replaces(s,'Carbon calculation laboratory</h1>','Carbon calculation laboratory / <span lang="gu">કાર્બન ગણતરી પ્રયોગશાળા</span></h1>')
    s=replaces(s,'All default inputs are illustrative, not measured Gujarat values or guaranteed credits. No eligibility, price or revenue is certified by these tools.</p>','All default inputs are illustrative, not measured Gujarat values or guaranteed credits. No eligibility, price or revenue is certified by these tools.</p><p lang="gu">મૂળભૂત ઇનપુટ માત્ર ઉદાહરણ છે, ગુજરાતના માપેલ મૂલ્ય કે ખાતરીભર્યા ક્રેડિટ નહીં. આ સાધન યોગ્યતા, ભાવ કે આવકનું પ્રમાણન કરતું નથી.</p>')
    s=replaces(s,'© 2026 Dr. Ronak R. Gadhvi ·','')
    s=replaces(s,'Filter tools<select','Filter tools / સાધનો પસંદ કરો<select')
    s=replaces(s,'<option>All</option><option>Ecosystems</option><option>Industry</option><option>Markets</option>','<option value="All">All / બધા</option><option value="Ecosystems">Ecosystems / પરિતંત્રો</option><option value="Industry">Industry / ઉદ્યોગ</option><option value="Markets">Markets / બજારો</option>')
    s=replaces(s,'const formulas=', 'const guLabels='+json.dumps(CALC_TRANSLATIONS,ensure_ascii=False)+';const cats={Ecosystems:"પરિતંત્રો",Industry:"ઉદ્યોગ",Markets:"બજારો"};const formulas=')
    s=replaces(s,'<small>${s[1]}</small><h2>${s[0]}</h2>', '<small>${s[1]} / ${cats[s[1]]}</small><h2>${s[0]} / <span lang="gu">${guLabels[i][0]}</span></h2>')
    s=replaces(s,'map(([name,v])=>`<label>${name}<input','map(([name,v],j)=>`<label>${name} / <span lang="gu">${guLabels[i][2][j]}</span><input')
    s=replaces(s,'<p>${s[3]}</p><button type="button">Reset inputs</button>','<p>${s[3]}</p><p lang="gu">${guLabels[i][1]}</p><button type="button">Reset inputs / ઇનપુટ ફરી ગોઠવો</button>')
    s=replaces(s,"'Enter valid inputs.'","'Enter valid inputs / માન્ય મૂલ્યો દાખલ કરો.'")
    s=replaces(s,'Methodological references</h2>','Methodological references / પદ્ધતિના સંદર્ભો</h2>')
    s=replaces(s,'not approved crediting methodologies.</p>','not approved crediting methodologies.</p><p lang="gu">આ સરળ ગણતરીઓ મંજૂર કાર્બન ક્રેડિટ પદ્ધતિ નથી. IPCC અને BEEના મૂળ સંદર્ભ ઉપર છે.</p>')
    return page(s)

def build(source=SOURCE, manifest_path=MANIFEST, output=None):
    manifest=json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    inputs=pinned(source,manifest)
    out=Path(output).resolve()
    if out==Path(source).resolve() or Path(source).resolve() in out.parents or ".git" in out.parts:
        raise ValueError("Never build in the source tree or Git metadata")
    if out.exists() and any(out.iterdir()):
        raise ValueError("Output must be empty; never build over website or repository")
    out.mkdir(parents=True,exist_ok=True)
    result={}
    for name in ("learn.html","project-roadmap.html","documentation-toolkit.html"):
        s=inputs[name]
        if name=="project-roadmap.html":
            s=re.sub(r'for\(const k of \["district","taluka","village"\]\)if\([^\n]+\n','',s,count=1)
            s=replaces(s,'No location selected. Use the atlas for location evidence.','Location integration is held for review.')
            s=replaces(s,'સ્થળ પસંદ નથી. સ્થળ પુરાવા માટે નકશો વાપરો.','સ્થળ સંકલનની તપાસ બાકી છે.')
        if name=="documentation-toolkit.html":
            s=re.sub(r'<script src="district-opportunity-core\.js"></script>','',s)
            s=replaces(s,'districts=window.GCODistrictOpportunity.GU','districts=Object.freeze({})')
            s=replaces(s,'district=Object.hasOwn(districts,reqDistrict)?reqDistrict:""','district=""')
        result[name]=page(s)
    result["calculators.html"]=calculators(inputs["calculators.html"])
    for name in ("carbon-academy-data.js","project-roadmap-data.js","documentation-toolkit-data.js"):
        result[name]=local_links(inputs[name])
    s=inputs["gco-attribution.js"]
    s=replaces(s,"V8 development preview","V8.4.4 isolated candidate (not deployed)")
    s=re.sub(r"    const chapter=location\.pathname.*?    const mark=", "    const mark=",s,flags=re.S)
    s=re.sub(r"    'chapter-\d+\.html':\[[^\n]+\n","",s)
    s=re.sub(r"    '(?:blue-carbon-screening|policy)\.html':\[[^\n]+\n","",s)
    result["gco-attribution.js"]=s
    result["gco.css"]=inputs["gco.css"]
    result["gco-attribution.css"]=inputs["gco-attribution.css"]
    result["index.html"]=home()
    result.update(support_pages())
    result["candidate.css"]=".gco-preview-note{margin:0;padding:10px 5%;background:#f5e9cc;color:#493b20;font:600 14px/1.5 system-ui;text-align:center}.gu-heading{display:block;font-size:clamp(20px,3vw,31px);color:#cfe8ca;margin-top:12px}.gco-hero{background:#e3eedc;padding:clamp(18px,4vw,42px);border-radius:18px;margin-bottom:22px;font-size:1.2rem}.module-number{font-size:40px;color:#176b57}.gco-held-link{color:#78552b!important}a[href^='availability.html']{text-decoration:underline dotted}.gco-module h2{margin-top:8px} [hidden]{display:none!important}@media print{.gco-preview-note{display:none!important}}"
    result["candidate.js"]="""'use strict';
document.addEventListener('DOMContentLoaded',()=>{
 const p=document.createElement('p');p.className='gco-preview-note';p.textContent='"""+LABEL+"""';document.body.prepend(p);
 function mark(){for(const a of document.querySelectorAll('a[href^="availability.html"]'))a.classList.add('gco-held-link');}
 mark();new MutationObserver(mark).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['href']});
});"""
    assert set(result)==FILES
    for name, data in result.items():
        if name.endswith(".html"):
            assert "noindex,nofollow" in data and "connect-src 'none'" in data
        if re.search(r'\b(?:fetch|XMLHttpRequest|sendBeacon|localStorage|sessionStorage|indexedDB|WebSocket)\s*[.(\[]',data):
            raise ValueError("Unexpected network/storage capability: "+name)
        (out/name).write_text(data,encoding="utf-8")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,default=SOURCE)
    p.add_argument("--manifest",type=Path,default=MANIFEST)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    print(f"Built {len(build(a.source,a.manifest,a.output))} isolated files; no deploy.")
