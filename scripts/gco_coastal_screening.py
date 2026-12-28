import json, pathlib, collections
from shapely.geometry import shape
from shapely.strtree import STRtree
from shapely import make_valid
root=pathlib.Path("carbon-observatory")
features=[]; labels=[]; rejected=0
for line in (root/"crz-data/NCSCM_CRZ_Regulation_Zones.geojsonl").open():
    try:
        f=json.loads(line); g=make_valid(shape(f["geometry"]))
        if g.is_empty: raise ValueError("empty")
        features.append(g); labels.append(str(f["properties"].get("layer") or "Unclassified"))
    except Exception: rejected+=1
tree=STRtree(features)
recon=json.loads((root/"admin-data/reconciliation.json").read_text())
out={}
for code,d in recon["districts"].items():
    counts=collections.Counter(); seen=set(); checked=0; invalid=0
    for name in d["village"]["files"]:
        for f in json.loads((root/"admin-data"/name).read_text())["features"]:
            try:
                g=make_valid(shape(f["geometry"]))
                if g.is_empty: raise ValueError("empty")
                key=g.wkb
                if key in seen: continue
                seen.add(key); checked+=1
                hits=tree.query(g,predicate="intersects")
                for label in set(labels[int(i)] for i in hits): counts[label]+=1
            except Exception: invalid+=1
    out[code]={"name":d["name"],"snapshotPolygonsChecked":checked,"invalid":invalid,"categoryPolygonCounts":dict(counts)}
result={"method":"Intersection of simplified NCSCM zone features with legacy village geometry files associated with each district. Files may span multiple current districts; counts are not LGD-matched village counts or legal classifications. Categories overlap; do not sum.","source":"https://czmp.ncscm.res.in/","zoneFeatures":len(features),"rejectedZoneFeatures":rejected,"districtFileGroups":out}
pathlib.Path("coastal-screening-audit.json").write_text(json.dumps(result,indent=2))
print("Processed",len(out),"district file groups;",len(features),"zone features")
