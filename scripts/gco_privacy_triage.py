"""Read-only aggregate triage of GCO text blobs in reachable public history.
Pattern hits are indicators, not findings. Never print paths, values, blobs or author metadata.
"""
import argparse, json, re, subprocess
from pathlib import Path
from collections import Counter
from gco_audit_reachable_history import git, paths, gco, possible_outside
MAX_BYTES=4*1024*1024
EXT={'.html','.css','.js','.ts','.json','.geojson','.geojsonl','.csv','.tsv','.xml','.kml','.md','.txt','.py','.yml','.yaml','.svg','.sql','.ini','.env'}
PATTERNS={
    'email_like':re.compile(rb'(?i)(?<![\w.])[a-z0-9._%+-]{1,64}@[a-z0-9.-]{1,253}\.[a-z]{2,24}(?![\w.])'),
    'formatted_indian_mobile_like':re.compile(rb'(?<!\d)(?:\+91[ -]?[6-9]\d{4}[ -]?\d{5}|[6-9]\d{4}[- ]\d{5})(?!\d)'),
    'private_key_header_like':re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----'),
    'github_token_like':re.compile(rb'(?<![A-Za-z0-9])(?:gh[pousr]_[A-Za-z0-9]{30,255}|github_pat_[A-Za-z0-9_]{40,255})(?![A-Za-z0-9])'),
    'aws_access_key_like':re.compile(rb'(?<![A-Z0-9])(?:AKIA|ASIA)[A-Z0-9]{16}(?![A-Z0-9])')
}
def indicators(b):
    return {k for k,p in PATTERNS.items() if p.search(b)}
def audit(repo,expected):
    if git(repo,'rev-parse','--is-shallow-repository').strip()!=b'false':raise ValueError('full checkout required')
    commits=set(git(repo,'rev-list','--all').decode().split())
    pins=json.loads(Path(expected).read_text())['branches']
    if not all(p['commit'] in commits for p in pins):raise ValueError('original tip unavailable')
    all_blobs=set(); text_blobs=set(); pairs=set()
    for sha in sorted(commits):
        for path,blob in paths(repo,sha):
            if gco(path) or possible_outside(path):
                pairs.add((path,blob));all_blobs.add(blob)
                if Path(path).suffix.lower() in EXT:text_blobs.add(blob)
    counts=Counter();scanned=large=nontext=with_indicator=0
    for blob in sorted(text_blobs):
        size=int(git(repo,'cat-file','-s',blob))
        if size>MAX_BYTES:large+=1;continue
        b=git(repo,'cat-file','blob',blob)
        if b'\x00' in b:nontext+=1;continue
        try:b.decode('utf-8')
        except UnicodeDecodeError:nontext+=1;continue
        scanned+=1;hits=indicators(b)
        if hits:with_indicator+=1
        counts.update(hits)
    return {'scope':'GCO and GCO-labelled outside data paths, reachable Git refs only; deduplicated blob content; aggregate pattern counts, no matches or paths emitted','commits':len(commits),'originalBranchPinsVerified':len(pins),'pathBlobVersions':len(pairs),'uniqueBlobs':len(all_blobs),'textCandidateBlobs':len(text_blobs),'textBlobsScanned':scanned,'oversizeTextBlobsSkipped':large,'nonUtf8OrBinaryTextCandidatesSkipped':nontext,'otherBlobsNotScanned':len(all_blobs-text_blobs),'blobsWithAnyIndicator':with_indicator,'blobHitsByIndicator':{k:counts[k] for k in PATTERNS},'maxTextBytes':MAX_BYTES,'limitations':['Benign public contacts, example strings and unrelated numbers can trigger patterns; absence does not rule out personal data or secrets.','Not a classification of actual identities, confidential material, copyright, source terms or IP ownership.','Archives, binary files, images, spreadsheets, encrypted or oversized files, unrecognized formats, commit messages/author data, caches, forks, artefacts and deleted/unreachable refs not inspected.','No repository mutation, no credential disclosure, no copy of any matched material.']}
def selftest():
    for name,value in [('email_like',b'example@example.invalid'),('formatted_indian_mobile_like',b'+91 98765 43210'),('private_key_header_like',b'-----BEGIN '+b'PRIVATE KEY-----'),('github_token_like',b'ghp_'+b'X'*36),('aws_access_key_like',b'AKIA'+b'X'*16)]:
        assert name in indicators(value)
    assert not indicators(b'synthetic plain text with no matches')
    print('Synthetic pattern tests passed (no values emitted).')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path('.'));p.add_argument('--expected',type=Path,default=Path('release/gco-v85-public-exposure-audit.json'));p.add_argument('--output',type=Path);p.add_argument('--self-test',action='store_true');a=p.parse_args()
    if a.self_test:selftest()
    else:
        if not a.output:raise ValueError('output required')
        result=audit(a.repo,a.expected);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
