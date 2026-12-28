/* Shared LGD selection: exact codes, validated parent hierarchy, no inferred geography. */
(function(root){
"use strict";
function resolve(dir,query){
 const d=String(query.get("district")||""),t=String(query.get("taluka")||""),v=String(query.get("village")||"");
 const district=dir.districts.get(d)||null;
 const candidate=dir.talukas.get(t),taluka=district&&candidate?.district===d?candidate:null;
 const row=dir.villages.get(v),village=taluka&&row?.district===d&&row?.taluka===t?row:null;
 return {district,taluka,village,invalid:Boolean((d&&!district)||(t&&!taluka)||(v&&!village))};
}
function params(selection){
 const q=new URLSearchParams();
 for(const k of ["district","taluka","village"]){if(!selection[k])break;q.set(k,selection[k].code)}
 return q;
}
function link(path,selection){const q=params(selection).toString();return path+(q?"?"+q:"")}
function children(dir,kind,parent){
 const map=kind==="taluka"?dir.talukas:kind==="village"?dir.villages:dir.districts;
 return [...map.values()].filter(r=>kind==="district"||(kind==="taluka"?r.district===parent:r.taluka===parent)).sort((a,b)=>a.name.localeCompare(b.name)||a.code.localeCompare(b.code));
}
const api={resolve,params,link,children};
if(typeof module==="object"&&module.exports)module.exports=api;else root.GCOSelection=api;
})(typeof globalThis!=="undefined"?globalThis:this);
