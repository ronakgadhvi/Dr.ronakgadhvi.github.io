import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("preview", ROOT/"scripts/gco_build_clearance_preview.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class TestClearance(unittest.TestCase):
    def copy_inputs(self, target):
        target.mkdir()
        for p in ("source-clearance.html","source-clearance.json","dataset-rights-register.json","chapter-07-projects.json","registry-data/vrod-summary.json","registry-data/gujarat-census.json"):
            dst=target/p;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy(m.GCO/p,dst)
    def test_original_totals_and_reconciliation(self):
        r=m.validate()
        self.assertEqual(r["registry"]["matched"],101)
        self.assertEqual(r["registry"]["onlyHistorical"],"VCS733")
        self.assertEqual(sum(g["count"] for g in r["groups"].values()),330)
    def test_allowlist_and_no_legacy_links(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"review"
            m.build(out)
            self.assertEqual({x.name for x in out.iterdir()},m.EXPECTED)
            html=(out/"index.html").read_text()
            self.assertNotIn('src="gco-attribution.js"',html)
            self.assertNotIn('href="dataset-rights-register.html"',html)
            self.assertNotIn('href="download-rights.html"',html)
            self.assertNotIn('href="index.html"',html)
            self.assertIn("noindex,nofollow",html)
            self.assertIn("source-clearance.json",html)
            with self.assertRaises(ValueError):m.build(out)
    def test_tampered_counts_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"source";self.copy_inputs(target)
            p=target/"source-clearance.json";r=json.loads(p.read_text());r["registry"]["screened"]=102;p.write_text(json.dumps(r))
            out=Path(d)/"review"
            with self.assertRaises(AssertionError):m.build(out,target)
            self.assertFalse(out.exists())
    def test_unknown_payload_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"source";self.copy_inputs(target)
            p=target/"source-clearance.json";r=json.loads(p.read_text());r["registry"]["rawProjects"]=[];p.write_text(json.dumps(r))
            with self.assertRaises(AssertionError):m.build(Path(d)/"review",target)
if __name__=="__main__":unittest.main()
