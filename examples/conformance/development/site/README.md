# From terrain to marker service

[Open the study](https://charlot-lang.dev/studio/?example=site) · [Walk through the assumptions](https://openie-dev.github.io/jmax/reference/site.html) · [Recorded exports](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/studio-ae2007af1ab8) · [Checksums](../../../../conformance/site.json)

The study compares three hypothetical Asheville gateway installations and six markers. A location counts only if it has a nonnegative radio margin, meets the service percentage under the modeled outages and passes installation checks. The sample estimates two eligible locations on West, three on East and none on South. Raising West's backup to 160 kbps qualifies all six with the original installation allowance. The result depends on demand order, access, equipment assumptions and price. Survey and physical marker trials remain pending.

## Reproduce the calculation

Use this directory as the working directory. Download the tested kernel and loader and check the hashes before execution. The module calculates all six paths together for each candidate. The Python reference computes the outage state one minute at a time, uses a separate diffraction expression and checks all 18 paths against the exported numbers.

```sh
curl -fsSLo kernel.mjs https://charlot-lang.dev/wasm/jmax_wasm.9d99bdbf03de.js
curl -fsSLo jmax_wasm_bg.wasm https://charlot-lang.dev/wasm/jmax_wasm_bg.dfc7cb4f48b4.wasm
shasum -a 256 kernel.mjs jmax_wasm_bg.wasm
```

```text
9d99bdbf03ded9318752f84833361c18965e493d0c6d0e78a17e49daae20e57c  kernel.mjs
dfc7cb4f48b4e9822c93dae4f8b50859e57fd2bf8374832858f9d26a543aca19  jmax_wasm_bg.wasm
```

```sh
node kernel-check.mjs
python3 verify.py
npm install --no-save playwright@1.65.2
npx playwright install chromium
node run.mjs
node kernel-check.mjs site-1350.jm
cmp site-390.geojson site-1350.geojson
cmp site-390.svg site-1350.svg
uv run --python 3.12 --with pyogrio==0.11.1 --with pyproj==3.7.1 python gis.py site-1350.geojson
```

Python 3.10 or later is required for the numerical checks. The browser test opens the current production page, varies backup capacity and price, rejects an invalid import, checks an unknown elevation, restores the study and opens a script in the editor. The selected East to Crossing script is checked at every sample. The [GeoJSON format](https://www.rfc-editor.org/rfc/rfc7946) stores WGS84 longitude before latitude. The file contains nine points and 18 two-endpoint connections. NAVD88 heights stay in the study file because their reference differs from WGS84 ellipsoidal height.

## Terrain source

The included [study](corridor.json) contains all 5,473 samples. No terrain service is needed to run it. The [USGS 3DEP metadata](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n36w083/USGS_13_n36w083.xml) identify the 12 May 2022 tile n36w083, NAD83 horizontal and NAVD88 heights in metres. The extraction script checks the tile revision and metadata. A changed upstream file requires review. It transforms WGS84 geodesic samples to the raster coordinates and reads the containing 1/3 arc-second cell at intervals of at most 8 m. Adjacent samples may use the same cell. Rounding heights and distances to millimetres preserves the calculation inputs and does not establish millimetre accuracy.

To resample, work on a copy. The following commands need network access. Compare the regenerated file with the archived input before rerunning.

```sh
cp corridor.json saved.json
uv run --python 3.12 --with rasterio==1.4.3 --with pyproj==3.7.1 python terrain.py
cmp saved.json corridor.json
```

## Can a midpoint check miss a ridge?

This is a geometric test for the terrain component of the site study. It does not predict radio coverage or authorize an installation.

The two hypothetical routes have the same endpoints, the same midpoint, and the same twelve sample positions. At 250 m, a single elevation differs by 18 m. With both terminals at 112 m elevation, either route has 18 m of clearance at the midpoint. The second crosses terrain 3 m above the direct line at 250 m.

| Terminal A (m) | Terminal B (m) | Midpoint clearance (m) | Lowest sampled clearance on the ridge path (m) |
|---:|---:|---:|---:|
| 112 | 112 | 18 | −3 |
| 112 | 120 | 22 | −1 |
| 120 | 112 | 22 | 3 |

Raising either terminal produces the same midpoint result. Raising the nearer terminal changes the clearance at the ridge by 6 m, compared with 2 m at the farther end. The result concerns only the sampled profile. Additional obstructions may lie between samples.

### Original ridge control

Open [ridge.jm](ridge.jm) in [Studio](https://charlot-lang.dev/studio/). To verify, copy the checked loader and WebAssembly module from the [field study](../fields/README.md#current-studio-replay) into this directory and run `node ridge.mjs`. The script compares each plotted sample to an independent linear interpolation, changes both endpoint heights in turn, then restores the original run. [Recorded output](observed.txt) includes the module hash.
