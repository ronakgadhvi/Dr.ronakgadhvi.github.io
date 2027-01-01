#!/usr/bin/env python3
import io,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from gco_v87_admin_audit import *
class TestAudit(unittest.TestCase):
    def test_spreadsheet_sparse(self):
        x=b'<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet" xmlns:ss="urn:schemas-microsoft-com:office:spreadsheet"><Worksheet><Table><Row><Cell><Data>1</Data></Cell><Cell ss:Index="4"><Data>0042</Data></Cell><Cell/></Row></Table></Worksheet></Workbook>'
        self.assertEqual(list(rows(io.BytesIO(x))),[['1','','','0042','']])
        self.assertEqual([code(x) for x in ['000042','42.0','0','00000','unknown','4.3']],['42','42','','','',''])
    def test_parent(self):
        d={'10':{'census2011':'101'},'11':{'census2011':'102'},'12':{'census2011':'102'},'13':{'census2011':'11'}}
        c=census_index(d)
        self.assertEqual(parent_code_match('10','10',d,c),'direct')
        self.assertEqual(parent_code_match('101','10',d,c),'census2011')
        self.assertEqual(parent_code_match('102','11',d,c),'ambiguous_census2011')
        self.assertEqual(parent_code_match('11','13',d,c),'other_current_code')
        self.assertEqual(parent_code_match('','13',d,c),'missing')
    def test_many_to_many_and_conflicts(self):
        v={'1':{'district':'10','taluka':'20'},'2':{'district':'10','taluka':'20'},'3':{'district':'10','taluka':'20'}}
        ps={'100':{},'101':{},'102':{}}
        def link(v,g,dt='10'):return {'village':v,'district':dt,'taluka':'20','gp':g}
        x=link_audit(v,ps,[link('1','100'),link('2','100'),link('2','101'),link('2','101'),link('3',''),link('3','102','11'),link('5','102')],'gp')
        self.assertEqual(x['metrics']['distinct_accepted_links'],3)
        self.assertEqual(x['metrics']['villages_multiple_parents'],1)
        self.assertEqual(x['metrics']['parents_multiple_villages'],1)
        self.assertEqual(x['metrics']['distinct_villages_linked_to_multiple_village_parents'],2)
        self.assertEqual(x['metrics']['duplicate_rows'],1)
        self.assertEqual(x['metrics']['blank_parent_rows'],1)
        self.assertEqual(x['metrics']['parent_context_conflict_rows'],1)
        self.assertEqual(x['metrics']['village_missing_or_ambiguous_rows'],1)
    def test_spatial_fixture(self):
        from osgeo import ogr,osr
        ogr.UseExceptions()
        with tempfile.TemporaryDirectory() as td:
            shp=Path(td)/'demo.shp';drv=ogr.GetDriverByName('ESRI Shapefile');ds=drv.CreateDataSource(str(shp))
            srs=osr.SpatialReference();srs.ImportFromEPSG(3395);l=ds.CreateLayer('demo',srs,ogr.wkbPolygon)
            for n in ['Vill_LGD','Dist_LGD','Subdis_LGD','Vill_name']:l.CreateField(ogr.FieldDefn(n,ogr.OFTString))
            def feat(vid,dt,tl,name,i):
                f=ogr.Feature(l.GetLayerDefn())
                for k,v in zip(['Vill_LGD','Dist_LGD','Subdis_LGD','Vill_name'],[vid,dt,tl,name]):f.SetField(k,v)
                x=i*1000;f.SetGeometry(ogr.CreateGeometryFromWkt(f'POLYGON (({x} 0,{x} 500,{x+500} 500,{x+500} 0,{x} 0))'));l.CreateFeature(f)
            feat('1','101','20','Alpha',1);feat('2','10','20','Other Name',2)
            feat('3','10','20','Gamma',3);feat('3','10','20','Gamma',4)
            feat('999999999','10','20','Unknown',5);feat('','10','20','Unknown',6);feat('42','10','20','Unknown',7)
            l=None;ds=None
            di={'10':{'id':'10','en':'Test North','gu':'','census2011':'101'}};ti={'20':{'district':'10','en':'Test Taluka','census2011':'201'}}
            vi={str(i):{'district':'10','taluka':'20','en':n} for i,n in enumerate(['Alpha','Beta','Gamma','Delta'],1)}
            result,per,detail,maps=spatial_audit(shp,vi,{k:[v] for k,v in vi.items()},di,ti,True)
            self.assertEqual(result['features'],7)
            self.assertEqual(result['distinct_exact_id_matches_to_unique_lgd'],3)
            self.assertEqual(result['one_valid_feature_exact_id_same_parent_and_name'],1)
            self.assertEqual(result['unique_lgd_ids_without_exact_soi_code'],1)
            self.assertEqual(result['sentinel_999999999_features'],1)
            self.assertEqual(result['exact_ids_multiple_features'],1)
            self.assertEqual(result['exact_id_census_normalized_parent_same_features'],1)
            self.assertEqual(len(maps),4)
            self.assertEqual(per[0]['strict'],1)
            self.assertEqual([x['category'] for x in detail],['strict','review','review','no_exact_id'])
if __name__=='__main__':unittest.main()
