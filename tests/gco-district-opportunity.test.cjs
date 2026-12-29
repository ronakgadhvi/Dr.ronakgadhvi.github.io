const test=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const root=path.join(__dirname,"..","carbon-observatory");
const api=require(path.join(root,"district-opportunity-core.js"));
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),"utf8"));
const recon=read("admin-data/reconciliation.json"),env=read("environment-data/summary.json"),registry=read("registry-data/gujarat-census.json");
test("District model reconciles original snapshot by exact LGD code",()=>{
 const m=api.build(recon,env,registry);
 assert.equal(m.districtCount,34);assert.equal(m.indexed,18489);assert.equal(m.linked,17964);assert.equal(m.classified,17964);
 assert.equal(m.rows.reduce((s,r)=>s+r.indexed,0),m.indexed);
 assert.equal(m.rows.reduce((s,r)=>s+r.linked,0),m.linked);
 assert.equal(m.rows.filter(r=>r.signal!==null).length,11);assert.equal(m.signalCount,21);
 const sabar=m.rows.find(r=>r.code==="458");assert.equal(sabar.indexed,713);assert.equal(sabar.linked,706);assert.equal(sabar.classes[3].ha,242482.94);
 assert.equal(sabar.signal,null);assert.equal(sabar.matched,null);assert.equal(sabar.nature,null);
 const jam=m.rows.find(r=>r.code==="447");assert.equal(jam.matched,6);
 const dwarka=m.rows.find(r=>r.code==="674");assert.equal(dwarka.classes[9].ha,4410);
 for(const r of m.rows){assert.ok(r.gu);assert.equal(r.classes.length,11);assert.ok(Math.abs(r.classes.reduce((s,x)=>s+x.pct,0)-100)<1e-8)}
 assert.equal(api.compare(m.rows,9)[0].code,"674");assert.equal(api.compare(m.rows,3,"સાબરકાંઠા")[0].code,"458");
});
test("Mismatch is rejected rather than substituting an area or registry count",()=>{
 assert.throws(()=>api.build(recon,{...env,lgdDate:"not-the-same"},registry),/vintage/);
 assert.throws(()=>api.build(recon,{...env,districts:{...env.districts,"458":{...env.districts["458"],linked:1}}},registry),/District source mismatch/);
 assert.throws(()=>api.build(recon,env,{...registry,screenedRecords:[]}),/Registry source count mismatch/);
});