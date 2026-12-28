/* Reproducible historical Census and snapshot GP evidence. */
(function(root){
"use strict";
function normalizedName(x){return String(x??"").normalize("NFKC").toLowerCase().replace(/[^\p{L}\p{N}]/gu,"")}

function censusMatch(r,c){
 if(!r.censusUnique)return {status:"ambiguous"};
 const row=c.villages[r.census];if(!row)return {status:"absent"};
 if(normalizedName(r.name)!==normalizedName(row.name))return {status:"nameReview",row};
 if(!Array.isArray(row.values)||row.values.length!==c.fields.length||row.values.some(n=>!Number.isSafeInteger(n)||n<0))return {status:"invalid"};
 return {status:"linked",row};
}

function buildEvidence(api,lgd,census,recon,manifest,files){
 const dir=api.directory(lgd),statusKeys=["linked","nameReview","ambiguous","absent","invalid"];
 const newGroup=()=>({indexed:0,mapped:0,gpLinked:0,gpCodes:new Set(),census:Object.fromEntries(statusKeys.map(k=>[k,0])),sums:census.fields.map(()=>0),catalogs:new Set()});
 const state=newGroup(),districts=Object.fromEntries([...dir.districts].map(([k])=>[k,newGroup()])),talukas=Object.fromEntries([...dir.talukas].map(([k])=>[k,newGroup()]));
 const gpMap=new Map(),gpIssues={},gpStatuses={linked:0,missingGP:0,gpNotInSnapshot:0,multipleGpPolygons:0,sourceDistrictMismatch:0,nameMismatch:0};
 let gpFeatures=0;
 for(const kind of ["village","panchayat"])for(const x of manifest[kind].districts){
  const f=files[x.file];if(!f||f.count!==x.count||f.invalid)throw Error("Invalid or missing "+x.file);
  if(kind==="panchayat")for(const p of f.properties){gpFeatures++;const id=api.code(p["LGD identifier"]);if(id){if(!gpMap.has(id))gpMap.set(id,[]);gpMap.get(id).push(p)}}
 }
 if(gpFeatures!==manifest.panchayat.source_rows-manifest.panchayat.skipped)throw Error("GP count mismatch");
 for(const r of dir.villages.values()){
  const m=censusMatch(r,census);const groups=[state,districts[r.district],talukas[r.taluka]].filter(Boolean);
  for(const g of groups){g.indexed++;g.census[m.status]++;if(m.status==="linked"){m.row.values.forEach((n,i)=>g.sums[i]+=n);g.catalogs.add(m.row.catalog)}}
 }
 const seen=new Set();
 for(const x of manifest.village.districts)for(const p of files[x.file].properties){
  const m=api.match("village",p,dir,recon.layers.village.duplicateCodes);if(!m.record)continue;
  const r=m.record;if(seen.has(r.code))throw Error("Duplicate linked village "+r.code);seen.add(r.code);
  const groups=[state,districts[r.district],talukas[r.taluka]].filter(Boolean);
  groups.forEach(g=>g.mapped++);
  const code=api.code(p.gp_code),matches=gpMap.get(code);
  const status=!code?"missingGP":!matches?"gpNotInSnapshot":matches.length!==1?"multipleGpPolygons":api.code(matches[0]["district LGD"])!==api.code(p["district LGD"])?"sourceDistrictMismatch":normalizedName(matches[0].name)!==normalizedName(p.gp_name)?"nameMismatch":"linked";
  gpStatuses[status]++;
  if(status==="linked")for(const g of groups){g.gpLinked++;g.gpCodes.add(code)}
  else gpIssues[r.code]=status;
 }
 if(seen.size!==recon.layers.village.matched)throw Error("Village linkage count mismatch");
 const finish=g=>({...g,gpCodes:g.gpCodes.size,catalogs:[...g.catalogs].sort()});
 return {version:1,lgdDate:lgd.date,censusYear:census.year,censusFields:census.fields,censusSource:census.source,gisRetrieved:{village:manifest.village.retrieved,panchayat:manifest.panchayat.retrieved},sourceRows:lgd.records,indexedRows:dir.villages.size,censusSourceVillages:Object.keys(census.villages).length,gpAudit:{features:gpFeatures,distinctCodes:gpMap.size,singleFeatureCodes:[...gpMap.values()].filter(x=>x.length===1).length,multipleFeatureCodes:[...gpMap.values()].filter(x=>x.length!==1).length,statuses:gpStatuses},state:finish(state),districts:Object.fromEntries(Object.entries(districts).map(([k,g])=>[k,finish(g)])),talukas:Object.fromEntries(Object.entries(talukas).map(([k,g])=>[k,finish(g)])),gpIssues};
}
const api={normalizedName,censusMatch,buildEvidence};if(typeof module==="object"&&module.exports)module.exports=api;else root.GCOLocationEvidence=api;
})(typeof globalThis!=="undefined"?globalThis:this);
