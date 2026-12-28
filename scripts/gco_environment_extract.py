#!/usr/bin/env python3
"""ESA WorldCover v200 spatial screening on exact-code linked village snapshot.
Requires GDAL, numpy, pyproj, node. Input 3x3 degree source GeoTIFFs: <tile>.tif.
No administrative attributes or historical land-cover values are transferred.
"""
import argparse, hashlib, json, math, pathlib, subprocess, datetime
from collections import defaultdict
import numpy as np
from osgeo import gdal, ogr, osr
import pyproj
from pyproj import Geod

CLASSES=[10,20,30,40,50,60,70,80,90,95,100]
STEP=1/1200
SIZE=3600
GEOD=Geod(ellps="WGS84")
URL="https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for block in iter(lambda:f.read(2**20),b""):h.update(block)
    return h.hexdigest()
def load(p):return json.loads(pathlib.Path(p).read_text())
def dump(p,obj):p.write_text(json.dumps(obj,separators=(",",":"),ensure_ascii=False)+"\n")
def row_hectares(top,n=SIZE,step=STEP):
    return np.array([abs(GEOD.polygon_area_perimeter([0,step,step,0],[top-i*step,top-i*step,top-(i+1)*step,top-(i+1)*step])[0])/10000 for i in range(n)])
def accumulate(labels,overlap,classes,weights,n):
    """Return per-label class hectares, known and unknown centre counts.
    Each centre belongs to exactly one matched valid polygon or is withheld.
    """
    lookup=np.full(256,-1,dtype=np.int16)
    lookup[CLASSES]=np.arange(len(CLASSES))
    arr=np.zeros((n+1,len(CLASSES)),dtype=np.float64)
    known=np.zeros(n+1,dtype=np.int64);unknown=known.copy()
    overlap_centres=int(np.count_nonzero(overlap>1))
    for y in range(0,labels.shape[0],256):
        lab=labels[y:y+256]; ol=overlap[y:y+256]; vals=lookup[classes[y:y+256]]
        mask=(lab>0)&(ol==1)
        is_known=mask&(vals>=0); is_unknown=mask&(vals<0)
        l=lab[is_known].astype(np.int64); c=vals[is_known].astype(np.int64)
        w=np.broadcast_to(weights[y:y+len(lab),None],lab.shape)[is_known]
        arr+=np.bincount(l*len(CLASSES)+c,weights=w,minlength=(n+1)*len(CLASSES)).reshape(arr.shape)
        known+=np.bincount(l,minlength=n+1)
        unknown+=np.bincount(lab[is_unknown].astype(np.int64),minlength=n+1)
    return arr,known,unknown,overlap_centres
def tile_bounds(tile):
    lat,lon=int(tile[1:3]),int(tile[4:7])
    return lon,lat,lon+3,lat+3
def tiles_for_bounds(bounds):
    a,b,c,d=bounds
    return [f"N{y:02}E{x:03}" for y in range(math.floor(c/3)*3,math.floor(d/3)*3+1,3) for x in range(math.floor(a/3)*3,math.floor(b/3)*3+1,3)]
def group():
    return {"linked":0,"classified":0,"invalid":0,"noSample":0,"validCells":0,"unclassifiedCells":0,"classHa":[0]*len(CLASSES)}
def add(g,record,invalid):
    g["linked"]+=1
    g["classified"]+=record[0]>0
    g["invalid"]+=invalid
    g["noSample"]+=record[0]==0 and not invalid
    g["validCells"]+=record[0];g["unclassifiedCells"]+=record[1]
    # Integer centi-hectares avoid rounding drift in district totals.
    for k,v in enumerate(record[2:]):g["classHa"][k]+=v
