import requests, openpyxl, io, json, hashlib
from pathlib import Path
url="https://gspp.berkeley.edu/assets/uploads/page/Voluntary-Registry-Offsets-Database--v2026-10.xlsx"
r=requests.get(url,timeout=180);r.raise_for_status()
w=openpyxl.load_workbook(io.BytesIO(r.content),read_only=True,data_only=True)
assert "PROJECTS" in w.sheetnames, w.sheetnames
s=w["PROJECTS"]
preview=[]
for row in s.iter_rows(min_row=1,max_row=12,values_only=True):
    preview.append([str(v) if v is not None else None for v in row])
out={"source":url,"edition":"2026-10","cutoff":"2026-10-31","sha256":hashlib.sha256(r.content).hexdigest(),"sheets":w.sheetnames,"projectSheetDimensions":[s.max_row,s.max_column],"headerPreview":preview}
Path("vrod-schema-audit.json").write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
