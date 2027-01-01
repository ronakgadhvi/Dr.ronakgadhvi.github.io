#!/usr/bin/env python3
"""Local-only independent NWDP–LGD comparison. No geometries or records are exported.
Run with GDAL Python and the v87 audit module. Outputs only aggregate counts.
"""
import argparse, collections, importlib.util, json, pathlib, sys
from osgeo import gdal, ogr
ap=argparse.ArgumentParser()
ap.add_argument('--v87-module',required=True)
ap.add_argument('--lgd',required=True)
ap.add_argument('--previous',required=True)
ap.add_argument('--geojson',required=True)
a=ap.parse_args()
spec=importlib.util.spec_from_file_location('v87',a.v87_module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
d,_=m.read_lgd(a.lgd); ds,ts,vs,*_=m.convert(d)
di,_=m.single_index(ds); ti,_=m.single_index(ts); vi,_=m.single_index(vs)
old={r['id']:r for r in json.load(open(a.previous))}
assert set(old)==set(vi)
prior={k for k,r in old.items() if r['category']!='no_exact_id'}
dc=m.census_index(di); tc=m.census_index(ti)
gdal.UseExceptions()
src=ogr.Open(a.geojson); layer=src.GetLayer()
stats=collections.Counter(); by_id=collections.defaultdict(list); source_districts=set(); agency=collections.Counter()
gdal.PushErrorHandler('CPLQuietErrorHandler')
for f in layer:
    stats['features']+=1
    source_districts.add(f['district']);agency[f['src_agency']]+=1
    k=m.code(f['vlcode']); dt=m.code(f['dtcode']);tl=m.code(f['sdcode']);g=f.GetGeometryRef()
    valid=bool(g and not g.IsEmpty() and g.IsValid())
    stats['invalid_or_empty_features']+=not valid
    if not k or k=='999999999':stats['missing_placeholder_code_features']+=1;continue
    if k not in vi:stats['features_without_exact_lgd_code']+=1;continue
    v=vi[k];name=m.norm(f['village'])==m.norm(v['en'])
    dm=m.parent_code_match(dt,v['district'],di,dc)
    tm=m.parent_code_match(tl,v['taluka'],ti,tc)
    by_id[k].append((valid,name,dm in {'direct','census2011'} and tm in {'direct','census2011'},v['census2011']==k))
gdal.PopErrorHandler()
nw=set(by_id); recovered=nw-prior; remain=set(vi)-(prior|nw)
strict={k for k,rs in by_id.items() if len(rs)==1 and all(rs[0][:3])}
valid={k for k,rs in by_id.items() if any(r[0] for r in rs)}
name={k for k,rs in by_id.items() if any(r[0] and r[1] for r in rs)}
new_name=name&recovered; new_strict=strict&recovered
prior_valid={k for k,r in old.items() if k in prior and not r['invalid_only']}
prior_strict={k for k,r in old.items() if r['category']=='strict'}
districts={}
for k,dist in di.items():
    ids={i for i,v in vi.items() if v['district']==k}
    districts[dist['en']]={'lgd_records':len(ids),'previous_exact':len(prior&ids),'nwdp_exact':len(nw&ids),'new_exact':len(recovered&ids),'new_valid_name':len(new_name&ids),'new_strict':len(new_strict&ids),'combined_exact':len((prior|nw)&ids),'remaining':len(remain&ids)}
out={'source_sha256':m.digest(a.geojson),'source_crs':layer.GetSpatialRef().GetName(),'source_district_count':len(source_districts),'source_agency':dict(agency),'source_stats':dict(stats),'lgd_records':len(vi),'previous_exact':len(prior),'nwdp_exact':len(nw),'nwdp_valid_exact':len(valid),'nwdp_strict':len(strict),'nwdp_exact_codes_equal_lgd_census2011':sum(any(r[3] for r in rs) for rs in by_id.values()),'new_exact':len(recovered),'new_valid':len(valid&recovered),'new_valid_name':len(new_name),'new_strict':len(new_strict),'combined_exact':len(prior|nw),'combined_has_valid_geometry':len(prior_valid|valid),'combined_remaining':len(remain),'combined_at_least_one_source_strict':len(prior_strict|strict),'remaining_lgd_status':dict(collections.Counter(vi[k]['status'] for k in remain)),'remaining_without_census2011_code':sum(not vi[k]['census2011'] for k in remain),'previous_exact_missing_from_nwdp':len(prior-nw),'districts':districts,'publication_approved':False,'boundary_vintage':'2025 catalogue; geometry date unspecified; not current 2026 administrative boundary certification'}
print(json.dumps(out,ensure_ascii=False,indent=2))
