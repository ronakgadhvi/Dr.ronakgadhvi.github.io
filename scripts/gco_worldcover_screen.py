import json, math, collections
import rasterio
from rasterio.features import rasterize
from rasterio.enums import Resampling
from rasterio.transform import from_bounds
import numpy as np
from shapely.geometry import shape, box
from shapely.strtree import STRtree
from pyproj import Geod
from pathlib import Path
d=json.load(open('/tmp/gj.geojson'))
features=[f for f in d['features'] if f.get('geometry',{}).get('type') in ('Polygon','MultiPolygon')]
geoms=[shape(f['geometry']) for f in features]
tree=STRtree(geoms)
counts=collections.defaultdict(lambda:collections.defaultdict(float))
geod=Geod(ellps='WGS84')
for lat in (18,21,24):
 for lon in (66,69,72,75):
  bounds=(lon,lat,lon+3,lat+3)
  ids=tree.query(box(*bounds),predicate='intersects')
  if not len(ids): continue
  url=f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N{lat:02d}E{lon:03d}_Map.tif'
  print(url,flush=True)
  with rasterio.open(url) as src:
   n=3600
   data=src.read(1,out_shape=(n,n),resampling=Resampling.nearest)
   tr=from_bounds(*bounds,n,n)
   zones=rasterize(((geoms[i],int(i)+1) for i in sorted(ids)),out_shape=(n,n),transform=tr,dtype='int32')
   for y in range(0,n,100):
    z=zones[y:y+100]; v=data[y:y+100]
    top=lat+3-y*3/n; bottom=top-3/n
    area=abs(geod.polygon_area_perimeter([lon,lon+3/n,lon+3/n,lon],[top,top,bottom,bottom])[0])/10000
    valid=(z>0)&np.isin(v,[10,20,30,40,50,60,70,80,90,95,100])
    keys=z[valid].astype('int64')*128+v[valid]
    unique,num=np.unique(keys,return_counts=True)
    for k,c in zip(unique,num): counts[int(k//128)-1][int(k%128)]+=float(c)*area
out={'source':'ESA WorldCover 2021 v200; DataMeet historical village boundaries ODbL','method':'Approximate 3 arcsecond nearest-neighbour sampling, pixel-centre assignment, 100-row latitude area approximation; not cadastral or current geography','rows':[{'index':i,'properties':features[i]['properties'],'classes':{str(k):round(v,2) for k,v in c.items()}} for i,c in sorted(counts.items())]}
assert out['rows']
Path('worldcover-screening.json').write_text(json.dumps(out,ensure_ascii=False))
print('Profiles:',len(out['rows']))