def main():
    p=argparse.ArgumentParser();p.add_argument("--root",type=pathlib.Path,default=pathlib.Path("carbon-observatory"));p.add_argument("--tiles",required=True,type=pathlib.Path);p.add_argument("--out",type=pathlib.Path);a=p.parse_args()
    root=a.root.resolve();out=a.out or root/"environment-data";out.mkdir(parents=True,exist_ok=True)
    index=json.loads(subprocess.check_output(["node",str(pathlib.Path(__file__).with_name("gco_environment_index.cjs")),str(root)]))
    rows=index["rows"];n=len(rows)
    sr=osr.SpatialReference();sr.ImportFromEPSG(4326);sr.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    memory=ogr.GetDriverByName("Memory").CreateDataSource("linked-villages")
    layer=memory.CreateLayer("linked",sr,ogr.wkbUnknown)
    layer.CreateField(ogr.FieldDefn("sid",ogr.OFTInteger))
    files=defaultdict(list)
    for i,r in enumerate(rows,1):files[r["file"]].append((i,r))
    invalid=set();tiles=set();hashes={}
    for file,items in files.items():
        path=root/"admin-data"/file;hashes[file]=sha(path);features=load(path)["features"]
        for i,r in items:
            geom=ogr.CreateGeometryFromJson(json.dumps(features[r["index"]]["geometry"]))
            gdal.PushErrorHandler("CPLQuietErrorHandler")
            try:valid=geom is not None and not geom.IsEmpty() and geom.IsValid() and geom.GetGeometryName() in ("POLYGON","MULTIPOLYGON")
            finally:gdal.PopErrorHandler()
            if not valid:invalid.add(i);continue
            # No repairs or new geometries: retain source polygons as published.
            f=ogr.Feature(layer.GetLayerDefn());f.SetField("sid",i);f.SetGeometry(geom)
            if layer.CreateFeature(f)!=0:raise RuntimeError("CreateFeature failed")
            tiles.update(tiles_for_bounds(geom.GetEnvelope()))
    assert layer.GetFeatureCount()==n-len(invalid)
    print(f"{n} linked features, {len(invalid)} invalid withheld; {len(tiles)} tiles",flush=True)
    areas=np.zeros((n+1,len(CLASSES)));known=np.zeros(n+1,dtype=np.int64);unknown=known.copy();overlapping=0;metadata=[]
    for tile in sorted(tiles):
        x0,y0,x1,y1=tile_bounds(tile);path=a.tiles/(tile+".tif")
        src=gdal.Open(str(path),gdal.GA_ReadOnly)
        if src is None or src.RasterXSize!=36000 or src.RasterYSize!=36000:raise RuntimeError("Unexpected raster "+tile)
        gt=src.GetGeoTransform()
        expected=(x0,1/12000,0,y1,0,-1/12000)
        if any(abs(u-v)>1e-9 for u,v in zip(gt,expected)) or not src.GetSpatialRef().IsSame(sr):raise RuntimeError("Unexpected CRS/grid "+tile)
        # Force use of native 10 m cells, not a pre-aggregated overview.
        coarse=gdal.Translate("",src,format="MEM",width=SIZE,height=SIZE,resampleAlg="nearest",overviewLevel="NONE")
        arr=coarse.ReadAsArray()
        if arr.dtype!=np.uint8 or arr.shape!=(SIZE,SIZE):raise RuntimeError("Unexpected class array "+tile)
        layer.SetSpatialFilterRect(x0,y0,x1,y1)
        def rasterize(additive):
            ds=gdal.GetDriverByName("MEM").Create("",SIZE,SIZE,1,gdal.GDT_UInt16)
            ds.SetGeoTransform((x0,STEP,0,y1,0,-STEP));ds.SetProjection(sr.ExportToWkt())
            layer.ResetReading()
            if additive:rc=gdal.RasterizeLayer(ds,[1],layer,burn_values=[1],options=["MERGE_ALG=ADD"])
            else:rc=gdal.RasterizeLayer(ds,[1],layer,options=["ATTRIBUTE=sid"])
            if rc!=0:raise RuntimeError("Rasterize failed "+tile)
            return ds.ReadAsArray()
        labels=rasterize(False);counts=rasterize(True)
        aa,kk,uu,oo=accumulate(labels,counts,arr,row_hectares(y1),n)
        areas+=aa;known+=kk;unknown+=uu;overlapping+=oo
        metadata.append({"tile":tile,"url":URL.format(tile=tile),"sha256":sha(path),"bytes":path.stat().st_size,"validCells":int(kk.sum()),"unclassifiedCells":int(uu.sum()),"overlapCellsWithheld":oo})
        print(tile,"valid",int(kk.sum()),"unknown",int(uu.sum()),"overlap excluded",oo,flush=True)
        src=coarse=None
    state=group();districts={k:group() for k in index["districts"]};talukas={k:group() for k in index["talukas"]};districtrows={k:{} for k in districts};invalid_codes=[]
    for i,r in enumerate(rows,1):
        record=[int(known[i]),int(unknown[i]),*[int(round(x*100)) for x in areas[i]]]
        if i in invalid:invalid_codes.append(r["code"])
        districtrows[r["district"]][r["code"]]=record
        for g in (state,districts[r["district"]],talukas[r["taluka"]]):add(g,record,i in invalid)
    assert sum(d["linked"] for d in districts.values())==n and state["linked"]==n and state["validCells"]==int(known.sum())
    assert state["classified"]+state["invalid"]+state["noSample"]==n
    audit=load(root/"admin-data/reconciliation.json");invalid_set=set(invalid_codes)
    for k,d in districts.items():
        assert d["linked"]==audit["districts"][k]["village"]["mapped"]
        dump(out/("district-"+k+".json"),{"version":1,"district":k,"lgdDate":index["date"],"rows":districtrows[k],"invalid":[v for v in districtrows[k] if v in invalid_set]})
    result={"version":1,"year":2021,"product":"ESA WorldCover v200","source":"https://doi.org/10.5281/zenodo.7254221","license":"https://creativecommons.org/licenses/by/4.0/","validation":"https://worldcover2021.esa.int/data/docs/WorldCover_PVR_V2.0.pdf","lgdDate":index["date"],"geometryRetrieved":index["geometryRetrieved"],"geometrySource":index["geometrySource"],"geometrySha256":index["geometrySha256"],"geometryFileHashes":hashes,"classes":CLASSES,"areaUnit":"centi-hectares","nativePixelDegrees":1/12000,"samplePixelDegrees":STEP,"algorithm":"10x nearest-neighbour sample from native raster; unique polygon centre assignment; WGS84 ellipsoidal sample-cell hectares; duplicate centres withheld; no repair; classified area aggregated by indexed LGD parent","indexVillages":index["indexed"],"overlapCellsWithheld":overlapping,"tiles":metadata,"state":state,"districts":districts,"talukas":talukas}
    result["computedDate"]=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    result["attribution"]="© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium"
    result["softwareVersion"]={"GDAL":gdal.VersionInfo("RELEASE_NAME"),"numpy":np.__version__,"pyproj":pyproj.__version__}
    dump(out/"summary.json",result)
    print(json.dumps(state),flush=True)
if __name__=="__main__":
    gdal.UseExceptions();main()
