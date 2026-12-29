# How long can a radio transmit on 36 joules?

[Open the editable notebook](https://charlot-lang.dev/notebook/?example=window) · [Apple silicon results](../../../conformance/evidence/window-v1/mac.json) · [Linux results](../../../conformance/evidence/window-v1/linux.json)

**Choose 28.9 seconds if the timer advances in tenths of a second.** Under the synthetic limits below the worst case leaves 0.0484 J. Adding one tick consumes 0.076 J more than the minimum available budget. The nominal notebook shows 6.6475 J left, which is why designing around the average alone would miss the problem.

## Derive the limit

JMax evaluates `expand((v*i+p)*t)` as `i*t*v + p*t`. The radio draws current *i* at voltage *v* while auxiliary equipment draws *p* watts for all *t* seconds. The remaining energy is *b − (vi + p)t*. With positive inputs it decreases when any load or the time increases, and increases with budget *b*.

| Input | Lower | Upper |
|---|---:|---:|
| Supply (V) | 4.8 | 5.2 |
| Current (A) | 0.18 | 0.22 |
| Auxiliary power (W) | 0.05 | 0.10 |
| Transmission time (s) | 28.5 | 28.9 |
| Energy budget (J) | 36 | 39 |

The highest load is 1.244 W. Divide the minimum 36 J by that load to get exactly 9000/311 seconds, about 28.939 seconds. Rounding down to the timer resolution gives 28.9 s.

## Verify the decision

Select **Run fresh**, then look at the last cell. Change the upper time limit from 28.9 to 29.0 in the duration annotation. The nominal value stays the same. Reissuing the certificate fails because the energy can now reach 36.076 J.

The [Rust checker](../development/certified) derives rational bounds, emits Lean declarations and calls Lean. The replay independently verifies the saved certificate, challenges it with the longer duration, and compares JMax with Python fractions at all 32 corners using an absolute tolerance of 1e−10 J. Both platforms produced the same certificate with 16 theorem checks. Lean checks the stated arithmetic claims. It cannot establish the physical input limits.

From this directory, use Python 3.10+, JMax 0.1.34-rc.2 and Lean 4.36.0. Set JMAX and LEAN to the executable paths.

```sh
cargo build --release --locked --manifest-path ../development/certified/Cargo.toml
python3 -B replay.py "$JMAX" "${CARGO_TARGET_DIR:-../development/certified/target}/release/jmax-certify" "$LEAN" > result.json
```

The study assumes constant power, independent intervals and a timer that obeys its limit. Retries, conversion losses, clock error and temperature effects would consume part of the small reserve. Recalculate with measured bounds before using this result in a device.
