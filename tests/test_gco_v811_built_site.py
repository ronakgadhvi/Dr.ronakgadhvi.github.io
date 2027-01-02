"""Verify the Jekyll Pages-style artifact contains only the approved GCO tree."""
import argparse, json, hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--site',type=Path,required=True);a=p.parse_args()
s=a.site.resolve();root=Path(__file__).resolve().parent.parent
m=json.loads((root/'review/gco-v810-allowlist.json').read_text())
expected=m['files'];actual={x.relative_to(s/'carbon-observatory').as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in (s/'carbon-observatory').rglob('*') if x.is_file()}
assert actual==expected, {'missing':sorted(set(expected)-set(actual)), 'extra':sorted(set(actual)-set(expected)), 'different':sorted(k for k in set(expected)&set(actual) if expected[k]!=actual[k])}
for x in ('scripts','review','tests','.github'):
    assert not (s/x).exists(),x
for x in ('index.html','sitemap.xml','google2539bba64f02c3b6.html'):
    assert (s/x).is_file(),x
    assert (s/x).read_bytes()==(root/x).read_bytes(),x
# Every personal-site image is unchanged; no user-specific data is printed.
original={x.relative_to(root/'assets').as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in (root/'assets').rglob('*') if x.is_file()}
for path,digest in original.items():
    assert (s/'assets'/path).is_file() and hashlib.sha256((s/'assets'/path).read_bytes()).hexdigest()==digest,path
print(json.dumps({'status':'PASS','gcoFiles':len(actual),'excludedDevelopmentDirs':4,'originalPersonalAssetsPreserved':True}))
