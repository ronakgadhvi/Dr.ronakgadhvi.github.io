"""Metadata-only scan of Git commits reachable from fetched public refs.

Run in a full checkout. No raw contents, author emails, map or project records
are read or exported. Results are aggregate counts and commit pins only.
"""
from pathlib import Path
from collections import Counter
import argparse,json,subprocess

def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args])
def paths(repo,commit):
    for entry in git(repo,'ls-tree','-r','-z',commit).split(b'\0'):
        if not entry:continue
        meta,name=entry.split(b'\t',1)
        mode,typ,sha=meta.split(b' ')
        if typ==b'blob':yield name.decode('utf-8',errors='surrogateescape'),sha.decode('ascii')
def gco(p):
    return p.startswith('carbon-observatory/')
def possible_outside(p):
    # Track GCO-labelled non-portal data-like paths without disclosing names.
    low=p.lower()
    return not gco(p) and ('gco' in low or 'carbon-observatory' in low) and low.endswith(('.csv','.geojson','.geojsonl','.json','.zip','.xlsx','.docx','.parquet','.rar','.kml','.png','.tif'))
def audit(repo,baseline,expected):
    repo=Path(repo)
    if git(repo,'rev-parse','--is-shallow-repository').strip()!=b'false':raise ValueError('Full checkout required')
    b=json.loads(Path(baseline).read_text());base={v['path']:v for v in b['assets']}
    pins=json.loads(Path(expected).read_text())
    refs=git(repo,'for-each-ref','--format=%(refname) %(objectname)','refs/remotes/origin/','refs/tags/','refs/heads/').decode().splitlines()
    tip_shas=set()
    for line in refs:
        ref,sha=line.rsplit(' ',1)
        # Resolve branch and annotated tags to commit; noncommit tags not histories.
        try:tip_shas.add(git(repo,'rev-parse',sha+'^{commit}').decode().strip())
        except subprocess.CalledProcessError:continue
    commits=set(git(repo,'rev-list','--all').decode().split())
    missing=[x['branch'] for x in pins['branches'] if x['commit'] not in commits]
    if missing:raise ValueError('Missing pinned branch history: '+str(missing))
    tip_pairs=set();all_pairs=set();outside=set();commit_with_gco=0
    for sha in sorted(commits):
        one=set()
        for p,blob in paths(repo,sha):
            if gco(p):one.add((p.removeprefix('carbon-observatory/'),blob))
            elif possible_outside(p):outside.add((p,blob))
        if one:commit_with_gco+=1
        all_pairs.update(one)
        if sha in tip_shas:tip_pairs.update(one)
    klass=Counter();exact=0
    for path,blob in all_pairs:
        a=base.get(path)
        klass[a['disposition'] if a else 'unclassified-path']+=1
        if a and a['blob']==blob:exact+=1
    return {'stage':'V8.5','scope':'All commits reachable from fetched local/remote branches and tags at run time; Git metadata only','commitCount':len(commits),'commitsContainingGCO':commit_with_gco,'refsScanned':len(refs),'distinctCommitTips':len(tip_shas),'pinnedOriginalBranchesVerified':len(pins['branches']),'uniqueGCOPaths':len({p for p,_ in all_pairs}),'uniqueGCOPathBlobVersions':len(all_pairs),'versionsObservedOnlyInHistory':len(all_pairs-tip_pairs),'exactBaselineVersions':exact,'changedOrNewVersions':len(all_pairs)-exact,'pathClassificationCounts':dict(sorted(klass.items())),'possibleOutsidePortalDataLikeVersions':len(outside),'privacyLimitations':['Path-based categories are not determinations of content, privacy or rights.','Only reachable commit metadata is covered; no forks, clones, cached views, unreachable objects, PR refs outside fetched refs, release and Actions artifact content, or deleted branches are certified.','No data removed, no private data copied, no production deployment, no history rewrite.']}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,default=Path('.'));p.add_argument('--baseline',type=Path,default=Path('release/gco-v84-separation.json'))
    p.add_argument('--expected',type=Path,default=Path('release/gco-v85-public-exposure-audit.json'));p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();result=audit(a.repo,a.baseline,a.expected)
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
