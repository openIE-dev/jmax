# JMax numerical replay and receiver study

The second kernel correction matches **115 of 115** fixed inputs on Linux
x86-64 and Apple silicon, with the WebAssembly module also replayed under
Node on both hosts. [Compare the build history and three references](comparison.csv).
The [earlier comparison](../common-v1/) records 89 matches for the original
release and 100 for the first correction. The same absolute tolerances,
source strings and outputs are required throughout. The final three CSV
columns give the newest results.

The build is identified by Rust revision `c8c0bbc93387b8a0a43adc666e1019c612bf08f7`
and the hashes in [Linux](linux-x86_64.json) and [Apple](macos-arm64.json).
These native research builds still report version 0.1.33. Earlier installers
retain the original behavior. Recheck calculations involving `clamp`.

## Receiver supply study

[Open the notebook](receiver.jmnb) in [Studio](https://charlot-lang.dev/studio/)
or run `jmax notebook receiver.jmnb --fresh --json` using the corrected build.
Eight synthetic measurements at 4 Hz are converted to power with a
quadratic calibration. Integrate the unfiltered samples over two seconds
and compare the smoothed trace with six aligned reference readings.

| Quantity | Result |
|---|---:|
| Energy | 5.375 J |
| Smoothed power at the 90th percentile | 3.5859375 W |
| Sample variance | 0.5173583984375 W² |
| Sample covariance | 0.6596354166666666 W² |
| Pearson correlation | 0.9804019968873764 |

The [GNU Octave](receiver.m), [R](receiver.R) and [Julia](receiver.jl)
programs produced [these results](reference.txt). Every value must match
within 1e-12 absolute error. Octave reverses the polynomial coefficients
to match JMax's ascending powers. The FIR output starts with zero history.
R explicitly pads the input. Julia computes the convolution sums. Each
moving average includes only full windows. The quantile uses linear
interpolation at index (n−1)q. The study uses generated inputs and measures
no physical equipment.

## Reproduction

From this directory in a checkout, use Python 3.10+ to validate the
original reference transcripts, all three versions of JMax observations
and the receiver outputs. The verifier uses only the standard library.

```sh
python3 -B check.py
```

For a new native and WebAssembly measurement use Node 22+, the native
executable and the matching web bindings as an ES module. Verify the
hashes in the platform record before comparing outputs.

```sh
python3 -B run.py ../../../conformance/evidence/inventory-v1/controls.json \
  /path/to/jmax /path/to/kernel.mjs /path/to/jmax_wasm_bg.wasm replay.json
```

Run `bash references.sh` with the local container and Julia variables
described in the [earlier comparison](../common-v1/README.md) to replay the
receiver programs in a read-only environment without network access.
Alternatively run the three source files with Octave 11.1.0, R 4.5.2 and
Julia 1.11.9. See [the methods](../common-v1/summary.json) for direct
operations, formulas and dense substitutes. The 15 language examples
compare numerical outcomes only. No MATLAB, Simulink or Mathematica
kernel was run. Independent acceptance remains open.
