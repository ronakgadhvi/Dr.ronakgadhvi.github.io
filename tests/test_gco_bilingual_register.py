import collections, json, pathlib, re, subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/'carbon-observatory'
r=json.loads((BASE/'dataset-rights-register.json').read_text())
assets=r['assets']; families=r['families']
assert len(assets)==len({x['path'] for x in assets})==330
assert len(families)==21
assert sum(x['kind']=='data-document-metadata' for x in assets)==226
assert collections.Counter(families[x['family']]['status'] for x in assets)=={'conditional':89,'pending':164,'held':21,'review-original':56}
assert sum(x['bytes']==0 for x in assets)==5
assert len(r['absent'])==5 and not any(x in {a['path'] for a in assets} for x in r['absent'])
for family in families.values():
    for name in ('title','source','license','action'):
        assert len(family[name])==2 and all(family[name]) and re.search(r'[\u0a80-\u0aff]',family[name][1])
    assert family['evidence']
for a in assets:
    assert a['bytes']>=0 and re.fullmatch(r'[0-9a-f]{40}',a['blob'])
    assert a['family'] in families
    assert '..' not in pathlib.PurePosixPath(a['path']).parts
if (ROOT/'.git').exists():
    for a in assets:
        path=BASE/a['path']
        assert path.is_file(),a['path']
        if a['kind']=='data-document-metadata':
            assert path.stat().st_size==a['bytes'],a['path']
            assert subprocess.check_output(['git','hash-object',str(path)],cwd=ROOT,text=True).strip()==a['blob'],a['path']
print('Baseline register: 330 assets, 226 unchanged data/document/metadata assets, no final clearance; five zero-byte assets and five absent prior entries')
