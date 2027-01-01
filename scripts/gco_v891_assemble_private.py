#!/usr/bin/env python3
"""Assemble V8.9.1 as a private offline revision of V8.9. No deployment."""
import argparse,shutil,json
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('previous-website','atlas','data','out'):p.add_argument('--'+k,required=True,type=Path)
a=p.parse_args();out=a.out.resolve()
if any(x in {'release','carbon-observatory','private-atlas','.git','.github'} for x in out.parts) or any(((x/'.git'/'HEAD').is_file() or (x/'.git').is_file()) for x in (out,*out.parents)):raise ValueError('Private output must be outside checkout and publication directories')
if out.exists():raise ValueError('Choose new directory')
qa=json.loads((a.data/'private-topology-qa.json').read_text());assert qa['publicationApproved'] is False and qa['soiInvalidDisplayAfter']==qa['nwdpInvalidDisplayAfter']==0
prev=a.previous_website
if 'administrative-atlas/index.html' not in (prev/'index.html').read_text():raise ValueError('Unexpected previous private preview home')
shutil.copytree(prev,out,ignore=shutil.ignore_patterns('administrative-atlas','OPEN_FIRST.txt','*CHECK.json'))
atlas=out/'administrative-atlas';atlas.mkdir()
for n in ('index.html','atlas.js','atlas.css','map-core.js'):shutil.copyfile(a.atlas/n,atlas/n)
for n in ('gco-private-data.js','gco-private-soi.js','gco-private-nwdp.js'):shutil.copyfile(a.data/n,atlas/n)
for n in ('NotoSansGujarati-Regular.ttf','NotoSansGujarati-Bold.ttf','OFL.txt'):shutil.copyfile(out/n,atlas/n)
shutil.copyfile(a.data/'private-topology-qa.json',out/'PRIVATE_TOPOLOGY_QA.json')
print(out)
