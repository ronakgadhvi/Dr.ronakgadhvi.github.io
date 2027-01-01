"""Dependency-free integrity checks, plus actual Node evaluation of educational models."""
import argparse, hashlib, html.parser, importlib.util, json, re, subprocess, tempfile
from pathlib import Path
from urllib.parse import urlsplit

def run(output):
    output=Path(output).resolve()
    class Parser(html.parser.HTMLParser):
        def __init__(self):super().__init__();self.refs=[];self.in_script=False;self.scripts=[];self.buf=''
        def handle_starttag(self,tag,attrs):
            a=dict(attrs)
            if tag in ('script','link','img','iframe','object','audio','video','source','form'):
                for k in ('src','href','action','data'):
                    if k in a:self.refs.append((tag,a[k]))
            if tag=='a' and 'href' in a:self.refs.append((tag,a['href']))
            if tag=='script' and 'src' not in a:self.in_script=True;self.buf=''
        def handle_data(self,data):
            if self.in_script:self.buf+=data
        def handle_endtag(self,tag):
            if tag=='script' and self.in_script:self.scripts.append(self.buf);self.in_script=False
    files=list(output.iterdir())
    assert len(files)==17 and all(p.is_file() and p.suffix in ('.html','.js','.css') for p in files)
    refs=0; scripts=0
    for p in files:
        s=p.read_text()
        if p.suffix=='.html':
            assert 'noindex,nofollow' in s and "connect-src 'none'" in s and "form-action 'none'" in s
            a=Parser();a.feed(s)
            for tag,url in a.refs:
                if url.startswith('#'):continue
                r=urlsplit(url)
                if r.scheme:
                    assert tag=='a' and r.scheme=='https',(p,tag,url)
                else:
                    assert not r.path.startswith('/') and (output/r.path).is_file(),(p,tag,url)
                refs+=1
            for script in a.scripts:
                subprocess.run(['node','--check','-'],input=script,text=True,check=True,capture_output=True)
                scripts+=1
        elif p.suffix=='.js':
            subprocess.run(['node','--check',str(p)],check=True,capture_output=True)
            scripts+=1
    node=r'''
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),path=require('path');
const dir=process.argv[1],load=x=>require(path.join(dir,x)),read=x=>fs.readFileSync(path.join(dir,x),'utf8');
const context={window:{}};vm.runInNewContext(read('carbon-academy-data.js'),context);
const a=context.window.GCOAcademy;assert.equal(a.modules.length,12);
for(const m of a.modules){for(const k of ['title','intro','detail','example','q','feedback']){assert(m[k][0].length);assert(/[\u0a80-\u0aff]/.test(m[k][1]));}
assert(m.correct>=0&&m.correct<m.opts.length);for(const ref of m.refs)assert(a.sources[ref][1].startsWith('https://'));for(const link of m.links)assert(fs.existsSync(path.join(dir,link[0].split('?')[0])));}
const r=load('project-roadmap-data.js');assert.equal(r.paths.length,13);assert.equal(r.stages.length,9);
for(const p of r.paths)for(const stage of r.stages)assert(r.checklist(p,stage.id).length>0);
const d=load('documentation-toolkit-data.js');assert.equal(d.docs.length,8);assert.equal(d.docs.reduce((n,x)=>n+x.fields.length,0),51);
for(const x of d.docs){assert(d.textExport(x.id,'current','gu').match(/[\u0a80-\u0aff]/));}
const attr=load('gco-attribution.js'),meta=attr.info('Blank worksheets','documentation-toolkit.html',new Date('2027-01-01Z'));
const txt=attr.text(d.textExport(d.docs[0].id,'all','both'),meta);assert(txt.includes('V8.4.4 isolated candidate'));assert(txt.includes('not certification'));assert(txt.includes('Gujarat Carbon Observatory'));assert(txt.match(/[\u0a80-\u0aff]/));
const calc=read('calculators.html');const specs=calc.match(/const specs=(.*?);const guLabels=/s)[1];const formulas=calc.match(/const formulas=(.*?);const root=/s)[1];
const c=vm.runInNewContext('({specs:'+specs+', formulas:'+formulas+'})');assert.equal(c.specs.length,7);
const expected=[8616.6666666667,8000,5600,3900,25000,5000,6900];
c.specs.forEach((s,i)=>assert(Math.abs(c.formulas[i](...s[2].map(x=>x[1]))-expected[i])<1e-6));
console.log('12 lessons; 117 activity-stage checklists; 8 worksheets/51 prompts; 7 numeric formulas; attributed bilingual export: PASS');
'''
    subprocess.run(['node','-e',node,str(output)],check=True)
    print(json.dumps({'result':'PASS','files':len(files),'htmlDependenciesChecked':refs,'javascriptSyntaxChecks':scripts,'outputSHA256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);run(p.parse_args().output)
