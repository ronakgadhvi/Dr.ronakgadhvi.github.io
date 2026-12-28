/* Exact LGD-code reconciliation. No name-based geometry matches. */
(function(root){
"use strict";
function code(x){const s=String(x??"").trim();return /^\d+$/.test(s)&&!/^0+$/.test(s)?s.replace(/^0+/,""):""}

function directory(data){
 const districts=new Map(),talukas=new Map(),villages=new Map(),talukaConflict=new Set(),villageConflict=new Set();
 for(const [census,rs] of Object.entries(data.index))for(const r of rs){
  const d=code(r.district_code),t=code(r.subdistrict_code),v=code(r.village_code);
  if(!d||!t||!v)continue;
  districts.set(d,{code:d,name:r.district_name});
  const previous=talukas.get(t);
  if(previous&&previous.district!==d)talukaConflict.add(t);
  else if(!previous)talukas.set(t,{code:t,name:r.subdistrict_name,district:d});
  if(villages.has(v))villageConflict.add(v);
  else villages.set(v,{code:v,name:r.village_name,district:d,taluka:t,census,censusUnique:rs.length===1,localName:r.local_language_name||"",pesa:r.pesa_status||""});
 }
 for(const key of talukaConflict)talukas.delete(key);
 for(const key of villageConflict)villages.delete(key);
 return {districts,talukas,villages,talukaConflict,villageConflict};
}

function match(kind,props,dir,excluded=[]){
 const id=code(props["LGD identifier"]);if(!id)return {status:"missingCode"};
 if(excluded.includes(id))return {status:"duplicateGeometryCode",id};
 const record=(kind==="taluka"?dir.talukas:dir.villages).get(id);if(!record)return {status:"notInIndex",id};
 if(kind==="village"&&(!dir.talukas.has(record.taluka)||dir.talukas.get(record.taluka).district!==record.district))return {status:"directoryConflict",id};
 const districtChanged=code(props["district LGD"])!==record.district;
 const talukaChanged=kind==="village"&&code(props.subdt_lgd)!==record.taluka;
 return {status:districtChanged?(talukaChanged?"districtAndTalukaChanged":"districtChanged"):(talukaChanged?"talukaChanged":"sameParents"),id,record};
}

function reconcile(data,manifest,files){
 const dir=directory(data);
 const byDistrict=Object.fromEntries([...dir.districts].map(([id,d])=>[id,{name:d.name,taluka:{directory:0,mapped:0,files:[]},village:{directory:0,mapped:0,files:[]}}]));
 for(const r of dir.talukas.values())byDistrict[r.district].taluka.directory++;
 for(const r of dir.villages.values())byDistrict[r.district].village.directory++;
 const layers={};
 for(const kind of ["taluka","village"]){
  const counts=new Map(),summary={features:0,missingGeometry:0,manifestCountMismatches:[],statuses:{sameParents:0,talukaChanged:0,districtChanged:0,districtAndTalukaChanged:0,missingCode:0,duplicateGeometryCode:0,notInIndex:0,directoryConflict:0},duplicateCodes:[],matched:0,directoryOnly:0},seen=new Set();
  for(const x of manifest[kind].districts){
   const f=files[x.file];if(!f)throw Error("Missing "+x.file);
   summary.features+=f.count;summary.missingGeometry+=f.invalid;
   if(f.count!==x.count)summary.manifestCountMismatches.push(x.file);
   for(const p of f.properties){const id=code(p["LGD identifier"]);if(id)counts.set(id,(counts.get(id)||0)+1)}
  }
  summary.duplicateCodes=[...counts].filter(([,n])=>n>1).map(([id])=>id).sort();
  for(const x of manifest[kind].districts)for(const p of files[x.file].properties){
   const hit=match(kind,p,dir,summary.duplicateCodes);summary.statuses[hit.status]++;
   if(hit.record){seen.add(hit.id);const d=byDistrict[hit.record.district][kind];d.mapped++;if(!d.files.includes(x.file))d.files.push(x.file)}
  }
  summary.matched=seen.size;
  summary.directoryOnly=(kind==="taluka"?dir.talukas:dir.villages).size-seen.size;
  if(summary.features!==manifest[kind].source_rows-manifest[kind].skipped||summary.missingGeometry||summary.manifestCountMismatches.length)throw Error(kind+" geometry manifest mismatch");
  layers[kind]=summary;
 }
 const entries=Object.values(data.index);
 return {version:1,directoryDate:data.date,geometryRetrieved:Object.fromEntries(["taluka","village"].map(k=>[k,manifest[k].retrieved])),directorySourceRows:data.records,indexedRows:entries.flat().length,censusKeys:entries.length,ambiguousCensusKeys:entries.filter(x=>x.length>1).length,indexOmittedRows:data.records-entries.flat().length,districtCount:dir.districts.size,talukaConflicts:[...dir.talukaConflict],villageConflicts:[...dir.villageConflict],layers,districts:byDistrict};
}
const api={code,directory,match,reconcile};if(typeof module==="object"&&module.exports)module.exports=api;else root.GCOAdmin=api;
})(typeof globalThis!=="undefined"?globalThis:this);
