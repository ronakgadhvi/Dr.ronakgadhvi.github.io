#!/usr/bin/env python3
"""Private candidate triage only; no verified geometry/recoding claims or map export.
All name/parent or Census alias matches remain human-review candidates.
"""
import argparse, collections, importlib.util, json
from pathlib import Path
from osgeo import ogr,gdal
C=collections.Counter; DD=collections.defaultdict
p=argparse.ArgumentParser()
p.add_argument('--v87-module',required=True)
p.add_argument('--lgd',required=True)
p.add_argument('--soi',required=True)
p.add_argument('--nwdp',required=True)
p.add_argument('--out',required=True,type=Path)
a=p.parse_args()
if any(x in {'release','carbon-observatory','private-atlas','.git','.github'} for x in a.out.resolve().parts) or any(((x/'.git'/'HEAD').is_file() or (x/'.git').is_file()) for x in (a.out.resolve(),*a.out.resolve().parents)):
    raise ValueError('Use private output path')
spec=importlib.util.spec_from_file_location('v87',a.v87_module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
d,_=m.read_lgd(a.lgd);ds,ts,vs,*_=m.convert(d)
di,_=m.single_index(ds);ti,_=m.single_index(ts);vi,_=m.single_index(vs)
dc=m.census_index(di);tc=m.census_index(ti);vc=m.census_index(vi)
cur_names=DD(set)
for v in vs:
    cur_names[(v['district'],v['taluka'],m.norm(v['en']))].add(v['id'])
sources={}; byname=DD(list); bycode=DD(list); exact=set(); counts=C()
parent_support=DD(C)
gdal.UseExceptions();gdal.PushErrorHandler('CPLQuietErrorHandler')
try:
    for label,path,fields in [
        ('SOI',a.soi,('Vill_LGD','Vill_name','Dist_LGD','Subdis_LGD','District','Sub_dist')),
        ('NWDP',a.nwdp,('vlcode','village','dtcode','sdcode','district','subdistric'))]:
        dsr=ogr.Open(path);layer=dsr.GetLayer()
        for f in layer:
            code,name,dt,tl,dname,tname=[f.GetFieldAsString(key) for key in fields]
            code=m.code(code)
            if code=='999999999':code=''
            dt=m.code(dt);tl=m.code(tl)
            g=f.GetGeometryRef();valid=bool(g and not g.IsEmpty() and g.IsValid())
            fkey=(label,f.GetFID())
            r={'source':label,'fid':f.GetFID(),'code':code,'name':name,'district_code':dt,'taluka_code':tl,'district_name':dname,'taluka_name':tname,'valid':valid}
            sources[fkey]=r
            counts[label+'_features']+=1
            if m.norm(name):byname[m.norm(name)].append(fkey)
            if code:bycode[code].append(fkey)
            if code in vi:
                exact.add(code);v=vi[code]
                if valid and m.norm(v['en'])==m.norm(name) and dt and tl:
                    parent_support[(label,dt,tl)][(v['district'],v['taluka'])]+=1
finally:gdal.PopErrorHandler()
missing=set(vi)-exact
assert len(missing)==583 and len(vi)==19205 and len(exact)==18622
def parent(r,v):
    d=m.parent_code_match(r['district_code'],v['district'],di,dc);t=m.parent_code_match(r['taluka_code'],v['taluka'],ti,tc)
    if d in {'direct','census2011'} and t in {'direct','census2011'}:return 'direct_or_census_parent'
    n=parent_support[(r['source'],r['district_code'],r['taluka_code'])][(v['district'],v['taluka'])]
    if n>=2:return 'historical_parent_supported_by_exact_code_name_matches'
    if d in {'direct','census2011'} or m.norm(r['district_name'])==m.norm(di[v['district']]['en']):return 'district_only'
    return 'unknown_or_conflicting'
records=[];tier_counts=C();district_counts=DD(C);candidate_counts=C()
for k in sorted(missing):
    v=vi[k]; oldcode=v.get('census2011',''); n=m.norm(v['en'])
    keys=set(byname.get(n,[]))
    if oldcode:keys.update(bycode.get(oldcode,[]))
    candidates=[]
    for key in sorted(keys):
        r=sources[key]
        if not r['valid']:continue
        name=m.norm(r['name'])==n
        alias=bool(oldcode and oldcode==r['code'] and vc[oldcode]=={k})
        occupied=r['code'] in vi and r['code']!=k
        pb=parent(r,v)
        distinct_current_name=len(cur_names[(v['district'],v['taluka'],n)])==1
        if occupied:
            rank='occupied_other_current_code'
        elif alias and name and pb=='direct_or_census_parent' and distinct_current_name:
            rank='census_alias_name_parent_candidate'
        elif name and pb=='direct_or_census_parent' and distinct_current_name:
            rank='name_parent_candidate'
        elif name and pb=='historical_parent_supported_by_exact_code_name_matches' and distinct_current_name:
            rank='name_historical_parent_candidate'
        elif alias:
            rank='census_alias_needs_review'
        elif name and pb=='district_only':
            rank='name_district_only_candidate'
        else:
            rank='name_other_parent_candidate'
        candidates.append(r|{'rank':rank,'parent_basis':pb,'name_match':name,'census_alias':alias,'currently_assigned_other_code':occupied})
    ranks=['census_alias_name_parent_candidate','name_parent_candidate','name_historical_parent_candidate','census_alias_needs_review','name_district_only_candidate','occupied_other_current_code','name_other_parent_candidate']
    best=next((rank for rank in ranks if any(c['rank']==rank for c in candidates)), 'no_valid_exact_name_or_alias_candidate')
    source_unique=all(sum(1 for x in candidates if x['rank']==best and x['source']==s)<=1 for s in ('SOI','NWDP'))
    if best in ranks[:4] and not source_unique:best='multiple_features_same_candidate_tier'
    tier_counts[best]+=1;district_counts[di[v['district']]['en']][best]+=1
    candidate_counts['any_valid_name_or_alias']+=bool(candidates)
    candidate_counts['any_unoccupied_valid_name_or_alias']+=any(not c['currently_assigned_other_code'] for c in candidates)
    records.append({'id':k,'en':v['en'],'gu':v['gu'],'district':di[v['district']]['en'],'taluka':ti[v['taluka']]['en'],'census2011':oldcode,'status':v['status'],'tier':best,'candidate_count':len(candidates),'candidates':candidates,'verified_geometry':False})
# Detect reused candidate features among unresolved records, never implicitly select any.
claims=DD(set)
for r in records:
    for c in r['candidates']:
        if c['rank'] in ('census_alias_name_parent_candidate','name_parent_candidate','name_historical_parent_candidate','census_alias_needs_review'):
            claims[(c['source'],c['fid'])].add(r['id'])
shared={k for k,v in claims.items() if len(v)>1}
stats={'exact_code_coverage':len(exact),'unmatched_records':len(missing),'source_feature_counts':dict(counts),'tiers':dict(tier_counts),'candidate_counts':dict(candidate_counts),'shared_candidate_features':len(shared),'unresolved_records_in_shared_candidate_groups':len(set().union(*(claims[k] for k in shared))) if shared else 0,'per_district':{k:dict(v) for k,v in sorted(district_counts.items())},'new_verified_boundary_count':0,'publication_approved':False}
a.out.mkdir(parents=True,exist_ok=True)
(a.out/'v881-private-gap-review.json').write_text(json.dumps(records,ensure_ascii=False,indent=1))
(a.out/'v881-aggregate.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
print(json.dumps(stats,ensure_ascii=False,indent=2))
