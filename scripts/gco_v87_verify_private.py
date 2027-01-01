#!/usr/bin/env python3
"""Check private output consistency without copying or printing source data."""
import argparse,json,math
from pathlib import Path
from collections import Counter
def verify(p):
    a=json.loads((p/'audit-private.json').read_text());s=a['spatial'];m=a['administrative'];g=a['gp_context_validated']
    prefix='window.GCO_PRIVATE_DATA = ';js=(p/'gco-private-data.js').read_text()
    assert js.startswith(prefix) and js.rstrip().endswith(';')
    d=json.loads(js[len(prefix):].rstrip()[:-1]);c=d['crosswalk'];v=d['villages'];vi={x['id']:x for x in v};cross={x['id']:x for x in c}
    checks=0
    def ck(condition):
        nonlocal checks
        assert condition,f'Invariant {checks+1} failed'
        checks+=1
    ck(not a['publication_approved'] and not d['publicationApproved'])
    ck(len(v)==m['village_rows']);ck(len(vi)==m['distinct_village_codes'])
    ck(len(c)==m['unambiguous_village_codes']==len(cross))
    ck(set(cross)<=set(vi))
    k=Counter(x['category'] for x in c)
    ck(k['strict']==s['one_valid_feature_exact_id_same_parent_and_name'])
    ck(k['strict']+k['review']==s['distinct_exact_id_matches_to_unique_lgd'])
    ck(k['no_exact_id']==s['unique_lgd_ids_without_exact_soi_code'])
    ck(sum(x['lgd_unique_villages'] for x in a['district_coverage'])==len(c))
    ck(sum(x['exact_id'] for x in a['district_coverage'])==k['strict']+k['review'])
    ck(sum(x['strict'] for x in a['district_coverage'])==k['strict'])
    ck(len(d['districts'])==m['district_rows']);ck(len(d['talukas'])==m['subdistrict_rows'])
    ck(len(d['gps'])==m['gp_unique_codes']);gpids={x['id'] for x in d['gps']}
    ck(sum(len(x) for x in d['gpLinks'].values())==g['distinct_accepted_links']);ck(len(d['gpLinks'])==g['villages_linked'])
    for v,ps in d['gpLinks'].items():ck(v in cross and len(ps)==len(set(ps)) and set(ps)<=gpids)
    ds={x['id'] for x in d['districts']};ts={x['id']:x['district'] for x in d['talukas']}
    for row in vi.values():ck(row['district'] in ds and ts.get(row['taluka'])==row['district'])
    for poly in d['polygons']:
        ck(poly['id'] in cross and cross[poly['id']]['category']!='no_exact_id')
        ck(bool(poly['polys']))
        for part in poly['polys']:
            ck(bool(part))
            for ring in part:
                ck(len(ring)>=4 and ring[0]==ring[-1])
                ck(all(len(xy)==2 and all(isinstance(z,(int,float)) and math.isfinite(z) for z in xy) for xy in ring))
    pc=Counter(x['id'] for x in d['polygons'])
    ck(all(pc[id]<=cross[id]['soi_features'] for id in pc))
    ck(all(pc[id]==1 for id,x in cross.items() if x['category']=='strict'))
    print(json.dumps({'result':'PASS','invariant_assertions':checks,'private_map_features':len(d['polygons']),'private_map_distinct_village_codes':len(pc),'records_printed':False,'publicationApproved':False}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);verify(p.parse_args().output)
