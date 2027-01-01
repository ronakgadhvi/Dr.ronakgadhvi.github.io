#!/usr/bin/env python3
"""Local-only LGD–SOI audit. Requires Python 3 and GDAL's osgeo Python bindings.
No network, no source uploads, no output unless --out specifies a private directory.
Do not publish output files: source redistribution / privacy / geospatial review is pending.
"""
import argparse, collections, hashlib, json, re, unicodedata, warnings, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

S='{urn:schemas-microsoft-com:office:spreadsheet}'
C=collections.Counter
DD=collections.defaultdict
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def code(s):
    s=str(s or '').strip()
    if re.fullmatch(r'[0-9]+(?:\.0+)?',s):
        return str(int(s.split('.')[0])) if int(s.split('.')[0])>0 else ''
    return ''
def rows(f):
    for _,r in ET.iterparse(f,events=('end',)):
        if r.tag!=S+'Row':continue
        a=[]
        for c in r.findall(S+'Cell'):
            idx=int(c.attrib.get(S+'Index',len(a)+1))
            if idx<=len(a):raise ValueError('Invalid SpreadsheetML cell index')
            a+=['']*(idx-len(a)-1)
            d=c.find(S+'Data')
            a.append((d.text or '').strip() if d is not None else '')
        yield a
        r.clear()
def norm(s):
    return ''.join(ch for ch in unicodedata.normalize('NFKC',s or '').casefold() if ch.isalnum())
def local_gu(s):
    # Non-Gujarati local-name entries (English, numeric, empty) are not translated.
    return s if any('\u0a80'<=c<='\u0aff' for c in s or '') else ''
def by_id(items):
    d=DD(list)
    for x in items:d[x['id']].append(x)
    return d
def single_index(items):
    grouped=by_id(items)
    return {k:v[0] for k,v in grouped.items() if len(v)==1},grouped
def read_lgd(path):
    pref={
        'district':'districtofSpecificState','subdistrict':'subDistrictofSpecificState',
        'village':'villageofSpecificState','pri':'priLbSpecificState','ulb':'ulbSpecificState',
        'gpmap':'villageGramPanchayatMapping','block':'blockofspecificState',
        'blockmap':'allBlockStateWithCoveredVillage1'}
    out={}; inv={}
    with zipfile.ZipFile(path) as z:
        for key,p in pref.items():
            names=[x for x in z.namelist() if Path(x).name.startswith(p)]
            if len(names)!=1:raise ValueError('Unexpected archive schema: '+key)
            meta=z.getinfo(names[0])
            if meta.file_size>100_000_000:raise ValueError('Archive member exceeds bound')
            with z.open(meta) as f:
                data=[]
                for r in rows(f):
                    if key=='blockmap':
                        if len(r)>=8 and code(r[0])=='24' and code(r[2]) and code(r[4]) and code(r[6]):data.append(r)
                    elif len(r)>1 and code(r[0]) and code(r[1]):data.append(r)
                out[key]=data;inv[key]={'rows':len(data),'bytes':meta.file_size}
    return out,inv
def convert(d):
    # No name-based merges, even when names duplicate; preserve source text and codes.
    ds=[{'id':code(r[1]),'en':r[3],'gu':local_gu(r[4]),'census2011':code(r[6])} for r in d['district']]
    ts=[{'id':code(r[3]),'district':code(r[1]),'en':r[5],'gu':local_gu(r[6]),'census2011':code(r[8])} for r in d['subdistrict']]
    vs=[{'id':code(r[5]),'district':code(r[1]),'taluka':code(r[3]),'en':r[7],'gu':local_gu(r[8]),'status':r[9],'census2011':code(r[11])} for r in d['village']]
    ps=[{'id':code(r[3]),'type':code(r[1]),'en':r[5],'gu':local_gu(r[6]),'parent':code(r[7])} for r in d['pri']]
    bs=[{'id':code(r[3]),'district':code(r[1]),'en':r[5],'gu':local_gu(r[6])} for r in d['block']]
    us=[{'id':code(r[3]),'type':code(r[1]),'en':r[5],'gu':local_gu(r[6])} for r in d['ulb']]
    gm=[{'village':code(r[9]),'district':code(r[1]),'taluka':code(r[5]),'gp':code(r[13])} for r in d['gpmap']]
    bm=[{'village':code(r[6]),'district':code(r[2]),'block':code(r[4])} for r in d['blockmap']]
    return ds,ts,vs,ps,bs,us,gm,bm
