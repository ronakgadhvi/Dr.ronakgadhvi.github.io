#!/usr/bin/env node
/* Rebuild or verify the public aggregate reconciliation from committed inputs. */
"use strict";
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const base=path.join(__dirname,"../carbon-observatory");
const api=require(path.join(base,"admin-reconciliation-core.js"));
const read=p=>JSON.parse(fs.readFileSync(path.join(base,p),"utf8"));
const manifest=read("admin-data/manifest.json"),data=read("lgd-screening.json"),files={};
for(const kind of ["taluka","village"])for(const row of manifest[kind].districts){
 const g=read("admin-data/"+row.file);
 assert.equal(g.type,"FeatureCollection",row.file);assert(Array.isArray(g.features),row.file);
 files[row.file]={count:g.features.length,properties:g.features.map(f=>f.properties||{}),invalid:g.features.filter(f=>!f.geometry||!["Polygon","MultiPolygon"].includes(f.geometry.type)||!f.geometry.coordinates?.length).length};
}
const result=api.reconcile(data,manifest,files);
const target="admin-data/reconciliation.json";
if(process.argv.includes("--check"))assert.deepEqual(read(target),result,"Stale reconciliation; run node scripts/gco_admin_reconcile.cjs");
else fs.writeFileSync(path.join(base,target),JSON.stringify(result,null,2)+"\n");
console.log(JSON.stringify({districts:result.districtCount,indexedRows:result.indexedRows,omitted:result.indexOmittedRows,layers:result.layers},null,2));
