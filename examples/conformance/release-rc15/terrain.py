"""Reproduce the published 2022 study after USGS rotated the current tile."""
import os, subprocess, sys, tempfile
from pathlib import Path
base = Path('examples/conformance/development/site')
live = 'https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n36w083/USGS_13_n36w083.'
pinned = live.replace('/current/','/historical/').replace('n36w083.','n36w083_20220512.')
source = (base/'terrain.py').read_text()
# Keep the recorded source field byte-identical. Read both tile and metadata
# from the historical endpoint and retain the original tag and datum checks.
if source.count(live)!=1 or source.count('source=url,')!=1 or not __debug__:
    raise ValueError('Review the new terrain script')
with tempfile.TemporaryDirectory() as d:
    script = Path(d)/'reconstruct.py'
    script.write_text(source.replace(live,pinned).replace('source=url,',f'source={live+"tif"!r},'))
    env = {k:v for k,v in os.environ.items() if k not in ('TILE','PYTHONOPTIMIZE')}
    subprocess.run([sys.executable,'-I',script],cwd=d,env=env,check=True,timeout=180)
    if (Path(d)/'corridor.json').read_bytes() != (base/'corridor.json').read_bytes():
        raise ValueError('Reconstructed study differs')
print('PASS terrain',pinned+'tif')
