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

# Exact LGD matching, excluding duplicate geometry codes and conflicting directory records.
def code(x):
    s=str(x or "").strip()
    return s.lstrip("0") if s.isascii() and s.isdigit() else ""
directory=json.loads((root/"lgd-screening.json").read_text())
manifest=json.loads((root/"admin-data/manifest.json").read_text())
villages={}; duplicates=set(); parents={}; conflicts=set()
for rs in directory["index"].values():
    for r in rs:
        d,t,v=map(code,[r.get("district_code"),r.get("subdistrict_code"),r.get("village_code")])
        if not all([d,t,v]): continue
        if t in parents and parents[t]!=d: conflicts.add(t)
        parents[t]=d
        if v in villages: duplicates.add(v)
        villages[v]=(d,t)
excluded=set(recon["layers"]["village"]["duplicateCodes"])|duplicates
matched={}; invalid=[]
for item in manifest["village"]["districts"]:
    for f in json.loads((root/"admin-data"/item["file"]).read_text())["features"]:
        v=code(f.get("properties",{}).get("LGD identifier"))
        if v in excluded or v not in villages: continue
        d,t=villages[v]
        if t in conflicts: continue
        try:
            g=make_valid(shape(f["geometry"]))
            if g.is_empty or g.geom_type not in ("Polygon","MultiPolygon"): raise ValueError("invalid polygon")
            hits=tree.query(g,predicate="intersects")
            matched[v]={"district":d,"taluka":t,"categories":sorted(set(labels[int(i)] for i in hits))}
        except Exception: invalid.append(v)
exact={"directoryDate":recon["directoryDate"],"geometryRetrieved":recon["geometryRetrieved"]["village"],"source":"https://czmp.ncscm.res.in/","method":"Exact unique LGD identifier match; intersects includes boundary touches. Simplified snapshot, not legal classification. Empty categories mean no intersection detected in this extract, not absence of regulation.","zoneFeatures":len(features),"rejectedZoneFeatures":rejected,"matched":len(matched),"expectedLinked":recon["layers"]["village"]["matched"],"invalid":invalid,"villages":matched}
pathlib.Path("coastal-village-screening.json").write_text(json.dumps(exact,separators=(",",":")))
assert len(matched)+len(invalid)==exact["expectedLinked"],"LGD reconciliation mismatch"
print("Exact LGD village matches",len(matched),"invalid",len(invalid))
