#!/usr/bin/env python3
"""Private independent topology QA on prepared display geometry; regenerate invalid views only.
Requires authorized original SOI source and the V8.7/V8.9 private inputs. No publication.
Never alter LGD record identities or source-evidence classification.
"""
import argparse,collections,importlib.util,json,math,shutil
from pathlib import Path
from osgeo import ogr,gdal

def load(path,prefix):
    s=path.read_text(encoding='utf8')
    if not s.startswith(prefix) or not s.rstrip().endswith(';'):raise ValueError('Unexpected input')
    return json.loads(s[len(prefix):].rstrip()[:-1])
def write(path,var,value):
    path.write_text('window.'+var+' = '+json.dumps(value,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
def valid(polys):
    if not polys or any(not poly or any(len(r)<4 or r[0]!=r[-1] or any(not math.isfinite(x) or not math.isfinite(y) for x,y in r) for r in poly) for poly in polys):return False
    g=ogr.CreateGeometryFromJson(json.dumps({'type':'MultiPolygon','coordinates':polys},separators=(',',':')))
    return bool(g and not g.IsEmpty() and g.IsValid() and g.GetArea()>0)
def exact_rings(g):
    t=ogr.GT_Flatten(g.GetGeometryType())
    if t==ogr.wkbPolygon:
        return [[[[r.GetX(i),r.GetY(i)] for i in range(r.GetPointCount())] for r in (g.GetGeometryRef(j) for j in range(g.GetGeometryCount()))]]
    if t==ogr.wkbMultiPolygon:
        return [p for i in range(g.GetGeometryCount()) for p in exact_rings(g.GetGeometryRef(i))]
    return []
def main():
    p=argparse.ArgumentParser()
    for n in ('data','soi-shp','v87-module','district-labels','out'):p.add_argument('--'+n,required=True,type=Path)
    a=p.parse_args();out=a.out.resolve()
    if any(x in {'release','carbon-observatory','private-atlas','.git','.github'} for x in out.parts) or any(((x/'.git'/'HEAD').is_file() or (x/'.git').is_file()) for x in (out,*out.parents)):raise ValueError('Use private output outside repo and release paths')
    if out.exists() and any(out.iterdir()):raise ValueError('Use empty output directory')
    spec=importlib.util.spec_from_file_location('v87',a.v87_module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    d=load(a.data/'gco-private-data.js','window.GCO_PRIVATE_DATA = ')
    assert d['publicationApproved'] is False
    v={x['id']:x for x in d['villages']};labels=json.loads(a.district_labels.read_text())
    assert set(labels)=={r['en'] for r in d['districts']}
    for row in d['districts']:
        r=labels[row['en']]
        assert r['gu'] and r['source'].startswith('https://')
        row['displayGu']=r['gu'];row['displayGuSource']=r['source']
    soi=load(a.data/'gco-private-soi.js','window.GCO_PRIVATE_SOI = ')
    nw=load(a.data/'gco-private-nwdp.js','window.GCO_PRIVATE_NWDP = ')
    gdal.UseExceptions();gdal.PushErrorHandler('CPLQuietErrorHandler')
    try:
        bad={i for i,r in enumerate(soi) if not valid(r['polys'])}
        nwbad=[i for i,r in enumerate(nw) if not valid(r['polys'])]
        if nwbad:raise ValueError('Unexpected invalid NWDP display geometries; do not silently render')
        src=ogr.Open(str(a.soi_shp));layer=src.GetLayer()
        ix=0;restored=collections.Counter()
        for f in layer:
            k=m.code(f.GetFieldAsString('Vill_LGD'));g=f.GetGeometryRef()
            if k not in v or not g or g.IsEmpty() or not g.IsValid():continue
            if ix>=len(soi):raise ValueError('Source alignment mismatch')
            row=soi[ix]
            assert (row['id'],row['oldDistrict'],row['oldTaluka'])==(k,m.code(f.GetFieldAsString('Dist_LGD')),m.code(f.GetFieldAsString('Subdis_LGD')))
            if ix in bad:
                assert m.generalized_polygons(g,ogr,55)==row['polys'],'Unexpected source feature ordering or content mismatch'
                for tol in (55,25,10,0):
                    h=g.SimplifyPreserveTopology(tol) if tol else g
                    polys=exact_rings(h) if h is not None and not h.IsEmpty() else []
                    if valid(polys):
                        row['polys']=polys;row['displayToleranceMetres']=tol
                        restored[str(tol)]+=1;break
                else:raise ValueError('Cannot regenerate valid display geometry from original feature')
            ix+=1
        assert ix==len(soi) and sum(restored.values())==len(bad)
        assert all(valid(r['polys']) for r in soi)
    finally:gdal.PopErrorHandler()
    for s,rows in [('soi',soi),('nwdp',nw)]:
        assert all(r['id'] in v and d['evidence'][r['id']][s]['valid'] for r in rows)
    assert len(soi)==19007 and len(nw)==18465 and len(v)==19205 and len(d['districts'])==34
    out.mkdir(parents=True,exist_ok=True)
    write(out/'gco-private-data.js','GCO_PRIVATE_DATA',d)
    write(out/'gco-private-soi.js','GCO_PRIVATE_SOI',soi)
    shutil.copyfile(a.data/'gco-private-nwdp.js',out/'gco-private-nwdp.js')
    report={'publicationApproved':False,'directoryRecords':len(v),'districtGujaratiDisplayLabels':len(labels),'soiFeatures':len(soi),'soiInvalidDisplayBefore':len(bad),'soiRegeneratedByToleranceM':dict(restored),'soiInvalidDisplayAfter':0,'nwdpFeatures':len(nw),'nwdpInvalidDisplayAfter':0,'sourceEvidenceUnchanged':True,'legalBoundaryCertified':False}
    (out/'private-topology-qa.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
