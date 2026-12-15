"""Reconstruct a candidate gateway study from the USGS 3DEP tile.
Dependencies: rasterio, pyproj. Each record uses its own nonuniform path length.
"""
import json, math, os, sys, urllib.request
from pathlib import Path
from xml.etree import ElementTree
from pyproj import Geod, Transformer
import rasterio as rio
from rasterio.windows import from_bounds

root='https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n36w083/USGS_13_n36w083.'
url=root+'tif'
etag='2d0ed9c4dd7468f1ee30798073c9dae9-92'
with urllib.request.urlopen(urllib.request.Request(url,method='HEAD')) as r:
 if r.headers['ETag'].strip('"')!=etag:raise ValueError('Tile version changed. Review the source first.')
with urllib.request.urlopen(root+'xml') as r:
 xml=ElementTree.parse(r)
 assert xml.findtext('.//altdatum')=='North American Vertical Datum of 1988'
 assert xml.findtext('.//pubdate')=='20220512'
geod=Geod(ellps='WGS84')
to_dem=Transformer.from_crs(4326,4269,always_xy=True)
# Endpoints are illustrative. No actual deployed or surveyed sites.
gates=[('West',-82.5965,35.5935),('East',-82.562,35.588),('South',-82.577,35.566)]
points=[('North bend',-82.581,35.610),('Creek',-82.573,35.602),('Greenway',-82.575,35.590),
        ('Crossing',-82.572,35.581),('Meadow',-82.578,35.573),('South bend',-82.57,35.562)]
targets=[dict(name=s,lon=x,lat=y,mast_m=4,demand_kbps=d) for (s,x,y),d in zip(points,[48,32,24,24,16,16])]
gateways=[]
with rio.open(os.environ.get('TILE',url)) as dem:
 assert dem.crs.to_epsg()==4269 and dem.nodata==-999999 and abs(dem.res[0]-1/10800)<1e-10
 window=from_bounds(-82.62,35.545,-82.525,35.625,transform=dem.transform).round_offsets().round_lengths()
 values=dem.read(1,window=window,masked=True)
 def elevation(coord):
  row,col=dem.index(*to_dem.transform(*coord))
  r,c=row-int(window.row_off),col-int(window.col_off)
  assert 0<=r<values.shape[0] and 0<=c<values.shape[1]
  val=values[r,c]
  return None if val is None or not math.isfinite(float(val)) else round(float(val),3)
 for k,(name,lon,lat) in enumerate(gates):
  profiles=[]
  for label,x,y in points:
   az,_,distance=geod.inv(lon,lat,x,y)
   n=math.ceil(distance/8)
   terrain=[elevation(geod.fwd(lon,lat,az,distance*i/n)[:2]) for i in range(n+1)]
   profiles.append(dict(target=label,distance_m=round(distance,3),terrain_m=terrain))
  gateways.append(dict(name=name,lon=lon,lat=lat,mast_m=[10,14,18][k],limit_m=[12,16,14][k],
   permission=[True,True,False][k],base_cost_usd=[4300,5900,5000][k],panel_w=[90,125,60][k],
   battery_wh=[360,500,240][k],primary_kbps=[192,256,192][k],backup_kbps=[64,112,96][k],
   profiles=profiles))
doc=dict(schema='jmax.site.v1',title='Asheville river corridor',terrain=dict(source=url,revision=etag,
 published='2022-05-12',horizontal='NAD83',vertical='NAVD88',sampling='1/3 arc-second cells, nearest centre on WGS84 geodesic, spacing at most 8 m'),
 radio=dict(mhz=915,eirp_dbm=24,rx_gain_dbi=2,rx_loss_db=2,sensitivity_dbm=-106,reserve_db=12),
 design=dict(load_w=8,sun_hours=3.5,efficiency=0.75,usable_fraction=0.8,autonomy_h=30,
  budget_usd=11000,mast_usd_per_m=105,marker_usd=510,min_service_pct=99.0),
 period_min=10080,outages=[dict(system=s,start_min=a,end_min=b) for s,a,b in [
 ('primary',180,360),('backup',320,390),('shared',330,350),('shared',900,915),('primary',8020,8050)]],
 targets=targets,gateways=gateways)
Path('corridor.json').write_text(json.dumps(doc,indent=2,allow_nan=False)+'\n')
print('Profiles',len(points)*len(gates),'samples',sum(len(p['terrain_m']) for g in gateways for p in g['profiles']))
