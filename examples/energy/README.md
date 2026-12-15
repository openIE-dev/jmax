# Energy budget for a reporting node

Open [energy.jmnb](energy.jmnb) in [JMax Notebook](https://charlot-lang.dev/notebook/) and choose **Run fresh**. The final cell simulates 27 designs over two weeks. Allow time for the sweep.

**All inputs are modeled.** The study contains no site estimates or measured hardware power. The cost assumptions are illustrative USD values. The harvester comparison and the storage study have separate supplies.

## Can the front end start?

Each source has a minimum raw power. Below it the DC output is zero. Otherwise DC output equals raw power times conversion efficiency. The first cell varies each stimulus by ±20% and each efficiency by ±10% of its nominal value. These monotone corner cases give deterministic bounds. They exclude parameter correlations, startup time and hysteresis.

| Index | Model and nominal stimulus | Start (µW) | Efficiency | Low / nominal / high DC (µW) |
|---|---|---:|---:|---:|
| 1 | Thermal, 20 mV/K across 10 K, matched to 5 Ω internal resistance | 1500 | 80% | 0 / 1600 / 2534.4 |
| 2 | Vibration, electrical damping 0.1 N s/m and relative RMS velocity 0.10 m/s | 500 | 70% | 403.2 / 700 / 1108.8 |
| 3 | Optical, 20 W/m² over 2 cm² | 500 | 20% | 576 / 800 / 1056 |
| 4 | RF, incident 2 mW/m² over effective aperture 0.01 m² | 18 | 30% | 0 / 6 / 7.92 |

Thermal power is the squared open-circuit voltage divided by four times the internal resistance. See the [Ferrotec reference](https://thermal.ferrotec.com/technology/thermoelectric-reference-guide/thermalref13/). Vibration power uses the product of electrical damping and mean squared relative velocity. The velocity is prescribed. See the [vibration review](https://www.mdpi.com/1424-8220/22/15/5555). Optical and RF inputs multiply incident density by collection area. RF uses effective aperture and assumes matched polarization. See the [rectenna study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6177435/). The chosen efficiencies apply to the raw input at each stage. Thermal and vibration conversion begin at electrical output, so those percentages do not measure total environmental conversion.

## What fails in winter?

A 16 mWh store starts 75% full. Summer provides 12 hours per day at the 1 mW panel rating. Winter provides eight at half power. The optional outage removes generation throughout hours 120 through 191. Each hour, reduce usable capacity by 1 µWh, add generation and spill excess. Leakage consumes 1 µWh plus one per full mWh of stored energy, capped by available charge. Serve the whole hour only if the remaining charge covers 120 µWh plus 60 µWh per scheduled report. A brownout skips all service and preserves the remaining charge for recovery.

| Supply | Brownout hours out of 336 | Hours served before first interruption in the 72-hour window |
|---|---:|---:|
| Summer | 0 | 72 |
| Winter | 59 | 25 |
| Summer with outage | 22 | 56 |
| Winter with outage | 109 | 9 |

Every reported energy uses µWh. Initial charge plus input must equal final charge plus service, leakage and spill. Efficiency counts 1,024 payload bits per served report divided by service and leakage joules. It assumes each served report arrives.

## Choose among 27 designs

The sweep varies storage, panel rating and reports per hour. Modeled cost is $12 plus $0.50 per mWh and $4 per mW. The study requires at least two reports per active hour and 300 active hours. Each eligible candidate earns 40% for outage hours divided by 72, 35% for bits per joule divided by 4,000 and 25% for savings against $36 divided by $18. The result gives the tie count within 1e-9 and the first winning ID. The unmodified study has two eligible candidates. If no design qualifies, the result becomes an all-zero vector, including a zero design ID and zero tie count. Raising the service threshold to 337 hours tests this case.

Design 17 scores 0.60934. It pairs a 16 mWh store with a 2 mW panel and two reports per hour for $28. It serves 54 consecutive hours in the outage, delivers 2,265.47 bits per consumed joule and loses 26 hours of service over two weeks. This design still fails a continuous 72-hour service requirement.

## Reproduce

Use Python 3.10 or newer and the JMax 0.1.14 executable. The verifier checks the generated source, compares every design against a separate integer energy ledger and rational scoring model, then alters one source result, one leakage value and the winning ID to confirm rejection.

```sh
python3 check.py "$(command -v jmax)"
```

Each PASS energy row gives maximum absolute error for the four sources, the four scenarios, all design fields and the ranking. Each must be below 1e-8 in the original units.
