'use strict';
// Local ZIP reader: exact three previously reviewed data entries, checked against byte-level digests.
// No upload, eval, dynamic script from the file, network or persistence. Unknown archives fail closed.
document.addEventListener('DOMContentLoaded',()=>{
 if(new URLSearchParams(location.search).get('lang')==='gu')document.documentElement.lang='gu';
 const input=document.getElementById('atlas-file'), status=document.getElementById('atlas-load-status');
 const entries=[
  {path:'administrative-atlas/gco-private-data.js',size:8242807,sha:'1ec9043413996c8c0bbb760cfdea5c0d92aec0031fe270dcaaf93be5b552d580',prefix:'window.GCO_PRIVATE_DATA = '},
  {path:'administrative-atlas/gco-private-soi.js',size:16599006,sha:'429e8c7f03308bf3fce93ccc346b82ae4d2427e8370f8a1f14695cae7d80dab7',prefix:'window.GCO_PRIVATE_SOI = '},
  {path:'administrative-atlas/gco-private-nwdp.js',size:8246085,sha:'2966cc7a769cc5d138d94b3280f4539905990d5410ad3f3472066f35e9666b31',prefix:'window.GCO_PRIVATE_NWDP = '}
 ];
 const td=new TextDecoder('utf-8',{fatal:true});
 function bad(){throw Error('Archive rejected')}
 function directory(buf){
  const v=new DataView(buf), bytes=new Uint8Array(buf), end=bytes.length-22;
  const u16=o=>v.getUint16(o,true),u32=o=>v.getUint32(o,true);
  let e=-1;for(let i=end;i>=Math.max(0,end-65535);i--){if(u32(i)===0x06054b50&&i+22+u16(i+20)===bytes.length){e=i;break;}}
  if(e<0||u16(e+4)||u16(e+6)||u16(e+8)!==u16(e+10))bad();
  const count=u16(e+10),size=u32(e+12),offset=u32(e+16);
  if(!count||count>200||offset+size!==e)bad();
  let p=offset;const found=new Map();
  for(let i=0;i<count;i++){
   if(p+46>e||u32(p)!==0x02014b50)bad();
   const flags=u16(p+8),method=u16(p+10),compressed=u32(p+20),raw=u32(p+24),nl=u16(p+28),xl=u16(p+30),cl=u16(p+32),local=u32(p+42);
   if(p+46+nl+xl+cl>e||u16(p+34)!==0)bad();
   const name=td.decode(bytes.subarray(p+46,p+46+nl));p+=46+nl+xl+cl;
   const target=entries.find(x=>x.path===name);if(!target)continue;
   if(found.has(name)||flags&1||![0,8].includes(method)||raw!==target.size||compressed>raw+65536||local+30>offset||u32(local)!==0x04034b50||u16(local+8)!==method||u16(local+6)!==flags)bad();
   const lnl=u16(local+26),lxl=u16(local+28),start=local+30+lnl+lxl;
   if(start+compressed>offset||td.decode(bytes.subarray(local+30,local+30+lnl))!==name)bad();
   found.set(name,{method,from:start,to:start+compressed});
  }
  if(p!==e||found.size!==entries.length)bad();
  return {bytes,found};
 }
 async function parse(zip,target){
  const {method,from,to}=zip.found.get(target.path);
  let raw;
  if(method===0)raw=zip.bytes.slice(from,to);
  else{
   const reader=new Blob([zip.bytes.subarray(from,to)]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader();
   raw=new Uint8Array(target.size);let pos=0;
   try{while(true){const {done,value}=await reader.read();if(done)break;if(pos+value.length>target.size)bad();raw.set(value,pos);pos+=value.length;}if(pos!==target.size)bad();}
   finally{await reader.cancel().catch(()=>{});}
  }
  if(raw.length!==target.size)bad();
  const sha=[...new Uint8Array(await crypto.subtle.digest('SHA-256',raw))].map(x=>x.toString(16).padStart(2,'0')).join('');
  if(sha!==target.sha)bad();
  const s=td.decode(raw).trim();
  if(!s.startsWith(target.prefix)||!s.endsWith(';'))bad();
  return JSON.parse(s.slice(target.prefix.length,-1));
 }
 let busy=false;
 input.addEventListener('change',async()=>{
  if(busy||!input.files.length)return;
  busy=true;input.disabled=true;
  status.textContent='Verifying local archive… / સ્થાનિક સંગ્રહની ચકાસણી…';
  try{
   const file=input.files[0];
   if(file.size<22||file.size>20000000||!window.crypto?.subtle||!window.DecompressionStream)bad();
   const zip=directory(await file.arrayBuffer()), data=[];
   for(const target of entries)data.push(await parse(zip,target));
   if(data[0].publicationApproved!==false||!Array.isArray(data[1])||!Array.isArray(data[2]))bad();
   input.value='';
   document.getElementById('local-session').hidden=false;
   document.getElementById('local-atlas').hidden=false;
   document.getElementById('local-access').hidden=true;
   document.getElementById('public-reference').hidden=true;
   window.GCOStartLocalAtlas(...data);
   document.getElementById('local-session').scrollIntoView({block:'start'});
  }catch{
   document.getElementById('local-session').hidden=true;
   document.getElementById('local-atlas').hidden=true;
   document.getElementById('local-access').hidden=false;
   document.getElementById('public-reference').hidden=false;
   input.value='';input.disabled=false;busy=false;
   status.textContent='Could not open this copy. Select the original V8.9.1 ZIP in a current browser, or extract it and open its index.html offline. No data sent. / આ નકલ ખૂલી નથી. મૂળ V8.9.1 ZIP પસંદ કરો અથવા તેને કાઢીને index.html ઑફલાઇન ખોલો. કોઈ ડેટા મોકલાયો નથી.';
  }
 });
 document.getElementById('clear-atlas').addEventListener('click',()=>location.reload());
 // Discard the private view when the browser restores this page from history.
 window.addEventListener('pageshow',event=>{if(event.persisted&&busy)location.reload()});
});
