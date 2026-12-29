"""Build the separate, non-deploying GCO source-review preview.

Only the new review page and its bounded metadata may enter the output.
Never copy the legacy portal, maps, project-level records or repository history.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GCO = ROOT / "carbon-observatory"
EXPECTED = {"index.html", "source-clearance.json"}

def validate(source=GCO):
    review = json.loads((source / "source-clearance.json").read_text(encoding="utf-8"))
    baseline = json.loads((source / "dataset-rights-register.json").read_text(encoding="utf-8"))
    assert set(review) == {"reviewed","baselineCommit","reviewStartCommit","baselineAssets","finalClearance","previewPolicy","groups","registry"}
    assert review["baselineCommit"] == baseline["snapshot"]
    assert review["baselineAssets"] == len(baseline["assets"]) == 330
    assert review["finalClearance"] == 0
    assert set(review["groups"]) == set(baseline["families"])
    permitted = {"aggregate-only", "link-only", "exclude-empty", "exclude-held", "original-review"}
    for key, group in review["groups"].items():
        assert set(group) == {"title","count","originalSource","originalLicence","disposition","finding","replacement","evidence"}
        assert group["count"] == sum(a["family"] == key for a in baseline["assets"])
        assert group["disposition"] in permitted
        assert len(group["finding"]) == len(group["replacement"]) == 2
        assert all(x["url"].startswith("https://") for x in group["evidence"])
    assert [k for k,g in review["groups"].items() if g["disposition"] == "aggregate-only"] == ["registry"]
    # Explicit bounded schema: fail on added raw/project-level data or other keys.
    r = review["registry"]
    assert set(r) == {"edition","cutoff","reportedInputSHA256","source","licence","citation","modifications","recordCount","registries","candidate","screened","registeredCertified","issuing","issued","retired","remaining","legacy","matched","onlyHistorical","excludedByTitle","excludedOutsideGujarat","locationEvidence","location"}
    assert set(r["registries"]) == {"ACR","ART","CAR","GOLD","ISO","VCS"}
    v = json.loads((source/"registry-data/vrod-summary.json").read_text(encoding="utf-8"))
    g = json.loads((source/"registry-data/gujarat-census.json").read_text(encoding="utf-8"))
    old = json.loads((source/"chapter-07-projects.json").read_text(encoding="utf-8"))
    assert r["edition"] == v["edition"] == "2026-10"
    assert r["cutoff"] == v["cutoff"] == g["cutoff"]
    assert r["source"] == v["source"] == g["source"]
    assert r["reportedInputSHA256"] == v["sha256"] == g["sha256"]
    assert r["licence"] == "https://creativecommons.org/licenses/by/4.0/"
    assert r["recordCount"] == v["recordCount"] == sum(r["registries"].values())
    assert r["registries"] == v["registries"]
    assert r["candidate"] == g["candidateStats"]["records"]
    for a,b in (("screened","records"),("registeredCertified","explicitRegisteredCertified"),("issuing","issuingProjects"),("issued","issued"),("retired","retired"),("remaining","remaining")):
        assert r[a] == g["screenedTitleStats"][b]
    o={(x["registry"], x["id"]) for x in old}
    n={(x["registry"], x["id"]) for x in g["screenedRecords"]}
    assert len(old) == len(o) == r["legacy"] == 102
    assert len(g["screenedRecords"]) == len(n) == r["screened"] == 101
    assert len(o & n) == r["matched"] == 101 and not (n-o)
    assert o-n == {("VCS", r["onlyHistorical"])} == {("VCS","VCS733")}
    assert r["excludedByTitle"] == len(g["excludedTitleIDs"]) == 3
    assert r["excludedOutsideGujarat"] == 1 and r["onlyHistorical"] in g["ambiguousTitleIDs"]
    assert r["candidate"] - r["excludedByTitle"] - r["excludedOutsideGujarat"] == r["screened"]
    return review

def build(output, source=GCO):
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise ValueError("preview output must be an empty directory")
    review = validate(source)
    page = (source/"source-clearance.html").read_text(encoding="utf-8")
    # Remove legacy dependencies and navigation. The candidate page has no
    # references to locally served historical material or external runtime code.
    for name in ("BRAND", "NAV"):
        pattern = r"<!-- GCO_LEGACY_"+name+r"_START -->.*?<!-- GCO_LEGACY_"+name+r"_END -->"
        page, count = re.subn(pattern, "", page, flags=re.S)
        if count != 1:
            raise ValueError("candidate isolation marker missing")
    if re.search(r'(?:src|href)\s*=\s*["\'](?:\.\./|/(?!/)|[^:"\'#]+\.(?:html|js|css|json|csv|geojson|png))', page, flags=re.I):
        raise ValueError("unexpected static legacy or remote dependency")
    if re.findall(r"fetch\(\s*['\"]([^'\"]+)['\"]",page) != ["source-clearance.json"]:
        raise ValueError("preview must load only the review metadata")
    if "<meta name=\"robots\" content=\"noindex,nofollow\">" not in page:
        raise ValueError("preview must be marked noindex")
    output.mkdir(parents=True, exist_ok=True)
    (output/"index.html").write_text(page, encoding="utf-8")
    (output/"source-clearance.json").write_text(json.dumps(review,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    assert {p.name for p in output.iterdir()} == EXPECTED
    print("Isolated GCO review built: two new files, 0 baseline raw files, 0 clearance; no deployment.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    build(args.output)
