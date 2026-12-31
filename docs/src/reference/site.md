# Which gateway keeps the markers online?

[Open the Asheville study in Studio](https://charlot-lang.dev/studio/?example=site) · [Download the inputs and replay scripts](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/site) · [Inspect the recorded results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/studio-ae2007af1ab8)

West has a usable radio path to all six markers. East has five. Under the example outage schedule and backup capacity, **East keeps three markers above 99% service, compared with two for West**. This is a screening exercise with hypothetical equipment, outages and costs. The elevation profiles come from a [USGS 3DEP tile](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n36w083/USGS_13_n36w083.xml). Field measurements remain pending.

## Compare the alternatives

Each row assumes a separate installation. Do not add the coverage counts together. The candidates share the same demand and outage schedule.

| Site | Radio paths | Meet service | Eligible | Installed | Daily balance | Battery |
|---|---:|---:|---:|---:|---:|---:|
| West | 6 | 2 | 2 | $8,410 | +44.25 Wh | 36 h |
| East | 5 | 3 | 3 | $10,430 | +136.125 Wh | 50 h |
| South | 2 | 2 | 0 | $9,950 | −34.5 Wh | 24 h |

1. Choose **West**. Follow the numbered rays to the six markers. Green meets the service target, amber has a usable radio path but misses the service target, red falls short of the radio budget and gray means terrain data are missing. The map shows connections to specific locations. It does not estimate coverage between points.
2. Change **Backup** from 64 to 160 kbps and select **Recalculate**. The same six radio paths now all meet the target. The study holds prices fixed, so obtain a separate quote for the capacity change.
3. Change **Budget** to $8,000. None of the sites qualify for installation. Choose **Reset example** and inspect **South**. It has two paths that meet service, but access is pending, the mast exceeds the limit and the energy and reserve checks both fail.
4. Select **East** and marker **4 · Crossing**. The vertical distance from the violet line to the curved terrain is the clearance. Amber marks the location that most limits the first Fresnel zone. Choose **Open in editor** to calculate clearance at every sample and plot the trace. This creates a script in your project. **Save .jm** downloads it without adding a file.
5. Download **GeoJSON** for all three alternatives and **Map SVG** for the selected gateway. Match the feature names to **Results JSON**. Save **Study JSON** to retain the inputs, then choose **Import JSON** to rerun them. The dialog keeps its changes only for this page session.

## Where the service goes

For this seven-day scenario there are 9,855 minutes with primary backhaul, 170 with only backup and 55 with neither. Overlapping failures count once. At full capacity a marker receives 10,025 of 10,080 minutes (99.45%). A primary-only marker receives 97.77%. The 99% threshold uses the unrounded fraction.

The model allocates full requests in the listed order on each link independently. West can fit North bend (48 kbps) and Meadow (16 kbps) into 64 kbps of backup capacity. A request that does not fit leaves the capacity available to the next marker. Backup is used only during a primary outage. There is no load balancing, failover delay or partial service. A different priority order can change the conclusion.

The panel supplies rated watts times peak sun hours times efficiency. Subtract 24 hours of constant load. Reserve is usable battery energy divided by load, with 30 hours required. Cost includes the gateway, mast length and a per-marker allowance. In the example, budget $450 for each installed marker and $60 for a share of replacement stock, totaling $510 per location. These are planning allowances. Access must include permission to replace equipment. The model does not simulate repairs or battery state over a weather record.

## Bring your own profiles

Start from [corridor.json](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/development/site/corridor.json). The schema is `jmax.site.v1`. Keep names unique across the file and keep profiles in target order. Preserve a common elevation datum at shared endpoints.

| Field | Required inputs |
|---|---|
| `terrain` | Source and revision, publication date, horizontal and vertical references, sampling method |
| `radio` | Frequency in MHz, transmit EIRP in dBm, receive gain in dBi, receive loss in dB, sensitivity at the receiver in dBm and reserve in dB |
| `design` | Load in W, sun hours, efficiency and usable battery fraction from 0 to 1, reserve hours, prices in USD and minimum service as a percentage |
| `targets` | 1–32 WGS84 points with longitude, latitude, height above ground in metres and positive integer demand in kbps |
| `gateways` | 1–12 alternatives with location, mast and limit in metres, access, base price, panel W, battery Wh, primary and backup kbps, and profiles |
| `profiles` | Target name, distance in metres and equally spaced elevations in metres from gateway to marker including both endpoints |
| `period_min` and `outages` | Up to 366 days, up to 512 primary, backup or shared failures in minutes, starting inclusive and ending exclusive |

Profiles must be 10 m to 50 km long, with 3–10,001 samples each and up to 150,000 samples in a 4 MiB file. Use `null` for an unknown elevation. A missing sample suppresses that path estimate and blocks installation eligibility for the gateway. Other links are conditional estimates that skip the unknown demand. The local map uses an equirectangular projection and does not support routes crossing the antimeridian. Validate coordinate references, sampling and terrain quality before interpreting a new study.

## Radio and terrain assumptions

The example uses 915 MHz, 24 dBm EIRP, 2 dBi receive gain, 2 dB receive loss, −106 dBm sensitivity and 12 dB reserve. This leaves 118 dB for propagation. The calculation uses the [free-space attenuation relation in ITU-R P.525](https://www.itu.int/rec/R-REC-P.525/en) with the slant distance. Effective Earth radius is 4/3 of 6,371 km. At each interior sample, subtract the ground elevation and Earth bulge from the interpolated sight line. Divide that clearance by the first Fresnel radius and multiply by −√2. Use the largest result for a single-edge loss estimate following [ITU-R P.526](https://www.itu.int/rec/R-REC-P.526/en).

This approximation does not resolve multiple obstacles, clutter, vegetation, buildings, interference, weather or fading. The service percentages apply only to the stated scenario. They establish no reliability guarantee. Confirm radio permissions, mounting, electrical and maintenance requirements and measured link performance before deployment.

[Read the reproducibility notes](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/site) · [Inspect the GIS export](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/studio-ae2007af1ab8/site-390.geojson) · [Check the workflow tracker](./completion.md#track-q)

## Reproduce the original terrain

The USGS current tile has changed. To recover the 5,473 elevations used by the published study, run `uv run --python 3.12 --with rasterio==1.4.3 --with pyproj==3.7.1 python examples/conformance/release-rc15/terrain.py` at the repository root. This [replay](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/release-rc15/terrain.py) uses the [May 2022 archive](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n36w083/USGS_13_n36w083_20220512.tif) and compares the entire output file with the study. Use current survey data for new installations.
