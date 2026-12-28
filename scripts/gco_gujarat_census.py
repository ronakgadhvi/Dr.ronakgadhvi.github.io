import json,re,collections
from pathlib import Path
p=Path("carbon-observatory/registry-data")
rows=json.loads((p/"vrod-projects.json").read_text())
m=json.loads((p/"vrod-summary.json").read_text())
assert len(rows)==m["recordCount"]==12015
india=[r for r in rows if r[11]=="India"]
assert len(india)==2019
exact=[r for r in india if re.search(r"\bgujarat\b",r[12] or "",re.I)]
review=[r for r in india if r not in exact and re.search(r"\bgujarat\b"," ".join(str(r[i] or "") for i in [1,13]),re.I)]
registered={"Registered","Active: Registered","Completed: Registered","Gold Standard Certified Project"}
def stats(a):
    return {"records":len(a),"sourceStatuses":dict(collections.Counter(r[4] or "Unknown" for r in a)),"explicitRegisteredCertified":sum(r[4] in registered for r in a),"issuingProjects":sum((r[15] or 0)>0 for r in a),"issued":sum(r[15] or 0 for r in a),"retired":sum(r[16] or 0 for r in a),"remaining":sum(r[17] or 0 for r in a),"missingIssued":sum(r[15] is None for r in a),"missingRetired":sum(r[16] is None for r in a),"missingRemaining":sum(r[17] is None for r in a)}
# Explicit title review: exclude known out-of-state company-name matches.
excluded={"GS2422","GS2424","VCS297"}
ambiguous={"VCS733"}
candidates=[r for r in india if r in exact or r in review]
screened=[r for r in candidates if r[0] not in excluded|ambiguous]
assert len(candidates)==105 and len(screened)==101,(len(candidates),len(screened))
out={"candidateStats":stats(candidates),"screenedTitleStats":stats(screened),"screenedByRegistry":{k:stats([r for r in screened if r[2]==k]) for k in m["registries"]},"excludedTitleIDs":sorted(excluded),"ambiguousTitleIDs":sorted(ambiguous),"screenedRecords":[{"registry":r[2],"id":r[0],"name":r[1],"status":r[4],"type":r[6],"methodology":r[8],"issued":r[15],"retired":r[16],"remaining":r[17]} for r in screened],"source":m["source"],"cutoff":m["cutoff"],"sha256":m["sha256"],"scope":"Six Berkeley registries only; state field contains Gujarat; not deduplicated across registries","gujarat":stats(exact),"byRegistry":{k:stats([r for r in exact if r[2]==k]) for k in m["registries"]},"indiaMissingState":sum(not r[12] for r in india),"additionalTextMatchesForReview":[[r[2],r[0],r[1],r[12],r[13]] for r in review],"methodologyLabels":{k:dict(collections.Counter(r[8] or "Unknown" for r in rows if r[2]==k)) for k in m["registries"]}}
(p/"gujarat-census.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in out.items() if k not in ["methodologyLabels","additionalTextMatchesForReview"]},indent=2))
