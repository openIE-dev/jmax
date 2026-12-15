# Numerical comparisons across GNU Octave, R, Julia and JMax

Each reference program computes 115 numerical results. All 345 matched the
[pinned controls](../../../conformance/evidence/inventory-v1/controls.json).
See [the comparison](comparison.csv) for the exact inputs, translations,
tolerances and observed results. [Transcripts](raw.json) contain all three
programs and their complete standard output, including versions and shapes.

| Engine | Matched | Rejected | Different answer |
|---|---:|---:|---:|
| GNU Octave 11.1.0 | 115 | 0 | 0 |
| R 4.5.2 | 115 | 0 | 0 |
| Julia 1.11.9 | 115 | 0 | 0 |
| JMax 0.1.33 native notebook and browser, each | 89 | 25 | 1 |
| JMax corrected native notebook and browser, each | 100 | 15 | 0 |

**Recheck calculations that used `clamp` in 0.1.33.** For `clamp(8,1,4)`
the original kernels returned 1. All three references and both corrected
kernels return 4. [Kernel hashes](../../../conformance/evidence/inventory-v1/manifest.json)
distinguish builds that share a version string.

The remaining rejected forms are `corr`, `cov`, `cross`, `erf`, `erfc`,
`factorial`, `fir_filter`, `gamma`, `lgamma`, `ln`, `ln_gamma`, `percentile`,
`polyval`, `sma` and `variance`. Some have aliases. Each result describes
one particular input through the notebook interface.

## What the numbers measure

* The library or operator category includes 84 Octave, 70 R and 75 Julia
  cases. The [method breakdown](summary.json) separates composed expressions,
  calls to libm and equivalent calculations using a different representation.
  R evaluates the two sparse examples as dense systems and the pseudoinverse
  via an SVD of a full-rank matrix. Julia uses a direct Fourier sum for the
  impulse magnitude and explicit filter and convolution sums.
* For each of 15 language examples we compare only the numerical value.
  For instance, the plot example checks the subsequent sum. The test
  does not compare rendering, indexing conventions or parser compatibility.
* Scalars have one value. Row and column vectors are compared as ordered
  lists. Matrices retain both dimensions and are decoded from column-major
  output. Octave correlation receives observations as rows. Each number
  must be finite and within the specified absolute tolerance, default 1e-12.
* These are small fixtures, including identities and symmetric inputs.
  They cannot establish accuracy over a domain, performance, stability,
  API coverage or equivalent workflows. MATLAB, Simulink and Mathematica
  have no native runs in this study. Criterion X02 remains open.

## Reproduce

From this folder, use Python 3.10 or later to check all recorded outputs,
including negative tests for a changed expression, a missing result and
a wrong number. No external packages or network access are needed.

```sh
python3 -B check.py
```

To run fresh reference calculations in an environment with the exact
versions above, put `octave-cli`, `Rscript` and `julia` on PATH. Use base R
with stats and Julia with LinearAlgebra, Statistics and SparseArrays.
Only fixed source in this directory is executed. Capture the new transcript
in a working copy. Regeneration validates all numerical results before
writing the two derived reports. Compare changes including the raw values.

```sh
python3 -B run.py > fresh.json && mv fresh.json raw.json
python3 -B check.py --generate
python3 -B check.py
```

Alternatively set `IMAGE` to a local container image with Python, R
and Octave and `JULIA_ROOT` to the unpacked Julia distribution, then
substitute `bash run.sh` for `python3 -B run.py`. The container uses a
read-only filesystem, temporary home and no network. The script checks
pinned JMax observations for both builds. See the [inventory replay](../inventory-v1/)
to run JMax itself.
