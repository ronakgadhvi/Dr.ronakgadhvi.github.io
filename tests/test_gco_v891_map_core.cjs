"use strict";
const assert=require("node:assert/strict"),path=require("node:path"),fs=require("node:fs");
const dir=process.argv[2]||(fs.existsSync(path.join(__dirname,"../private-atlas/v891/map-core.js"))?path.join(__dirname,"../private-atlas/v891"):path.join(__dirname,"../atlas"));
const M=require(path.resolve(dir,"map-core.js"));let checks=0;
function eq(a,b){assert.deepEqual(a,b);checks++}
function ok(x){assert.ok(x);checks++}
function square(x,y,s){return [[x,y],[x+s,y],[x+s,y+s],[x,y+s],[x,y]]}
const f=(id,polys)=>({id,polys,b:M.bounds(polys)});
const a=f("a",[[square(0,0,100),square(20,20,20)]]),b=f("b",[[square(100,0,100)]]),c=f("c",[[square(60,60,100)]]),d=f("a",[[square(5,5,10)]]),multi=f("m",[[square(300,300,20)],[square(400,400,20)]]);
eq(a.b,[0,0,100,100]);eq(M.extent([a,b]),[0,0,200,100]);
eq(M.hit([a,b],10,10).feature.id,"a");eq(M.hit([a,b],30,30),{feature:null,ambiguous:false});
eq(M.hit([a,b],100,50),{feature:null,ambiguous:true});eq(M.hit([a,c],80,80),{feature:null,ambiguous:true});
eq(M.hit([a,d],10,10).feature.id,"a");eq(M.hit([multi],410,410).feature.id,"m");
eq(M.hit([multi],350,350),{feature:null,ambiguous:false});
eq(M.hit([a],40,30),{feature:null,ambiguous:true});eq(M.hit([a],-1,-1),{feature:null,ambiguous:false});
for(const [w,h] of [[360,340],[768,530],[1440,650]]){
 const v=M.fit(M.extent([a,b]),w,h);eq(v.cx,100);eq(v.cy,50);
 const p=M.screenAt(v,w,h,100,50);eq(p,[w/2,h/2]);eq(M.worldAt(v,w,h,p[0],p[1]),[100,50]);
 const n=M.pan(v,20,-10);ok(Math.abs(M.screenAt(n,w,h,100,50)[0]-w/2-20)<1e-8);ok(Math.abs(M.screenAt(n,w,h,100,50)[1]-h/2+10)<1e-8);
 eq(M.zoom(v,100,v.scale*.66,v.scale*64).scale,v.scale*64);ok(M.intersect(a.b,M.viewport(v,w,h)));
}
console.log(JSON.stringify({result:"PASS",assertions:checks,fictionalOnly:true}));
