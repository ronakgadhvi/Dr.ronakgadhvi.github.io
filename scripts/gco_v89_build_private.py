#!/usr/bin/env python3
"""Merge evidence classifications, not polygons; build private offline review only."""
import argparse,collections,importlib.util,json,shutil
from pathlib import Path
from osgeo import ogr,gdal,osr
C=collections.Counter
DD=collections.defaultdict

def load_js(path):
    prefix='window.GCO_PRIVATE_DATA = '
    s=path.read_text(encoding='utf8')
    if not s.startswith(prefix) or not s.rstrip().endswith(';'):raise ValueError('Unexpected prior private dataset')
    return json.loads(s[len(prefix):].rstrip()[:-1])

def main():
    p=argparse.ArgumentParser()
    for name in ['v87-module','previous-data','nwdp','gap-review','coastal-review','out']:
        p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    out=a.out.resolve()
    if any(x in {'release','carbon-observatory','private-atlas','.git','.github'} for x in out.parts) or any(((x/'.git'/'HEAD').is_file() or (x/'.git').is_file()) for x in (out,*out.parents)):
        raise ValueError('Private output must be outside project checkout and publication trees')
    if out.exists() and any(out.iterdir()):raise ValueError('Choose a new empty private output directory')
    spec=importlib.util.spec_from_file_location('v87',a.v87_module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    base=load_js(a.previous_data)
    if base.get('publicationApproved') is not False:raise ValueError('Expected private-only input')
    ds,ts,vs=({r['id']:r for r in base[k]} for k in ('districts','talukas','villages'))
    old={r['id']:r for r in base['crosswalk']}
    assert set(old)==set(vs) and len(vs)==19205 and len(ts)==309 and len(ds)==34
    dc,tc=m.census_index(ds),m.census_index(ts)
    stats=C()
    records=DD(list);nwpolys=[]
    gdal.UseExceptions();gdal.PushErrorHandler('CPLQuietErrorHandler')
    src=ogr.Open(str(a.nwdp));layer=src.GetLayer()
    # Native geometry is a projected metre CRS. Generalize EACH source feature separately;
    # never mosaic, snap, dissolve or substitute another source's feature.
    sr=layer.GetSpatialRef()
    if not sr.IsProjected() or abs(sr.GetLinearUnits()-1)>1e-6:raise ValueError('Expected projected metre CRS')
    try:
        for f in layer:
            stats['features']+=1
            k=m.code(f['vlcode'])
            g=f.GetGeometryRef()
            valid=bool(g and not g.IsEmpty() and g.IsValid())
            if k not in vs:continue
            v=vs[k]
            d=m.parent_code_match(m.code(f['dtcode']),v['district'],ds,dc)
            t=m.parent_code_match(m.code(f['sdcode']),v['taluka'],ts,tc)
            name=m.norm(f['village'])==m.norm(v['en'])
            records[k].append((valid,name,d in {'direct','census2011'} and t in {'direct','census2011'}))
            if valid:
                polys=m.generalized_polygons(g,ogr,55.0)
                if polys and all(poly and all(len(ring)>=4 and ring[0]==ring[-1] for ring in poly) for poly in polys):
                    nwpolys.append({'id':k,'polys':polys})
                else:stats['not_rendered']+=1
    finally:gdal.PopErrorHandler()
    gap_raw=json.loads(a.gap_review.read_text());gap={r['id']:r for r in gap_raw}
    coastal_raw=json.loads(a.coastal_review.read_text());coastal={r['id']:r for r in coastal_raw}
    assert len(gap_raw)==len(gap)==583 and len(coastal_raw)==len(coastal)==68 and set(coastal)<=set(gap)
    evidence={}
    for k in vs:
        prev=old[k]; rec=records.get(k,[])
        soi_exact=prev['category']!='no_exact_id'
        soi_valid=soi_exact and not prev['invalid_only']
        soi_strict=prev['category']=='strict'
        nw_valid=any(r[0] for r in rec)
        nw_strict=len(rec)==1 and all(rec[0])
        exact=soi_exact or bool(rec)
        valid=soi_valid or nw_valid
        strict=soi_strict or nw_strict
        # Name and alias candidates remain distinct from exact-code evidence.
        assert (k in gap)==(not exact)
        previous_candidate=not exact and gap[k]['tier']!='no_valid_exact_name_or_alias_candidate'
        nc=coastal.get(k)
        status='strict' if strict else 'review' if valid else 'invalid' if exact else 'candidate' if previous_candidate or nc else 'unmatched'
        evidence[k]={'status':status,'soi':{'features':prev['soi_features'],'valid':soi_valid,'strict':soi_strict},'nwdp':{'features':len(rec),'valid':nw_valid,'strict':nw_strict},'previousCandidate':bool(previous_candidate),'coastalCandidateCount':nc['source_feature_count'] if nc else 0,'coastalSameParentCount':nc['same_parent_count'] if nc else 0}
    counts=C(e['status'] for e in evidence.values())
    assert dict(counts)==dict(C({'strict':17116,'review':1505,'invalid':1,'candidate':198,'unmatched':385})), counts
    groups=DD(set)
    for v,gps in base['gpLinks'].items():
        assert v in vs
        for gp in gps:groups[gp].add(v)
    assert len(base['gps'])==14607 and len(groups)==14607 and sum(len(v)>1 for v in groups.values())==2400 and sum(map(len,groups.values()))==19018
    assert len({p['id'] for p in nwpolys})==18465
    assert len({p['id'] for p in base['polygons']})==18001
    data={k:base[k] for k in ('districts','talukas','villages','gps','blocks','gpLinks','blockLinks')}
    data.update({'publicationApproved':False,'edition':'2026-12-29','evidence':evidence,'counts':dict(counts),'groupCount':2400,'sourceMeta':{'soi':{'edition':'SOI DBF 2024-12-11','featureCount':len(base['polygons'])},'nwdp':{'edition':'NWDP catalogue 2025; geometry date unspecified','featureCount':len(nwpolys)}}})
    out.mkdir(parents=True,exist_ok=True)
    def write(name,var,content):
        (out/name).write_text('window.'+var+' = '+json.dumps(content,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    write('gco-private-data.js','GCO_PRIVATE_DATA',data)
    write('gco-private-soi.js','GCO_PRIVATE_SOI',base['polygons'])
    write('gco-private-nwdp.js','GCO_PRIVATE_NWDP',nwpolys)
    print(json.dumps({'result':'PASS','directoryRecords':len(vs),'districts':len(ds),'subdistricts':len(ts),'gps':len(groups),'gpLinks':sum(map(len,groups.values())),'groupCandidates':2400,'statuses':dict(counts),'coastalCandidateRecords':len(coastal),'nwdpSourceFeatures':stats['features'],'nwdpRenderableFeatures':len(nwpolys),'nwdpNotRendered':stats['not_rendered'],'soiRenderableFeatures':len(base['polygons']),'publicClearance':False},indent=2))
if __name__=='__main__':main()
