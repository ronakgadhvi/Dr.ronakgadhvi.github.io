// Run from repository root: node --test tests/gco-gujarat-evidence.test.cjs
// These are data reconciliation and simulated-DOM checks, not a real browser privacy audit.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.resolve(__dirname,'..','carbon-observatory');
const html=fs.readFileSync(path.join(root,'gujarat-projects.html'),'utf8');
const snapshot=JSON.parse(fs.readFileSync(path.join(root,'registry-data','gujarat-census.json'),'utf8'));
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
class El {
 constructor(tag){this.tag=tag;this.children=[];this.style={};this.dataset={};this.value='';this.textContent='';this.hidden=false}
 append(...children){this.children.push(...children)}
 replaceChildren(...children){this.children=children;if(this.tag==='select')this.value=this.children[0]?.value||''}
 add(o){this.children.push(o)}
 get options(){return this.children}
 scrollIntoView(){}
}
test('Gujarat evidence: counts, filters and bilingual state',async()=>{
 const ids={};
 for(const m of html.matchAll(/<(input|select|div|p|button|section)[^>]*\bid="([^"]+)"/g))ids[m[2]]=new El(m[1]);
 const document={getElementById:id=>ids[id],createElement:t=>new El(t),querySelectorAll:()=>[],documentElement:{lang:'en'}};
 function Option(label,value){this.label=label;this.value=value}
 const fetch=async url=>{assert.equal(url,'registry-data/gujarat-census.json');return {ok:true,json:async()=>snapshot}};
 new Function('document','Option','fetch',script)(document,Option,fetch);
 await new Promise(resolve=>setImmediate(resolve));
 assert.ok(ids.snapshot.textContent.includes('31 October 2026'));
 const hasCount=(n)=>assert.ok(ids.result.textContent.startsWith(n+' '),ids.result.textContent);
 hasCount(101);
 assert.equal(snapshot.screenedTitleStats.records,101);
 assert.equal(snapshot.screenedTitleStats.issued,25189318);
 assert.equal(snapshot.screenedTitleStats.retired,15257922);
 assert.equal(snapshot.screenedTitleStats.remaining,9931396);
 assert.equal(ids.stages.children.length,6);
 assert.equal(ids.districts.children.length,11);
 ids.natureBtn.onclick();hasCount(10);assert.equal(ids.records.children.length,10);
 ids.reviewBtn.onclick();hasCount(25);
 ids.reset.onclick();ids.stage.value='registered';ids.stage.onchange();hasCount(55);
 ids.reset.onclick();ids.stage.value='pipeline';ids.stage.onchange();hasCount(13);
 ids.reset.onclick();ids.district.value='Jamnagar';ids.district.onchange();hasCount(6);
 ids.reset.onclick();ids.issued.value='positive';ids.issued.onchange();hasCount(65);
 ids.reset.onclick();ids.scope.value='multi';ids.scope.onchange();hasCount(14);
 ids.reset.onclick();ids.scope.value='district';ids.scope.onchange();hasCount(21);
 ids.reset.onclick();ids.q.value='VCS2756';ids.q.oninput();hasCount(1);
 ids.lang.onclick();assert.equal(document.documentElement.lang,'gu');assert.ok(ids.result.textContent.includes('મેળ'));
 ids.reset.onclick();ids.more.onclick();assert.equal(ids.records.children.length,50);
});
