/* V7.2 visual location evidence: references travel with every indicator. */
(function(){
"use strict";
const officialLGD="https://lgdirectory.gov.in/downloadDirectory.do";
const censusFinder="https://censusindia.gov.in/census.website/data/population-finder";
const pinSource="https://data.gov.in/resource/local-government-directory-lgd-villages-pin-codes";
const fmt=n=>Number(n).toLocaleString("en-IN",{maximumFractionDigits:1});
const pct=(n,d)=>d>0?100*n/d:null;
const make=(tag,text,cls)=>{const e=document.createElement(tag);if(text!=null)e.textContent=text;if(cls)e.className=cls;return e};
const link=(url,label)=>{const a=make("a",label);a.href=url;return a};
const line=(parent,parts)=>{const p=make("p",null,"gco-evidence-source");for(const x of parts)p.append(x);parent.append(p)};
const card=(label,value)=>{const x=make("div",null,"gco-evidence-metric");x.append(make("span",label),make("strong",value));return x};
const heading=(host,title)=>host.append(make("h4",title,"gco-evidence-heading"));
const dataCache=new Map();
const json=url=>{if(!dataCache.has(url))dataCache.set(url,fetch(url).then(r=>{if(!r.ok)throw Error(url+" unavailable");return r.json()}).catch(e=>{dataCache.delete(url);throw e}));return dataCache.get(url)};
function bar(host,label,n,d,color,unit=""){
 const p=pct(n,d),row=make("div",null,"gco-evidence-bar"),h=make("div",null,"gco-evidence-bar-head");h.append(make("span",label),make("b",p===null?"Unavailable":fmt(n)+" / "+fmt(d)+(unit?" "+unit:"")+" · "+fmt(p)+"%"));const track=make("div",null,"gco-evidence-track"),fill=make("div",null,"gco-evidence-fill "+color);fill.style.width=(p===null?0:Math.max(0,Math.min(100,p)))+"%";track.append(fill);row.append(h,track);host.append(row);
}
function citations(host,catalogs){
 if(catalogs.length===1){line(host,["Official district source: ",link("https://censusindia.gov.in/nada/index.php/catalog/"+encodeURIComponent(catalogs[0]),"PCA "+catalogs[0])]);return}
 const d=make("details",null,"gco-citations"),s=make("summary","Census 2011 source catalogue"+(catalogs.length!==1?"s":"")+" ("+catalogs.length+")");d.append(s);const p=make("div",null,"gco-citation-list");
 for(const id of catalogs)p.append(link("https://censusindia.gov.in/nada/index.php/catalog/"+encodeURIComponent(id),"PCA "+id));d.append(p);host.append(d);
}
function renderCoverage(host,g,ev){
 heading(host,"Evidence coverage");
 const cards=make("div",null,"gco-evidence-grid");cards.append(card("Indexed villages",fmt(g.indexed)),card("Linked GP codes",fmt(g.gpCodes)));host.append(cards);
 bar(host,"Village GIS",g.mapped,g.indexed,"blue","villages");
 bar(host,"Census 2011 matched",g.census.linked,g.indexed,"green","villages");
 bar(host,"GP snapshot linked",g.gpLinked,g.indexed,"gold","villages");
 line(host,[link(officialLGD,"LGD · "+ev.lgdDate.slice(0,10))," · ",link("https://github.com/ramSeraph/indian_admin_boundaries/releases","NIC-derived GIS · retrieved "+ev.gisRetrieved.village),". Geometry and GP links are snapshot evidence, not current legal boundaries."]);
}
function demographic(host,g,ev,context,censusRow,censusState){
 heading(host,"Historical demographics · 2011");
 const n=g.census.linked;
 if(n===0){host.append(make("p",censusState==="nameReview"?"Census code exists but village name differs. Withheld pending review.":censusState==="ambiguous"?"Ambiguous Census identifier. No automatic match.":"No verified Census village record for this selection.","gco-evidence-warn"));if(censusRow){line(host,["Historical Census name: "+censusRow.name+" · ",link("https://censusindia.gov.in/nada/index.php/catalog/"+censusRow.catalog,"Official PCA catalogue")]);}else line(host,[link(censusFinder,"Official Census population finder")]);return}
 const val=k=>g.sums[ev.censusFields.indexOf(k)],pop=val("TOT_P"),hh=val("No_HH"),workers=val("TOT_WORK_P"),lit=val("P_LIT"),age7=pop-val("P_06"),cult=val("MAIN_CL_P")+val("MARG_CL_P"),lab=val("MAIN_AL_P")+val("MARG_AL_P");
 const metrics=make("div",null,"gco-evidence-grid");metrics.append(card("Population",fmt(pop)),card("Households",fmt(hh)),card("Cultivators",fmt(cult)),card("Agricultural labourers",fmt(lab)));host.append(metrics);
 const contextNote=context.kind==="village"?"Historical Census village record; not a current population estimate.":"Sum of "+fmt(n)+" matched historical village records in the indexed LGD selection. Excludes towns and unresolved villages; not a historical or current district/taluka total.";
 host.append(make("p",contextNote,"gco-evidence-note"));
 const chart=make("div",null,"gco-evidence-chart");const male=val("TOT_M"),female=val("TOT_F");
 if(pop>0){const t=make("div",null,"gco-evidence-stacked");for(const [v,color] of [[male,"blue"],[female,"rose"]]){const b=make("span",null,color);b.style.width=(v/pop*100)+"%";t.append(b)}chart.append(make("div","Population by sex","gco-evidence-bar-title"),t,make("div","Male "+fmt(male)+" · Female "+fmt(female),"gco-evidence-note"))}
 bar(chart,"Literacy (age 7+)",lit,age7,"green");
 bar(chart,"Worker participation",workers,pop,"blue");
 host.append(chart);
 const review=g.indexed-n;if(review>0)host.append(make("p",fmt(review)+" indexed villages not included: "+fmt(g.census.nameReview)+" name differences, "+fmt(g.census.ambiguous)+" ambiguous keys, "+fmt(g.census.absent)+" not found, "+fmt(g.census.invalid)+" invalid records.","gco-evidence-warn"));
 line(host,[link(censusFinder,"Registrar General & Census Commissioner, India · Primary Census Abstract 2011"),". Workers are not unique farm holdings, landowners or current beneficiaries."]);citations(host,g.catalogs);
}
function villageGroup(ctx,ev,census){
 const r=ctx.record,m=window.GCOLocationEvidence.censusMatch(r,census),g={indexed:1,mapped:ctx.hit?1:0,gpLinked:0,gpCodes:0,census:{linked:0,nameReview:0,ambiguous:0,absent:0,invalid:0},sums:ev.censusFields.map(()=>0),catalogs:[]};
 g.census[m.status]=1;if(m.status==="linked"){g.sums=m.row.values;g.catalogs=[m.row.catalog]}
 const p=ctx.hit?.feature?.properties;const gpState=!ctx.hit?"noVillagePolygon":ev.gpIssues[r.code]||"linked";if(gpState==="linked"){g.gpLinked=1;g.gpCodes=1}return {g,m,gpState,p};
}
function gpInfo(host,g,ev,ctx,v){
 heading(host,"Gram Panchayat & postal evidence");
 if(ctx.kind==="village"){
  const labels={linked:"Unique GP code & snapshot feature agree",missingGP:"No GP identifier on village snapshot",gpNotInSnapshot:"GP code not found in GP snapshot",multipleGpPolygons:"GP code has multiple snapshot features; no unique polygon link",sourceDistrictMismatch:"GP and village source district differ; withheld",nameMismatch:"GP name differs; withheld",noVillagePolygon:"No unambiguous village polygon"};
  const p=v.p,txt=p?.gp_name?p.gp_name+" · LGD "+(p.gp_code||"unavailable"):"Gram Panchayat unavailable";
  host.append(make("strong",txt,"gco-evidence-gp"),make("p",labels[v.gpState]||"Unresolved","gco-evidence-note"));if(v.gpState==="linked"&&ctx.showGp){const b=make("button","View linked GP polygon");b.type="button";b.onclick=ctx.showGp;host.append(b)}
 }else host.append(make("p",fmt(g.gpLinked)+" indexed villages link to "+fmt(g.gpCodes)+" distinct GP codes with a single matching source feature. Not a census of current Gram Panchayats.","gco-evidence-note"));
 line(host,[link("https://github.com/ramSeraph/indian_admin_boundaries/releases","NIC-derived village / GP snapshot · "+ev.gisRetrieved.panchayat),"."]);
 host.append(make("p","Postal PIN not imported. Official Gujarat preview: 19,067 rows (1 Dec 2026 update); download requires portal login. No PIN inferred from place names.","gco-evidence-warn"));
 line(host,[link(pinSource,"Ministry of Panchayati Raj · LGD villages with PIN codes")," · ",link("https://data.gov.in/Godl","Government Open Data License – India")]);
}
async function render(host,context){
 host.classList.add("gco-evidence");host.append(make("p","Loading cited location evidence…","gco-evidence-note"));
 try{
  const ev=await json("admin-data/location-evidence.json");if(!host.isConnected)return;if(ev.version!==1||ev.lgdDate!==context.lgdDate)throw Error("Evidence snapshot is not aligned with directory");
  let g,v;
  if(context.kind==="village"){const census=await json("census-screening.json");if(census.year!==ev.censusYear)throw Error("Census year mismatch");v=villageGroup(context,ev,census);g=v.g}
  else g=context.kind==="taluka"?ev.talukas[context.code]:context.kind==="district"?ev.districts[context.code]:ev.state;
  if(!g)throw Error("No evidence group");if(!host.isConnected)return;host.replaceChildren();
  const banner=make("div",null,"gco-evidence-banner");banner.append(make("span",context.kind==="state"?"ADMINISTRATIVE COVERAGE":"SOURCE YEARS"),make("strong",context.kind==="state"?"Gujarat":"Census 2011 · LGD 2026"));host.append(banner);
  renderCoverage(host,g,ev);const env=make("div");host.append(env);window.GCOEnvironment.render(env,{...context,indexed:g.indexed,geometryRetrieved:ev.gisRetrieved.village});demographic(host,g,ev,context,v?.m.row,v?.m.status);gpInfo(host,g,ev,context,v);
 }catch(e){if(host.isConnected)host.replaceChildren(make("p","Location evidence unavailable: "+e.message,"gco-evidence-warn"))}
}
async function stateCoverage(host){
 try{const [ev,recon]=await Promise.all([json("admin-data/location-evidence.json"),json("admin-data/reconciliation.json")]);if(ev.lgdDate!==recon.directoryDate)throw Error("Snapshot mismatch");host.classList.add("gco-evidence","gco-evidence-state");host.replaceChildren();renderCoverage(host,ev.state,ev);
  const grid=make("div",null,"gco-evidence-grid");grid.append(card("2011 village records",fmt(ev.censusSourceVillages)),card("GP snapshot features",fmt(ev.gpAudit.features)),card("Unique GP-feature codes",fmt(ev.gpAudit.singleFeatureCodes)),card("Name differences withheld",fmt(ev.state.census.nameReview)));host.append(grid);
  const details=make("details",null,"gco-citations");details.append(make("summary","Compare all 34 indexed districts"));
  for(const [code,d] of Object.entries(recon.districts).sort((a,b)=>a[1].name.localeCompare(b[1].name))){const g=ev.districts[code],item=make("div",null,"gco-district-coverage");item.append(make("h4",d.name+" · "+fmt(g.indexed)+" indexed villages"));bar(item,"Village GIS",g.mapped,g.indexed,"blue");bar(item,"Census match",g.census.linked,g.indexed,"green");bar(item,"GP link",g.gpLinked,g.indexed,"gold");details.append(item)}
  host.append(details);line(host,[link("admin-data/location-evidence.json","Download machine-readable audit")," · ",link(censusFinder,"Census source")," · ",link(pinSource,"PIN source")]);
 }catch(e){host.textContent="Evidence visualization unavailable: "+e.message}
}
window.GCOLocationUI={render,stateCoverage};
})();
