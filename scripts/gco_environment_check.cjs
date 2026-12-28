const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),cp=require('node:child_process');
const root=process.argv[2]||'carbon-observatory',read=f=>JSON.parse(fs.readFileSync(path.join(root,f)));
const s=read('environment-data/summary.json'),idx=JSON.parse(cp.execFileSync(process.execPath,[path.join(__dirname,'gco_environment_index.cjs'),root],{maxBuffer:32*1024*1024}));
assert.equal(s.version,1);assert.equal(s.year,2021);assert.equal(s.lgdDate,idx.date);assert.equal(s.geometryRetrieved,idx.geometryRetrieved);assert.equal(s.geometrySha256,idx.geometrySha256);assert.equal(s.indexVillages,idx.indexed);
assert.deepEqual(s.classes,[10,20,30,40,50,60,70,80,90,95,100]);
const manifest=read('admin-data/manifest.json');
assert.deepEqual(Object.keys(s.geometryFileHashes).sort(),manifest.village.districts.map(x=>x.file).sort());
for(const [file,sha] of Object.entries(s.geometryFileHashes))assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,'admin-data',file))).digest('hex'),sha,file);
const g=()=>({linked:0,classified:0,invalid:0,noSample:0,validCells:0,unclassifiedCells:0,classHa:Array(11).fill(0)});
const st=g(),ds=Object.fromEntries(Object.keys(idx.districts).map(d=>[d,g()])),ts=Object.fromEntries(Object.keys(idx.talukas).map(t=>[t,g()]));
const byCode=new Map(idx.rows.map(r=>[r.code,r])),seen=new Set();
for(const d of Object.keys(ds)){
 const z=read('environment-data/district-'+d+'.json');assert.equal(z.district,d);assert.equal(z.lgdDate,s.lgdDate);assert.equal(z.version,1);
 assert.equal(new Set(z.invalid).size,z.invalid.length);
 for(const c of z.invalid)assert(Object.hasOwn(z.rows,c));
 for(const [c,r] of Object.entries(z.rows)){
  const x=byCode.get(c);assert(x&&!seen.has(c)&&x.district===d,c);seen.add(c);
  assert.equal(r.length,13);assert(r.every(n=>Number.isSafeInteger(n)&&n>=0),c);
  const invalid=z.invalid.includes(c);if(invalid)assert(r.every(n=>n===0),c);
  const area=r.slice(2).reduce((a,b)=>a+b,0);
  if(r[0]){assert(area>0);assert(area/r[0]>=65&&area/r[0]<=100,'Unexpected cell area '+c)}else assert.equal(area,0,c);
  for(const a of [st,ds[d],ts[x.taluka]]){
   a.linked++;a.classified+=Number(r[0]>0);a.invalid+=Number(invalid);a.noSample+=Number(!invalid&&!r[0]);a.validCells+=r[0];a.unclassifiedCells+=r[1];
   r.slice(2).forEach((v,j)=>a.classHa[j]+=v);
  }
 }
}
assert.equal(seen.size,idx.rows.length);assert.deepEqual(st,s.state);assert.deepEqual(ds,s.districts);assert.deepEqual(ts,s.talukas);
assert.equal(s.tiles.reduce((a,t)=>a+t.validCells,0),st.validCells);assert.equal(s.tiles.reduce((a,t)=>a+t.unclassifiedCells,0),st.unclassifiedCells);assert.equal(s.tiles.reduce((a,t)=>a+t.overlapCellsWithheld,0),s.overlapCellsWithheld);
assert.equal(new Set(s.tiles.map(t=>t.tile)).size,s.tiles.length);for(const t of s.tiles){assert(/^[a-f0-9]{64}$/.test(t.sha256));assert(t.url.includes(t.tile)&&t.bytes>0)}
console.log('Environmental data verified:',seen.size,'exact linked polygons;',st.classified,'classified;',Object.keys(ds).length,'districts;',Object.keys(ts).length,'talukas;',st.validCells,'unique classified cells');
