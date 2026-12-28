/* V7.3 spatial evidence on the exact linked village polygons, not historical geographic transfers. */
(function(){
"use strict";
const classes=[
 [10,"Tree cover","#006400"],[20,"Shrubland","#ffbb22"],[30,"Grassland","#ffff4c"],[40,"Cropland","#f096ff"],[50,"Built-up","#fa0000"],[60,"Bare / sparse vegetation","#b4b4b4"],[70,"Snow and ice","#f0f0f0"],[80,"Permanent water","#0064c8"],[90,"Herbaceous wetland","#0096a0"],[95,"Mangroves","#00cf75"],[100,"Moss and lichen","#fae6a0"]
];
const fmt=n=>Number(n).toLocaleString("en-IN",{maximumFractionDigits:1});
const ha=n=>fmt(n/100)+" ha", total=g=>g.classHa.reduce((a,b)=>a+b,0),percent=(n,d)=>d?100*n/d:0;
const make=(tag,text,cls)=>{const e=document.createElement(tag);if(text!=null)e.textContent=text;if(cls)e.className=cls;return e};
const link=(url,label)=>{const a=make("a",label);a.href=url;return a};
const txt=(host,text,cls="gco-env-note")=>host.append(make("p",text,cls));
const cache=new Map(),get=url=>{if(!cache.has(url))cache.set(url,fetch(url).then(r=>{if(!r.ok)throw Error("Data not available ("+r.status+")");return r.json()}).catch(e=>{cache.delete(url);throw e}));return cache.get(url)};
function references(host,m){
 const p=make("p",null,"gco-env-source");
 p.append(link(m.source,"Zanaga et al. (2022) · ESA WorldCover 2021 v200")," · ",link(m.validation,"Validation report")," · ",link(m.license,"CC BY 4.0")," · ",link("geoatlas-status.html#environment-audit","Method and coverage")," · ",link(m.geometrySource,"GIS snapshot source"));
 host.append(p);txt(host,"© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. Derived screening estimates by GCO.");
}
function metric(label,value,cls=""){
 const e=make("div",null,"gco-env-metric "+cls);e.append(make("span",label),make("strong",value));return e;
}
function row(g,i,den){
 const [,label,color]=classes[i],v=g.classHa[i],per=percent(v,den),r=make("div",null,"gco-env-class"),head=make("div",null,"gco-env-class-head"),title=make("span",label),swatch=make("i",null,"gco-env-dot");
 swatch.style.background=color;title.prepend(swatch);head.append(title,make("b",v?ha(v)+" · "+fmt(per)+"%":"Not detected"));const track=make("div",null,"gco-env-track"),fill=make("span");fill.style.background=color;fill.style.width=per+"%";track.append(fill);r.append(head,track);return r;
}
function mapMode(mode){
 const control=document.getElementById("atlasMode");if(!control)return;
 const cover=document.getElementById("cover");if(cover&&!cover.checked)cover.click();
 control.value=mode;control.dispatchEvent(new Event("change"));
}
function opportunity(host,g){
 const details=make("details",null,"gco-env-details");details.append(make("summary","Restoration screening considerations"));
 txt(details,"Mapped cover is evidence for investigation, not an estimate of eligible project area or carbon credits.");
 const items=[
  [3,"Agroforestry and agricultural soil carbon","Verify tenure, crop system, willingness, management history and additionality.","farm"],
  [0,"Tree and forest restoration","Verify actual forest status, degradation, native species and baseline.","forest"],
  [2,"Native grassland restoration","Verify native grassland quality, grazing rights and current use; avoid blanket tree planting.","forest"],
  [9,"Blue carbon","Mapped mangrove extent is not restoration potential. Verify tidal hydrology, elevation, mudflats, land rights and CRZ restrictions.","blue"],
  [8,"Wetland conservation","Check seasonal hydrology, wetland delineation, invasive plants and site protection.","wetland"]
 ];
 for(const [i,title,note,mode] of items){
  const e=make("div",null,"gco-env-opportunity");e.append(make("strong",title),make("span",g.classHa[i]?ha(g.classHa[i])+" mapped "+classes[i][1].toLowerCase():"Not detected by this sample"),make("p",note));
  if(document.getElementById("atlasMode")){const b=make("button","View "+mode+" map", "gco-env-maplink");b.type="button";b.onclick=()=>mapMode(mode);e.append(b)}
  details.append(e);
 }
 const p=make("p",null,"gco-env-source");p.append(link("methodologies.html","Carbon methodologies")," · ",link("decision-support.html","Project decision support"));details.append(p);host.append(details);
}
function groupChart(host,g,m,context){
 const sum=total(g),banner=make("div",null,"gco-env-heading");banner.append(make("span","ESA WORLDCOVER 2021 · SNAPSHOT GIS"),make("h4","Land-cover intelligence"));
 host.append(banner);
 if(!g.classified||!sum){
  txt(host,"No spatially classified village coverage for this selection. Not a zero-area estimate.","gco-env-warning");references(host,m);return;
 }
 const grid=make("div",null,"gco-env-metrics");grid.append(metric("Classified area",ha(sum),"primary"),metric("Cropland",ha(g.classHa[3])),metric("Tree cover",ha(g.classHa[0])),metric("Water + herbaceous wetland + mangroves",ha(g.classHa[7]+g.classHa[8]+g.classHa[9])));host.append(grid);
 const panel=make("div",null,"gco-env-composition"),donut=make("div",null,"gco-env-donut"),segments=[];let cursor=0;
 const sorted=classes.map((_,i)=>i).sort((a,b)=>g.classHa[b]-g.classHa[a]);
 for(const i of sorted){if(!g.classHa[i])continue;const next=cursor+percent(g.classHa[i],sum);segments.push(classes[i][2]+" "+cursor+"% "+next+"%");cursor=next}
 donut.style.background="conic-gradient("+segments.join(",")+")";donut.setAttribute("role","img");donut.setAttribute("aria-label",sorted.filter(i=>g.classHa[i]).map(i=>classes[i][1]+" "+fmt(percent(g.classHa[i],sum))+" percent").join(", "));
 const center=make("div",null,"gco-env-donut-center");center.append(make("b",fmt(percent(g.classHa[sorted[0]],sum))+"%"),make("span",classes[sorted[0]][1]));donut.append(center);
 const body=make("div",null,"gco-env-class-list");body.append(make("strong","Composition of classified area"));for(const i of sorted.slice(0,5))body.append(row(g,i,sum));const rest=make("details",null,"gco-env-details");rest.append(make("summary","Remaining classes ("+(classes.length-5)+")"));for(const i of sorted.slice(5))rest.append(row(g,i,sum));body.append(rest);panel.append(donut,body);host.append(panel);
 const denominator=context.kind==="village"?1:context.indexed??g.linked;
 const coverage=make("div",null,"gco-env-coverage");coverage.append(make("strong",fmt(g.classified)+" / "+fmt(denominator)+" indexed villages classified"));const track=make("div",null,"gco-env-track");const fill=make("span");fill.style.width=Math.min(100,percent(g.classified,denominator))+"%";fill.style.background="#187e66";track.append(fill);coverage.append(track,make("p",fmt(g.validCells)+" unique classified grid centres · "+fmt(g.unclassifiedCells)+" unclassified centres","gco-env-note"));host.append(coverage);
 txt(host,context.kind==="village"?"Direct spatial sampling of this linked village polygon.":"Aggregation of non-overlapping sampled cells in linked village polygons grouped by indexed LGD parent. Not an entire district/taluka administrative land-area total.");
 txt(host,"Approx. 100 m sampling of the native 10 m 2021 product. Small or narrow habitats may be missed. No detected samples does not prove absence. Tree cover is not legal forest; cropland is not agroforestry. No current-year or change estimate.");
 if(g.invalid||g.noSample)txt(host,fmt(g.invalid)+" invalid geometry records and "+fmt(g.noSample)+" polygons without usable classified centres withheld.","gco-env-warning");
 references(host,m);opportunity(host,g);
}
function validMeta(m,date,geometryDate){
 if(m.version!==1||m.year!==2021||!Array.isArray(m.classes)||m.classes.join(",")!==classes.map(x=>x[0]).join(",")||m.lgdDate!==date||m.geometryRetrieved!==geometryDate)throw Error("Environmental data vintage mismatch");
}
function villageGroup(m,z,context){
 if(z.version!==1||z.lgdDate!==m.lgdDate||z.district!==context.record.district)throw Error("Village evidence vintage mismatch");
 const r=z.rows[context.code];
 if(!r||!context.hit)return null;
 if(r.length!==13||!r.every(n=>Number.isSafeInteger(n)&&n>=0))throw Error("Village data schema mismatch");
 return {linked:1,classified:r[0]>0?1:0,validCells:r[0],unclassifiedCells:r[1],classHa:r.slice(2),invalid:z.invalid.includes(context.code)?1:0,noSample:!r[0]&&!z.invalid.includes(context.code)?1:0};
}
async function render(host,context){
 host.classList.add("gco-env");host.setAttribute("aria-live","polite");txt(host,"Loading spatial land-cover evidence…");
 try{
  const m=await get("environment-data/summary.json");validMeta(m,context.lgdDate,context.geometryRetrieved);
  let g=context.kind==="state"?m.state:context.kind==="district"?m.districts[context.code]:m.talukas[context.code];
  if(context.kind==="village"){
   const z=await get("environment-data/district-"+context.record.district+".json");
   g=villageGroup(m,z,context);
  }
  if(!host.isConnected)return;host.replaceChildren();
  if(!g){host.append(make("h4","Land-cover intelligence"));txt(host,"No unambiguous linked village geometry; no land-cover value has been assigned.","gco-env-warning");references(host,m);return}
  groupChart(host,g,m,context);
 }catch(e){if(host.isConnected){host.replaceChildren();txt(host,"Environmental evidence unavailable: "+e.message,"gco-env-warning")}}
}
async function stateCoverage(host){
 host.classList.add("gco-env","gco-env-wide");txt(host,"Loading environmental evidence…");
 try{
  const [m,a]=await Promise.all([get("environment-data/summary.json"),get("admin-data/reconciliation.json")]);validMeta(m,a.directoryDate,a.geometryRetrieved.village);
  if(!host.isConnected)return;host.replaceChildren();groupChart(host,m.state,m,{kind:"state",indexed:a.indexedRows});
  const note=make("div",null,"gco-env-method");note.append(metric("Source tiles",fmt(m.tiles.length)),metric("Shared grid centres withheld",fmt(m.overlapCellsWithheld)),metric("Linked GIS polygons",fmt(m.state.linked)),metric("Unlinked indexed villages",fmt(a.indexedRows-m.state.linked)));host.append(note);
  const c=make("section",null,"gco-env-compare");c.append(make("h3","Compare all 34 indexed districts"));txt(c,"Choose a class and a measure. Percentages use each district’s classified village area, not its legal geographic area.");
  const controls=make("div",null,"gco-env-controls"),cl=make("select"),unit=make("select");cl.setAttribute("aria-label","Compare land-cover class");unit.setAttribute("aria-label","Comparison measure");
  for(const [id,label] of classes)cl.add(new Option(label,String(id)));cl.value="40";unit.add(new Option("Share of classified area (%)","share"));unit.add(new Option("Classified hectares (ha)","ha"));
  controls.append(cl,unit);c.append(controls);const chart=make("div",null,"gco-env-district-bars");chart.setAttribute("aria-live","polite");c.append(chart);
  function redraw(){
   const i=classes.findIndex(x=>String(x[0])===cl.value),isShare=unit.value==="share",r=Object.entries(m.districts).map(([id,g])=>({id,name:a.districts[id].name,g,value:isShare?percent(g.classHa[i],total(g)):g.classHa[i]/100})).sort((x,y)=>y.value-x.value||x.name.localeCompare(y.name));
   const max=isShare?100:Math.max(1,...r.map(x=>x.value));chart.replaceChildren();
   for(const x of r){
    const q=make("div",null,"gco-env-district-row"),label=make("span",x.name),bar=make("div",null,"gco-env-track"),fill=make("span");fill.style.background=classes[i][2];fill.style.width=(100*x.value/max)+"%";bar.append(fill);q.append(label,bar,make("b",x.g.classified?(isShare?fmt(x.value)+"%":fmt(x.value)+" ha"):"Unavailable"));chart.append(q)
   }
  }cl.onchange=unit.onchange=redraw;redraw();host.append(c);
  const p=make("p",null,"gco-env-source");p.append(link("environment-data/summary.json","Download spatial audit and class totals")," · ",link("https://github.com/ronakgadhvi/Dr.ronakgadhvi.github.io/blob/main/scripts/gco_environment_extract.py","Reproducible extraction script")," · ",link("https://esa-worldcover.org/en/data-access","Official product documentation"));host.append(p)
 }catch(e){host.replaceChildren();txt(host,"Environmental coverage unavailable: "+e.message,"gco-env-warning")}
}
// Thematic map uses exact-code groups, not the historical raster's masks.
async function thematic(kind,district,date,geometryDate){
 const m=await get("environment-data/summary.json");validMeta(m,date,geometryDate);
 if(kind==="taluka")return m.talukas;
 const z=await get("environment-data/district-"+district+".json");
 if(z.version!==1||z.lgdDate!==m.lgdDate||z.district!==district)throw Error("Thematic data vintage mismatch");
 return Object.fromEntries(Object.entries(z.rows).map(([code,r])=>[code,{classHa:r.slice(2),classified:r[0]>0?1:0}]));
}
const grades=["#f6faf6","#c7e8d5","#7cc5a6","#329579","#07573e"];
function symbol(g,mode){
 if(!g||!g.classified||!total(g))return {color:"#85928d",label:"No classified evidence",missing:true};
 const sum=total(g);
 if(mode==="dominant"){
  const i=classes.map((_,i)=>i).sort((a,b)=>g.classHa[b]-g.classHa[a])[0];
  return {color:classes[i][2],label:"Dominant: "+classes[i][1]+" · "+fmt(percent(g.classHa[i],sum))+"%"};
 }
 const i=classes.findIndex(x=>String(x[0])===mode);
 if(i<0)return {color:"#85928d",label:"Unknown theme",missing:true};
 const share=percent(g.classHa[i],sum),step=share===0?0:share<=25?1:share<=50?2:share<=75?3:4;
 return {color:grades[step],label:classes[i][1]+" · "+fmt(share)+"% of classified area"};
}
function legend(host,mode,kind){
 host.replaceChildren();if(!mode)return;
 const p=make("p",kind==="taluka"?"2021 land cover · linked village samples grouped by taluka; not the full taluka polygon.":"2021 land cover · linked village polygons.","gco-env-note");host.append(p);
 const items=mode==="dominant"?classes.map(x=>[x[1],x[2]]):[["0%",grades[0]],["0–25% (>0)",grades[1]],["25–50%",grades[2]],["50–75%",grades[3]],["75–100%",grades[4]]];
 items.push(["Unavailable","#85928d"]);const grid=make("div",null,"gco-env-map-legend");
 for(const [label,color] of items){const span=make("span",label),dot=make("i",null,"gco-env-dot");dot.style.background=color;span.prepend(dot);grid.append(span)}
 host.append(grid);const a=make("p",null,"gco-env-source");a.append(link("geoatlas-status.html#environment-audit","Source and method")," · Existing satellite background is historical-map context, not the thematic statistics.");host.append(a);
}
window.GCOEnvironment={render,stateCoverage,thematic,symbol,legend};
})();
