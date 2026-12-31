#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
cd examples/conformance/development/site
if [ "${1:-}" = terrain ];then
  cp corridor.json saved.json
  uv run --python 3.12 --with rasterio==1.4.3 --with pyproj==3.7.1 python terrain.py
  cmp saved.json corridor.json
  echo PASS terrain
  exit
fi
curl -fsSLo kernel.mjs https://charlot-lang.dev/wasm/jmax_wasm.9d99bdbf03de.js
curl -fsSLo jmax_wasm_bg.wasm https://charlot-lang.dev/wasm/jmax_wasm_bg.dfc7cb4f48b4.wasm
echo '9d99bdbf03ded9318752f84833361c18965e493d0c6d0e78a17e49daae20e57c  kernel.mjs
dfc7cb4f48b4e9822c93dae4f8b50859e57fd2bf8374832858f9d26a543aca19  jmax_wasm_bg.wasm'|sha256sum -c -
node kernel-check.mjs
python3 verify.py
npm install --no-save --ignore-scripts --no-audit --no-fund playwright@1.65.2
npx playwright install chromium
node run.mjs
node kernel-check.mjs site-1350.jm
cmp site-390.geojson site-1350.geojson
cmp site-390.svg site-1350.svg
uv run --python 3.12 --with pyogrio==0.11.1 --with pyproj==3.7.1 python gis.py site-1350.geojson
echo PASS GIS
