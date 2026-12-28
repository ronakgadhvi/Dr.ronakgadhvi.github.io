#!/usr/bin/env node
"use strict";
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const root=path.join(__dirname,"../carbon-observatory");
const api=require(path.join(root,"admin-reconciliation-core.js"));
const evidence=require(path.join(root,"location-evidence-core.js"));
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),"utf8"));
const manifest=read("admin-data/manifest.json"),lgd=read("lgd-screening.json"),census=read("census-screening.json"),recon=read("admin-data/reconciliation.json"),files={};
for(const kind of ["village","panchayat"])for(const row of manifest[kind].districts){
 const g=read("admin-data/"+row.file);assert.equal(g.type,"FeatureCollection",row.file);
 files[row.file]={count:g.features.length,properties:g.features.map(f=>f.properties||{}),invalid:g.features.filter(f=>!f.geometry||!["Polygon","MultiPolygon"].includes(f.geometry.type)||!f.geometry.coordinates?.length).length};
}
const result=evidence.buildEvidence(api,lgd,census,recon,manifest,files);
const dst="admin-data/location-evidence.json";
if(process.argv.includes("--check"))assert.deepEqual(read(dst),result,"Location evidence drift; regenerate with node scripts/gco_location_evidence.cjs");
else fs.writeFileSync(path.join(root,dst),JSON.stringify(result)+"\n");
assert.equal(Object.values(result.state.census).reduce((a,b)=>a+b,0),result.indexedRows);
assert.equal(Object.values(result.gpAudit.statuses).reduce((a,b)=>a+b,0),result.state.mapped);
assert.equal(result.state.gpLinked,result.gpAudit.statuses.linked);
console.log("Location evidence verified",JSON.stringify({indexed:result.indexedRows,census:result.state.census,gp:result.gpAudit}));
