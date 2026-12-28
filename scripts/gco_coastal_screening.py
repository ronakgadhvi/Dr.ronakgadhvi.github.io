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

# Audit explicit NDZ labels separately; never manufacture a regulatory buffer.
import re
def is_ndz(value):
    return bool(re.search(r"\bNDZ\b|\bNO[\s_-]*DEVELOPMENT[\s_-]*ZONE\b",str(value),re.I))
ndz_geoms=[]; inventory=collections.Counter(); ndz_labels=collections.Counter()
for kind in ("Zones","Lines"):
    for line in (root/f"crz-data/NCSCM_CRZ_Regulation_{kind}.geojsonl").open():
        f=json.loads(line); p=f.get("properties",{})
        fields=[str(p.get(k) or "") for k in ("layer","full_layer_name","FEATURE_NA","FEAUTURE","Layer")]
        inventory[(kind,fields[0])]+=1
        if any(is_ndz(v) for v in fields):
            ndz_labels[(kind,fields[0])]+=1
            if kind=="Zones":
                g=make_valid(shape(f["geometry"]))
                if not g.is_empty and g.geom_type in ("Polygon","MultiPolygon"): ndz_geoms.append(g)
ndz_tree=STRtree(ndz_geoms)
ndz_hits={}
if ndz_geoms:
    for item in manifest["village"]["districts"]:
        for f in json.loads((root/"admin-data"/item["file"]).read_text())["features"]:
            v=code(f.get("properties",{}).get("LGD identifier"))
            if v not in matched: continue
            g=make_valid(shape(f["geometry"]))
            hits=ndz_tree.query(g,predicate="intersects")
            if len(hits): ndz_hits[v]=int(len(hits))
audit={"source":"https://czmp.ncscm.res.in/","method":"Explicit NDZ labels only; polygon intersection includes boundary touches. No derived buffer or legal determination.","layerInventory":[{"kind":k,"layer":l,"features":n} for (k,l),n in sorted(inventory.items())],"ndzLabels":[{"kind":k,"layer":l,"features":n} for (k,l),n in sorted(ndz_labels.items())],"ndzPolygonFeatures":len(ndz_geoms),"intersectingVillageCodes":ndz_hits,"status":"research extract only" if ndz_geoms else "no explicitly labelled NDZ polygons identified in extract"}
pathlib.Path("coastal-ndz-audit.json").write_text(json.dumps(audit,indent=2))
print("NDZ audit",audit["status"],len(ndz_geoms),len(ndz_hits))

# Equal-area measurement of the union of NDZ overlaps, avoiding double counting.
from shapely.ops import transform, unary_union
from pyproj import Transformer
project=Transformer.from_crs("EPSG:4326","EPSG:6933",always_xy=True).transform
areas={}
for item in manifest["village"]["districts"]:
    for f in json.loads((root/"admin-data"/item["file"]).read_text())["features"]:
        v=code(f.get("properties",{}).get("LGD identifier"))
        if v not in ndz_hits: continue
        g=make_valid(shape(f["geometry"]))
        pieces=[g.intersection(ndz_geoms[int(i)]) for i in ndz_tree.query(g,predicate="intersects")]
        overlap=unary_union(pieces)
        village_area=transform(project,g).area/10000
        area=transform(project,overlap).area/10000
        assert area<=village_area+0.01
        areas[v]={"district":matched[v]["district"],"taluka":matched[v]["taluka"],"ndzHa":round(area,4),"villageHa":round(village_area,4),"sharePct":round(100*area/village_area,4) if village_area else None}
audit["areas"]=areas
audit["areaMethod"]="Union of intersected simplified source polygons, EPSG:6933 equal-area projection; approximate research measurement, not cadastral or legal area."
audit["positiveAreaVillages"]=sum(r["ndzHa"]>0 for r in areas.values())
pathlib.Path("coastal-ndz-audit.json").write_text(json.dumps(audit,indent=2))
print("NDZ measured villages",len(areas),"positive area",audit["positiveAreaVillages"])
