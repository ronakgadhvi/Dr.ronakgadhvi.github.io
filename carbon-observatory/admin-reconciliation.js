/* Current-directory navigation on the existing historical atlas. */
(function(){
"use strict";
window.initGCOAdminOverlay=function({map,right,heading,el,onHistoricalDistrictChange}){
 const panel=document.createElement("section");panel.id="adminCurrentProfile";panel.hidden=true;right.insertBefore(panel,heading);
 const layerSelect=el("adminOverlay"),districtSelect=el("adminDistrict"),talukaSelect=el("adminTaluka"),villageSelect=el("adminVillage"),status=el("adminStatus");
 const api=window.GCOAdmin,cache=new Map();let manifest,audit,dir,adminLayer,selectedLayer,seq=0,features=[],ready=false,themeEpoch=0;
 map.createPane("newAdmin");map.getPane("newAdmin").style.zIndex=625;
 const normalize=x=>String(x||"").toLowerCase().replace(/[^a-z]/g,"").replace(/^ahmadabad$/,"ahmedabad").replace(/^kutch$/,"kachchh").replace(/^aravalli$/,"arvalli").replace(/^sabarkantha$/,"sabarkantha").replace(/^dohad$/,"dahod").replace(/^dang$/,"dangs");
 const sorted=xs=>xs.sort((a,b)=>a.name.localeCompare(b.name,"en")||a.code.localeCompare(b.code));
 const option=(x,label)=>new Option(label||x.name,x.code);
 const current=()=>["taluka","village"].includes(layerSelect.value);
 const activeDistrict=()=>dir?.districts.get(districtSelect.value);
 const activeTaluka=()=>dir?.talukas.get(talukaSelect.value);
 const activeVillage=()=>dir?.villages.get(villageSelect.value);
 function removeSelected(){if(selectedLayer)map.removeLayer(selectedLayer);selectedLayer=null}
 function removeLayers(){themeEpoch++;if(adminLayer)map.removeLayer(adminLayer);adminLayer=null;removeSelected();el("adminThemeStatus").replaceChildren();el("map").dataset.environmentTheme=""}
 function info(title,entries,kind,note,context){
  panel.hidden=false;panel.replaceChildren();
  const h=document.createElement("h3");h.textContent=title;panel.append(h);if(context){const host=document.createElement("div");panel.append(host);window.GCOLocationUI.render(host,{...context,lgdDate:audit.directoryDate})}
  const t=document.createElement("table");for(const [k,v] of entries){const tr=t.insertRow();tr.insertCell().textContent=k;tr.insertCell().textContent=v==null||v===""?"Unavailable":String(v)}panel.append(t);
  const links=document.createElement("p");const a=document.createElement("a");a.href="https://lgdirectory.gov.in/";a.textContent="Official LGD";links.append(a," · ");const b=document.createElement("a");b.href=manifest[kind].source;b.textContent="GIS snapshot source";links.append(b," · ");const c=document.createElement("a");c.href="geoatlas-status.html#admin-audit";c.textContent="Coverage and limitations";links.append(c);panel.append(links);
  const p=document.createElement("p");p.textContent=note+" Historical environmental evidence below retains its own selection and geography; Census figures above are historical records linked independently by explicit identifiers; no historical land-cover, carbon or finance values are automatically transferred.";panel.append(p);
 }
 const baseNote="Exact identifier linkage is not legal boundary verification. GIS polygons retain their original geometry; parent assignment is from the indexed LGD snapshot.";
 const dates=kind=>[["LGD indexed snapshot",audit.directoryDate.slice(0,10)],["GIS retrieved",manifest[kind].retrieved+" (retrieval date, not boundary vintage)"]];
 function showDistrict(){
  const d=activeDistrict(),kind=layerSelect.value,x=audit.districts[d.code][kind];
  info(d.name+" — administrative coverage",[["District LGD",d.code],["Talukas linked / indexed",audit.districts[d.code].taluka.mapped+" / "+audit.districts[d.code].taluka.directory],["Villages linked / indexed",audit.districts[d.code].village.mapped+" / "+audit.districts[d.code].village.directory],["Source district files",x.files.length?x.files.join(", "):"None"],...dates(kind)],kind,baseNote+(d.code==="789"?" Vav–Tharad is a reassignment of legacy Banas Kantha geometry, not a surveyed new district outline.":""),{kind:"district",code:d.code,name:d.name});
 }
 function showRecord(record,hit,kind){
  const d=dir.districts.get(record.district),t=kind==="taluka"?record:dir.talukas.get(record.taluka);
  const f=hit?.feature?.properties,match=hit?.match;
  const labels={sameParents:"Code linked; snapshot parent codes agree",talukaChanged:"Code linked; taluka changed",districtChanged:"Code linked; district changed",districtAndTalukaChanged:"Code linked; district and taluka changed"};
  info(record.name+" — LGD "+kind,[["District",d.name+" ("+d.code+")"],["Taluka",t.name+" ("+t.code+")"],...(kind==="village"?[["Village LGD",record.code],["Local-language name",record.localName],["Census 2011 key",record.census+(record.censusUnique?"":" (ambiguous; not a safe Census join)")],["Snapshot Gram Panchayat",f?.gp_name?f.gp_name+" ("+(f.gp_code??"code unavailable")+")":"Unavailable"]]:[]),["Geometry linkage",match?labels[match.status]:"No unambiguous polygon in this indexed reconciliation"],...(f?[["GIS feature name",f.name],["GIS source district",f.district+" ("+f["district LGD"]+")"],...(kind==="village"?[["GIS source taluka",f.sdtname+" ("+f.subdt_lgd+")"]]:[])]:[]),...dates(kind)],kind,baseNote,{kind,code:record.code,name:record.name,record,hit,showGp:kind==="village"?()=>showGp(hit):null});
  if(kind==="taluka"){const b=document.createElement("button");b.textContent="View villages in "+record.name;b.onclick=()=>{layerSelect.value="village";rebuildDistricts(d.code,record.code);loadDistrict()};panel.append(b)}
 }
 function rebuildTalukas(wanted=""){
  talukaSelect.replaceChildren(new Option("All indexed talukas",""));
  if(current()&&activeDistrict())for(const t of sorted([...dir.talukas.values()].filter(t=>t.district===districtSelect.value)))talukaSelect.add(option(t,t.name+" ("+t.code+")"));
  if([...talukaSelect.options].some(x=>x.value===wanted))talukaSelect.value=wanted;
  rebuildVillages();
 }
 function rebuildVillages(wanted=""){
  villageSelect.replaceChildren(new Option("Select indexed village",""));
  if(layerSelect.value==="village"&&activeTaluka())for(const v of sorted([...dir.villages.values()].filter(v=>v.district===districtSelect.value&&v.taluka===talukaSelect.value)))villageSelect.add(option(v,v.name+" ("+v.code+")"));
  if([...villageSelect.options].some(x=>x.value===wanted))villageSelect.value=wanted;
  villageSelect.disabled=!activeTaluka();
 }
 function rebuildDistricts(wanted="",wantedTaluka=""){
  el("adminThemeLabel").hidden=!current();el("adminThemeStatus").hidden=!current();
  districtSelect.replaceChildren(new Option("Select district",""));
  el("adminTalukaLabel").hidden=!current();el("adminVillageLabel").hidden=layerSelect.value!=="village";
  if(!ready||!layerSelect.value)return;
  if(current())for(const d of sorted([...dir.districts.values()]))districtSelect.add(option(d));
  else for(const x of manifest.panchayat.districts)districtSelect.add(new Option(x.name,x.file));
  if([...districtSelect.options].some(x=>x.value===wanted))districtSelect.value=wanted;
  rebuildTalukas(wantedTaluka);
 }
 async function file(name,kind){
  if(!cache.has(name))cache.set(name,fetch("admin-data/"+name).then(r=>{if(!r.ok)throw Error("HTTP "+r.status+" — "+name);return r.json()}).then(g=>{const row=manifest[kind].districts.find(x=>x.file===name);if(!row||!Array.isArray(g.features)||g.features.length!==row.count)throw Error("Manifest mismatch: "+name);return g.features}).catch(e=>{cache.delete(name);throw e}));
  return cache.get(name);
 }
 function chooseFeature(item,layer){
  const kind=layerSelect.value;
  if(current()){
   const r=item.match.record;
   talukaSelect.value=kind==="taluka"?r.code:r.taluka;
   rebuildVillages(kind==="village"?r.code:"");
   drawCurrent();
  }else{
   removeSelected();selectedLayer=L.geoJSON(item.feature,{pane:"selectionOutline",interactive:false,style:{color:"#075985",weight:4,fill:false}}).addTo(map);
   info(item.feature.properties.name||"Selected Gram Panchayat",Object.entries(item.feature.properties),kind,"Gram Panchayat snapshot only; linked village–GP relationships are snapshot evidence only, not current legal jurisdiction.");
   map.fitBounds(layer.getBounds(),{padding:[25,25]});
  }
 }
 const outlineStyle={color:"#075985",weight:1.5,fillColor:"#38bdf8",fillOpacity:.12,dashArray:null};
 async function updateTheme(){
  const e=++themeEpoch,target=adminLayer,mode=el("adminTheme").value,kind=layerSelect.value;
  const status=el("adminThemeStatus");status.replaceChildren();el("map").dataset.environmentTheme="";
  if(!target||!current())return;
  const byFeature=new Map(features.map(x=>[x.feature,x.match?.record]));
  function restore(){target.eachLayer(l=>{l.setStyle(outlineStyle);const tip=document.createElement("span");tip.textContent=byFeature.get(l.feature)?.name||l.feature.properties.name||"Unnamed";l.getTooltip()?.setContent(tip)})}
  restore();if(!mode)return;
  status.textContent="Loading linked thematic data…";
  try{
   const data=await window.GCOEnvironment.thematic(kind,districtSelect.value,audit.directoryDate,audit.geometryRetrieved.village);
   if(e!==themeEpoch||target!==adminLayer)return;
   target.eachLayer(l=>{
    const record=byFeature.get(l.feature);const v=window.GCOEnvironment.symbol(data[record?.code],mode);
    l.setStyle({color:"#325e50",weight:1.1,fillColor:v.color,fillOpacity:v.missing ? .42 : .8,dashArray:v.missing?"3 3":null});
    const tip=document.createElement("span");tip.textContent=(record?.name||"Unnamed")+" · "+v.label;l.getTooltip()?.setContent(tip);
   });
   window.GCOEnvironment.legend(status,mode,kind);el("map").dataset.environmentTheme=mode;
  }catch(err){if(e===themeEpoch){status.textContent="Thematic map unavailable: "+err.message;restore()}}
 }
 function mapFeatures(items){
  removeLayers();
  if(!items.length)return;
  const lookup=new Map(items.map(x=>[x.feature,x]));
  adminLayer=L.geoJSON({type:"FeatureCollection",features:items.map(x=>x.feature)},{pane:"newAdmin",style:{color:"#075985",weight:1.5,fillColor:"#38bdf8",fillOpacity:.12},onEachFeature:(f,l)=>{
   const item=lookup.get(f),tip=document.createElement("span");tip.textContent=item?.match?.record?.name||f.properties.name||"Unnamed";l.bindTooltip(tip,{sticky:true});
   l.on("click",e=>{L.DomEvent.stopPropagation(e);if(item)chooseFeature(item,l)})
  }}).addTo(map);
  if(adminLayer.getBounds().isValid())map.fitBounds(adminLayer.getBounds(),{padding:[25,25]});updateTheme();
 }
 function drawCurrent(){
  const kind=layerSelect.value,d=activeDistrict();if(!d)return;
  const t=activeTaluka(),v=activeVillage(),record=kind==="taluka"?t:v;
  const scoped=features.filter(x=>!t||(kind==="taluka"?x.match.record.code===t.code:x.match.record.taluka===t.code));
  const hit=record?scoped.find(x=>x.match.id===record.code):null;
  mapFeatures(record?(hit?[hit]:[]):scoped);
  if(record)showRecord(record,hit,kind);else if(t&&kind==="village"){
   info(t.name+" — village coverage",[["District",d.name+" ("+d.code+")"],["Taluka LGD",t.code],["Linked village polygons",scoped.length],["Indexed villages",villageSelect.options.length-1],...dates(kind)],kind,baseNote,{kind:"taluka",code:t.code,name:t.name});
  }else showDistrict();
  status.textContent=record&&!hit?"Directory-only / unresolved: no unambiguous polygon for "+record.name+".":(record?1:scoped.length)+" newer polygon features · exact LGD-code links; not current surveyed boundaries.";
 }
 async function loadDistrict(){
  const n=++seq,kind=layerSelect.value;removeLayers();features=[];panel.hidden=true;
  if(!kind){status.textContent="Historical selection only.";return}
  if(!ready){status.textContent="Loading administrative reconciliation…";return}
  if(!districtSelect.value){status.textContent="Select a district.";if(current()){panel.hidden=false;panel.replaceChildren();const host=document.createElement("div");panel.append(host);window.GCOLocationUI.render(host,{kind:"state",name:"Gujarat",lgdDate:audit.directoryDate})}return}
  status.textContent="Loading linked administrative polygons…";
  try{
   if(current()){
    const d=activeDistrict(),expected=audit.districts[d.code][kind];
    const all=(await Promise.all(expected.files.map(x=>file(x,kind)))).flat();if(n!==seq)return;
    features=all.map(feature=>({feature,match:api.match(kind,feature.properties,dir,audit.layers[kind].duplicateCodes)})).filter(x=>x.match.record?.district===d.code);
    if(features.length!==expected.mapped)throw Error("Audited feature count mismatch; regenerate reconciliation");
    drawCurrent();
   }else{
    const all=await file(districtSelect.value,kind);if(n!==seq)return;
    features=all.map(feature=>({feature}));mapFeatures(features);
    info(districtSelect.selectedOptions[0].textContent+" — Gram Panchayat snapshot",[["Source polygons",features.length],["GIS retrieved",manifest[kind].retrieved]],kind,"The Gram Panchayat layer uses 33 source district groups; village links are available in the LGD location intelligence profile, not a verified current legal hierarchy.");
    status.textContent=features.length+" newer polygon features · snapshot Gram Panchayats; not current LGD hierarchy.";
   }
  }catch(e){if(n===seq){removeLayers();features=[];panel.hidden=true;status.textContent="Administrative overlay unavailable: "+e.message}}
 }
 async function showGp(hit){
  const p=hit?.feature?.properties;if(!p)return;
  const gp=api.code(p.gp_code),district=api.code(p["district LGD"]),name="panchayat-"+district+".geojson";
  if(!gp||!manifest.panchayat.districts.some(x=>x.file===name))return;
  layerSelect.value="panchayat";rebuildDistricts(name);await loadDistrict();
  if(layerSelect.value!=="panchayat"||districtSelect.value!==name)return;
  const matches=features.filter(x=>api.code(x.feature.properties["LGD identifier"])===gp);
  if(matches.length===1)chooseFeature(matches[0],L.geoJSON(matches[0].feature));
 }
 function historicalDistrict(){
  if(!ready||!layerSelect.value)return;
  const name=el("district").value;
  const match=[...districtSelect.options].find(o=>normalize(o.textContent)===normalize(name)&&o.value);
  if(match){districtSelect.value=match.value;rebuildTalukas();loadDistrict()}
 }
 layerSelect.onchange=()=>{const old=districtSelect.value,t=talukaSelect.value;rebuildDistricts(old,t);if(!districtSelect.value){const match=[...districtSelect.options].find(o=>normalize(o.textContent)===normalize(el("district").value)&&o.value);if(match){districtSelect.value=match.value;rebuildTalukas()}}loadDistrict()};
 el('adminExplore').onclick=()=>{layerSelect.value='taluka';layerSelect.onchange()};
 districtSelect.onchange=()=>{rebuildTalukas();loadDistrict()};
 talukaSelect.onchange=()=>{rebuildVillages();loadDistrict()};
 villageSelect.onchange=()=>loadDistrict();
 el("adminTheme").onchange=updateTheme;
 onHistoricalDistrictChange(historicalDistrict);
 Promise.all(["admin-data/manifest.json","admin-data/reconciliation.json","lgd-screening.json"].map(url=>fetch(url).then(r=>{if(!r.ok)throw Error(url+" HTTP "+r.status);return r.json()}))).then(([m,a,d])=>{
  manifest=m;audit=a;dir=api.directory(d);
  if(a.version!==1||a.directoryDate!==d.date||a.directorySourceRows!==d.records||a.districtCount!==dir.districts.size||["taluka","village"].some(k=>a.geometryRetrieved[k]!==m[k].retrieved||a.layers[k].features!==m[k].source_rows-m[k].skipped))throw Error("Reconciliation not current with source files");
  ready=true;rebuildDistricts();status.textContent=a.districtCount+" LGD districts in indexed snapshot; choose a layer. Historical and linked administrative geography are separate.";if(layerSelect.value)historicalDistrict();
 }).catch(e=>status.textContent="Administrative reconciliation unavailable: "+e.message);
};
})();
