"""Private, reproducible Gujarat LGD ZIP + Survey of India shapefile audit.

Outputs aggregate counts only; never publishes source records or geometries.
SpreadsheetML (XML disguised as .xls) is parsed by report-specific headers,
not by name joins. Run on a private path with Python; geometry requires the
GDAL Python bindings (e.g. /usr/bin/python3 on Ubuntu).
"""
import argparse
import hashlib
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET

NS = "{urn:schemas-microsoft-com:office:spreadsheet}"
REPORTS = {
    "districts": ("districtofSpecificState", 7, 0, {1:"District Code",3:"District Name"}),
    "subdistricts": ("subDistrictofSpecificState", 9, 0, {1:"District code",3:"Subdistrict Code"}),
    "villages": ("villageofSpecificState", 13, 0, {3:"Sub-District Code",5:"Village Code"}),
    "pri": ("priLbSpecificState", 8, 0, {2:"Localbody Type Name",3:"Localbody Code"}),
    "ulb": ("ulbSpecificState", 9, 0, {2:"Localbody Type Name",3:"Localbody Code"}),
    "gp_mapping": ("villageGramPanchayatMapping", 15, 0, {9:"Village Code",13:"Local Body Code"}),
    "blocks": ("blockofspecificState", 7, 0, {1:"District Code",3:"Block Code"}),
    "block_mapping": ("allBlockStateWithCoveredVillage1", 8, 0, {0:"State Code",6:"Village Code"}),
}
def sha256(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def code(s):
    s=str(s or "").strip()
    return str(int(s)) if re.fullmatch(r"[0-9]+",s) and int(s)>0 else None

def read_report(stream, spec):
    _, width, key, expected = spec
    header=False
    out=[]
    for _, elem in ET.iterparse(stream,events=("end",)):
        if elem.tag!=NS+"Row":continue
        row=[]
        for cell in elem.findall(NS+"Cell"):
            i=int(cell.get(NS+"Index",len(row)+1))
            if i<=len(row):raise ValueError("Invalid SpreadsheetML cell index")
            row.extend([""]*(i-len(row)-1))
            row.append((cell.findtext(NS+"Data") or "").strip())
        if len(row)==width and all(row[i]==name for i,name in expected.items()):
            header=True
        elif header and len(row)>key and re.fullmatch(r"[0-9]+(?:\.0)?",row[key]):
            if len(row)!=width:raise ValueError("Unexpected data row width")
            out.append(row)
        elem.clear()
    if not header or not out:raise ValueError("Missing expected report header or records")
    return out

def read_archive(path):
    result={}
    with zipfile.ZipFile(path) as z:
        infos=z.infolist()
        if sum(i.file_size for i in infos)>500_000_000:raise ValueError("Archive exceeds private audit size limit")
        for k,spec in REPORTS.items():
            prefix=spec[0]
            match=[i for i in infos if Path(i.filename).name.startswith(prefix) and i.filename.lower().endswith(".xls")]
            if len(match)!=1:raise ValueError("Missing or ambiguous report: "+k)
            with z.open(match[0]) as f:result[k]=read_report(f,spec)
    return result

def index(rows,key):
    out={}
    for r in rows:
        k=code(r[key])
        if not k or k in out:raise ValueError("Missing or duplicate primary code")
        out[k]=r
    return out

def audit_lgd(r):
    d,t,v,p,u,b=(index(r[k],i) for k,i in (("districts",1),("subdistricts",3),("villages",5),("pri",3),("ulb",3),("blocks",3)))
    errors=Counter()
    if set(p)&set(u):errors["PRI and ULB identity overlap"]+=len(set(p)&set(u))
    for x in t.values():
        if x[1] not in d:errors["subdistrict missing district"]+=1
    for x in v.values():
        if x[1] not in d or x[3] not in t or t[x[3]][1]!=x[1]:errors["village parent mismatch"]+=1
    gp=defaultdict(set)
    no_gp_rows=0
    seenmap=set()
    mapped_source=set()
    for x in r["gp_mapping"]:
        vc,pc=x[9],x[13];mapped_source.add(vc)
        if vc not in v or (x[1],x[5])!=(v[vc][1],v[vc][3]):
            errors["GP mapping village parent mismatch"]+=1;continue
        if not pc:
            no_gp_rows+=1;continue
        if pc not in p or p[pc][2]!="Gram Panchayat":
            errors["GP mapping target absent or not GP"]+=1;continue
        if (vc,pc) in seenmap:errors["duplicate GP relationship"]+=1;continue
        seenmap.add((vc,pc));gp[vc].add(pc)
    if set(v)-mapped_source:errors["village absent from GP mapping report"]+=len(set(v)-mapped_source)
    for pc,x in p.items():
        expected={"Gram Panchayat":"Taluka Panchayat","Taluka Panchayat":"District Panchayat"}.get(x[2])
        if expected and (x[7] not in p or p[x[7]][2]!=expected):errors["PRI parent mismatch"]+=1
    block_map=set()
    block_missing=0
    block_parent=0
    for x in r["block_mapping"]:
        bc,vc=x[4],x[6]
        if x[0]!="24" or bc not in b or vc not in v:
            block_missing+=1;continue
        if x[2]!=b[bc][1] or x[2]!=v[vc][1]:block_parent+=1
        if (bc,vc) in block_map:errors["duplicate block relationship"]+=1
        block_map.add((bc,vc))
    dt=Counter(x[1] for x in t.values());dv=Counter(x[1] for x in v.values());db=Counter(x[1] for x in b.values())
    dg=defaultdict(set);dgv=Counter();dgm=Counter()
    for vc,pcs in gp.items():
        dk=v[vc][1];dg[dk].update(pcs);dgv[dk]+=1;dgm[dk]+=len(pcs)>1
    dis={k:{"name":x[3],"subdistricts":dt[k],"villages":dv[k],"gpLinkedVillages":dgv[k],"noGpLink":dv[k]-dgv[k],"multiGpVillages":dgm[k],"linkedDistinctGps":len(dg[k]),"developmentBlocks":db[k]} for k,x in d.items()}
    gps={k for k,x in p.items() if x[2]=="Gram Panchayat"}
    linked=set().union(*gp.values())
    core={"districts":len(d),"subdistricts":len(t),"villages":len(v),"priBodies":len(p),"gramPanchayats":len(gps),"urbanLocalBodies":len(u),"developmentBlocks":len(b),"gpMappingRows":len(r["gp_mapping"]),"gpRelationships":len(seenmap),"gpLinkedVillages":len(gp),"noGpLink":len(v)-len(gp),"multiGpVillages":sum(len(a)>1 for a in gp.values()),"linkedDistinctGps":len(linked),"gpWithoutLinkedVillage":len(gps-linked),"blankGpMappingRows":no_gp_rows,"blockMappingRows":len(r["block_mapping"]),"blockRelationshipsWithExistingCodes":len(block_map),"blockMissingCodeOrStateRows":block_missing,"blockParentDisagreementRows":block_parent}
    return {"counts":core,"districts":dis,"errors":dict(errors),"priTypes":dict(Counter(x[2] for x in p.values())),"ulbTypes":dict(Counter(x[2] for x in u.values())),"villageStatus":dict(Counter(x[9] for x in v.values()))},(d,t,v)

def audit_soi(shp, indices):
    from osgeo import ogr,gdal
    ogr.DontUseExceptions()
    d,t,v=indices
    ds=ogr.Open(str(shp),0)
    if ds is None:raise ValueError("Unable to open geometry")
    ly=ds.GetLayer(0)
    expected={"State_LGD","Dist_LGD","Subdis_LGD","Vill_LGD"}
    fields={ly.GetLayerDefn().GetFieldDefn(i).GetName() for i in range(ly.GetLayerDefn().GetFieldCount())}
    if not expected<=fields:raise ValueError("Unexpected SOI schema")
    allcodes=Counter();districtcodes=set();subcodes=set();stats=Counter();entries=[]
    gdal.PushErrorHandler("CPLQuietErrorHandler")
    try:
        for f in ly:
            state,dk,tk,vk=(code(f[name]) for name in ("State_LGD","Dist_LGD","Subdis_LGD","Vill_LGD"))
            if dk:districtcodes.add(dk)
            if tk:subcodes.add(tk)
            if vk:allcodes[vk]+=1
            g=f.GetGeometryRef()
            valid=bool(g and not g.IsEmpty() and g.IsValid())
            stats["features"]+=1
            stats["validGeometry" if valid else "invalidOrEmptyGeometry"]+=1
            stats["missingStateCode"]+=state is None
            stats["missingDistrictCode"]+=dk is None
            stats["missingSubdistrictCode"]+=tk is None
            stats["missingVillageCode"]+=vk is None
            entries.append((state,dk,tk,vk,valid))
    finally:gdal.PopErrorHandler()
    # A direct code hit alone does not prove the spatial or administrative identity.
    hits=set();same=set();goodparent=set();legacyparent=set();reasons=Counter();per=defaultdict(Counter)
    c2011=defaultdict(set)
    for vk,r in v.items():
        legacy=code(r[11])
        if legacy:c2011[legacy].add(vk)
    for state,dk,tk,vk,valid in entries:
        if not vk:reasons["missingVillageCode"]+=1;continue
        if vk not in v:
            reasons["noDirectCurrentVillageCode"]+=1
            if len(c2011.get(vk,set()))==1:stats["noDirectCodeButUniqueLegacyCandidateFeatures"]+=1
            continue
        hits.add(vk)
        row=v[vk];curd,curt=row[1],row[3]
        # Same normalized village code and all three current hierarchy codes.
        if (state,dk,tk)==("24",curd,curt):
            same.add(vk)
            if valid and allcodes[vk]==1:
                goodparent.add(vk)
                reasons["uniqueValidDirectAllParentsAgree"]+=1
            else:reasons["allParentsAgreeDuplicateOrInvalid"]+=1
        else:
            reasons["directCodeParentDisagreesOrMissing"]+=1
            legacy_district=code(d[curd][6])
            # LGD explicitly supplies the Census 2011 district-code column.
            # This is a distinct historical-code hypothesis, never a current parent match.
            if state=="24" and legacy_district and dk==legacy_district and tk==curt and valid and allcodes[vk]==1:
                legacyparent.add(vk)
    for vk in hits:per[v[vk][1]]["directCodeHits"]+=1
    for vk in same:per[v[vk][1]]["allParentsAgree"]+=1
    for vk in goodparent:per[v[vk][1]]["uniqueValidDirectAllParentsAgree"]+=1
    for vk in legacyparent:per[v[vk][1]]["uniqueValidHistoricalDistrictCodeCandidate"]+=1
    srs=ly.GetSpatialRef()
    return {"counts":dict(stats),"districtCodeValues":len(districtcodes),"subdistrictCodeValues":len(subcodes),"districtCodesAlsoInCurrentLgd":len(districtcodes&set(d)),"uniqueVillageCodes":len(allcodes),"duplicatedVillageCodes":sum(n>1 for n in allcodes.values()),"featuresWithDuplicatedVillageCode":sum(n for n in allcodes.values() if n>1),"currentVillageDirectCodeHits":len(hits),"currentVillagesAllParentsAgree":len(same),"currentVillagesUniqueValidAllParentsAgree":len(goodparent),"currentVillagesUniqueValidHistoricalDistrictCodeCandidate":len(legacyparent),"currentVillagesStrictOrHistoricalCandidate":len(goodparent|legacyparent),"currentVillageNoDirectCodeHit":len(v)-len(hits),"classificationByFeature":dict(reasons),"perDistrict":{k:dict(per[k]) for k in d},"epsg":srs.GetAuthorityCode(None) if srs else None,"dbfDate":ly.GetMetadataItem("DBF_DATE_LAST_UPDATE"),"geometryType":ogr.GeometryTypeToName(ly.GetGeomType())}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lgd-zip",required=True,type=Path)
    p.add_argument("--soi-shp",type=Path)
    p.add_argument("--soi-archive",type=Path)
    p.add_argument("--retrieved",required=True)
    a=p.parse_args()
    lgd,idx=audit_lgd(read_archive(a.lgd_zip))
    result={"retrieved":a.retrieved,"releaseReady":False,"rightsCleared":False,"atlasIntegrationAllowed":False,"lgdArchiveSha256":sha256(a.lgd_zip),"lgd":lgd}
    if a.soi_shp:
        result["soi"]=audit_soi(a.soi_shp,idx)
        if a.soi_archive:result["soiArchiveSha256"]=sha256(a.soi_archive)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
