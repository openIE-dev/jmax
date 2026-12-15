# The `jmax` command line

[Check integration, interpolation, special functions and roots](./parity.md#numerical-boundaries) with `quad`, `interp`, `scalar` and `root`. Use `--json` for machine-readable values and diagnostics.

Use `jmax --help` to list commands and `jmax <command> --help` for their options.

## Offline figures

The [manual replay](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/manual-v1)
found five HTML exports in 0.1.33 that needed a separate viewer package.
Check the rendered figure even when the command exits successfully.
The preview supplies an offline SVG viewer and companion JSON.
Open the exported `index.html` with the other files in the same directory.
Use Shift and drag to zoom in, arrow keys to pan and Home to reset.

## Evaluation limits in the research builds

The [limit table and replay](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/limits-v1)
identify the newer builds by hash. They check source length, syntax complexity,
signal window lengths, dense products and result sizes. Try `jmax eval 'hann(-1)'`
followed by `jmax eval 'sum(hann(1))'`. The first command should report a
length error and the second should return one. Workspaces count bindings
as well as the final result. For large signals, plot the data directly
or return a scalar reduction. These limits cover selected evaluation paths.
The full resource isolation criterion remains open.

## Native MCP preview

The [transport replay and binary hashes](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/isolation-v1)
identify the updated Linux and Apple silicon builds. Run `jmax mcp` for
newline-delimited JSON-RPC over standard input and output. The original
0.1.33 installers predate these limits.

A request may contain up to 1 MiB before the line feed. The server
discards any excess through the end of that record and returns −32001.
Malformed JSON or UTF-8 returns −32700. Each direct tool process has
120 seconds and 2 MiB each for standard output and standard error.
The encoded response limit is 8 MiB. Larger replies return −32002.
A request without an ID cannot launch a tool. Use a dedicated working
environment with trusted inputs. The process retains the permissions of
the user who launched it.

### Grant access to a specific file

The preview starts each MCP tool in a fresh working directory. By default
it stages no user files and publishes no exports. Narrow the tool list
when the assistant needs only one operation.

```sh
jmax mcp --allow-tool stats --read ./experiment/measurements.csv
jmax mcp --allow-tool export --read ./study.jm --save ./results.json
```

Use only the basename in tool requests. Each read grant snapshots a regular
file at startup. The combined input limit is 32 MiB and the server accepts
at most 128 read and save grants with distinct portable names. Only inputs
selected by that call enter its temporary directory. A save grant permits
one new file. A later call cannot overwrite it. Restart the server to
change grants or reread modified inputs. External Lean execution requires
a trusted local `--lean-dir`. The launcher filters recognizable credentials
in requests, staged data, tool responses and published files. Keep secrets
out of source and data. These controls do not confine arbitrary processes.

Studio asks before merging files whose includes would connect to existing
code in either direction. Cancel to keep the current files unchanged.
The import and study checks can withhold inputs containing common credential
patterns. Project storage remains shared within the browser origin.

## Format a source file

In [Studio](https://charlot-lang.dev/studio/), open a JMax file and choose **Format** or press **Alt + Shift + F**. On macOS, Alt is Option. Undo restores all spacing in one step. Formatting does not execute a script. If the parser reports an error, fix it in the original source and try again.

In JMax 0.1.33, try the same [two-instrument calibration](https://github.com/openIE-dev/jmax/tree/v0.1.33/examples/conformance/development/format). Run these commands from the example directory.

```sh
jmax fmt calibration.jm > clean.jm
jmax fmt --check clean.jm
jmax run clean.jm
jmax fmt --json calibration.jm > changes.json
```

The readings are 10 and 6. Their difference is 4. The source retains both section markers, the literal containing a # sign, scientific notation and escaped quotes. Use a different output filename. Redirecting into the input file can erase it before JMax starts.

| Command | Result |
|---|---|
| `jmax fmt file.jm` | Write the formatted module to standard output. Omit the filename or pass `-` to read standard input. |
| `jmax fmt --check file.jm` | Exit 0 for clean input, 1 for needed changes, 2 for a parse or read error. |
| `jmax fmt --json file.jm` | Return `source`, `edits` and `anchors`. The input file stays unchanged. |

The formatter aligns blocks with two spaces and adjusts spacing between tokens. It preserves comments, blank lines, line endings and the spelling of literals. It rechecks the tokens, reparses and compares syntax trees with the original locations restored. A second pass should produce zero edits.

An edit replaces a half-open range `[from, to)` in the **original** source, counting UTF-16 code units from zero. Apply the list in reverse order. An anchor pairs an original token location with its formatted location. Lines and columns start at one and count Unicode scalar values. For example, in `diagnostics.jm` the error moves from line 2, column 5 to line 2, column 3. The call from `scale` moves from column 13 to 10 on line 6. The outer call stays at line 8, column 1. These locations let an editor trace an error back to the original file.

### Enter a matrix by rows

```text
let A = [1, 2; 3, 4]
A * A
```

This gives `[[7, 10], [15, 22]]`. A semicolon separates rows. Commas separate entries within each row. Rows must have equal length. Use `[[1, 2], [3, 4]]` for older JMax installations. Spaces alone do not separate matrix entries.

## Conditional integration

[Inspect 38 records](./integrals.html) · [Run the study](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/integrals)

Use the native CLI to integrate a real exponential on the positive half-line or a two-sided pulse centered at b. A negative exponent coefficient gives decay. For a nonzero pulse, a zero or positive coefficient gives a divergent integral.

```sh
jmax eval 'integrate(exp(a*x),x,0,oo)'
jmax eval 'integrate(x^2*exp(-abs(x-3)),x,-oo,oo)'
jmax eval --digits 80 'integrate(abs(t-b)^2*exp(a*abs(t-b)),t,-oo,oo)' > integral.json
jmax replay-integral integral.json --expect 'integrate(abs(t-b)^2*exp(a*abs(t-b)),t,-oo,oo)'
```

The first integral equals −1/a for a < 0. The second equals 22. In the last example, split at b and substitute u = b − t on the left and u = t − b on the right. Each side contributes 2/(−a)³ for a < 0. The total is 4/(−a)³. Test each side before adding. For example, `x*exp(abs(x))` is odd but both tails diverge.

Read `status` first. For `conditional`, the value applies only when `condition` holds. Expand `steps` to see the substitutions and moment recurrence. Replay recomputes the record at the stored precision and compares the input and outputs. This checks reproducibility. A formal proof would need an independent proof checker.

Supported weights are polynomials through degree 32, subject to the substitutions above. The rate may be rational or affine in one real parameter. Unsupported definite integrals now return an error. The two-argument antiderivative command is unchanged.

## Real algebra

Use these commands in the native CLI. [Explore 30 recorded cases](./domains.html) or [download the study](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/domains_031). Results are JSON. Each coefficient is an exact rational string in ascending powers. An empty coefficient list denotes zero.

```sh
jmax eval 'reduce_real(x/x-1,x,eq)'
jmax eval 'reduce_real((x^2-1)/(x-1),x,ge,closed(-2,2))'
jmax eval 'reduce_real(x^2-2,x,lt)'
jmax eval 'refine_real(sqrt(x^2),x,negative)'
jmax eval 'solve_system(a*x+y-1,x+a*y-1,x,y,a)'
```

**Recompute equations with canceled denominators from 0.1.29.** The ordinary solver could return all values for the first example. It now rejects variable denominators, negative powers and fractional powers in polynomial solves. The new command keeps zero excluded. The second result is [−1, 1) ∪ (1, 2]. Canceling a factor leaves the original hole in the domain.

### Read a result

* `reduce_real(f,x,relation[,assumption])` compares f to zero using `eq`, `ne`, `gt`, `ge`, `lt` or `le`. Subtract the right side before comparing rational functions. Read `domain` for permitted inputs and `solution` for the subset satisfying the comparison.
* `refine_real(f,x[,assumption])` returns a reduced fraction in `argument` and the operation to apply to it. For negative x, √(x²) becomes −x. For an unrestricted real x it becomes |x|. The `excluded` field lists original algebraic exclusions. Check `domain` for the complete restrictions, including those introduced by logarithms and radicals.
* Use `real`, `positive`, `negative`, `nonnegative`, `nonpositive`, `nonzero` or a rational interval such as `left_open(-2,3)`. Also available are `open`, `closed` and `right_open`.
* Each interval gives the lower and upper endpoints followed by two inclusion flags. Equal closed endpoints mean a single point. Empty lists mean empty sets. Endpoints named `root_N` refer to the unique root of the stated polynomial in the rational bracket under `algebraic`. This preserves irrational boundaries.
* `solve_system(f,g,x,y,a)` solves f = g = 0 for x and y with real parameter a. Each branch gives a region in `when`. Unique values follow the input variable order. With one free variable, the dependent variable equals offset + slope × free. With two, every pair works. In the last example, x = y = 1/(a+1) except at ±1. At 1 every pair satisfying x+y = 1 works. At −1 no pair works.

### Scope and method

Denominator zeros are retained before polynomial cancellation. A Sturm chain separates the real roots of all critical factors. Exact signs determine open gaps and individual boundaries, including repeated roots. System branches use the determinant, augmented minors and remaining nonzero pivots.

Use rational functions or one outer `abs`, `sqrt`, `log`, `ln` or reciprocal square root. Systems require two affine equations with polynomial parameter coefficients. Intermediate products and combined boundary polynomials are limited to degree 12. The algorithm can stop earlier for large coefficients, closely spaced roots, unsupported syntax or exhausted arithmetic budgets. The precision grammar accepts up to 4,096 ASCII bytes. These commands are available in native evaluation only.

## Precision mode

Use `jmax eval --digits` when integer division or floating-point cancellation would change a result. [Explore all 27 calculations](./precision.html) or [download the comparison](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/precision_031). These examples run in the native CLI.

```sh
jmax eval --digits 40 'sin(1/3)'
jmax eval --digits 80 'sqrt(10^70+1)-10^35'
jmax eval --digits 80 '(-37/41)^57'
jmax eval --digits 40 'roots((x^2+1)^2,x)'
jmax eval --digits 40 'taylor(exp(-x)*cos(2*x),x,0,12)'
jmax eval --digits 80 'laplace(exp(-2*t)*sin(3*t),t,w)'
jmax eval --digits 40 'limit((1-cos(x))/x^2,x,0)'
```

In ordinary `eval`, `1/3` uses integer division and equals zero. In precision mode, it stays the exact fraction `1/3` and the sine is about 0.3271946968. The second example resolves a positive difference of about 5 × 10⁻³⁶ between numbers near 10³⁵. Ordinary evaluation lost this difference. Precision mode is opt-in. Existing scripts and notebook arithmetic retain their semantics.

Read the JSON field `kind` in each `jmax.precision.v1` result. Keep numeric strings intact when loading reports. Converting them to binary64 discards precision.

| Kind | Result and scope |
|---|---|
| `rational` | Reduced `exact` fraction and rounded `decimal`. Whole numbers, decimals, scientific notation, +, −, *, / and integral powers use rational arithmetic. |
| `real` | The `decimal` value and `working_places` used for outward-rounded intervals. Both endpoints must agree at the requested significant digits. Supports `pi`, `sqrt`, `log`, `ln` and `exp`, `sin`, `cos` with arguments of magnitude at most 32 for the last three. |
| `roots` | For a nonconstant rational polynomial through degree 12, each distinct root has real and imaginary coordinates, multiplicity and integer center coordinates. Divide `center` by `center_scale` to recover the exact center. Each disk has radius 10⁻⁽ᵈ⁺⁸⁾ for d requested digits. A coordinate within this radius of zero displays as zero. |
| `series` | `series(f,x,c,n)` and `taylor(f,x,c,n)` give coefficients in ascending powers of x − c, including zeros through order n ≤ 64. Centers must be rational. Supports rational expressions regular at the center, exp, sin and cos at argument zero and log at argument one. |
| `laplace` | Multiply a polynomial through degree 12 by optional real exponentials and one sine or cosine. Arguments must be rational multiples of time. Numerator and denominator coefficients use ascending powers of the transform variable. The answer for the example is 3 / (w² + 4w + 13) for Re(w) > −2. |
| `rational` for `limit` | At rational points, compare analytic series of the numerator and denominator through denominator order 32. At `oo` or `-oo`, compare polynomial degrees and leading terms through degree 64. A pole or unresolved denominator returns an error. |

Choose 2–200 significant digits. Rounding uses nearest with ties to even. Bounds include 4096 ASCII input bytes, 512 characters per number, decimal exponents within ±1024, integral powers within ±4096, 16384 bits for bounded rational intermediates and up to 1024 decimal places of interval work. Expression complexity, root convergence and coefficient sizes have separate limits. Precision mode can reject an expression even when its exact mathematical value exists. For example, interval subtraction of two independent enclosures of `pi` cannot determine significant digits of their zero difference.

## Neural classification

How likely is a packet to arrive given signal margin, power reserve and channel load? [Download the study](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/neural_031) and run these commands from its directory. Each command writes a new file and prints the same JSON. Use a fresh output name for each run.

```sh
jmax network input-719.json --out cpu.json
jmax network input-719.json --backend gpu --out gpu.json
```

[Open the synthetic study’s calibration report](./calibration.html). To produce your own report, run `python3 report.py cpu.json calibration.html` in the example directory. The standalone HTML includes training loss, raw and calibrated reliability, scores and a table of nonempty bins. The report uses only the Python standard library and requires a new output path.

The CPU path is available on all five native targets. The GPU path ships on macOS and Linux x86-64. It requires a discrete or integrated adapter. Check `execution` for the device name, API and batch count. A missing hardware backend causes an error. A GPU can take longer on this small dataset.

1. Put your feature names in `features` and choose `hidden` tanh units. Each row in `train`, `validation` and `test` contains the features in order and a final label of 0 or 1. Assign disjoint splits before fitting. Normalize using training data only. The program cannot infer whether two rows refer to the same observation.
2. Supply `weights` as one input weight per feature followed by a bias for each hidden unit. Append one output weight per unit and one output bias. The result uses the same order. Choose `epochs` full-batch updates and a learning `rate`. A reverse-mode program differentiates binary cross-entropy on logits. GPU execution computes each example’s forward and reverse passes in f32. Both paths accumulate in row order, update weights and score in f64.
3. Choose a grid of positive `temperatures`. JMax divides each validation logit by the candidate temperature and selects the first minimum negative log likelihood. Read `validation_nll` in grid order. The test split stays out of fitting and selection.
4. Compare `raw` and `calibrated` on the test split. Lower Brier score and negative log likelihood indicate better probability estimates on these rows. Each reliability bin contains the number of predictions, sum of predicted probabilities and number of observed successes. Expected calibration error (ECE) averages the absolute gap between confidence and observed rate, weighted by bin count. The probability 1 belongs to the last bin. Accuracy uses a threshold of 0.5.

The `jmax.network.v1` request accepts up to 8 MiB, 1–64 features and hidden units, 256 parameters, 1–10000 epochs, rates in (0, 100], 1–128 temperatures in [10⁻⁶, 10⁶] and 2–100 bins. Scale features and initial weights to magnitude at most 10000. Each nonempty split allows at most 65536 rows and 4194304 output scalars, counting one logit plus one gradient per parameter per row. Training rows × (epochs + 1) × parameter count must fit within 100 million. This command fits a single hidden layer for a binary target.

## Seasonal forecasts

How much power will a receiver draw after its logger comes back online? [Download the forecasting study](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/seasonal_031). Run the native CLI from the example directory.

```sh
jmax forecast window.json --model seasonal --out predictions.json --plot power.svg
```

The example supplies 84 timestamped rows. Eleven readings are missing, including the last two. JMax fits 73 observed values and predicts the six requested future times. Open `power.svg` to see individual observations, predicted means and pointwise prediction intervals. Hover over a point for its timestamp and value. The JSON response goes to standard output. Both file options are optional and require new paths.

Use `jmax.seasonal.v1` in the `schema` field of the request. All fields below are required.

| Field | Meaning |
|---|---|
| `time` and `values` | Strictly increasing integer Unix seconds and matching measurements. Use `null` for a missing reading. Keep one unit throughout. |
| `at` | Increasing Unix seconds after the last input row. Supply times only, so the fit cannot use future measurements. |
| `period_seconds` | Positive integer cycle length. For daily demand use 86400. |
| `harmonics` | Number of sine and cosine pairs, from 1 to 16. Start with one for a single daily peak. Test a second pair when intraday structure repeats. |
| `half_life_seconds` | Positive residual correlation half-life from 1e−6 to 1e12 seconds. At one half-life the residual correlation is 0.5. Choose it from earlier data before evaluating a holdout. |
| `level` | Pointwise prediction level from 0.5 through 0.999999. A value of 0.95 gives a 95% interval for each future observation. |

The coefficients are the intercept, the change per cycle and sine/cosine pairs in order. The phase origin is the first usable timestamp. The fit includes a linear trend and one seasonal period. Correlation decays with elapsed time between actual readings. No missing measurement is filled with zero. Standard errors account for future process variation and uncertainty in the fitted coefficients, conditional on the chosen period and half-life.

The request may contain up to 100,000 rows and 10,000 future times within 4 MiB. The number of observed values must exceed 2 + 2 × `harmonics`. Sample multiple phases of the cycle to distinguish the terms. The model rejects duplicated timestamps, unresolved seasonal terms and regular-grid options such as `--steps`. For an equally spaced file of values, the existing `ar`, `arima` and `hw` models still accept those options.

## Receiver reliability and power

[Download the model study](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/models_031). From that directory, run the native CLI twice to produce a JSON file for analysis and a standalone report for review.

```sh
jmax infer deployment.json > results.json
jmax infer deployment.json --html > report.html
```

Open `report.html` in a browser. The report works offline. It includes a survival curve, site effects, observation-level residuals, three predictive distributions and the numerical tables behind them. The data are simulated. Use unique names in `analyses` to compare different scenarios in a single report.

### Time to first outage

Use `kaplan_meier` for independent right-censored observations. Supply a vector of nonnegative `time` values and one `event` flag per observation. A 1 means the outage occurred and a 0 means observation stopped. All times should use the same units.

At day 3, two receivers fail and one leaves the study. All three still belong to the risk set for that day. The median is 10 days. A curve that stays above one half returns `not reached`. For a plateau at one half, the median uses its start and the next event time when available. Greenwood standard errors and pointwise log-log bounds use `level`, default 0.95. The bounds read `undefined` at survival zero or one.

### Power by site

Use `random_intercept` for repeated observations of `y` at values of `x` with a string `group` per row. The fitted model has a common slope and a normally distributed intercept shift per group. Restricted maximum likelihood estimates the group and residual variances. The example has 23 power observations across six sites. Its fitted slope is about 1.278 mW per unit of load.

Check `converged`, the two coefficient standard errors, the restricted log likelihood and the conditional residuals in input order. Group estimates are sorted by label. The intraclass correlation `icc` is the share of modeled variance attributable to the group intercept. A zero group variance sets `boundary`. The fit needs between 2 and 4,096 groups, replication, a varying predictor and estimable within-group noise. It rejects a singular fit or an unresolved variance maximum.

### Transmission probability

Use `beta_binomial` with `successes` out of `trials`, `prior` shapes [a, b], a probability `threshold` and a `future` trial count. The posterior is exact for a beta prior and exchangeable Bernoulli observations conditional on one probability. The central credible interval describes that probability. The predictive mass describes the number of future successes, starting at zero.

For 36 successes out of 40, a uniform prior yields a posterior mean of 0.881. The probability that the true success rate exceeds 0.9 is only 0.392. With prior shapes [5, 5] it falls to 0.052. Inspect all three priors before relying on that threshold decision.

Use up to 100,000 trials, prior shapes between 0.25 and 10,000, and between 1 and 10,000 future trials. Zero trials returns the prior. Confidence and credible levels use the range given below. HTML output is limited to 16 MiB. Use JSON for larger tables.

## Statistical inference

Does a receiver redesign save power? [Download the study](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/inference_031) and run it from the example directory with the native CLI.

```sh
jmax infer paired.json
```

The 12 simulated pairs compare the baseline and candidate in milliwatts. The mean saving is 1.25 mW. The paired t interval at 95% runs from −0.237 to 2.737 mW. It includes zero, so this study alone cannot establish a saving. The Welch calculation treats the groups as independent for comparison. Use the paired result when the observations share a measurement condition.

To run just one test, save this as `trial.json` and run `jmax infer trial.json`.

```json
{"schema":"jmax.inference.v1","analyses":{
  "saving":{"method":"paired_t","x":[10,12,11,13],"y":[8,11,14,10],"level":0.95}
}}
```

Results use the same names under `results` in `jmax.inference.result.v1`. Differences use x minus y. The tests are two-sided. Confidence levels default to 0.95 and range from 0.5 through 0.999999.

| Method | Inputs and interpretation |
|---|---|
| `paired_t`, `welch_t` | Supply `x` and `y`. The paired effect divides the mean difference by the sample standard deviation of differences. Welch reports pooled Cohen’s d separately from the unequal-variance test. |
| `wilcoxon` | Paired `x` and `y`. Positive signed rank sum with tied ranks averaged, zero differences dropped and a tie-adjusted normal approximation without continuity correction. |
| `binomial` | `successes`, `trials` and `null` probability. Exact probability ordering with a Clopper–Pearson interval. |
| `fisher` | A 2 × 2 `table` of counts. Exact conditional test with fixed margins and probability ordering. |
| `pearson` | `observed` counts and positive `probabilities` summing to one. Check `small_expected` before relying on the chi-square approximation. |
| `adjust` | A vector `p`. Bonferroni, Holm, Benjamini–Hochberg and Benjamini–Yekutieli adjustments preserve input order. |
| `t_power` | `design` is `paired` or `two_sample`. Use `n` pairs or `n` observations per equal-sized group, standardized `effect` and `alpha` between 0.000001 and 0.5. Power includes both rejection tails. |
| `bootstrap` | Paired `x` and `y`, unsigned 64-bit `seed` and `resamples`. The percentile interval uses linear interpolation (type 7). Set `trace` to true for replicate means and flat one-based indices in draw order. |

One request accepts 1 to 64 named analyses in a regular JSON file up to 4 MiB. Samples, power design sizes and replicate counts range from 2 to 100,000. Exact tests allow up to 100,000 trials or total counts. Pearson accepts 2 to 1,000 categories. A batch may draw up to ten million indices, including at most 200,000 traced indices. Invalid inputs fail the whole batch. This command runs locally outside MCP.

## Streaming SQL queries

Download [power.csv](https://github.com/openIE-dev/jmax/blob/v0.1.31/examples/streaming_031/power.csv) and [power.schema.json](https://github.com/openIE-dev/jmax/blob/v0.1.31/examples/streaming_031/power.schema.json) to the same directory. Find readings of at least 8.25 mW from stations other than 003.

```sh
jmax query power.csv selected.csv --sql "SELECT seq, station, mw AS power FROM power WHERE mw >= 8.25 AND station <> '003'"
jmax transcode selected.csv sample.json
```

The query streams five rows and keeps two in source order. The output schema keeps the unit on the renamed column. The station code is text. An unknown measurement passes a filter only if the predicate evaluates to true, for example `mw IS NULL`.

| seq | station | power (mW) |
|---:|---|---:|
| 1 | 001 | 9.25 |
| 4 | 001 | 8.25 |

Use `query` for a single [typed CSV](#typed-table-conversion) with its companion schema. For small outputs, `transcode` can export other formats within its own limits. Large outputs can feed another query directly.

- Specify the input filename without its extension after `FROM`. Bare names use ASCII case-insensitive lookup. Double quotes select an exact identifier. Single quotes mark strings. Double an embedded quote to escape it.
- Select `*` or a list of different columns. Use `AS` to rename a column. Filter with comparisons, `AND`, `OR`, `NOT`, parentheses, inclusive `BETWEEN`, `IN`, `IS NULL` or `IS NOT NULL`. Comparisons require compatible types. Use null tests for lists and records.
- The command performs one forward scan. It cannot join, sort, aggregate, run multiple statements or execute database commands. It validates every field, including fields omitted from the output.
- Schema and individual record limits are 256 KiB each. A schema allows 256 fields in total and at most 12 levels of nesting. SQL allows 8,192 bytes, 512 tokens and 32 levels of predicate nesting. There is no whole-file input size or row-count limit on the scan.
- Both destination paths must be new. JMax stages the output in the destination directory, so leave enough disk space for all matching rows. A malformed tail record cancels the write. The command is local to the native CLI and excluded from MCP.

## Scientific datasets

Keep the axes of a receiver sweep intact while moving it between tools. Download [receiver.json](https://github.com/openIE-dev/jmax/blob/v0.1.31/examples/datasets_031/receiver.json). Each of the three frequencies has a power reading for two receivers and one time slot.

```sh
jmax dataset receiver.json sweep.mat
jmax dataset sweep.mat
jmax dataset sweep.mat power.nc --array power
jmax dataset power.nc results.h5
jmax dataset results.h5 study.rds
jmax dataset study.rds study.RData
jmax dataset study.RData power.jm --array power
jmax run power.jm
```

The inventory prints `{"gain":[2,3],"power":[2,1,3]}`. The selection keeps the singleton time axis. In R, `readRDS("study.rds")$power[2,1,3]` returns 60. The generated script binds `data_power` to a JMax array. For multiple arrays, it creates one binding per name and returns the last in alphabetical order. Choose a new output path for each conversion.

| File | Supported storage |
|---|---|
| `.mat` | Little-endian MAT Level 5, real dense double arrays. Accept zlib members and write uncompressed matrices. Excludes v7.3, cells, structs, complex and sparse data. |
| `.h5`, `.hdf5` | Unfiltered binary64 root datasets or Octave matrix groups on input. Write plain root datasets in logical axis order. Octave's raw HDF5 loader displays these axes in reverse order. |
| `.nc` | NetCDF classic CDF-1 and 64-bit-offset CDF-2 input. Write CDF-1 with generated dimension names. No attributes, fill values, unlimited axes or NetCDF-4. |
| `.rds`, `.RData`, `.rda` | XDR versions 2 and 3, plain or gzip input. RDS holds a named list, workspaces hold array bindings. Write uncompressed version 3 lists or version 2 workspaces. Only the dim attribute is supported on arrays. |
| `.json` | `jmax.dataset.v1` with `column-major` order. Every array carries its shape and flat binary64 values. Axis zero varies fastest. |
| `.jm` | Output only. Import the generated script into JMax to compute on the values. |

Only array names, logical dimensions and finite binary64 values travel between formats. Keep units, axis labels and other metadata separately. Use trusted local files up to 32 MiB, 1–128 arrays, ranks 2–16, positive dimensions, at most 262,144 values per array and one million in total. Names start with an ASCII letter and contain up to 63 ASCII letters, digits or underscores. Selection validates the entire input before writing. File conversion is unavailable over MCP.

## Typed table conversion

Move a typed table between CSV, JSON, Arrow IPC and Parquet with `jmax transcode`. Keep units, nested records and missing measurements together.

Download [readings.json](https://github.com/openIE-dev/jmax/blob/v0.1.31/examples/exchange_031/readings.json) and run these commands in a new directory.

```sh
jmax transcode readings.json sample.parquet
jmax transcode sample.parquet sample.arrow
jmax transcode sample.arrow sample.csv
jmax transcode sample.csv recovered.json
```

Each command needs a new output path. The last command reads both `sample.csv` and `sample.schema.json`. Keep these files together when moving the data. The converter refuses to overwrite either destination. The CSV header follows the schema order. Each cell contains one JSON value with standard CSV quoting. This lets the text `"001"` keep its leading zeros and distinguishes a missing value (`null`), an empty string (`""`) and the literal string `"null"`. Ordinary CSV imports in Studio use a separate format.

The six rows include one absent record and another record with two missing fields. Inspect the `samples` entries in the recovered document. An absent list, an empty list and a list with a single missing element have different meanings. The first sample retains its milliwatt unit in the field metadata.

| Representation | Supported data |
|---|---|
| JSON | One object with `metadata`, ordered `fields` and an array of `rows`. Each record includes every key, including missing values. |
| CSV | The same schema in a companion JSON file without `rows`. The CSV stores only column headings and values. |
| Arrow | IPC file with schema and field metadata. Batches are combined in file order. |
| Parquet | Arrow-compatible columns. Reads include Snappy and uncompressed inputs. Round trips preserve logical values and metadata. Compression, page boundaries and row group sizes can change. |

### Schema and limits

Each field has a unique `name` among its siblings, a `type`, a boolean `nullable` and optional string-to-string `metadata`. Store a unit such as `mW` under the key `unit`. A list has one child field in `children`. A struct has a nonempty ordered list of children. Use `bool`, `utf8`, `int32`, `int64` and finite `float64` for leaves. Use `int64` for large integer identifiers. Integer literals outside ±2⁵³ are rejected for `float64`.

The native command accepts regular files up to 32 MiB, 100,000 rows, 256 fields across 12 levels, and one million value slots. Null struct children still occupy slots. Decoded strings and field names in binary input have a separate 32 MiB budget. Work on trusted local files. This in-memory command is excluded from the MCP tool list.

Unsupported inputs include Arrow streams, dictionary-typed Arrow fields, timestamps, decimals, maps, unsigned integers and nonfinite numbers. Use `jmax convert` for unit arithmetic. Transcoding preserves the unit label and leaves the measurement unchanged.

[Reproduce the comparison with PyArrow](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/exchange_031).

## Studio and notebooks

Export a notebook from the [browser editor](https://charlot-lang.dev/notebook/) and save it as `study.jmnb`. A Studio sweep project (`.jmx`) opens in [Studio](https://charlot-lang.dev/studio/). Choose a notebook export for the native runner.

```sh
jmax notebook study.jmnb --json
jmax notebook study.jmnb --fresh --json
jmax reason "(x + 1)^2 == x^2 + 2*x + 1"
```

The first command prints one JSON report per executed cell. The second disables reuse of earlier values during evaluation. The last command produces a symbolic reasoning packet. Add `--lean` to request a separate check using a locally installed Lean 4 executable. A symbolic simplification alone does not verify a proof.

Use `jmax session` for a persistent workspace. To import a two-port Touchstone file and replay it, run

```sh
jmax touchstone filter.s2p --notebook > filter.jmnb
jmax notebook filter.jmnb --json
```

## Command reference

### Evaluate & run

| Command | What it does |
|---|---|
| `jmax run` | Run a JMax source file |
| `jmax eval` | Evaluate an expression. [Use `--digits` for exact arithmetic](#precision-mode). |
| `jmax plot` | Run a file and export plots to SVG Plot expression(s) over [from, to] (with --from/--to), or render the plot statements in a source file |
| `jmax export` | Export data/plots to various formats |
| `jmax emit` | Emit the compiled flowG graph to a target IR (onnx|stablehlo|wgsl|triton|mlir-linalg) |
| `jmax ingest` | Ingest a foreign model format into a flowG ProgramGraph JSON (gguf|fx|onnx) |

### Symbolic & verify

| Command | What it does |
|---|---|
| `jmax verify` | Verify a symbolic identity `lhs == rhs` (CAS self-check + Lean proof) |
| `jmax dsolve` | Solve an ODE symbolically: y' = `<expr>` (first order), or a y''+b y'+c y=0 |

### Calculus & autodiff

| Command | What it does |
|---|---|
| `jmax grad` | Gradient of an expression at a point, by reverse-mode autodiff. Point values bind to the variables in alphabetical order |
| `jmax hessian` | Hessian of an expression at a point, via second-order AD |
| `jmax quad` | Numerically integrate `<expr>`(var) over [from, to] (adaptive Gauss-Kronrod) |
| `jmax quad2` | Double integral ∫∫ f(x,y) over a rectangle, by tensored adaptive Gauss-Kronrod (SciPy dblquad) |
| `jmax quad3` | Triple integral ∫∫∫ f(x,y,z) over a box, by tensored adaptive Gauss-Kronrod (SciPy tplquad) |

### Roots & nonlinear systems

| Command | What it does |
|---|---|
| `jmax root` | Find a root of a single-variable expression near x0 (Newton + AD) |
| `jmax fsolve` | Solve a general nonlinear system (each eqn = 0, ';'-separated) by damped Newton — SciPy's fsolve. Handles sin/exp/etc; needs a square system |
| `jmax solve-system` | Solve a polynomial system (each eqn = 0, ';'-separated) via Gröbner bases |

### Optimization

| Command | What it does |
|---|---|
| `jmax lm` | Fit [linear models](./parity.md#regression-models) from JSON and predict with confidence and prediction intervals. |
| `jmax glm` | Fit binary or count models with an optional offset and convergence diagnostics. |
| `jmax minimize` | Minimize an expression from a starting point (gradient descent + AD). Start values bind to the variables in alphabetical order |
| `jmax lsq` | Nonlinear least squares: minimize ½Σrᵢ² over arbitrary residual expressions (';'-separated) — SciPy least_squares / MATLAB lsqnonlin. Handles overdetermined systems |
| `jmax fit` | Fit a model to (x, y) data by Levenberg-Marquardt (Jacobian via AD) |
| `jmax lp` | Solve a linear program: maximize cᵀx s.t. Ax ≤ b, x ≥ 0. File: first row = objective c; each later row = "a₁ … aₙ b" |
| `jmax qp` | Solve a QP: min ½xᵀGx + aᵀx s.t. Cx = d (or Cx ≤ d with --ineq). File has `G`/`a`/`C`/`d` section headers, each followed by number rows |

### ODEs, BVPs, SDEs

| Command | What it does |
|---|---|
| `jmax ode` | Integrate dy/dt = `<expr>`(t, y) from t0 to tf (RK45, or --stiff) |
| `jmax bvp` | Solve a two-point boundary value problem y''=f(x,y,yp) with y(a),y(b) fixed, by shooting (RK45+Newton) — MATLAB bvp4c / SciPy solve_bvp |
| `jmax sde` | Integrate a stochastic ODE dX = drift dt + diffusion dW over many paths |

### Linear algebra — factorization & solve

| Command | What it does |
|---|---|
| `jmax linsolve` | Solve A·x = b. A from matrix file, b from vector file |
| `jmax lusolve` | Solve A·x = b by SPARSE DIRECT factorization: LU, or LDLᵀ/Cholesky with --spd. Exact, unlike the iterative solvers |
| `jmax linalg` | Read a [complex matrix JSON request](./parity.md#complex-matrices-and-least-squares) and return eigenpairs, pivoted QR or minimum-norm least squares. |
| `jmax svd` | Singular values of a matrix (file: rows of numbers) |
| `jmax det` | Determinant of a square matrix (file: rows of numbers) |
| `jmax rank` | Numerical rank of a matrix file (via SVD) |
| `jmax rrqr` | Rank-revealing column-pivoted QR (Businger–Golub): numerical rank + the R diagonal + column permutation |
| `jmax pinv` | Moore-Penrose pseudoinverse of a matrix file |
| `jmax expm` | Matrix exponential e^(A·t) — the state-transition matrix of ẋ=Ax (scaling-and-squaring + Padé). NOT the entrywise exp |
| `jmax sqrtm` | Principal matrix square root √A (X·X = A), by the Denman–Beavers iteration |
| `jmax logm` | Principal matrix logarithm log A (the inverse of expm), by inverse scaling-and-squaring |

### Linear algebra — eigenvalues

| Command | What it does |
|---|---|
| `jmax eig` | Eigenvalues of a symmetric matrix (file: rows of numbers) |
| `jmax eigvals` | All eigenvalues (real + complex) of a GENERAL square matrix, by Hessenberg + Francis QR — LAPACK dgeev-class |
| `jmax eigs` | Extreme eigenvalues of a large SYMMETRIC SPARSE matrix by Lanczos (matvec-only, no factorization) — SciPy eigsh / ARPACK |
| `jmax geneig` | Symmetric-definite generalized eigenvalues K x = λ M x (modal analysis; K symmetric, M SPD) |

### Matrices & tensors — factorization

| Command | What it does |
|---|---|
| `jmax nmf` | Non-negative matrix factorization A ≈ W H, W,H ≥ 0 (interpretable parts; topic models / unmixing). scikit-learn NMF |
| `jmax lowrank` | Best rank-k approximation of a matrix by truncated SVD (Eckart–Young); --report shows energy + compression |
| `jmax einsum` | Einstein summation over matrix operands (NumPy einsum): matmul "ij,jk->ik", trace "ii->", transpose "ij->ji", etc |

### Interpolation & spectral

| Command | What it does |
|---|---|
| `jmax interp` | Interpolate (x, y) samples (spline/linear/pchip/nearest) and plot the curve |
| `jmax cheb` | Chebyshev spectral methods: approximate | diff | integrate an expression to spectral accuracy (chebfun-style) |

### Signal processing

| Command | What it does |
|---|---|
| `jmax fft` | Magnitude spectrum (FFT) of a real signal read from a file |
| `jmax spectrogram` | STFT spectrogram of a real signal: per-frame magnitude spectra |
| `jmax biquad` | Apply a biquad IIR filter to a signal |
| `jmax wavelet` | Discrete wavelet transform: multiresolution energy decomposition or wavelet denoising (SciPy pywt / MATLAB Wavelet Toolbox) |

### Statistics & data

| Command | What it does |
|---|---|
| `jmax stats` | Summary statistics of a data sample read from a file |
| `jmax sample` | Sample from a distribution, e.g. `sample normal 0 1 -n 5 --seed 42` |
| `jmax ttest` | Welch two-sample t-test on two data files |
| `jmax wilcoxon` | Wilcoxon signed-rank test on two paired data files |
| `jmax anova` | One-way ANOVA across groups — one data file per group |
| `jmax friedman` | Friedman test from a matrix file (rows = blocks, columns = treatments) |
| `jmax levene` | Levene's test for equality of variances — one data file per group |
| `jmax df` | Inspect a CSV dataframe (shape, head, describe), or group-by aggregate |
| `jmax forecast` | [Forecast irregular data](#seasonal-forecasts) or fit AR, ARIMA and Holt-Winters models |
| `jmax kalman` | Kalman filter + RTS smoother: 1-D constant-velocity position tracking from noisy measurements |

### Simulation — FEM / CFD (2-D & 3-D)

| Command | What it does |
|---|---|
| `jmax heat` | Steady-state heat conduction (FEM) on a rectangle; writes a field SVG. Fix edge temperatures with --left/--right/--top/--bottom (omit = insulated) |
| `jmax stress` | 2-D cantilever (linear elasticity, FEM): clamped left edge, load on the right edge. Reports tip deflection + peak von Mises; writes a stress SVG |
| `jmax modal` | Modal analysis (FEM): natural frequencies + mode shape of a left-clamped plate. Prints the lowest frequencies; plots the chosen mode |
| `jmax transient` | Transient heat (FEM): a hot square cooling with cold edges, integrated implicitly (Crank–Nicolson). Prints the cooling curve; plots the final field |
| `jmax inverse` | Inverse design (differentiable FEM): recover a hidden conductivity inclusion from observed field data via adjoint-gradient descent |
| `jmax heat3d` | 3-D steady heat in a solid box (tetrahedral FEM): hot x=0 face, cold x=length face. Plots the boundary surface temperature (isometric) |
| `jmax stress3d` | 3-D cantilever (solid tetrahedral FEM): clamped x=0 face, downward load on the end face. Reports tip deflection + peak von Mises; plots surface |
| `jmax modal3d` | 3-D modal analysis (tetrahedral FEM): natural frequencies + mode shape of a left-clamped solid. Prints frequencies; plots the deformed mode |
| `jmax stokes` | Incompressible Stokes flow: a lid-driven cavity (top wall slides). Plots the speed field with velocity arrows showing the recirculating vortex |
| `jmax unsteady` | Transient (time-stepped) incompressible Navier–Stokes: a lid-driven cavity spinning up from rest. Prints a kinetic-energy history and plots the final velocity field |
| `jmax stokes3d` | 3-D incompressible Stokes flow in a box "pipe": top face slides in +x, other walls no-slip. Plots the boundary-surface speed field (isometric) |
| `jmax inverse-design` | Multiple-excitation inverse design (differentiable FEM): recover a hidden conductivity inclusion using several boundary excitation patterns at once. Plots true vs recovered conductivity |
| `jmax advect` | Scalar advection–diffusion boundary layer: solved with SUPG vs plain Galerkin to show SUPG removes the high-Péclet oscillations. Writes the SUPG field SVG plus a `-galerkin` companion |
| `jmax thermo` | Thermo-mechanical coupling (multiphysics): steady heat across a clamped plate, then the thermal stress from constrained expansion. von Mises plot |
| `jmax topopt` | Topology optimization (SIMP + Optimality Criteria): find the stiffest material layout of a cantilever for a given volume budget. Renders the optimized density field |
| `jmax topopt3d` | 3-D topology optimization (SIMP + OC on tetrahedra): the stiffest solid layout of a cantilever for a volume budget. Renders the optimized solid |
| `jmax energy` | Energy receipts for sparse-Poisson solves: a 3-D Laplacian scaling study printing exact FLOPs and estimated joules for each ILU(0)-CG solve |
| `jmax bench` | Benchmark the sparse FEM solver: a 3-D Poisson scaling study reporting DOFs, CG iterations, wall time, and throughput (rayon-parallel SpMV) |
| `jmax lbm` | Lattice-Boltzmann CFD (D2Q9 BGK): lid-driven cavity or Poiseuille channel |

### Machine learning for operators

| Command | What it does |
|---|---|
| `jmax fno` | Fourier Neural Operator demo: learn an operator (deriv/integrate/smooth) |

### Visualization

| Command | What it does |
|---|---|
| `jmax chart` | Render a publication-quality chart (SVG) from data. kind: line | scatter | bar | histogram | density | heatmap | box |
| `jmax project` | Project an n-D data matrix down to 2-D (PCA or random) for plotting. Emits `x y` rows — pipe into `jmax chart scatter` |
| `jmax splom` | SPLOM-of-projections: emit an interactive bundle with one linked, brushable scatter panel per projection of the same n-D rows |
| `jmax animate` | Animate a transition between two datasets (state-transition tween). Writes `frame_NNN.svg` you can encode to GIF/MP4, or `--interactive` for an auto-playing WebGPU bundle |

### Units

| Command | What it does |
|---|---|
| `jmax convert` | Convert a value between units, e.g. `convert 60 km/hour m/s` |


The sections below give worked examples for the most common commands.

## Evaluate & Run

### `jmax eval "<expr>"`

Evaluate an expression — scalars, matrices, vectors, symbolic, or composed numeric functions.

```text
jmax eval "[[1,2],[3,4]] * [5,6]"   → [17, 39]
```

### `jmax run file.jmax`

Run a JMax program and print its result.

```text
jmax run fit_model.jmax
```

### `jmax plot file.jmax`

Run a program and open its plots as SVG.

```text
jmax plot dashboard.jmax
```

### `jmax emit <target> file`

Lower a function to ONNX, StableHLO, WGSL, Triton, or MLIR-linalg.

```text
jmax emit wgsl kernel.jmax
```

## Symbolic & Verification

### `jmax eval "expand((x+1)^2)"`

Computer-algebra: expand, simplify, differentiate, integrate, solve — exact, canonical.

```text
→ 1 + x^2 + 2*x
```

### `jmax eval "integrate(x^2, x)"`

Rule-based symbolic integration; the inverse of differentiation.

```text
→ x^3/3
```

### `jmax eval "solve(x^2-1, x)"`

Solve polynomial equations exactly.

```text
→ x = 1, x = -1
```

### `jmax verify "<lhs> == <rhs>"`

Prove an identity two ways: a sound CAS self-check, and an emitted Lean 4 theorem.

```text
jmax verify "(x+1)^2 == x^2 + 2*x + 1"
```

## Autodiff

### `jmax grad "<f>" <point...>`

Gradient by reverse-mode automatic differentiation of the computation graph.

```text
jmax grad "x^2*y + sin(x)" 1.3 0.7
```

### `jmax hessian "<f>" <point...>`

Full Hessian via second-order (forward-over-reverse) AD.

```text
jmax hessian "x^2*y + sin(x)" 1.3 0.7
```

## Optimization

### `jmax minimize "<f>" <x0...>`

Use `--constraints "x^2+y^2<=1" --json` for a [convergence report](./parity.md#checking-a-constrained-optimum). Inspect the exit code before using a candidate.

Unconstrained minimization (gradient descent; --newton for the AD-Hessian Newton method).

```text
jmax minimize "(1-x)^2 + 100*(y-x^2)^2" -1.2 1 --newton
```

### `jmax root "<f>" <x0>`

Find a root by Newton's method (derivative via AD).

```text
jmax root "cos(x) - x" 0.5   → 0.7390851
```

### `jmax fit "<model>" data.csv`

Levenberg-Marquardt curve fitting; Jacobian from AD.

```text
jmax fit "a*exp(b*x)" data.csv --p0 1,0
```

### `jmax lp file` · `jmax qp file [--ineq]`

Linear programs (two-phase simplex) and quadratic programs (KKT / active-set).

```text
jmax lp problem.txt   → max cᵀx s.t. Ax ≤ b
```

## Differential Equations

### `jmax ode "<dy/dt>" y0`

For a [trajectory with dense output](./parity.md#sampling-a-trajectory-up-to-an-event), use `--method rk45` or `--method rosenbrock` with `--sample`, `--events` and `--json`.

Integrate an ODE — adaptive Dormand-Prince RK45, or --stiff for an implicit solver with an AD Jacobian.

```text
jmax ode "1000*(cos(t) - y)" 2 --tf 1 --stiff
```

## Linear Algebra

### `jmax eig file` · `jmax svd file`

Eigenvalues (symmetric, Jacobi) and singular values.

```text
jmax eig sym.txt   → 3, 1
```

### `jmax det file` · `jmax rank file`

Determinant (LU) and numerical rank (SVD).

```text
jmax det m.txt   → 10
```

### `jmax linsolve A b` · `jmax pinv file`

Solve A·x = b, and the Moore-Penrose pseudoinverse.

```text
jmax linsolve A.txt b.txt   → x
```

## Signal Processing

### `jmax fft signal.txt`

Magnitude spectrum via radix-2 FFT.

```text
jmax fft sig.txt   → spectral peak at bin k
```

### `jmax spectrogram signal`

Short-time Fourier transform — per-frame magnitude spectra.

```text
jmax spectrogram sig.txt --frame 16 --hop 8
```

### `jmax biquad signal`

Apply an IIR biquad (RBJ low/high-pass) filter.

```text
jmax biquad sig.txt --kind lowpass --fc 0.1
```

## Statistics

### `jmax stats file`

Summary statistics — n, mean, std, min, median, max.

```text
jmax stats data.txt
```

### `jmax sample <dist> <params>`

Deterministic sampling from Normal / Uniform / Exponential.

```text
jmax sample normal 0 1 -n 5 --seed 42
```

### `jmax ttest a b` · `jmax wilcoxon a b`

Welch two-sample t-test; Wilcoxon signed-rank (paired, nonparametric).

```text
jmax ttest a.txt b.txt   → t, p
```

### `jmax anova g1 g2 …` · `jmax friedman m`

One-way ANOVA, Friedman repeated-measures, Levene, Mann-Whitney, KS.

```text
jmax anova g1.txt g2.txt g3.txt   → F, p
```

## Dataframes

### `jmax df file.csv`

Inspect a CSV: shape, inferred types, head, per-column describe.

```text
jmax df cities.csv
```

### `jmax df file --groupby c --value v`

Group-by aggregation (mean / sum / count / min / max).

```text
jmax df sales.csv --groupby city --value revenue --agg sum
```

### `jmax df file --to-parquet out`

Read CSV or Parquet; write real Parquet (validated against Apache Arrow).

```text
jmax df data.csv --to-parquet data.parquet
```

## Units

### `jmax convert <v> <from> <to>`

Dimensional unit conversion with compound units and metric prefixes.

```text
jmax convert 60 km/hour m/s   → 16.667 m/s
```

