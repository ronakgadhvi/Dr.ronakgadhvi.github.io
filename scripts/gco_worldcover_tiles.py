import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.transform import from_bounds
from shapely.geometry import shape, box
from shapely.strtree import STRtree
from PIL import Image
features=json.load(open('/tmp/gj.geojson'))['features']
geoms=[shape(f['geometry']) for f in features if f.get('geometry')]
tree=STRtree(geoms)
out=Path('carbon-observatory/worldcover-map')
out.mkdir(exist_ok=True)
manifest=[]
for lat in (18,21,24):
 for lon in (66,69,72,75):
  bounds=(lon,lat,lon+3,lat+3)
  ids=tree.query(box(*bounds),predicate='intersects')
  if not len(ids): continue
  n=3600
  url=f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N{lat:02d}E{lon:03d}_Map.tif'
  with rasterio.open(url) as src:
   data=src.read(1,out_shape=(n,n),resampling=Resampling.nearest)
  mask=rasterize(((geoms[i],1) for i in ids),out_shape=(n,n),transform=from_bounds(*bounds,n,n),dtype='uint8')
  data[mask==0]=0
  palette=[0]*768
  colors={10:'006400',20:'ffbb22',30:'ffff4c',40:'f096ff',50:'fa0000',60:'b4b4b4',70:'f0f0f0',80:'0064c8',90:'0096a0',95:'00cf75',100:'fae6a0'}
  for k,c in colors.items(): palette[k*3:k*3+3]=bytes.fromhex(c)
  im=Image.fromarray(data,mode='P');im.putpalette(palette)
  name=f'N{lat}E{lon}.png';im.save(out/name,transparency=0,optimize=True)
  manifest.append({'file':name,'bounds':[[lat,lon],[lat+3,lon+3]],'source':url})
assert manifest
(out/'manifest.json').write_text(json.dumps({'resolution':'3 arcseconds; nearest neighbour','source':'ESA WorldCover 2021 v200 CC BY 4.0; historical DataMeet mask ODbL','tiles':manifest}))
