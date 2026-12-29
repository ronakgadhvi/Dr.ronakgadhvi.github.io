from pathlib import Path
import json
import unittest
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1] / "carbon-observatory"
DATA = json.loads((ROOT / "current-district-evidence.json").read_text(encoding="utf-8"))

class CurrentDistrictAudit(unittest.TestCase):
    def test_coverage_and_scope(self):
        districts = DATA["districts"]
        self.assertEqual(len(districts), 34)
        self.assertEqual(len({d["id"] for d in districts}), 34)
        self.assertEqual(len({d["directory"]["url"] for d in districts}), 34)
        self.assertEqual(sum(d["directory"]["reportedCount"] for d in districts), 309)
        self.assertEqual(sum(d["formedAfter2011"] for d in districts), 8)
        self.assertEqual({d["id"] for d in districts if d["formedAfter2011"]},
                         {"arvalli","botad","chhotaudepur","devbhumidwarka","girsomnath","mahisagar","morbi","vav-tharad"})
        self.assertFalse(DATA["releaseReady"])

    def test_metadata_and_government_sources(self):
        for d in DATA["districts"]:
            with self.subTest(district=d["id"]):
                p = d["profile"]
                self.assertTrue(all(d["name"]))
                self.assertEqual(len(d["name"]), 2)
                self.assertEqual(len(p["note"]), 2)
                self.assertTrue(p["reviewOnly"])
                self.assertFalse(d["atlasEligible"])
                self.assertEqual(d["rightsStatus"], "pending")
                self.assertEqual(p["referenceDate"], "not-established")
                self.assertEqual(d["directory"]["checked"], DATA["checked"])
                self.assertIn(p["populationYear"], (2011, None))
                self.assertIn(p["status"], ("review","conflict","scope","gap"))
                for k in ("population","areaKm2","villages","reportedTalukas"):
                    self.assertTrue(p[k] is None or (isinstance(p[k],(int,float)) and p[k] > 0))
                for url in (d["directory"]["url"], p["url"], *p["additional"]):
                    u = urlparse(url)
                    self.assertEqual(u.scheme, "https")
                    self.assertTrue(u.hostname.endswith((".gov.in",".nic.in")), url)

    def test_split_district_and_missing_values(self):
        rows = {d["id"]:d for d in DATA["districts"]}
        v = rows["vav-tharad"]
        self.assertEqual(v["directory"]["reportedCount"],8)
        self.assertEqual(v["profile"]["villages"],360)
        self.assertEqual(v["profile"]["populationYear"],2011)
        self.assertIsNone(rows["banaskantha"]["profile"]["population"])
        self.assertIsNone(rows["ahmedabad"]["profile"]["population"])
        self.assertIsNone(rows["sabarkantha"]["profile"]["villages"])
        self.assertIsNone(rows["rajkot"]["profile"]["population"])

    def test_distinct_from_historical_catalogue(self):
        historical=json.loads((ROOT/"official-data-intake.json").read_text(encoding="utf-8"))
        self.assertEqual(historical["census"]["referenceYear"],2011)
        self.assertEqual(len(historical["census"]["resources"]),26)
        for page in ("official-data-intake.html","data-centre.html","district-opportunities.html"):
            self.assertIn('href="current-district-evidence.html"',(ROOT/page).read_text(encoding="utf-8"))
        page=(ROOT/"current-district-evidence.html").read_text(encoding="utf-8")
        self.assertIn('noindex,nofollow',page)
        self.assertIn('gco-attribution.js',page)
        self.assertIn('not the certified revenue-taluka total',page)
        self.assertNotIn(' download=',page)

if __name__ == "__main__":
    unittest.main()
