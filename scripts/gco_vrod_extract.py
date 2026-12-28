import requests,openpyxl,io,json,hashlib,collections
from pathlib import Path
url="https://gspp.berkeley.edu/assets/uploads/page/Voluntary-Registry-Offsets-Database--v2026-10.xlsx"
r=requests.get(url,timeout=180);r.raise_for_status()
digest=hashlib.sha256(r.content).hexdigest()
assert digest=="abf766875418ac9d855a225771fca1901d86a4181094d2593d5c00d1d66bb8cf"
w=openpyxl.load_workbook(io.BytesIO(r.content),read_only=True,data_only=True)
rows=[];seen=set();header=False
for a in w["PROJECTS"].iter_rows(max_col=23,values_only=True):
    if a[0]=="Project ID":
        assert a[2]=="Voluntary Registry" and a[4]=="Voluntary Status" and a[11]=="Country"
        header=True;continue
    if not header or not a[0] or not a[2] or not a[1]:continue
    key=(str(a[2]),str(a[0]))
    assert key not in seen,key
    seen.add(key)
    rows.append([str(v) if v is not None else None for v in a[:15]]+[v if isinstance(v,(int,float)) else None for v in a[15:23]])
assert len(rows)==12015,len(rows)
summary={"edition":"2026-10","cutoff":"2026-10-31","source":url,"sha256":digest,"recordCount":len(rows),"registries":dict(collections.Counter(a[2] for a in rows)),"statuses":dict(collections.Counter(a[4] or "Unknown" for a in rows)),"countries":dict(collections.Counter(a[11] or "Unknown" for a in rows)),"issued":sum(a[15] or 0 for a in rows),"retired":sum(a[16] or 0 for a in rows)}
p=Path("carbon-observatory/registry-data");p.mkdir(exist_ok=True)
(p/"vrod-summary.json").write_text(json.dumps(summary,ensure_ascii=False))
(p/"vrod-projects.json").write_text(json.dumps(rows,ensure_ascii=False,separators=(",",":")))
print(json.dumps(summary,ensure_ascii=False))
