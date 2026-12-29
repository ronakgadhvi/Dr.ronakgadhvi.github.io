import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from gco_validate_official_intake import SCHEMAS, validate_manifest

FIXTURES = {
    "states": [["24","Synthetic state"]],
    "districts": [["24","90001","Synthetic district","001"]],
    "subdistricts": [["24","90001","90002","Synthetic taluka","00001"]],
    "villages": [["24","90001","90002","90003","Synthetic village","000001"]],
    "local_bodies": [["24","90004","Synthetic local body","Gram Panchayat"]],
    "village_gp": [["24","90003","90004"]],
    "census_villages": [["24","001","00001","000001","Synthetic historical village","10","30","15","15"]],
}
def hashfile(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.rows = {k:[v[:] for v in vs] for k,vs in FIXTURES.items()}
    def tearDown(self):
        self.tmp.cleanup()
    def manifest(self, omit=()):
        entries = []
        for k, rows in self.rows.items():
            if k in omit: continue
            p = self.root / (k+".csv")
            original = self.root / (k+".original")
            original.write_text("synthetic test bytes", encoding="utf-8")
            with p.open("w", encoding="utf-8", newline="") as f:
                w = csv.writer(f); w.writerow(SCHEMAS[k]); w.writerows(rows)
            entries.append({"kind":k,"source_url":"https://www.data.gov.in/catalog/local-government-directory-lgd","retrieved":"2026-12-29","source_version":"synthetic fixture","normalization_notes":"Synthetic canonical fixture only","rights_status":"pending","original_file":original.name,"original_sha256":hashfile(original),"normalized_csv":p.name,"normalized_sha256":hashfile(p)})
        path=self.root/"manifest.json";path.write_text(json.dumps(entries),encoding="utf-8");return path
    def test_valid_never_publishes(self):
        report=validate_manifest(self.manifest())
        self.assertEqual(report["status"],"structural-checks-passed-not-cleared")
        self.assertEqual(report["candidate_exact_historical_joins"],1)
        self.assertEqual(report["error_count"],0)
        for k in ("releaseReady","publicationAllowed","geometryValidated","rightsCleared","sourceCompletenessConfirmed"):
            self.assertFalse(report[k])
        self.assertNotIn("Synthetic village",json.dumps(report))
    def test_duplicate_identity_and_orphan(self):
        self.rows["villages"].append(self.rows["villages"][0][:])
        self.rows["villages"].append(["24","99999","90002","90005","Synthetic orphan","000002"])
        report=validate_manifest(self.manifest())
        self.assertEqual(report["status"],"failed-structural-checks")
        self.assertGreaterEqual(report["error_count"],3)
    def test_zero_missing_and_ambiguous_legacy(self):
        self.rows["villages"].extend([["24","90001","90002","90006","Synthetic","000000"],["24","90001","90002","90007","Synthetic","000001"]])
        report=validate_manifest(self.manifest())
        self.assertEqual(report["error_count"],0)
        self.assertEqual(report["candidate_exact_historical_joins"],0)
        self.assertEqual(report["ambiguous_legacy_village_codes"],1)
    def test_population_zero_is_valid_missing_or_mismatch_is_not(self):
        self.rows["census_villages"][0][5:]=["0","0","0","0"]
        self.assertEqual(validate_manifest(self.manifest())["error_count"],0)
        self.rows["census_villages"][0][-1]=""
        self.assertGreater(validate_manifest(self.manifest())["error_count"],0)
        self.rows["census_villages"][0][-1]="1"
        self.assertGreater(validate_manifest(self.manifest())["error_count"],0)
    def test_historical_parent_mismatch_not_linked(self):
        self.rows["districts"][0][-1]="002"
        self.assertEqual(validate_manifest(self.manifest())["candidate_exact_historical_joins"],0)
    def test_local_body_type_and_missing_input(self):
        self.rows["local_bodies"][0][-1]="Municipality"
        self.assertGreater(validate_manifest(self.manifest())["error_count"],0)
        self.rows["local_bodies"][0][-1]="Gram Panchayat"
        report=validate_manifest(self.manifest(omit=("census_villages",)))
        self.assertEqual(report["status"],"partial-intake")
    def test_hash_mismatch(self):
        path=self.manifest()
        (self.root/"villages.original").write_text("changed",encoding="utf-8")
        report=validate_manifest(path)
        self.assertIn("SHA-256 mismatch",[e["error"] for e in report["errors"]])
    def test_public_catalogue_only(self):
        data=json.loads((ROOT/"carbon-observatory/official-data-intake.json").read_text(encoding="utf-8"))
        self.assertFalse(data["releaseReady"])
        self.assertEqual(data["downloadedFiles"],0);self.assertEqual(data["verifiedFiles"],0);self.assertEqual(data["publishedRows"],0)
        for key,count in [("lgd",7),("census",26)]:
            rows=data[key]["resources"]
            self.assertEqual(len(rows),count)
            self.assertEqual(len({r["url"] for r in rows}),count)
            self.assertTrue(all(r["stage"]=="catalogue-only" and len(r["name"])==2 and r["url"].startswith("https://www.data.gov.in/resource/") for r in rows))
        self.assertEqual(data["census"]["referenceYear"],2011)
        self.assertEqual(data["geometry"]["stage"],"product-only")
if __name__=="__main__":unittest.main()
