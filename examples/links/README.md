# Which path can carry an alert?

Open [links.jmnb](links.jmnb) in [JMax Notebook](https://charlot-lang.dev/notebook/) and choose **Run fresh**. The first comparison asks whether an assumed link budget survives extra loss. The second asks how much energy a short alert would cost. These are separate experiments. The probability of delivery in the second experiment is an explicit input. A positive path margin alone cannot establish that probability.

## Experiment 1 · Loss budget

Margin is allowed loss minus modeled loss. All table values except distance and frequency are in dB. The allowances are scenario assumptions, including the terminal budget and the required receiver level. The stress column gives an additional penalty. Each path has its own reference level. Compare remaining margin across cases, never absolute RF, optical and acoustic power levels.

| ID | Path | Range | Allowed | Stress | Margin | Stressed margin |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Ground, 915 MHz | 1.5 km | 120 | 9 | 12.80 | 3.80 |
| 2 | Aerial, 2.4 GHz | 1.3 km | 115 | 10 | 10.67 | 0.67 |
| 3 | LEO, 2 GHz | 550 km | 165 | 5 | 8.72 | 3.72 |
| 4 | MEO, 2 GHz | 20,200 km | 185 | 5 | −2.58 | −7.58 |
| 5 | GEO, 2 GHz | 35,786 km | 185 | 5 | −7.54 | −12.54 |
| 6 | Underground tunnel, 915 MHz | 500 m | 110 | 25 | 4.12 | −20.88 |
| 7 | Underwater acoustic | 1.5 km | 75 | 12 | 9.68 | −2.32 |
| 8 | Optical through air | 1 km | 47 | 30 | 16.31 | −13.69 |

- Ground, air and satellite paths use [free-space attenuation](https://www.itu.int/rec/R-REC-P.525/) with fixed excess losses of 12, 2 and 3 dB respectively. The aircraft has 1,200 m horizontal separation and 500 m height. Satellite ranges assume overhead geometry. There is no ephemeris, Doppler or network coverage prediction.
- The underground case assumes an open tunnel. Use free-space loss to 10 m, then 0.08 dB per metre and 15 dB for a bend. The slope and bend are illustrative. [Tunnel propagation research](https://stacks.cdc.gov/view/cdc/228001) describes geometry-dependent attenuation. This model does not cover propagation through bulk soil.
- The acoustic path assumes spherical spreading relative to 1 m and absorption of 1.2 dB/km. Refraction, bottom interaction and changing sound speed are excluded. See the [DOSITS introduction to ocean sound](https://dosits.org/wp-content/uploads/2018/10/DOSITS-Booklet-2018-Final-web.pdf).
- The optical path uses a uniform circular beam, 40 mm launch diameter, 2 mrad full-angle divergence, 100 mm receive diameter, 1.5 dB atmospheric loss and 3 dB alignment loss. The stress case adds a fog penalty. The example simplifies the [ITU terrestrial optical design framework](https://www.itu.int/rec/R-REC-P.1814/).

## Experiment 2 · Equal payload over 100 m

Each scenario carries a 16-bit application alert. It allows three attempts, stopping after successful delivery. A persistent blockage prevents every try. Otherwise each try succeeds independently with the listed conditional probability. Even during blockage the sender uses all three attempts. The receiving end is powered during each transmission. Active energy includes a fixed wake cost per attempt. Feedback, idle listening, infrastructure and installation are outside the model.

| ID | Medium | Active time per try | Conditional success | Blocked | Delivery | Expected active energy | Delivered bits/J |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Radio | 2.56 ms | 88% | 2% | 97.83% | 0.711 mJ | 22,001 |
| 2 | Free-space optical | 0.128 ms | 98% | 10% | 90.00% | 1.320 mJ | 10,911 |
| 3 | Acoustic modem | 128 ms | 75% | 5% | 93.52% | 485 mJ | 30.85 |
| 4 | JANUS timing model | 1.1 s | 93% | 5% | 94.97% | 3,139 mJ | 4.84 |
| 5 | Wired optical fiber | 0.0128 ms | 99.9% | 0.1% | 99.90% | 0.104 mJ | 153,091 |

For JANUS, reserve 16 useful bits within the baseline application block and model [32 preamble and 144 baseline chips](https://dael.euracoustics.org/confs/fa2023/data/articles/000577.pdf) at [26 divided by 4,160 seconds per chip](https://iris.unipa.it/retrieve/b79a1ab1-1b6f-4fb5-86b8-c77d050735e4/Robust%20Communications%20for%20the%20Underwater%20Internet%20of%20Things.pdf#page=30). No optional wake tones or cargo are modeled. This exercise tests airtime accounting only. It does not encode a compliant frame or claim interoperability. All other links assume 128 transmitted bits. Rates, electronics power, wake energy and probability inputs are synthetic. The ranking is conditional on those choices.

## Verify the comparison

Run the command below from this folder using Python 3.10 or newer with JMax 0.1.14 on the path. The verifier converts path losses to linear power ratios and enumerates all possible stopping events using exact fractions. Both execution modes must agree within 1e-9 in the units of each quantity. Perturbing the orbital margin, JANUS energy or delivery probability must fail verification.

```sh
python3 check.py "$(command -v jmax)"
```

The service record includes one-way transmission plus propagation in seconds, expected attempts, expected payload bits, active joules and the ratio of expected payload to expected energy. The script requires the unmodified notebook to match [generate.py](generate.py). Save experiments under a different filename.
