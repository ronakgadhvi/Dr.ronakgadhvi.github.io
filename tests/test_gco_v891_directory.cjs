// JavaScript interaction harness. Uses an intentionally minimal DOM/canvas STUB.
// It tests data-driven behavior, not browser rendering, CSP, layout or pixel hit testing.
// Accept private data only in local runs. CI must use an explicitly fictional fixture.
const fs=require("node:fs"),vm=require("node:vm"),path=require("node:path"),assert=require("node:assert/strict");
const [htmlPath,dataPath]=process.argv.slice(2);
if(!htmlPath||!dataPath)throw Error("Usage: node test_gco_v89_directory.cjs <atlas directory> <private data directory>");
const Ddir=dataPath;let checks=0;
function check(x,m){assert.ok(x,m);checks++}
class Elem {
 constructor(tag="div"){this.tagName=tag.toUpperCase();this.children=[];this._text="";this.className="";this.value="";this.dataset={};this.style={};this.attrs={};this.hidden=false;this.disabled=false;this.clientWidth=750;this.clientHeight=500;this.width=750;this.height=500;this.parentElement={};}
 set textContent(s){this._text=String(s);this.children=[]}
 get textContent(){return this._text+this.children.map(x=>x.textContent).join("")}
 append(...nodes){this.children.push(...nodes)}
 replaceChildren(...nodes){this.children=nodes;this._text=""}
 setAttribute(k,v){this.attrs[k]=v}
 focus(){}
 getContext(){return new Proxy({getImageData:()=>({data:[0,0,0,0]})},{get:(o,k)=>o[k]||(()=>{}),set:(o,k,v)=>(o[k]=v,true)})}
}
const html=fs.readFileSync(path.join(htmlPath,"index.html"),"utf8"),elements=Object.fromEntries([...html.matchAll(/\bid="([^"]+)"/g)].map(m=>[m[1],new Elem(m[1]==="map"?"canvas":"div")]));
const context={console,URLSearchParams,requestAnimationFrame:fn=>{fn();return 0},location:{protocol:"file:",hostname:"",search:""},document:{documentElement:{lang:"en"},getElementById:id=>elements[id],createElement:t=>new Elem(t)},window:{devicePixelRatio:1,addEventListener:(ev,fn)=>{if(ev==="DOMContentLoaded")context.init=fn}},Path2D:class{moveTo(){}lineTo(){}closePath(){}},ResizeObserver:class{observe(){}},setTimeout,clearTimeout};
vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(htmlPath,"map-core.js"),"utf8"),context);
for(const file of ["gco-private-data.js","gco-private-soi.js","gco-private-nwdp.js"])vm.runInContext(fs.readFileSync(path.join(Ddir,file),"utf8"),context);
const D=context.window.GCO_PRIVATE_DATA;
vm.runInContext(fs.readFileSync(path.join(htmlPath,"atlas.js"),"utf8"),context);context.init();
const get=id=>elements[id],change=(id,v)=>{get(id).value=v;get(id).onchange({target:get(id)})},type=v=>{get("search").value=v;get("search").oninput({target:get("search")})},click=id=>get(id).onclick(),n=()=>Number(get("listCount").textContent.split(" ")[0].replaceAll(",","")),reset=()=>click("reset");
const contains=(node,s)=>node.textContent.includes(s),byId=new Map(D.villages.map(v=>[v.id,v]));
function countBy(key){const m=new Map;for(const v of D.villages)m.set(v[key],(m.get(v[key])||0)+1);return m}
const dc=countBy("district"),tc=countBy("taluka");
check(n()===D.villages.length,"all villages");check(get("district").children.length===D.districts.length+1);check(get("taluka").children.length===D.talukas.length+1);
check(get("metrics").children.length===5);check(get("coverage").children.length===D.districts.length);
for(const district of D.districts){change("district",district.id);check(n()===(dc.get(district.id)||0),"district count "+district.id);for(const t of D.talukas.filter(t=>t.district===district.id)){change("taluka",t.id);check(n()===(tc.get(t.id)||0),"subdistrict count "+t.id)}change("taluka","")}
reset();
for(const [s,c] of Object.entries(D.counts)){get("evCards").children.find(b=>b.dataset.state===s).onclick();check(n()===c,"status "+s)}
reset();
const groups=new Map();for(const [v,ids] of Object.entries(D.gpLinks))for(const g of ids){if(!groups.has(g))groups.set(g,[]);groups.get(g).push(v)}
const [group,vids]=[...groups].sort((a,b)=>b[1].length-a[1].length)[0];
change("mode","gp");check(n()===D.gps.length);change("filter","group");check(n()===D.groupCount);type(group);const gbutton=get("villageList").children.find(b=>b.dataset.id===group);check(gbutton);gbutton.onclick();check(contains(get("detail"),"Group Gram Panchayat candidate"));const gb=get("detail").children.filter(b=>b.tagName==="BUTTON");check(gb.length===vids.length);gb[0].onclick();check(get("mode").value==="village");check(contains(get("detail"),"Gram Panchayat relationships"));
for(const s of ["strict","review","invalid","candidate","unmatched"]){reset();const v=D.villages.find(x=>D.evidence[x.id].status===s);if(!v)continue;type(v.id);const b=get("villageList").children.find(b=>b.dataset.id===v.id);check(b,"id query: "+v.id);b.onclick();check(contains(get("detail"),v.id));if(["candidate","unmatched"].includes(s)){check(contains(get("mapSelection"),"no renderable polygon"));change("mapSource","nwdp");check(contains(get("mapSelection"),"no renderable polygon"))}}
reset();check(!get("zoomIn").disabled);click("zoomIn");check(get("zoomLevel").textContent.includes("1.5"));click("zoomOut");check(get("zoomLevel").textContent.includes("1.0"));click("zoomIn");click("fitMap");check(get("zoomLevel").textContent.includes("1.0"));check(get("focusVillage").disabled);const first=D.villages.find(v=>D.evidence[v.id].soi.valid);type(first.id);get("villageList").children.find(b=>b.dataset.id===first.id).onclick();check(!get("focusVillage").disabled);click("focusVillage");check(get("mapContext").textContent.includes(first.en));reset();const gu=D.villages.find(v=>v.gu);if(gu){type(gu.gu);check(n()>0)}click("lang");check(context.document.documentElement.lang==="gu");check(contains(get("title"),"ગામ"));check(D.districts.every(r=>!r.displayGu||get("district").children.some(x=>x.textContent===r.displayGu)));reset();click("lang");check(n()===D.villages.length);
console.log(JSON.stringify({result:"PASS",assertions:checks,districts:D.districts.length,subdistricts:D.talukas.length,villages:D.villages.length,gps:D.gps.length,testType:"JavaScript DOM/canvas stub, not browser rendering"}));
