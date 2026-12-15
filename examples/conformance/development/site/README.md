# Can a midpoint check miss a ridge?

**Q02 is open.** This is a geometric test for the terrain component of the site study. It does not predict radio coverage or authorize an installation.

The two hypothetical routes have the same endpoints, the same midpoint, and the same twelve sample positions. At 250 m, a single elevation differs by 18 m. With both terminals at 112 m elevation, either route has 18 m of clearance at the midpoint. The second crosses terrain 3 m above the direct line at 250 m.

| Terminal A (m) | Terminal B (m) | Midpoint clearance (m) | Lowest sampled clearance on the ridge path (m) |
|---:|---:|---:|---:|
| 112 | 112 | 18 | −3 |
| 112 | 120 | 22 | −1 |
| 120 | 112 | 22 | 3 |

Raising either terminal produces the same midpoint result. Raising the nearer terminal changes the clearance at the ridge by 6 m, compared with 2 m at the farther end. The result concerns only the sampled profile. Additional obstructions may lie between samples.

## Reproduce

Open [ridge.jm](ridge.jm) in [Studio](https://charlot-lang.dev/studio/). To verify, copy the checked loader and WebAssembly module from the [field study](../fields/README.md#current-studio-replay) into this directory and run `node ridge.mjs`. The script compares each plotted sample to an independent linear interpolation, changes both endpoint heights in turn, then restores the original run. [Recorded output](observed.txt) includes the module hash.

## Remaining site-study checks

- Import a georeferenced terrain profile with its origin, horizontal and vertical reference, sample spacing, date and missing-elevation policy. Treat unsurveyed sections as unknown. Compare obstruction candidates along the entire path.
- Document frequency, reference planes, antenna and receiver assumptions. Separate the [ITU-R P.525 free-space calculation](https://www.itu.int/rec/R-REC-P.525/en) from [ITU-R P.526 diffraction effects](https://www.itu.int/rec/R-REC-P.526/en). The present control omits both, along with clutter, curvature and weather.
- Compare coverage at the service locations. Model availability and backhaul capacity with explicit outage windows, shared failures and failover. Carry power, mounting, access, replacement and cost constraints into the decision.
- Export point and path features in [GeoJSON](https://www.rfc-editor.org/rfc/rfc7946). Check longitude before latitude, data provenance, coordinate round trips and consistent results in a second reader. Keep simulated outcomes separate from field measurements.
