import json, hashlib, urllib.request
import pyarrow.parquet as pq
from pathlib import Path
base="https://raw.githubusercontent.com/vanga/india-local-government-directory/main/data/"
meta=json.load(urllib.request.urlopen(base+"lgd_villages.metadata.json"))
urllib.request.urlretrieve(base+"lgd_villages.parquet","/tmp/lgd.parquet")
assert hashlib.sha256(Path("/tmp/lgd.parquet").read_bytes()).hexdigest()==meta["parquet_sha256"]
rows=pq.read_table("/tmp/lgd.parquet",filters=[("state_code","=",24)]).to_pylist() if pq.read_schema("/tmp/lgd.parquet").field("state_code").type.__str__().startswith("int") else pq.read_table("/tmp/lgd.parquet",filters=[("state_code","=","24")]).to_pylist()
assert len(rows)==meta["state_row_counts"]["24"]
index={}
for r in rows:
    c=str(r["census_2011_code"] or "").strip()
    if c.isdigit() and int(c)>0:
        index.setdefault(c.zfill(6),[]).append({k:r[k] for k in ("village_code","village_name","district_code","district_name","subdistrict_code","subdistrict_name","local_language_name","pesa_status")})
assert len(index)>15000
Path("carbon-observatory/lgd-screening.json").write_text(json.dumps({"source":meta["source_url"],"archive":base,"date":meta["generated_at"],"records":len(rows),"index":index},ensure_ascii=False,default=str))
print("Gujarat records",len(rows),"Census keys",len(index))
