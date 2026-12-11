import json, pathlib, urllib.request, subprocess, hashlib
import geopandas as gpd
from shapely.geometry import box
from shapely import make_valid
from datetime import datetime, timezone
out=pathlib.Path("carbon-observatory/crz-data");out.mkdir(exist_ok=True)
base="https://github.com/ramSeraph/indian_admin_boundaries/releases/download/coastal/"
names=["Bharatmaps_Parivesh_CRZ2019_Regulatory_Lines","Bharatmaps_Parivesh_CRZ2019_Regulatory_Zones","Bharatmaps_Parivesh_CRZ_Regulatory_Lines","Bharatmaps_Parivesh_CRZ_Regulatory_Zones","NCSCM_CRZ_Regulation_Lines","NCSCM_CRZ_Regulation_Zones"]
manifest=[]
for name in names:
    url=base+name+".geojsonl.7z"
    archive=pathlib.Path("/tmp")/(name+".7z")
    subprocess.run(["curl","-fL","--retry","3",url,"-o",str(archive)],check=True)
    digest=hashlib.file_digest(archive.open("rb"),"sha256").hexdigest()
    folder=pathlib.Path("/tmp")/name;folder.mkdir(exist_ok=True)
    subprocess.run(["7z","x","-y","-o"+str(folder),str(archive)],check=True)
    files=list(folder.rglob("*.geojsonl"))
    if not files: raise RuntimeError("Missing GeoJSONL "+name)
    target=out/(name+".geojsonl")
    count=0;fields=set();examples={}
    from shapely.geometry import shape,mapping
    region=box(68,19.8,75,25)
    with target.open("w") as dst:
        for file in files:
            with file.open() as src:
                for line in src:
                    if not line.strip(): continue
                    f=json.loads(line)
                    if not f.get("geometry"): continue
                    props=f.get("properties") or {}
                    states=[str(props.get(k,"")).strip().lower() for k in ("state","STATE_NAME","state_1")]
                    if "gujarat" not in states: continue
                    g=shape(f["geometry"])
                    if g.is_empty or not g.intersects(region): continue
                    g=make_valid(g).intersection(region)
                    if g.is_empty: continue
                    g=g.simplify(0.000025,preserve_topology=True)
                    f["geometry"]=mapping(g)
                    props=f.get("properties") or {}
                    fields.update(props)
                    for k,v in props.items():
                        if v is not None and k not in examples: examples[k]=str(v)[:200]
                    dst.write(json.dumps(f,separators=(",",":"))+"\n");count+=1
    manifest.append(dict(name=name,source=url,sha256=digest,features=count,fields=sorted(fields),examples=examples,bytes=target.stat().st_size))
    archive.unlink()
    import shutil
    shutil.rmtree(folder)
    print(name,count,flush=True)
    if target.stat().st_size>90_000_000:
        parts=[]
        with target.open() as src:
            dst=None; size=0
            for line in src:
                n=len(line.encode("utf-8"))
                if dst is None or size+n>25_000_000:
                    if dst: dst.close()
                    part=out/(name+"-"+str(len(parts)+1)+".geojsonl");parts.append(part.name);dst=part.open("w");size=0
                dst.write(line);size+=n
            if dst: dst.close()
        target.unlink()
        manifest[-1]["parts"]=parts
        manifest[-1]["publication"]="Gujarat filtered split display geometry"
    else: manifest[-1]["publication"]="Gujarat source-state filtered regional extract; simplified 0.000025 degrees"
(out/"manifest.json").write_text(json.dumps(dict(retrieved=datetime.now(timezone.utc).isoformat(),bbox=[68,19.8,75,25],warning="Filtered by explicit Gujarat source-state attributes; missing or inconsistent state labels may omit features. Simplified display geometry; not suitable for legal area measurement.",datasets=manifest),indent=2))