def link_audit(villages,parents,relations,kind):
    # Explicit local-body code only, no inference from missing relation rows.
    pairs=set(); raw=C(); state=C()
    for r in relations:
        vid,pid=r['village'],r[kind]
        if not pid:raw['blank_parent_rows']+=1;continue
        raw['nonblank_parent_rows']+=1
        if not vid or vid not in villages:raw['village_missing_or_ambiguous_rows']+=1;continue
        if pid not in parents:raw['parent_missing_or_ambiguous_rows']+=1;continue
        v=villages[vid];p=parents[pid]
        # A stale mapping's district/taluka isn't silently attributed to current unit.
        if r['district']!=v['district'] or (kind=='gp' and r['taluka']!=v['taluka']) or (kind=='block' and p['district']!=v['district']):
            raw['parent_context_conflict_rows']+=1;continue
        pair=(vid,pid)
        if pair in pairs:raw['duplicate_rows']+=1
        pairs.add(pair)
    byv=DD(set);byp=DD(set)
    for v,p in pairs:byv[v].add(p);byp[p].add(v)
    for p in parents:state[len(byp[p])]+=1
    groups={p for p in parents if len(byp[p])>1}
    return {'metrics':dict(raw)|{'distinct_accepted_links':len(pairs),'villages_linked':len(byv),'parents_linked':len([p for p,v in byp.items() if v]),'parents_sans_links':state[0],'villages_multiple_parents':sum(len(x)>1 for x in byv.values()),'parent_link_count_histogram':{str(k):v for k,v in sorted(state.items())},'parents_multiple_villages':len(groups),'distinct_villages_linked_to_multiple_village_parents':len(set().union(*(byp[p] for p in groups))) if groups else 0,'largest_parent_village_count':max(state.keys(),default=0)},'byv':byv,'byp':byp}
def polygon_rings(g,ogr):
    gt=ogr.GT_Flatten(g.GetGeometryType())
    if gt==ogr.wkbPolygon:
        return [[[round(r.GetX(i),1),round(r.GetY(i),1)] for i in range(r.GetPointCount())] for r in (g.GetGeometryRef(j) for j in range(g.GetGeometryCount())) if r.GetPointCount()>=4]
    return []
def generalized_polygons(g,ogr,tolerance):
    # Local visualization only; no area/ownership measurement from simplified coordinates.
    h=g.SimplifyPreserveTopology(tolerance)
    if h is None or h.IsEmpty():return []
    gt=ogr.GT_Flatten(h.GetGeometryType())
    if gt==ogr.wkbPolygon:return [polygon_rings(h,ogr)]
    if gt==ogr.wkbMultiPolygon:return [polygon_rings(h.GetGeometryRef(i),ogr) for i in range(h.GetGeometryCount())]
    return []
def parent_code_match(source, target, master, census_index):
    if not source:return 'missing'
    if source==target:return 'direct'
    # Never substitute census for a contradictory current LGD code.
    if source in master:return 'other_current_code'
    ids=census_index.get(source,set())
    if len(ids)==1 and target in ids:return 'census2011'
    if len(ids)>1:return 'ambiguous_census2011'
    return 'unresolved'
def census_index(master):
    r=DD(set)
    for k,v in master.items():
        if v.get('census2011'):r[v['census2011']].add(k)
    return r
