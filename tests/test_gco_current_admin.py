import io
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from gco_audit_current_admin import REPORTS,read_report,audit_lgd,code,index

D=json.loads((ROOT/"carbon-observatory/current-admin-audit.json").read_text(encoding="utf-8"))
class CurrentAdminTests(unittest.TestCase):
    def test_aggregate_scope(self):
        l=D["lgd"]["counts"];g=D["soi"];rows=D["districts"]
        self.assertEqual(len(rows),34)
        self.assertEqual(len({x["code"] for x in rows}),34)
        self.assertEqual(l["subdistricts"],309)
        self.assertEqual(l["villages"],19205)
        self.assertEqual(l["gramPanchayats"],14607)
        self.assertEqual(l["gpLinkedVillages"],18196)
        self.assertEqual(l["noGpLink"],1009)
        self.assertEqual(l["multiGpVillages"],679)
        self.assertEqual(l["developmentBlocks"],267)
        self.assertEqual(l["urbanLocalBodies"],169)
        self.assertEqual(D["lgd"]["errors"],{})
        self.assertEqual(l["blockParentDisagreementRows"],18)
        for k in ("subdistricts","villages","gpLinkedVillages","noGpLink","multiGpVillages","developmentBlocks"):
            self.assertEqual(sum(x[k] for x in rows),l[k])
        self.assertEqual(sum(x["directCodeHits"] for x in rows),g["currentVillageDirectCodeHits"])
        self.assertEqual(sum(x["uniqueValidAllParentsAgree"] for x in rows),g["currentVillagesUniqueValidAllParentsAgree"])
        self.assertEqual(g["counts"]["features"],19824)
        self.assertEqual(g["counts"]["invalidOrEmptyGeometry"],3)
        self.assertEqual(g["currentVillagesUniqueValidAllParentsAgree"],2903)
        self.assertEqual(g["districtCodesAlsoInCurrentLgd"],7)
        self.assertEqual(g["currentVillagesUniqueValidHistoricalDistrictCodeCandidate"],12445)
        self.assertEqual(g["currentVillagesStrictOrHistoricalCandidate"],15348)
        self.assertEqual(sum(x["uniqueValidHistoricalDistrictCodeCandidate"] for x in rows),12445)
        self.assertFalse(D["releaseReady"])
        self.assertFalse(D["rightsCleared"])
        self.assertFalse(D["atlasIntegrationAllowed"])
        for x in rows:
            self.assertFalse(x["atlasEligible"])
            self.assertEqual(x["rightsStatus"],"pending")
            self.assertEqual(x["subdistricts"],x["sourceDirectoryCount"])
            self.assertEqual(x["gpLinkedVillages"]+x["noGpLink"],x["villages"])
            self.assertLessEqual(x["uniqueValidAllParentsAgree"],x["allParentsAgree"])
            self.assertLessEqual(x["allParentsAgree"],x["directCodeHits"])
        vav=next(x for x in rows if x["code"]=="789")
        self.assertEqual((vav["villages"],vav["gpLinkedVillages"],vav["uniqueValidAllParentsAgree"]),(418,412,0))
    def test_sheet_parse(self):
        xml='<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet"><Worksheet><Table>'
        def row(xs):return '<Row>'+''.join('<Cell><Data>'+s+'</Data></Cell>' for s in xs)+'</Row>'
        xml+=row(["S. No.","District Code","District Version","District Name","District Name","Census 2001 Code","Census 2011 Code"])
        xml+=row(["1.0","900","1","Synthetic","Synthetic","",""])
        xml+='</Table></Worksheet></Workbook>'
        self.assertEqual(read_report(io.BytesIO(xml.encode()),REPORTS["districts"])[0][1],"900")
        self.assertEqual(code("03728"),"3728")
        self.assertIsNone(code("<Null>"))
        self.assertIsNone(code("0000"))
        with self.assertRaises(ValueError):index([["1"],["01"]],0)
    def test_relationships(self):
        def r(n,items):
            x=[""]*n
            for j,v in items.items():x[j]=v
            return x
        fixture={
            "districts":[r(7,{1:"900",3:"Synthetic"})],
            "subdistricts":[r(9,{1:"900",3:"901"})],
            "villages":[r(13,{1:"900",3:"901",5:"902",9:"Inhabitant"}),r(13,{1:"900",3:"901",5:"903",9:"Inhabitant"})],
            "pri":[r(8,{2:"District Panchayat",3:"910"}),r(8,{2:"Taluka Panchayat",3:"911",7:"910"}),r(8,{2:"Gram Panchayat",3:"912",7:"911"}),r(8,{2:"Gram Panchayat",3:"913",7:"911"})],
            "ulb":[r(9,{2:"Municipality",3:"920"})],
            "blocks":[r(7,{1:"900",3:"930"})],
            "gp_mapping":[r(15,{1:"900",5:"901",9:"902",13:"912"}),r(15,{1:"900",5:"901",9:"902",13:"913"}),r(15,{1:"900",5:"901",9:"903"})],
            "block_mapping":[r(8,{0:"24",2:"900",4:"930",6:"902"})],
        }
        a,_=audit_lgd(fixture);c=a["counts"]
        self.assertEqual(a["errors"],{})
        self.assertEqual((c["gpLinkedVillages"],c["noGpLink"],c["multiGpVillages"],c["gpRelationships"]),(1,1,1,2))
        fixture["gp_mapping"][0][13]="920"
        a,_=audit_lgd(fixture)
        self.assertEqual(a["errors"]["GP mapping target absent or not GP"],1)
    def test_nav_and_gate(self):
        for n in ("current-district-evidence.html","official-data-intake.html","data-centre.html","district-opportunities.html"):
            self.assertIn("administrative-integration.html",(ROOT/"carbon-observatory"/n).read_text(encoding="utf-8"))
        html=(ROOT/"carbon-observatory/administrative-integration.html").read_text(encoding="utf-8")
        self.assertIn("noindex,nofollow",html);self.assertIn("gco-attribution.js",html)
        self.assertNotIn(" download=",html)
if __name__=="__main__":unittest.main()
