# Check a JMax notebook with Lean

[Open the power budget](https://charlot-lang.dev/notebook/?example=proof). The reference notebook has 13 calculations and two independent branches. Select **Run fresh** and expand **reserve** in **Proofs and bounds** to see what can go wrong with a seemingly adequate battery.

| Quantity | Nominal | Proven interval |
|---|---:|---:|
| Supply × current | 1 W | 0.864 to 1.144 W |
| Radio plus auxiliary power | 1.075 W | 0.914 to 1.244 W |
| Energy consumed | 32.25 J | 26.963 to 37.942 J |
| Budget remaining | 5.25 J | −1.942 to 12.037 J |
| Temperature margin | 9 K | 7 to 11 K |

The lower end is attainable. Set supply to 5.2 V, current to 0.22 A, auxiliary power to 0.1 W, duration to 30.5 seconds and budget to 36 J. The deficit is exactly 971/500 J. These limits are synthetic and independent. They exclude retries, variation during the window, converter losses and physical calibration.

Change only `S1` to `S4` in the supply annotation. The supply and its five descendants change identity even though the nominal numbers are identical. The separate temperature calculation retains the same inputs. Changing prose or whitespace can leave the mathematical dependencies intact, but it invalidates the whole-file certificate. The browser compares the exact bytes it would save. A user-supplied receipt stays labeled unverified. Recalculation alone cannot establish a proof.

## Issue and verify a bundle

On an approved build host use Cargo, the JMax 0.1.33 CLI and Lean 4.36.0. Only Lean's standard library is required. Point `JMAX` and `LEAN` to trusted executable files. Use the actual Lean toolchain executable, not a version manager shim. The published example used the official Linux x86-64 release of JMax.

```sh
cargo build --release --locked
checker="$(printenv CARGO_TARGET_DIR || echo target)/release/jmax-certify"
"$checker" issue "$JMAX" "$LEAN" power.jmnb power-proof
"$checker" verify "$JMAX" "$LEAN" power.jmnb power-proof
python3 verify.py "$checker" "$JMAX" "$LEAN"
```

The destination for `issue` must be new. It receives the original notebook, `Bounds.lean`, `axioms.txt` and `certificate.json` only after both tools succeed. Use **Open certificate** with the same notebook in the browser to inspect local dependencies. For the distributed example, **Save notebook** and the three reference downloads supply all four files. Name the notebook `study.jmnb` inside the bundle.

`verify` checks exact source bytes, regenerates the proof in a temporary directory, runs each JMax cell fresh, asks Lean to check the theorems again and compares all files. It never executes a supplied proof file. Exit 0 means verified against these tools. Exit 2 means the input changed and includes invalidated, unchanged and removed calculations. Exit 1 covers malformed inputs, unproven claims, tool failures or altered bundle contents. A different binary fingerprint requires a fresh issue. Local digests detect changes and support replay. They do not authenticate authors or measurement provenance.

For an independent browser replay, install Playwright 1.65.2 and Chromium on a test machine and run `node run.mjs`. It uses disposable contexts at 390 and 1350 pixels. Set `BASE_URL` to test another origin.

## Write a checked calculation

Use standard `jmax.notebook.v1` JSON with `md` and `code` cells. Each checked code cell contains an annotation, a single scalar binding, and its returned name. Separate tokens with spaces. Use decimal literals with a decimal point. For example, put each of these three blocks in a separate code cell.

```text
#@input V 4.8 5.2 Supply tolerance S1
let supply = 5.0
supply
```

```text
#@input A 0.18 0.22 Current envelope R1
let radio = 0.2
radio
```

```text
#@bound W 0.86 1.15
let power = supply * radio
power
```

Replace the last annotation with `#@derive W` to compute the enclosure without asserting a target. Use named preceding cells with `+`, `-`, `*` and `/`. Every input requires a closed interval and provenance text. Intermediate names must be unique. Cycles, forward references, unit conflicts, unsupported source, and divisors whose interval includes zero are rejected. A loose target never replaces the tighter computed enclosure.

The unit vector records length, mass, time, current, temperature and decimal scale. Recognized labels are `1 m kg s Hz A V W J ohm C K F H W/K m2 W/m2 J/K N Pa m/s`. Prefixes `G M k m u n p` are supported on `s Hz A V W J ohm C F H m`. Addition and subtraction require identical scales. Multiplying V by mA gives mW. There are no implicit conversions or affine units.

## What the proofs cover

Each input becomes an explicit rational hypothesis. Derived definitions reference prior definitions. Lean checks universal bounds using the signed endpoint product rule, order reversal for safe reciprocals and rational inequalities. It also checks the declared dimension vectors against each operation. Input dimensions and physical assumptions are supplied by the author. The Rust translator and mapping of labels to physical units remain trusted. Source strings never become Lean identifiers or proof code.

The proof concerns exact rational arithmetic over the declared input boxes. Repeated variables may make an enclosure conservative. The nominal JMax binary64 check allows `1e-12 × max(1, |exact nominal|)` absolute difference. It does not prove floating-point rounding, measurement quality, arbitrary notebook programs or physical safety. The profile supports up to 64 cells, 256 KiB, ASCII calculation text and 512-bit rational components. Each subprocess has a 45 second timeout. The verifier accepts only explicit axiom reports with no dependencies or a subset of `propext`, `Classical.choice` and `Quot.sound`.

### Cross-platform replay

The two Linux x86-64 runs and one macOS arm64 run returned identical cells, Lean source and axiom lists. The [published evidence](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/certify-0.1.0) includes both platform receipts. On Apple silicon, copy `apple-certificate.json` to `certificate.json` in a separate copy of the bundle before verifying. The reference browser downloads contain the Linux tool fingerprints. If your binaries differ, issue a new bundle and compare its theorem statements and results.
