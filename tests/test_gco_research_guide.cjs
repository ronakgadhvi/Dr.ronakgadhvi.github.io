const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const base=path.resolve(__dirname,'../carbon-observatory'),sandbox={window:{}};
vm.runInNewContext(fs.readFileSync(path.join(base,'research-guide-data.js'),'utf8'),sandbox);
const guide=sandbox.window.GCOResearchGuide;
assert.equal(guide.length,20);
assert.equal(guide.reduce((n,c)=>n+c.sections.length,0),85);
const bilingual=(a)=>{assert.equal(a.length,2);assert(a.every(s=>typeof s==='string'&&s.length>2));assert(/[\u0a80-\u0aff]/.test(a[1]));};
for(let i=0;i<20;i++){
 const c=guide[i];assert.equal(c.id,String(i+1).padStart(2,'0'));bilingual(c.title);bilingual(c.intro);
 assert(c.sections.length>=4);for(const s of c.sections){assert(s.range);bilingual(s.title);bilingual(s.text);}
 assert(c.links.length>=1);for(const l of c.links){bilingual(l.title);assert(/^[a-z0-9-]+\.html(?:\?[^#]*)?$/.test(l.file),l.file);if(fs.existsSync(path.resolve(base,'../.git')))assert(fs.existsSync(path.join(base,l.file.split('?')[0])),l.file);}
}
console.log('All 20 chapter guides and 85 section explanations contain parallel English and Gujarati and local pathways');
