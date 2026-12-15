# jmax examples

[Conditional integration](integrals/) checks both tails of a pulse and replays the exported steps.

[Real algebra](domains_031/) keeps excluded points and tests conditional solutions against SymPy.

[High precision](precision_031/) compares rational and real arithmetic, complex roots, series, transforms and limits with SymPy and mpmath.

[Neural calibration](neural_031/) predicts packet delivery and compares gradients against Autograd.

[Seasonal forecasting](seasonal_031/) uses irregular receiver measurements and three held-out windows.

[Receiver models](models_031/) compares time to first outage, power by site and Bayesian transmission forecasts with R.

[Statistical inference](inference_031/) compares two receiver designs and checks the results against base R.

[Streaming queries](streaming_031/) filters a receiver log and compares bounded scans against SQLite.

[Scientific datasets](datasets_031/) shows how to preserve array dimensions in five binary formats.

[Typed file exchange](exchange_031/) covers nested JSON values, CSV with a companion schema, Arrow IPC and Parquet.

[Station telemetry](stations/) includes the CSV inputs, R reference, JMax script and a verifier.

[Receiver array](arrays/) covers reshaping, permutation, masking, broadcasting, slicing and reductions with a Julia reference.

Runnable example programs for jmax. Each subdirectory is an independent example
with its own README explaining what it shows and how to run it.

## Install

Choose a [native release](https://github.com/openIE-dev/jmax/releases) or open a notebook in the [browser](https://charlot-lang.dev/notebook/).

## Examples

| Example | Shows | Run |
|---|---|---|
| [`matrix/`](./matrix/) | sparse networks, dense factors and convergence | `jmax run examples/matrix/grid.jm` |
| [`profiling/`](./profiling/) | compare per-cell graph costs, cache reuse and energy sources | [open Notebook](https://charlot-lang.dev/notebook/) |
| [`interop/`](./interop/) | pass solar measurements through C, Rust and Python | [install the SDK](https://github.com/openIE-dev/jmax/releases/tag/sdk-v0.1.0) |
| [`composition/`](./composition/) | compare user-defined types and execution costs with Julia | [install jmax-pkg 0.2.0](https://github.com/openIE-dev/jmax/releases/tag/pkg-v0.2.0) |
| [`packages/`](./packages/) | sign, resolve, restore and roll back a solar study | [install the companion](https://github.com/openIE-dev/jmax/releases/tag/pkg-v0.2.0) |
| [`learning/`](./learning/) | train and reuse a model on synthetic solar data | `python3 examples/learning/check.py` |
| [`hello/`](./hello/) | solve, eigenvalues, determinant | `jmax run examples/hello/hello.jm` |
| [`linear-algebra/`](./linear-algebra/) | `\` solve, determinant and squared residual | `jmax run examples/linear-algebra/solve.jm` |
| [`signal-processing/`](./signal-processing/) | FFT, filter synthesis, phase, delay, power density and sample-rate conversion | `jmax notebook examples/signal-processing/filters.jmnb --fresh --json` |
| [`modem/`](./modem/) | Synchronization, equalization and bit errors | `jmax notebook examples/modem/modem.jmnb --fresh --json` |
| [`iq/`](./iq/) | Calibrated complex baseband, sequence gaps and replay | Studio → I/Q monitor → Open capture |
| [`diagram/`](./diagram/) | Typed block models, energy integration and feedback | Studio → Block model → Open |
| [`hybrid/`](./hybrid/) | Relay crossings, algebraic feedback and two sample clocks | Studio → Block model → Open |
| [`project/`](./project/) | Nested solar station, parameter presets, saved versions and headless model script | Studio → Block model → Open |
| [`controller/`](./controller/) | Generate a Rust voltage controller and check x86-64 and ARM64 traces | Node, Rust and Python |
| [`statistics/`](./statistics/) | mean/std + OLS regression | `jmax run examples/statistics/stats.jm` |
| [`plotting/`](./plotting/) | `plot` as a statement → SVG | `jmax run examples/plotting/plot.jm` |
| [`symbolic/`](./symbolic/) | exact algebra via `jmax eval` | see README |
| [`optimization/`](./optimization/) | minimize / root / fit (CLI) | see README |

## License

Examples in this directory are licensed under MIT OR Apache-2.0, the same as the rest of this repository. See [LICENSE-MIT](../LICENSE-MIT) and [LICENSE-APACHE](../LICENSE-APACHE).
