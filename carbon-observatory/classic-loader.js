'use strict';
// Read only two version-pinned entries from the user's archived copy; never execute archived HTML or JavaScript.
document.addEventListener('DOMContentLoaded',()=>{
 const input=document.getElementById('classic-file'), status=document.getElementById('classic-status');
 const entries=[
 {path:'index.html',size:19954550,sha:'e55cd7d043a5321d75976b79eae6c67e8abc6b432bf2754acdaf15dcb62bc69e'},
 {path:'GCO_Phase8D1D4G_Coastal_GeoAtlas.html',size:4299608,sha:'8715e75cfc76b76ae60a8feac6474a1ff9c05809a3de2dff882a0dd51c904243'}];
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
  return td.decode(raw);
 }

 function extract(s,start,end){const x=s.indexOf(start),y=s.indexOf(end,x+start.length);if(x<0||y<0)bad();return JSON.parse(s.slice(x+start.length,y));}
 let busy=false;
 input.addEventListener('change',async()=>{
  if(busy||!input.files.length)return;busy=true;input.disabled=true;status.textContent='Verifying original archive… / મૂળ સંગ્રહ ચકાસી રહ્યા છીએ…';
  try{
   const f=input.files[0];if(f.size<22||f.size>20000000||!window.crypto?.subtle||!window.DecompressionStream)bad();
   const z=directory(await f.arrayBuffer()),html=await parse(z,entries[0]),coast=await parse(z,entries[1]);
   const D={rows:extract(html,'const R=','; const labels='),districts:extract(html,'const DIST=',';const TAL='),talukas:extract(html,'const TAL=',';const originalRender=')};
   const C=extract(coast,'const DATA=',';\nconst $=');
   if(!Array.isArray(D.rows)||!D.districts||!D.talukas||!C.regulatory||!C.villages)bad();
   input.value='';window.GCOStartClassicAtlas(D,C);
  }catch(e){input.value='';input.disabled=false;busy=false;document.getElementById('classic-gate').hidden=false;document.getElementById('classic-workspace').hidden=true;status.textContent='Could not open this copy. Select the original V4.1B7 Private Release ZIP in a current browser. No data sent. / મૂળ V4.1B7 ZIP પસંદ કરો. કોઈ ડેટા મોકલાયો નથી.';}
 });
 window.addEventListener('pageshow',e=>{if(e.persisted&&busy)location.reload()});
});
