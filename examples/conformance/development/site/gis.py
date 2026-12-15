"""Inspect the downloaded mixed-geometry layer using GDAL and WGS84 geodesics."""
import json, sys
from pathlib import Path
from pyproj import Geod
import pyogrio

file = Path(sys.argv[1])
info = pyogrio.read_info(file, force_feature_count=True)
assert info['features'] == 27 and info['crs'] == 'EPSG:4326'
paths = [f for f in json.loads(file.read_text())['features'] if f['geometry']['type']=='LineString']
assert len(paths) == 18
for path in paths:
    a,b = path['geometry']['coordinates']
    _,_,d = Geod(ellps='WGS84').inv(*a,*b)
    assert abs(d-path['properties']['distance_m']) <= .00051
print('PASS GDAL',pyogrio.__gdal_version_string__,info['crs'],'27 features, 18 geodesic distances')
