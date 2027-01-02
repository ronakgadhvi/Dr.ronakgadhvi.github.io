"use strict";
window.GCOStartLocalAtlas=(D,soi,nwdp)=>{
const $=id=>document.getElementById(id),M=window.GCOMapCore;
if(!M||!D||D.publicationApproved!==false||!Array.isArray(soi)||!Array.isArray(nwdp))throw Error("Invalid local dataset");
const words={
 home:["Home","મુખ્ય પાનું"],eyebrow:["ADMINISTRATIVE INTELLIGENCE","વહીવટી માહિતી"],title:["Find your village or Gram Panchayat","તમારું ગામ અથવા ગ્રામ પંચાયત શોધો"],intro:["Explore the full LGD directory, 29 December 2026. Historical geometry is evidence, not a certified current boundary.","29 ડિસેમ્બર 2026ની સંપૂર્ણ LGD ડિરેક્ટરી જુઓ. ઐતિહાસિક ભૂમિતિ પુરાવો છે, હાલની પ્રમાણિત સીમા નહીં."],evTitle:["Boundary evidence","સીમા સંબંધિત પુરાવા"],evIntro:["All village records are searchable, even without matching polygons.","મેળ ખાતા પોલિગોન ન હોય તો પણ બધી ગામ નોંધો શોધી શકાય છે."],edition:["LGD · 29 Dec 2026","LGD · 29 ડિસેમ્બર 2026"],evLimit:["Historical exact-code evidence does not establish current legal limits or publication permission. Click a card to filter the directory.","ઐતિહાસિક કોડનો મેળ હાલની કાનૂની સીમા કે પ્રકાશન પરવાનગી સાબિત કરતો નથી. કાર્ડ દબાવી નોંધો ફિલ્ટર કરો."],
 lMode:["Explore","શોધ પ્રકાર"],lDistrict:["District","જિલ્લો"],lTaluka:["LGD subdistrict","LGD ઉપજિલ્લો"],lSearch:["Name or LGD code","નામ અથવા LGD કોડ"],reset:["Reset","ફરી શરૂ કરો"],mapTitle:["Historical village boundary evidence","ગામની ઐતિહાસિક સીમાના પુરાવા"],lSource:["Boundary source","સીમાનો સ્રોત"],keyStrict:["Strict historical match","કડક ઐતિહાસિક મેળ"],keyReview:["Exact code · review needed","સમાન કોડ · તપાસ જરૂરી"],keySelected:["Selected village","પસંદ કરેલું ગામ"],mapNote:["This map shows one historical source at a time, generalized at 55 m in its native projected CRS. District and subdistrict filters use current LGD links only, not official current boundary polygons. Search and status filters affect the list, not the map. Click an unambiguous interior to drill down, or use the directory. Overlap or shared edges require directory selection.","આ નકશો એક સમયે એક જ ઐતિહાસિક સ્રોત દર્શાવે છે, મૂળ પ્રક્ષેપિત સીઆરએસમાં 55 મીટરે સામાન્યકૃત. જિલ્લા અને ઉપજિલ્લા ફિલ્ટર હાલના LGD સંબંધ પર આધારિત છે, અધિકૃત વર્તમાન સીમા પર નહીં. શોધ અને સ્થિતિ ફિલ્ટર યાદી પર લાગુ પડે છે, નકશા પર નહીં. વધુ વિગતો માટે સ્પષ્ટ પોલિગોનની અંદર અથવા યાદી પર દબાવો; એકબીજા પર આવતી સીમા કે સામાન્ય કિનારી માટે યાદી વાપરો."],detailTitle:["Administrative details","વહીવટી વિગતો"],prev:["Previous","પાછળ"],next:["Next","આગળ"],covTitle:["District evidence coverage","જિલ્લાવાર પુરાવાનું આવરણ"],covNote:["Each bar partitions distinct LGD village records into the five evidence statuses above. Click a district to explore it. No current legal boundary certificate is implied.","દરેક પટ્ટી અલગ LGD ગામ નોંધોને ઉપરની પાંચ પુરાવા સ્થિતિઓમાં વહેંચે છે. જિલ્લા પર દબાવી વિગતો જુઓ. હાલની કાનૂની સીમાનું પ્રમાણપત્ર નથી."],covLegend:["Exact-code matches / all LGD records","કોડનો મેળ / બધી LGD નોંધો"],sourceTitle:["Sources and limitations","સ્રોત અને મર્યાદાઓ"],sourceCopy:["LGD: 29 Dec 2026. SOI: 11 Dec 2024 DBF edition. NWDP: 2025 catalogue; original geometry date unspecified. NCSCM: candidate identity review, 2 Jan 2027; candidate geometry is not loaded. Exact-code and strict crosswalk results are historical evidence only. GP grouping reflects recorded distinct village links, not legally notified groups. No GP boundary is inferred. Data rights are not cleared for publication.","LGD: 29 ડિસેમ્બર 2026. SOI: 11 ડિસેમ્બર 2024 DBF આવૃત્તિ. NWDP: 2025 સૂચિ; મૂળ ભૂમિતિની તારીખ નિર્દિષ્ટ નથી. NCSCM: સંભવિત ઓળખ તપાસ, 2 જાન્યુઆરી 2027; સંભવિત ભૂમિતિ અહીં નથી. કોડ અને કડક મેળ માત્ર ઐતિહાસિક પુરાવા છે. પંચાયત સમૂહ નોંધાયેલ અલગ ગામ સંબંધ પર આધારિત છે, અધિકૃત જાહેર સમૂહ નહીં. પંચાયત સીમા અનુમાનવામાં આવી નથી. જાહેર પ્રકાશન માટે ડેટાના અધિકાર મંજૂર નથી."],lgdLink:["Local Government Directory · Government of India","સ્થાનિક સરકાર ડિરેક્ટરી · ભારત સરકાર"],soiLink:["Survey of India · Government of India","સર્વે ઑફ ઇન્ડિયા · ભારત સરકાર"],nwLink:["National Water Data Portal · NWIC","રાષ્ટ્રીય જળ ડેટા પોર્ટલ · NWIC"],coastLink:["NCSCM · Gujarat CZMP village layer","NCSCM · ગુજરાત CZMP ગામ સ્તર"],missingGu:["District Gujarati display labels are verified separately from the Gujarat district portals. Other local names use Gujarati LGD source values where available; otherwise the original English name is explicitly identified. No names are invented.","જિલ્લાના ગુજરાતી દર્શાવવાના નામ ગુજરાતના જિલ્લા પોર્ટલ પરથી અલગથી ચકાસ્યાં છે. અન્ય સ્થાનિક નામ ઉપલબ્ધ હોય ત્યારે LGDના ગુજરાતી નામ વપરાય છે; નહીં તો મૂળ અંગ્રેજી નામ સ્પષ્ટ દર્શાવ્યું છે. અનુમાનિત નામ નથી."],jumpResults:["View results","પરિણામો જુઓ"],fitMap:["Fit view","પૂર્ણ દૃશ્ય"],focusVillage:["Focus village","ગામ પર ઝૂમ"],mapHelp:["Drag to pan; + / − to zoom; arrow keys to move when map is focused.","નકશો ખસેડવા ખેંચો; ઝૂમ માટે + / −; નકશા પર ફોકસ હોય ત્યારે તીર કી વાપરો."],districtLink:["Gujarat district portals · Gujarati district labels","ગુજરાત જિલ્લા પોર્ટલ · ગુજરાતી જિલ્લા નામ"],bharuchLink:["Bharuch","ભરૂચ"],vavLink:["Vav-Tharad","વાવ-થરાદ"],footer:["Local private review only. No tracking, forms or external map data requests.","માત્ર ખાનગી ઑફલાઇન તપાસ. ટ્રેકિંગ, ફોર્મ કે બાહ્ય નકશા ડેટા વિનંતી નથી."]};
const statusWords={strict:["Strict historical crosswalk","કડક ઐતિહાસિક મેળ"],review:["Valid geometry · review needed","માન્ય ભૂમિતિ · તપાસ જરૂરી"],invalid:["Exact code · invalid geometry","કોડનો મેળ · અમાન્ય ભૂમિતિ"],candidate:["Name or alias candidate","નામ અથવા ઉપનામનો સંભવિત મેળ"],unmatched:["No candidate in tested sources","તપાસેલા સ્રોતોમાં સંભવિત મેળ નથી"]};
const statusKeys=Object.keys(statusWords);
let palette="district";
let gu=new URLSearchParams(location.search).get("lang")==="gu"?1:0,mode="village",district="",taluka="",filter="",selected="",query="",page=0,source="soi",lastDraw="";
const txt=(en,g)=>gu?g:en,nm=x=>x?(gu?(x.displayGu||x.gu||x.en+" (મૂળ અંગ્રેજી)"):(x.en||x.gu)):"—",label=s=>statusWords[s]?.[gu]||"—",fmt=n=>Number(n).toLocaleString("en-IN");
const byId=rows=>new Map(rows.map(r=>[r.id,r])),ds=byId(D.districts),ts=byId(D.talukas),vs=byId(D.villages),gps=byId(D.gps),blocks=byId(D.blocks);
const e=id=>D.evidence[id],node=(tag,t,cls)=>Object.assign(document.createElement(tag),{textContent:t,className:cls||""}),opt=(v,t)=>Object.assign(document.createElement("option"),{value:v,textContent:t});
const links=new Map();for(const [vid,ids] of Object.entries(D.gpLinks))for(const gid of ids){if(!links.has(gid))links.set(gid,[]);links.get(gid).push(vid);}
const gpContext=new Map();for(const [gid,vids] of links){gpContext.set(gid,{districts:new Set(vids.map(v=>vs.get(v)?.district)),talukas:new Set(vids.map(v=>vs.get(v)?.taluka))});}
const norm=s=>(s||"").normalize("NFKC").toLocaleLowerCase().replace(/[^\p{L}\p{N}\p{M}]+/gu,"");
const searchKeys=new Map([...D.villages,...D.gps].map(r=>[(D.evidence[r.id]&&vs.get(r.id)===r?"v:":"g:")+r.id,[norm(r.en),norm(r.gu),norm(r.id)]]));
const sorted={village:[...D.villages].sort((a,b)=>a.en.localeCompare(b.en)||a.id.localeCompare(b.id)),gp:[...D.gps].sort((a,b)=>a.en.localeCompare(b.en)||a.id.localeCompare(b.id))};
function scopeVillage(v){return (!district||v.district===district)&&(!taluka||v.taluka===taluka);}
function scopeGp(g){const c=gpContext.get(g.id);return (!district||c?.districts.has(district))&&(!taluka||c?.talukas.has(taluka));}
function results(){
 const q=norm(query.trim()),items=sorted[mode],keys=mode==="village"?"v:":"g:";
 return items.filter(r=>(mode==="village"?scopeVillage(r)&&(!filter||e(r.id).status===filter):scopeGp(r)&&(!filter||(filter==="group"?(links.get(r.id)||[]).length>1:filter==="single"?(links.get(r.id)||[]).length===1:!(links.get(r.id)||[]).length)))&&(!q||searchKeys.get(keys+r.id)?.some(x=>x.includes(q)))).sort((a,b)=>q?(b.id===q)-(a.id===q):0);
}
function fill(id,items,val){$(id).replaceChildren(...items.map(([v,t])=>opt(v,t)));$(id).value=val;}
function selectors(){
 fill("mode",[["village",txt("Village","ગામ")],["gp",txt("Gram Panchayat","ગ્રામ પંચાયત")]],mode);
 fill("district",[["",txt("All districts","બધા જિલ્લાઓ")],...[...D.districts].sort((a,b)=>nm(a).localeCompare(nm(b))).map(d=>[d.id,nm(d)])],district);
 const choices=D.talukas.filter(t=>!district||t.district===district).sort((a,b)=>nm(a).localeCompare(nm(b)));
 if(taluka&&!choices.some(x=>x.id===taluka))taluka="";
 fill("taluka",[["",txt("All subdistricts","બધા ઉપજિલ્લા")],...choices.map(t=>[t.id,nm(t)])],taluka);
 $("lFilter").textContent=mode==="village"?txt("Evidence status","પુરાવાની સ્થિતિ"):txt("Panchayat relationship","પંચાયત સંબંધ");
 fill("filter",mode==="village"?[["",txt("All statuses","બધી સ્થિતિઓ")],...statusKeys.map(s=>[s,label(s)])]:[["",txt("All relationships","બધા સંબંધો")],["group",txt("Group candidates","સમૂહ ઉમેદવાર")],["single",txt("Single village","એક ગામ")],["none",txt("No recorded links","નોંધાયેલ જોડાણ નથી")]],filter);
 fill("mapSource",[["soi","SOI · 2024"],["nwdp","NWDP · "+txt("2025 catalogue","2025 સૂચિ")]],source);
 fill("mapPalette",[["district",txt("District grouping","જિલ્લા પ્રમાણે રંગ")],["taluka",txt("Subdistrict grouping","ઉપજિલ્લા પ્રમાણે રંગ")],["evidence",txt("Evidence confidence","પુરાવાની સ્થિતિ")]],palette);
}
function fact(h,k,v){const r=node("div","","fact");r.append(node("strong",k),node("span",v));h.append(r);}
function btn(h,name,fn){const b=node("button",name,"link-button");b.type="button";b.onclick=fn;h.append(b);}
function selectVillage(id){const v=vs.get(id);if(!v)return;mode="village";selected=id;district=v.district;taluka=v.taluka;filter=query="";$("search").value="";page=0;render();}
function selectGp(id){if(!gps.has(id))return;mode="gp";selected=id;district=taluka=filter=query="";$("search").value="";page=0;render();}
function detail(){
 const h=$("detail");h.replaceChildren();
 if(!selected){const arr=results();fact(h,txt("Current selection","હાલની પસંદગી"),taluka?nm(ts.get(taluka)):district?nm(ds.get(district)):txt("Entire Gujarat","સમગ્ર ગુજરાત"));fact(h,txt("Search results","શોધ પરિણામો"),fmt(arr.length));if(mode==="village")fact(h,txt("Historical exact-code matches","ઐતિહાસિક કોડનો મેળ"),fmt(arr.filter(v=>["strict","review","invalid"].includes(e(v.id).status)).length));else fact(h,txt("Multi-village GP candidates","બહુગામ પંચાયત ઉમેદવાર"),fmt(arr.filter(g=>(links.get(g.id)||[]).length>1).length));h.append(node("p",txt("Select a record to inspect its identity and relationships.","ઓળખ અને સંબંધ જોવા નોંધ પસંદ કરો."),"note"));return;}
 if(mode==="gp"){
   const g=gps.get(selected),vids=links.get(selected)||[];
   h.append(node("div",vids.length>1?txt("Group Gram Panchayat candidate","સમૂહ ગ્રામ પંચાયત ઉમેદવાર"):vids.length===1?txt("One recorded village","એક નોંધાયેલ ગામ"):txt("No recorded village link","ગામનું નોંધાયેલ જોડાણ નથી"),"status"+(vids.length>1?" warning":"")));
   fact(h,txt("Gram Panchayat","ગ્રામ પંચાયત"),nm(g));fact(h,"LGD",g.id);fact(h,txt("Distinct linked villages","અલગ જોડાયેલા ગામ"),fmt(vids.length));h.append(node("p",txt("Recorded relationships only; formal group status and GP jurisdiction/geometry are not certified.","માત્ર નોંધાયેલ સંબંધો; અધિકૃત સમૂહ દરજ્જો અને પંચાયત અધિકારક્ષેત્ર/ભૂમિતિ પ્રમાણિત નથી."),"note"));
   for(const v of vids.map(id=>vs.get(id)).sort((a,b)=>nm(a).localeCompare(nm(b))))btn(h,nm(v)+" · "+v.id+" · "+nm(ds.get(v.district))+" / "+nm(ts.get(v.taluka)),()=>selectVillage(v.id));
   return;
 }
 const v=vs.get(selected),r=e(v.id);h.append(node("div",label(r.status),"status "+(r.status==="review"?"warning":r.status)));
 fact(h,txt("Village","ગામ"),nm(v));fact(h,"LGD",v.id);fact(h,txt("District · LGD subdistrict","જિલ્લો · LGD ઉપજિલ્લો"),nm(ds.get(v.district))+" · "+nm(ts.get(v.taluka)));fact(h,txt("Recorded village status","નોંધાયેલ ગામ સ્થિતિ"),({Inhabitant:txt("Inhabited","વસવાટવાળું"),"Un-Inhabitant":txt("Uninhabited","બિનવસવાટવાળું"),Forest:txt("Forest","વન")})[v.status]||v.status);
 if(v.census2011)fact(h,txt("Census 2011 code","2011 વસ્તી ગણતરી કોડ"),v.census2011);
 for(const s of ["soi","nwdp"]){const a=r[s];fact(h,s==="soi"?"SOI · 2024":"NWDP · "+txt("2025 catalogue","2025 સૂચિ"),!a.features?txt("No exact code","કોડનો સીધો મેળ નથી"):fmt(a.features)+" · "+(a.strict?txt("Strict historical match","કડક ઐતિહાસિક મેળ"):a.valid?txt("Valid geometry, review needed","માન્ય ભૂમિતિ, તપાસ જરૂરી"):txt("Invalid/empty geometry","અમાન્ય/ખાલી ભૂમિતિ")));}
 if(r.previousCandidate)fact(h,txt("Earlier name/alias review","પહેલાંની નામ/ઉપનામ તપાસ"),txt("Candidate only; not linked to current geometry","માત્ર સંભવિત મેળ; હાલની ભૂમિતિ સાથે જોડાયેલ નથી"));
 if(r.coastalCandidateCount)fact(h,txt("NCSCM coastal candidate","NCSCM તટીય સંભવિત મેળ"),fmt(r.coastalCandidateCount)+" "+txt("candidate features","સંભવિત ભૂમિતિ")+" · "+fmt(r.coastalSameParentCount)+" "+txt("exact parent-name matches; not verified","મૂળ એકમના નામનો મેળ; ચકાસેલ નથી"));
 fact(h,txt("Development block","વિકાસ બ્લોક"),(D.blockLinks[v.id]||[]).map(id=>nm(blocks.get(id))).join(" · ")||txt("No context-validated link","સંદર્ભ-ચકાસેલ જોડાણ નથી"));
 const gl=D.gpLinks[v.id]||[];fact(h,txt("Gram Panchayat relationships","ગ્રામ પંચાયત સંબંધો"),gl.length?fmt(gl.length):txt("No recorded link","નોંધાયેલ જોડાણ નથી"));for(const id of gl){let g=gps.get(id),n=(links.get(id)||[]).length;btn(h,nm(g)+" · "+id+" · "+fmt(n)+" "+txt("linked villages","જોડાયેલા ગામ")+(n>1?" · "+txt("Group candidate","સમૂહ ઉમેદવાર"):""),()=>selectGp(id));}
}
function list(){
 const arr=results(),pages=Math.max(1,Math.ceil(arr.length/25));page=Math.min(page,pages-1);$("listTitle").textContent=mode==="village"?txt("Village records","ગામની નોંધો"):txt("Gram Panchayats","ગ્રામ પંચાયતો");$("listCount").textContent=fmt(arr.length)+" "+txt("records","નોંધો");$("page").textContent=(page+1)+" / "+pages;$("prev").disabled=page===0;$("next").disabled=page===pages-1;
 $("villageList").replaceChildren(...(arr.length?arr.slice(page*25,page*25+25).map(v=>{
 const b=node("button",nm(v),"vrow"+(selected===v.id?" current":""));b.type="button";b.dataset.id=v.id;b.setAttribute("aria-pressed",String(selected===v.id));b.append(node("small",v.id+" · "+(mode==="village"?nm(ds.get(v.district))+" / "+nm(ts.get(v.taluka))+" · "+label(e(v.id).status):fmt((links.get(v.id)||[]).length)+" "+txt("linked villages","જોડાયેલા ગામ"))));b.onclick=()=>mode==="village"?selectVillage(v.id):selectGp(v.id);return b;}):[node("p",txt("No matching records. Try clearing filters or search by LGD code.","મેળ ખાતી નોંધ નથી. ફિલ્ટર દૂર કરો અથવા LGD કોડથી શોધો."),"note")]));
}
function metrics(){
 $("metrics").replaceChildren(...[[D.districts.length,txt("Districts","જિલ્લાઓ")],[D.talukas.length,txt("LGD subdistricts","LGD ઉપજિલ્લા")],[D.villages.length,txt("Village records","ગામ નોંધો")],[D.gps.length,txt("Gram Panchayats","ગ્રામ પંચાયતો")],[D.groupCount,txt("Group GP candidates","સમૂહ ગ્રામ પંચાયત ઉમેદવાર")]].map(([n,l])=>{const b=node("div","","metric");b.append(node("strong",fmt(n)),node("span",l));return b;}));
 $("evCards").replaceChildren(...statusKeys.map(s=>{const b=node("button","","status-card");b.type="button";b.dataset.state=s;b.append(node("strong",fmt(D.counts[s]||0)),node("span",label(s)));b.onclick=()=>{mode="village";district=taluka=selected=query="";filter=s;$("search").value="";page=0;render();$("mode").focus()};return b;}));
}
const cover=new Map();for(const v of D.villages){if(!cover.has(v.district))cover.set(v.district,Object.fromEntries(statusKeys.map(s=>[s,0])));cover.get(v.district)[e(v.id).status]++;}
function coverage(){const h=$("coverage");h.replaceChildren(...[...D.districts].sort((a,b)=>nm(a).localeCompare(nm(b))).map(d=>{const r=node("div","","covrow"),b=node("button",nm(d)),bar=node("div","","bar"),c=cover.get(d.id)||Object.fromEntries(statusKeys.map(s=>[s,0])),total=Object.values(c).reduce((a,b)=>a+b,0);b.type="button";b.onclick=()=>{mode="village";district=d.id;taluka=selected=filter=query="";$("search").value="";page=0;render();$("district").focus()};for(const [s,cls] of statusKeys.map((s,i)=>[s,["good","warn","invalid","candidate","unknown"][i]])){const z=node("div","",cls);z.style.width=(100*c[s]/Math.max(1,total))+"%";bar.append(z)}bar.setAttribute("role","img");bar.setAttribute("aria-label",statusKeys.map(s=>label(s)+": "+fmt(c[s])).join(", "));r.append(b,bar,node("small",fmt(c.strict+c.review+c.invalid)+" / "+fmt(total)));return r;}));}
const mapData={soi,nwdp},cached={};
function indexed(s){
 if(!cached[s])cached[s]=mapData[s].map(p=>({...p,b:M.bounds(p.polys),v:vs.get(p.id)})).filter(p=>p.v&&p.b);
 return cached[s];
}
const canvas=$("map"),ctx=canvas.getContext("2d");
let current=[],visible=[],camera=null,fitCamera=null,scopeKey="",viewportSize=null,renderFrame=0,drag=null,skipClick=false;
function mapText(){
 const sel=mode==="village"&&selected?vs.get(selected):null,has=!!sel&&current.some(p=>p.id===sel.id);
 $("view").textContent=fmt(current.length)+" "+txt("historical features","ઐતિહાસિક ભૂમિતિ")+" · "+fmt(new Set(current.map(p=>p.id)).size)+" "+txt("distinct village codes","અલગ ગામ કોડ");
 $("paletteLegend").textContent=palette==="evidence"?txt("Evidence colour: green = strict historical match; gold = review needed. Red = selection.","પુરાવાનો રંગ: લીલો = કડક ઐતિહાસિક મેળ; સોનેરી = તપાસ જરૂરી; લાલ = પસંદગી."):txt("Colours group historical village polygons by current LGD "+(palette==="district"?"district":"subdistrict")+" links, not independent administrative boundaries. Red = selected village.","રંગો ઐતિહાસિક ગામ પોલિગોનને હાલના LGD "+(palette==="district"?"જિલ્લા":"ઉપજિલ્લા")+" સંબંધ પ્રમાણે જૂથ કરે છે, સ્વતંત્ર વહીવટી સીમા નથી. લાલ = પસંદ કરેલું ગામ.");
 $("evidenceLegend").hidden=palette!=="evidence";
 $("mapStatus").textContent=source==="soi"?txt("DBF edition: 11 Dec 2024","DBF આવૃત્તિ: 11 ડિસેમ્બર 2024"):txt("2025 catalogue; geometry date unspecified","2025 સૂચિ; ભૂમિતિની તારીખ નિર્દિષ્ટ નથી");
 $("mapContext").textContent=[district?nm(ds.get(district)):txt("Gujarat","ગુજરાત"),taluka?nm(ts.get(taluka)):"",sel?nm(sel):""].filter(Boolean).join(" › ");
 $("mapSelection").textContent=mode==="gp"&&selected?txt("Gram Panchayat geometry is not shown or inferred. Use linked villages to inspect their separate evidence.","ગ્રામ પંચાયત ભૂમિતિ દર્શાવી કે અનુમાનિત નથી. અલગ પુરાવા જોવા જોડાયેલા ગામ પસંદ કરો."):sel&&!has?txt("Selected village has no renderable polygon in this source. Its LGD record remains available. Try the other source or consult official maps.","પસંદ કરેલા ગામનો આ સ્રોતમાં દર્શાવી શકાય તેવો પોલિગોન નથી. LGD નોંધ ઉપલબ્ધ છે. બીજા સ્રોત અથવા અધિકૃત નકશા જુઓ."):"";
 $("focusVillage").disabled=!has;
 $("fitMap").disabled=!fitCamera;
 $("zoomIn").disabled=!camera||!fitCamera||camera.scale>=fitCamera.scale*64;
 $("zoomOut").disabled=!camera||!fitCamera||camera.scale<=fitCamera.scale*.66;
 $("zoomLevel").textContent=camera&&fitCamera?txt("Zoom","ઝૂમ")+" "+(camera.scale/fitCamera.scale).toFixed(1)+"×":"";
}
function worldPath(p){
 if(p.path)return p.path;
 const pt=new Path2D();for(const poly of p.polys)for(const ring of poly){for(let i=0;i<ring.length;i++){const [x,y]=ring[i];i?pt.lineTo(x,y):pt.moveTo(x,y)}pt.closePath()}
 p.path=pt;return pt;
}
const colors=["#73c0a6","#94c6e3","#dfb26b","#a7b5e3","#8ebd77","#e7a898","#69b3bc","#d0b9e5","#b8ce86","#e2c49c","#8dafd9","#c39ab7","#75a99b","#9bd2bd","#b5afd5","#e1a5b1","#82c5d2"];
function groupColor(code){let n=0;for(const c of String(code))n=(n*31+c.charCodeAt(0))>>>0;return colors[n%colors.length];}
function draw(force=false){
 const W=Math.max(200,Math.round(canvas.clientWidth)),H=Math.max(200,Math.round(canvas.clientHeight)),px=Math.min(2,window.devicePixelRatio||1),sel=mode==="village"?selected:"",scope=[source,district,taluka].join("|");
 if(scope!==scopeKey||!viewportSize||W!==viewportSize.w||H!==viewportSize.h){
  current=indexed(source).filter(p=>scopeVillage(p.v));fitCamera=M.fit(M.extent(current),W,H);camera=fitCamera?{...fitCamera}:null;scopeKey=scope;viewportSize={w:W,h:H};
 }
 const key=[scope,sel,W,H,px,camera?.cx,camera?.cy,camera?.scale,gu,palette].join("|");
 if(!force&&key===lastDraw){mapText();return}lastDraw=key;$("tip").hidden=true;
 if(canvas.width!==Math.round(W*px))canvas.width=Math.round(W*px);
 if(canvas.height!==Math.round(H*px))canvas.height=Math.round(H*px);
 ctx.setTransform(px,0,0,px,0,0);ctx.clearRect(0,0,W,H);mapText();
 if(!camera){visible=[];ctx.fillStyle="#536962";ctx.font="14px system-ui";ctx.fillText(txt("No renderable features in this source","આ સ્રોતમાં દર્શાવી શકાય તેવી ભૂમિતિ નથી"),12,30,W-24);return;}
 const view=M.viewport(camera,W,H),s=camera.scale;
 visible=current.filter(p=>M.intersect(p.b,view));
 ctx.setTransform(px*s,0,0,-px*s,px*(W/2-camera.cx*s),px*(H/2+camera.cy*s));
 for(const p of visible){
  const path=worldPath(p);ctx.fillStyle=palette==="evidence"?(e(p.id)[source].strict?"#71b7a0":"#e6b862"):groupColor(p.v[palette==="district"?"district":"taluka"]);ctx.fill(path,"evenodd");ctx.strokeStyle="#365a57";ctx.lineWidth=(taluka?.8:.25)/s;ctx.stroke(path);
 }
 if(sel)for(const p of visible.filter(p=>p.id===sel)){const path=worldPath(p);ctx.fillStyle="#d86143";ctx.fill(path,"evenodd");ctx.strokeStyle="#863520";ctx.lineWidth=2/s;ctx.stroke(path);}
}
function point(ev){const r=canvas.getBoundingClientRect();return [ev.clientX-r.left,ev.clientY-r.top]}
function hit(ev){
 if(!camera||!visible.length)return {feature:null,ambiguous:false};
 const [x,y]=point(ev),{w,h}=viewportSize;if(x<0||y<0||x>=w||y>=h)return {feature:null,ambiguous:false};
 return M.hit(visible,...M.worldAt(camera,w,h,x,y));
}
function scheduledDraw(){if(!renderFrame)renderFrame=requestAnimationFrame(()=>{renderFrame=0;draw()})}
function boundedZoom(f){if(!camera||!fitCamera)return;camera=M.zoom(camera,f,fitCamera.scale*.66,fitCamera.scale*64);draw()}
function changePan(x,y){if(!camera)return;camera=M.pan(camera,x,y);draw()}
$("zoomIn").onclick=()=>boundedZoom(1.5);$("zoomOut").onclick=()=>boundedZoom(1/1.5);
$("fitMap").onclick=()=>{if(fitCamera)camera={...fitCamera};draw(true)};
$("focusVillage").onclick=()=>{if(!selected||mode!=="village"||!fitCamera)return;const b=M.extent(current.filter(p=>p.id===selected));if(!b)return;camera=M.fit(b,viewportSize.w,viewportSize.h,48);camera.scale=Math.min(camera.scale,fitCamera.scale*64);draw(true)};
canvas.onpointerdown=ev=>{if(!ev.isPrimary||ev.button!==0||!camera)return;const [x,y]=point(ev);skipClick=false;drag={x,y,initial:{...camera},moved:false,id:ev.pointerId};canvas.setPointerCapture?.(ev.pointerId)};
canvas.onpointermove=ev=>{
 if(drag&&drag.id===ev.pointerId){
  const [x,y]=point(ev),dx=x-drag.x,dy=y-drag.y;
  if(drag.moved||Math.hypot(dx,dy)>5){drag.moved=true;canvas.classList?.add("is-panning");camera=M.pan(drag.initial,dx,dy);$("tip").hidden=true;scheduledDraw();return;}
 }
 const result=hit(ev),p=result.feature;
 $("tip").hidden=!(p||result.ambiguous);
 if(result.ambiguous)$("tip").textContent=txt("Overlapping historical polygons or a shared edge. Choose the record in the directory.","એકબીજા પર આવતાં ઐતિહાસિક પોલિગોન અથવા સામાન્ય કિનારી. ડિરેક્ટરીમાંથી નોંધ પસંદ કરો.");
 else if(p)$("tip").textContent=nm(p.v)+" · "+p.id+" · "+nm(ds.get(p.v.district))+" / "+nm(ts.get(p.v.taluka))+" · "+(e(p.id)[source].strict?txt("Strict historical","કડક ઐતિહાસિક"):txt("Review needed","તપાસ જરૂરી"));
};
function endDrag(ev){if(!drag||drag.id!==ev.pointerId)return;skipClick=drag.moved;drag=null;canvas.classList?.remove("is-panning");if(skipClick)draw()}
canvas.onpointerup=endDrag;canvas.onpointercancel=endDrag;canvas.onpointerleave=()=>{$("tip").hidden=true};
canvas.onclick=ev=>{
 if(skipClick){skipClick=false;return;}
 const p=hit(ev).feature;if(!p)return;
 if(!district||!taluka){mode="village";selected=filter=query="";$("search").value="";page=0;if(!district)district=p.v.district;else taluka=p.v.taluka;render();}
 else selectVillage(p.id);
};
canvas.onkeydown=ev=>{
 const k=ev.key;if(!["ArrowLeft","ArrowRight","ArrowUp","ArrowDown","+","=","-","Home"].includes(k))return;
 ev.preventDefault();if(k==="+"||k==="=")boundedZoom(1.5);else if(k==="-")boundedZoom(1/1.5);else if(k==="Home")$("fitMap").onclick();else changePan(k==="ArrowLeft"?80:k==="ArrowRight"?-80:0,k==="ArrowUp"?80:k==="ArrowDown"?-80:0);
};
function render(){document.documentElement.lang=gu?"gu":"en";for(const [id,w] of Object.entries(words))$(id).textContent=w[gu];$("lang").textContent=gu?"English":"ગુજરાતી";$("home").href="index.html"+(gu?"?lang=gu":"");$("zoomIn").setAttribute("aria-label",txt("Zoom in","ઝૂમ વધારો"));$("zoomOut").setAttribute("aria-label",txt("Zoom out","ઝૂમ ઘટાડો"));canvas.setAttribute("aria-label",txt("Historical village geometry; use filters and results for keyboard access","ઐતિહાસિક ગામ ભૂમિતિ; કીબોર્ડ માટે ફિલ્ટર અને પરિણામ ઉપયોગ કરો"));selectors();metrics();detail();list();coverage();draw();}
$("mode").onchange=a=>{mode=a.target.value;selected=filter=query="";$("search").value="";page=0;render()};$("district").onchange=a=>{district=a.target.value;taluka=selected="";page=0;render()};$("taluka").onchange=a=>{taluka=a.target.value;if(taluka)district=ts.get(taluka).district;selected="";page=0;render()};$("filter").onchange=a=>{filter=a.target.value;selected="";page=0;render()};$("search").oninput=a=>{query=a.target.value;selected="";page=0;detail();list();draw()};$("reset").onclick=()=>{mode="village";district=taluka=filter=selected=query="";source="soi";palette="district";scopeKey="";$("search").value="";page=0;render()};$("lang").onclick=()=>{gu=1-gu;render()};$("mapSource").onchange=a=>{source=a.target.value;draw()};$("mapPalette").onchange=a=>{palette=a.target.value;draw()};$("prev").onclick=()=>{page--;list()};$("next").onclick=()=>{page++;list()};let resize;new ResizeObserver(()=>{clearTimeout(resize);resize=setTimeout(()=>draw(),100)}).observe(canvas.parentElement);render();
};
