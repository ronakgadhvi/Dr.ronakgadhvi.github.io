import importlib.util
import pathlib
import tempfile
import unittest

SCRIPT=pathlib.Path(__file__).resolve().parents[1]/"scripts/gco_release_inventory.py"
spec=importlib.util.spec_from_file_location("audit",SCRIPT)
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)

class AuditTests(unittest.TestCase):
    def test_internal_resolution(self):
        self.assertEqual(a.local_target("carbon-observatory/x.html","../index.html?area=private"),("local","index.html"))
        self.assertEqual(a.local_target("carbon-observatory/x.html","../"),("local","."))
        self.assertEqual(a.local_target("carbon-observatory/x.html","https://ronakgadhvi.github.io/Dr.ronakgadhvi.github.io/carbon-observatory/y.html"),("local","carbon-observatory/y.html"))
        self.assertEqual(a.local_target("carbon-observatory/x.html","https://verra.org/secret?token=secret"),("external",None))
        self.assertEqual(a.local_target("carbon-observatory/x.html","mailto:person@example.org"),("mailto",None))
    def test_inventory_reports_without_contact_values(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d);(root/"carbon-observatory").mkdir()
            page="carbon-observatory/index.html"
            (root/page).write_text('<html lang="en"><span data-gu="ગુજરાતી">Eng</span><a href="missing.html?token=SECRET">link</a><a href="mailto:private@example.org">contact</a><script src="https://cdn.example.org/script.js"></script><a href="https://verra.org/methods/">provider</a><input type="email"><script>localStorage.setItem("x","y")</script></html>',encoding="utf8")
            r=a.scan(root,{page},{"carbon-observatory/old.html",page})
            self.assertEqual(r["counts"]["assets"],1);self.assertEqual(r["counts"]["html_pages"],1)
            self.assertEqual(r["counts"]["pages_with_gujarati_signal"],1)
            self.assertEqual(r["counts"]["missing_static_references"],1)
            self.assertEqual(r["verra_deep_link_candidates"],[page])
            self.assertEqual(r["contact_link_candidates"]["mailto"],[page])
            self.assertEqual(r["static_signals"]["browser-storage"],[page])
            self.assertEqual(r["historical_only_paths"],["carbon-observatory/old.html"])
            self.assertNotIn("private@example.org",str(r));self.assertNotIn("SECRET",str(r))
            self.assertIn("HOLD",r["status"])
if __name__=="__main__":unittest.main()
