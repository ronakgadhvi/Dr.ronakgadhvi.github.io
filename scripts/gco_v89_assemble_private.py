#!/usr/bin/env python3
"""Connect existing GCO educational preview to private atlas in a new local directory."""
import argparse,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('preview','atlas','data','out'):p.add_argument('--'+k,required=True,type=Path)
a=p.parse_args()
out=a.out.resolve()
if any(x in {'release','carbon-observatory','private-atlas','.git','.github'} for x in out.parts) or any(((x/'.git'/'HEAD').is_file() or (x/'.git').is_file()) for x in (out,*out.parents)):
    raise ValueError('Use an output path outside project checkout and release directories')
if out.exists():raise ValueError('Use a new directory')
# Copy existing candidate educational modules unchanged except navigation and explicit private notice.
shutil.copytree(a.preview,out)
atlas=out/'administrative-atlas';atlas.mkdir()
for n in ('index.html','atlas.js','atlas.css'):shutil.copyfile(a.atlas/n,atlas/n)
for n in ('gco-private-data.js','gco-private-soi.js','gco-private-nwdp.js'):shutil.copyfile(a.data/n,atlas/n)
for n in ('NotoSansGujarati-Regular.ttf','NotoSansGujarati-Bold.ttf','OFL.txt'):shutil.copyfile(out/n,atlas/n)
h=out/'index.html';s=h.read_text()
old='<p>Fictional village–Panchayat relationship exercise.</p><p lang="gu">કાલ્પનિક ગામ–પંચાયત સંબંધ અભ્યાસ.</p><a class="gco-module-link" data-gco-module="administrative-integration.html" href="administrative-integration.html">Open / ખોલો →</a>'
new='<p>Private offline Gujarat administrative atlas: complete LGD village and Gram Panchayat directory, separate historical GIS sources and evidence status.</p><p lang="gu">ખાનગી ઑફલાઇન ગુજરાત વહીવટી એટલસ: સંપૂર્ણ LGD ગામ અને ગ્રામ પંચાયત ડિરેક્ટરી, અલગ ઐતિહાસિક GIS સ્રોતો અને પુરાવાની સ્થિતિ.</p><a class="gco-module-link" data-gco-module="administrative-atlas/index.html" href="administrative-atlas/index.html">Open private atlas / ખાનગી એટલસ ખોલો →</a><p><a href="administrative-integration.html">Learn about relationships / સંબંધો સમજો</a></p>'
if old not in s:raise ValueError('Existing home module has changed; do not overwrite blindly')
s=s.replace(old,new)
old='District, taluka, village and Group Gram Panchayat geography, registry records, finance and decision-support data are not available in this preview. Source rights and validation must be resolved before they are restored.'
new='The private offline directory is available for review, but current legal boundary validation, public geography, registry records, finance and decision-support data remain held. No release permission is implied.'
s=s.replace(old,new).replace('આ પૂર્વદર્શનમાં જિલ્લા, તાલુકા, ગામ અને સમૂહ ગ્રામ પંચાયતની ભૂગોળ, રજિસ્ટ્રી રેકોર્ડ, નાણાં અને નિર્ણય સહાયના ડેટા ઉપલબ્ધ નથી. પુનઃસ્થાપન પહેલાં સ્ત્રોતના હકો અને ચકાસણી પૂર્ણ કરવી જરૂરી છે.','ખાનગી ઑફલાઇન ડિરેક્ટરી તપાસ માટે ઉપલબ્ધ છે, પરંતુ હાલની કાનૂની સીમા ચકાસણી, જાહેર ભૂગોળ, રજિસ્ટ્રી નોંધો, નાણા અને નિર્ણય સહાયના ડેટા અટકાવેલા છે. પ્રકાશનની મંજૂરી નથી.')
h.write_text(s)
n=out/'candidate.js';s=n.read_text().replace("['administrative-integration.html','Administration','વહીવટ'],","['administrative-atlas/index.html','Private atlas','ખાનગી એટલસ'],['administrative-integration.html','Administration','વહીવટ'],")
s=s.replace('Educational preview · release not approved / શૈક્ષણિક પૂર્વદર્શન · પ્રકાશનની મંજૂરી બાકી','PRIVATE OFFLINE REVIEW · NOT FOR PUBLICATION / ખાનગી ઑફલાઇન તપાસ · જાહેર પ્રકાશન માટે નહીં')
n.write_text(s)
h=out/'administrative-integration.html';s=h.read_text()
s=s.replace('<a href="source-clearance.html">','<p><a data-gco-module="administrative-atlas/index.html" href="administrative-atlas/index.html">Open private offline atlas / ખાનગી ઑફલાઇન એટલસ ખોલો</a></p><a href="source-clearance.html">',1)
h.write_text(s)
print(out)