def spatial_audit(shp,vi,vg,di,ti,with_map=False,tolerance=55):
    from osgeo import ogr,gdal
    gdal.UseExceptions()
    ds=ogr.Open(str(shp),0)
    if ds is None:raise ValueError('Shapefile not readable')
    layer=ds.GetLayer(0)
    srs=layer.GetSpatialRef()
    if not srs or not srs.IsProjected():raise ValueError('Expected projected source CRS')
    srs.AutoIdentifyEPSG()
    crs=srs.GetAuthorityCode(None)
    if crs!='3395':raise ValueError(f'Unexpected CRS: {crs}')
    gr=DD(list);stats=C(); oldds=set();oldts=set();maprows=[];details=[]; dci=census_index(di);tci=census_index(ti);parent_basis=C()
    candidate_names=DD(set)
    for k,v in vi.items():candidate_names[(v['district'],v['taluka'],norm(v['en']))].add(k)
    gdal.PushErrorHandler('CPLQuietErrorHandler')
    try:
        for f in layer:
            def val(n):return f.GetFieldAsString(n)
            vid=code(val('Vill_LGD'));dt=code(val('Dist_LGD'));tl=code(val('Subdis_LGD'))
            sentinel=vid=='999999999'
            if sentinel:stats['sentinel_999999999_features']+=1;vid=''
            name=val('Vill_name');geo=f.GetGeometryRef()
            if dt:oldds.add(dt)
            if tl:oldts.add(tl)
            invalid=geo is None or geo.IsEmpty() or not geo.IsValid()
            stats['features']+=1
            if invalid:stats['invalid_or_empty_features']+=1
            if not vid and not sentinel:stats['missing_or_non_numeric_village_id_features']+=1
            if vid:gr[vid].append({'fid':f.GetFID(),'district':dt,'taluka':tl,'name':name,'valid':not invalid})
            if not vid or vid not in vi:
                status='ambiguous_lgd_id' if vid in vg else ('unmatched_soi_id' if vid else ('placeholder_soi_id' if sentinel else 'missing_soi_id'))
                if name and len(candidate_names[(dt,tl,norm(name))])==1:stats['unmatched_features_with_unique_exact_name_parent_candidate']+=1
            else:
                v=vi[vid]
                dm=parent_code_match(dt,v['district'],di,dci);tm=parent_code_match(tl,v['taluka'],ti,tci)
                parent_basis[(dm,tm)]+=1
                qualified=dm in {'direct','census2011'} and tm in {'direct','census2011'}
                direct=dm==tm=='direct'
                gr[vid][-1]['district_basis']=dm;gr[vid][-1]['taluka_basis']=tm
                gr[vid][-1]['parent_normalized']=qualified
                if direct:stats['exact_id_raw_parent_same_features']+=1
                elif qualified:stats['exact_id_census_normalized_parent_same_features']+=1
                status='exact_id_parent_reconciled' if qualified else 'exact_id_parent_changed_or_inconsistent'
                if norm(name)!=norm(v['en']):stats['exact_id_name_disagreement_features']+=1
            stats[status]+=1
            if not invalid and vid in vi and with_map:
                polys=generalized_polygons(geo,ogr,tolerance)
                if polys:
                    maprows.append({'id':vid,'oldDistrict':dt,'oldTaluka':tl,'nameMatch':norm(name)==norm(vi[vid]['en']),'parentMatch':status=='exact_id_parent_reconciled','districtBasis':dm,'talukaBasis':tm,'polys':polys})
                else:stats['map_simplification_failed_features']+=1
    finally:gdal.PopErrorHandler()
    exact=set(gr)&set(vi); same=set(); direct_ids=set(); clean=set(); multiple=set(); invalid_only=set(); name_diff=set(); parent_diff=set()
    for v in exact:
        fs=gr[v];c=vi[v]
        if len(fs)>1:multiple.add(v)
        if any(not f['valid'] for f in fs):stats['exact_ids_with_at_least_one_invalid_feature']+=1
        if not any(f['valid'] for f in fs):invalid_only.add(v)
        if all((f['district'],f['taluka'])==(c['district'],c['taluka']) for f in fs):direct_ids.add(v)
        if all(f.get('parent_normalized',False) for f in fs):same.add(v)
        else:parent_diff.add(v)
        if any(norm(f['name'])!=norm(c['en']) for f in fs):name_diff.add(v)
        if len(fs)==1 and v in same and v not in name_diff and fs[0]['valid']:clean.add(v)
    # This is strict crosswalk QA, not legal conformance. No ambiguous matches are promoted.
    metrics=dict(stats)|{'source_crs_epsg':int(crs),'source_district_codes':len(oldds),'source_subdistrict_codes':len(oldts),'distinct_numeric_soi_village_ids':len(gr),'soi_ids_multiple_features':sum(len(x)>1 for x in gr.values()),'distinct_exact_id_matches_to_unique_lgd':len(exact),'unique_lgd_ids_without_exact_soi_code':len(set(vi)-exact),'soi_distinct_ids_absent_lgd':len(set(gr)-set(vg)),'exact_ids_all_features_raw_parent_same':len(direct_ids),'exact_ids_all_features_reconciled_parent':len(same),'parent_basis_feature_counts':{'district_'+d+'__taluka_'+t:n for (d,t),n in sorted(parent_basis.items())},'exact_ids_parent_conflict_or_change':len(parent_diff),'exact_ids_name_disagreement':len(name_diff),'exact_ids_multiple_features':len(multiple),'exact_ids_only_invalid_geometry':len(invalid_only),'one_valid_feature_exact_id_same_parent_and_name':len(clean)}
    per=[]
    for dt,d in sorted(di.items(),key=lambda p:p[1]['en']):
        ids={k for k,v in vi.items() if v['district']==dt}
        per.append({'district':dt,'en':d['en'],'gu':d['gu'],'lgd_unique_villages':len(ids),'exact_id':len(ids&exact),'strict':len(ids&clean),'no_exact_id':len(ids-exact),'parent_changed_or_conflict':len(ids&parent_diff),'name_disagreement':len(ids&name_diff),'multiple_features':len(ids&multiple),'only_invalid_geometry':len(ids&invalid_only),'talukas':sum(t['district']==dt for t in ti.values())})
    for v,c in vi.items():
        category='strict' if v in clean else ('review' if v in exact else 'no_exact_id')
        details.append({'id':v,'category':category,'soi_features':len(gr.get(v,[])),'source_parents':sorted({(f['district'],f['taluka']) for f in gr.get(v,[])}),'parent_basis':sorted({(f.get('district_basis',''),f.get('taluka_basis','')) for f in gr.get(v,[])}),'name_disagreement':v in name_diff,'parent_changed_or_conflict':v in parent_diff,'invalid_only':v in invalid_only})
    return metrics,per,details,maprows
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--lgd-zip',required=True,type=Path)
    p.add_argument('--soi-shp',required=True,type=Path)
    p.add_argument('--soi-archive',type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--private-atlas',action='store_true',help='Write source-derived data and generalized polygon geometry ONLY for a private offline atlas')
    a=p.parse_args()
    if any(x in {'release','carbon-observatory','private-atlas','.git','.github'} for x in a.out.resolve().parts) or any((x/'.git').exists() for x in (a.out.resolve(),*a.out.resolve().parents)):
        raise ValueError('Use a private output directory, not a release, website or Git metadata path')
    a.out.mkdir(parents=True,exist_ok=True)
    d,inv=read_lgd(a.lgd_zip)
    districts,talukas,villages,pri,blocks,ulb,gpmap,blockmap=convert(d)
    di,dg=single_index(districts);ti,tg=single_index(talukas);vi,vg=single_index(villages);pi,pg=single_index(pri);bi,bg=single_index(blocks)
    gu={k:v for k,v in pi.items() if v['type']=='3'}
    # Repeated codes are quarantined, even when their records match; count both rows and distinct codes.
    metrics={'district_rows':len(districts),'district_unique_codes':len(dg),'subdistrict_rows':len(talukas),'subdistrict_unique_codes':len(tg),'block_rows':len(blocks),'ulb_rows':len(ulb),'village_rows':len(villages),'distinct_village_codes':len(vg),'unambiguous_village_codes':len(vi),'village_duplicate_code_groups':sum(len(v)>1 for v in vg.values()),'village_rows_for_duplicate_codes':sum(len(v) for v in vg.values() if len(v)>1),'village_null_id_rows':sum(not x['id'] for x in villages),'duplicate_extra_rows':len(villages)-len(vg),'pri_rows':len(pri),'pri_types':dict(C(x['type'] for x in pri)),'gp_unique_codes':len(gu),'village_status_counts':dict(C(x['status'] for x in villages)),'village_rows_with_gujarati_script':sum(bool(x['gu']) for x in villages),'district_rows_with_gujarati_script':sum(bool(x['gu']) for x in districts),'subdistrict_rows_with_gujarati_script':sum(bool(x['gu']) for x in talukas),'gp_rows_with_gujarati_script':sum(bool(x['gu']) for x in gu.values()),'village_district_or_taluka_integrity_fail_rows':sum(x['district'] not in di or x['taluka'] not in ti or ti[x['taluka']]['district']!=x['district'] for x in villages)}
    gm=link_audit(vi,gu,gpmap,'gp');bm=link_audit(vi,bi,blockmap,'block')
    gm_all=DD(set);v_gp=DD(set)
    for r in gpmap:
        if r['gp'] in gu and r['village'] in vg:
            gm_all[r['gp']].add(r['village']);v_gp[r['village']].add(r['gp'])
    hist=C(len(gm_all[x]) for x in gu)
    group_all={x for x in gu if len(gm_all[x])>1}
    gp_source={'raw_rows':len(gpmap),'raw_nonblank_gp_rows':sum(bool(r['gp']) for r in gpmap),'raw_blank_gp_rows':sum(not r['gp'] for r in gpmap),'raw_distinct_valid_master_code_pairs':sum(len(v) for v in gm_all.values()),'gp_histogram_by_distinct_village_code':dict(sorted(hist.items())),'group_candidates':len(group_all),'distinct_village_codes_linked_to_group_candidates':len(set().union(*(gm_all[g] for g in group_all))) if group_all else 0,'group_candidate_link_count':sum(len(gm_all[g]) for g in group_all),'villages_with_multiple_gps':sum(len(x)>1 for x in v_gp.values()),'max_linked_village_codes':max(hist.keys(),default=0)}
    sp,per,details,maps=spatial_audit(a.soi_shp,vi,vg,di,ti,a.private_atlas)
    sidecars={p.suffix.lower():digest(p) for p in a.soi_shp.parent.glob(a.soi_shp.stem+'.*') if p.is_file()}
    report={'schema':'gco-v87-admin-audit-1','source_dates':{'lgd':'2026-12-29','soi':'2024-12-11 (DBF header; not a current boundary certification)'},'source_hashes':{'lgd_zip':digest(a.lgd_zip),'soi_archive':digest(a.soi_archive) if a.soi_archive else None,'soi_sidecars':sidecars},'archive_inventory':inv,'administrative':metrics,'gp_source_distinct_code_counts':gp_source,'gp_context_validated':gm['metrics'],'block_context_validated':bm['metrics'],'spatial':sp,'district_coverage':per,'publication_approved':False,'formal_group_gp_status_verified':False}
    (a.out/'audit-private.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    # All codes, names and geometries stay local. Duplicate row details available for review.
    (a.out/'duplicate-review-private.json').write_text(json.dumps({k:v for k,v in vg.items() if len(v)>1},ensure_ascii=False,indent=2))
    (a.out/'crosswalk-private.json').write_text(json.dumps(details,ensure_ascii=False,separators=(',',':')))
    if a.private_atlas:
        data={'districts':districts,'talukas':talukas,'villages':villages,'gps':list(gu.values()),'blocks':blocks,'gpLinks':{k:sorted(v) for k,v in gm['byv'].items()},'blockLinks':{k:sorted(v) for k,v in bm['byv'].items()},'crosswalk':details,'polygons':maps,'districtCoverage':per,'metrics':metrics,'spatial':sp,'publicationApproved':False,'sourceDates':report['source_dates']}
        # Escape for safe JS; no HTML interpolation or user-input execution.
        (a.out/'gco-private-data.js').write_text('window.GCO_PRIVATE_DATA = '+json.dumps(data,ensure_ascii=True,separators=(',',':'))+';\n')
    # Standard output only aggregate values (no record values or coordinates).
    print(json.dumps({k:report[k] for k in ['administrative','gp_source_distinct_code_counts','gp_context_validated','block_context_validated','spatial']},indent=2))
if __name__=='__main__':main()
