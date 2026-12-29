/* Read-only landing-state review on localhost. External requests are recorded and blocked. */
const fs=require("node:fs"),{chromium}=require("playwright");
const inventory=JSON.parse(fs.readFileSync(process.argv[2]||"/tmp/gco-release-inventory.json","utf8"));
const out=process.argv[3]||"/tmp/gco-release-browser.json",base=process.env.GCO_AUDIT_BASE||"http://127.0.0.1:8000",origin=new URL(base).origin;
const urlFor=p=>base+"/"+p.split("/").map(encodeURIComponent).join("/");
const same=u=>{try{return new URL(u).origin===origin}catch{return false}};
const localPath=u=>{try{return new URL(u).pathname}catch{return "(unparseable)"}};
const safeError=e=>String(e?.name||"Error").replace(/[^A-Za-z]/g,"").slice(0,40)||"Error";
(async()=>{
 const b=await chromium.launch({headless:true}),results=[],queue=inventory.pages.slice();
 async function worker(){
  while(queue.length){
   const file=queue.shift(),row={file,http:null,pageErrors:[],localHttpErrors:[],blockedExternal:[],overflow:null,cookies:null,localStorageKeys:null,sessionStorageKeys:null,navigationError:null};
   const ctx=await b.newContext({viewport:{width:390,height:844},serviceWorkers:"block"});
   const page=await ctx.newPage(),external=new Set(),http=new Set(),errors=new Set();
   try{
    await ctx.route("**/*",route=>{const request=route.request(),u=request.url();if(same(u)||u.startsWith("data:")||u.startsWith("blob:"))return route.continue();let host;try{host=new URL(u).hostname||"(non-http)"}catch{host="(unknown)"}external.add(host+" ["+request.resourceType()+"]");return route.abort("blockedbyclient")});
    page.on("pageerror",e=>errors.add(safeError(e)));
    page.on("response",r=>{if(same(r.url())&&r.status()>=400)http.add(String(r.status())+" "+localPath(r.url()))});
    try{const response=await page.goto(urlFor(file),{waitUntil:"domcontentloaded",timeout:12000});row.http=response?.status()??null;await page.waitForTimeout(650);
     const stats=await page.evaluate(()=>({overflow:document.documentElement.scrollWidth>innerWidth,localStorageKeys:localStorage.length,sessionStorageKeys:sessionStorage.length}));Object.assign(row,stats);row.cookies=(await ctx.cookies()).length;
    }catch(e){row.navigationError=safeError(e)}
   }finally{row.pageErrors=[...errors];row.localHttpErrors=[...http];row.blockedExternal=[...external].sort();results.push(row);await ctx.close()}
  }
 }
 try{await Promise.all(Array.from({length:3},worker))}finally{await b.close()}
 results.sort((a,b)=>a.file.localeCompare(b.file));
 const subset=pred=>results.filter(pred).map(x=>x.file),summary={pagesAttempted:results.length,successfulNavigation:results.filter(x=>x.http>=200&&x.http<400&&!x.navigationError).length,localHttpErrorRoutes:subset(x=>x.localHttpErrors.length),pageErrorRoutes:subset(x=>x.pageErrors.length),navigationErrorRoutes:subset(x=>x.navigationError),horizontalOverflowRoutes:subset(x=>x.overflow),externalRequestRoutes:subset(x=>x.blockedExternal.length),storageOrCookieRoutes:subset(x=>x.cookies>0||x.localStorageKeys>0||x.sessionStorageKeys>0)};
 fs.writeFileSync(out,JSON.stringify({status:"HOLD — initial-load diagnostics only; blocked external dependencies may cause candidate errors",scope:"390px initial load; external requests intercepted, not sent; no form input or remote site testing. Existing integration tests separately exercise selected flows.",commit:inventory.commit,summary,results},null,2)+"\n","utf8");
 console.log("GCO_BROWSER_COUNTS "+JSON.stringify(Object.fromEntries(Object.entries(summary).map(([k,v])=>[k,Array.isArray(v)?v.length:v]))));
 for(const [k,v] of Object.entries(summary))if(Array.isArray(v))console.log("GCO_BROWSER_"+k+" "+JSON.stringify(v));
 console.log("GCO_BROWSER_LOCAL_FAILURES "+JSON.stringify(results.filter(x=>x.localHttpErrors.length||x.navigationError).map(({file,http,localHttpErrors,navigationError})=>({file,http,localHttpErrors,navigationError})).slice(0,40)));
 console.log("GCO_BROWSER_EXTERNAL_HOSTS "+JSON.stringify([...new Set(results.flatMap(x=>x.blockedExternal))].sort()));
 console.log("GCO_RELEASE_DECISION HOLD — initial-load audit is not permission or release clearance");
})().catch(e=>{console.error("Audit runner failed:",safeError(e));process.exit(1)});
