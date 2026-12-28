// Reuse the published exact-LGD linkage rather than assigning by village names.
const fs=require('node:fs'),path=require('node:path'),root=process.argv[2]||'carbon-observatory';
const read=f=>JSON.parse(fs.readFileSync(path.join(root,f)));
const api=require(path.resolve(root,'admin-reconciliation-core.js'));
const lgd=read('lgd-screening.json'),manifest=read('admin-data/manifest.json'),audit=read('admin-data/reconciliation.json'),dir=api.directory(lgd);
if(lgd.date!==audit.directoryDate||manifest.village.retrieved!==audit.geometryRetrieved.village)throw Error('Input vintage differs from reconciliation');
const rows=[],seen=new Set(),counts={};
for(const x of manifest.village.districts){
 const features=read('admin-data/'+x.file).features;
 if(features.length!==x.count)throw Error('Source count mismatch '+x.file);
 for(const [i,f] of features.entries()){
  const m=api.match('village',f.properties,dir,audit.layers.village.duplicateCodes);
  if(!m.record)continue;
  if(seen.has(m.id)||!f.geometry)throw Error('Duplicate or missing linked geometry '+m.id);
  seen.add(m.id);const {code,district,taluka}=m.record;rows.push({code,district,taluka,file:x.file,index:i});counts[district]=(counts[district]||0)+1;
 }
}
if(rows.length!==audit.layers.village.matched)throw Error('Total linkage count mismatch');
for(const [id,d] of Object.entries(audit.districts))if((counts[id]||0)!==d.village.mapped)throw Error('District linkage count mismatch '+id);
console.log(JSON.stringify({rows,districts:Object.fromEntries(dir.districts),talukas:Object.fromEntries(dir.talukas),indexed:dir.villages.size,date:lgd.date,geometryRetrieved:manifest.village.retrieved,geometrySource:manifest.village.source,geometrySha256:manifest.village.sha256}));
