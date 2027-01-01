# JMax

[MATLAB and Simulink results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc15) · 108 of 120 acceptance criteria verified (90%). The two new studies cover RF tolerance and multirate feedback. Evidence covers 434 of 438 archived examples. [Run a shared Linux session](https://openie-dev.github.io/jmax/install.html#shared-linux-sessions).

**[Release status](https://openie-dev.github.io/jmax/reference/completion.html)** · [Remaining work](https://openie-dev.github.io/jmax/reference/completion.html#remaining-work) · [Download the tracker](https://openie-dev.github.io/jmax/reference/completion.csv)

Stable **0.1.33** and native preview **0.1.34-rc.15** are separate downloads. The [signed preview report](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/release-rc15/README.md) covers Linux x86-64 and Apple silicon. The browser has its [own verification record](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/browser-rc13/README.md).

[Restore a signed project offline](https://openie-dev.github.io/jmax/reference/projects.html) with separate stable and preview examples, or run a bounded calculation in the optional Linux container. [See the interface comparison](conformance/evidence/continuity-rc5/).

[Run the offline study kit](https://openie-dev.github.io/jmax/qualification.html) on Linux x86-64 or Apple silicon. Replay 14 example suites, check migrations and find matching bands in a one-port Touchstone file. [Review the signed reports](conformance/evidence/qualification-rc5/).

[Try native 0.1.34-rc.15](https://openie-dev.github.io/jmax/install.html) on Apple silicon or Linux x86-64. Try an isolated calculation with `jmax --isolate -- eval "6*7"`. Native CPU jobs also have heap and compute limits. [Review the release checks](conformance/evidence/release-rc15/). Stable downloads remain at 0.1.33.

[Explore the verified radio runtime study](https://charlot-lang.dev/notebook/?example=window). [Notebook rc.2 evidence](conformance/evidence/notebook-rc2/) covers 124 selected numerical cases, 141 manual commands and two native builds. The [tracker](https://openie-dev.github.io/jmax/reference/dashboard.html) records 108 of 120 criteria verified. [Review the clean builds and production recovery test](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/recovery-rc2).

[Explore recovery time in Notebook](https://charlot-lang.dev/notebook/?example=recovery). The browser kernel and Apple silicon 0.1.34-rc.1 matched 124 selected results against R, Julia and GNU Octave. [See the inputs, reference versions and remaining limits](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/survival-v1).

[Inspect the native range-sum preview](examples/conformance/development/range-sums/). On four Linux workloads the preview reduced warm edit times by a factor of 9.8 to 14.1 compared with 0.1.33. The stable binaries remain at 0.1.33.

[Search the compatibility inventory](https://openie-dev.github.io/jmax/reference/inventory.html) for supported forms, outstanding differences and reproducible inputs. **Recheck 0.1.33 calculations that used clamp.** The notebook and browser kernel returned 1 for `clamp(8,1,4)`. The corrected builds return 4. [Inspect the evidence](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/inventory-v1).

[Compare 115 numerical examples in GNU Octave, R, Julia and JMax](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/science-v1). The latest native research builds and Studio kernel match all 115 inputs. The original release matched 89. The [receiver notebook](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/science-v1/receiver.jmnb) combines calibration, filtering, energy and statistics. [MATLAB and Simulink results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc15) cover the recovery, RF and two-rate feedback studies. A licensed Wolfram comparison remains open.

[Train a packet delivery model](https://openie-dev.github.io/jmax/reference/accelerators.html) in your browser or [replay the independent checks](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/accelerators) for CPU, Metal, WebGPU and CUDA. The lab accepts local JSON and exports a scored report.

[Compare JMax with Julia, R and GNU Octave](https://openie-dev.github.io/jmax/reference/parity.html#interactive-performance) on four workloads. [Replay the regression check](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/performance) against the [raw timings and answers](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/performance-0.1.33).

[Migrate a radio study](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/migration) from selected MATLAB, Octave, Julia, R and Wolfram inputs. The Rust companion reports unsupported syntax before execution. [View the two-platform results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/migrate-0.1.0). This migration check covers syntax. Reference results for the numerical studies are separate.

[Restore a signed radio study](examples/conformance/development/history/). In [Notebook](https://charlot-lang.dev/notebook/), choose **History** to invite an editor, review a conflicting calculation or recover an earlier revision with its original engine.

[Trace a radio power budget in Studio](https://charlot-lang.dev/studio/?example=debug). Choose **Debug** and set `watts > 1.0` on line 4. [Inspect the 39 J draw, step through the callers and fix a failed assertion](examples/conformance/development/debugger/).

[Check a power budget in JMax Notebook](https://charlot-lang.dev/notebook/?example=proof). The nominal 5.25 J reserve can fall to −1.942 J within the stated input limits. [Replay the Lean proofs and edit tests](examples/conformance/development/certified/).

[Run seeded notebooks in parallel](examples/conformance/development/parallel/). Build the Rust companion to checkpoint, cancel and resume a batch, including transfer to a second machine.

[Use Studio offline](https://charlot-lang.dev/studio/). Open **Workspace settings** in Explorer or press Alt + Shift + 0. Choose **Save offline** while connected, then wait for **Ready offline**. [Keyboard guide and recovery test](examples/conformance/development/studio-access/).

[Ask about measurements in Studio](https://charlot-lang.dev/studio/). Choose **Study assistant** in Explorer to turn a question and a CSV into editable code, notebook cells and a replayable receipt. [Examples and limitations](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/assistant).

[Format JMax code](https://openie-dev.github.io/jmax/reference/cli.html#format-a-source-file) in Studio or with `jmax fmt`. [Replay the 56 modules](https://github.com/openIE-dev/jmax/tree/v0.1.33/examples/conformance/development/format).

> **Recheck results that depended on `assert`.** The Linux x86-64 build of JMax 0.1.31 and an earlier Studio kernel returned a result after a failed function assertion. Validate the input independently and rerun affected calculations with JMax 0.1.32 or later, or in Studio. Test your installation with [the reproduction](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/assertions). An unhandled assertion must stop the run. [Trace an error and recover](https://github.com/openIE-dev/jmax/tree/v0.1.32/examples/conformance/development/exceptions).

> **Recheck equations with canceled denominators from 0.1.29.** The ordinary solver could report all values for `solve(x/x-1,x)`. Version 0.1.30 rejects unsafe polynomial solves. Use `reduce_real(x/x-1,x,eq)` to keep zero excluded. [Reproduce the issue](examples/conformance/development/domains/).

> **Recompute results that used indexed writes inside functions.** JMax 0.1.18 could ignore an assignment such as `x[0] = 9` and return the old value. Version 0.1.19 rejects this operation. Upgrade to 0.1.32 and rerun the original script. [Reproduce the issue and verify the fix](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/indexed-writes).

[Compare terrain, power, coverage and backhaul in Studio](https://charlot-lang.dev/studio/?example=site). [Reproduce the Asheville study](https://openie-dev.github.io/jmax/reference/site.html).

[Explore a 3D thermal field](https://charlot-lang.dev/studio/?example=thermal). [Inspect temperature and velocity, clip a slice and replay a camera](https://openie-dev.github.io/jmax/reference/fields.html).

[Find the peak in one million samples](https://charlot-lang.dev/studio/?example=transient). [Inspect individual values and export the visible range](https://openie-dev.github.io/jmax/reference/publication.html).

[Explore Smith power bounds in Studio](https://charlot-lang.dev/studio/?example=smith-power). [Recover a sweep from the exported coordinates](https://openie-dev.github.io/jmax/reference/smith.html).

Find when an exponential pulse has a finite integral. Inspect each tail and replay the derivation from a JSON file. [Explore the study](https://openie-dev.github.io/jmax/reference/integrals.html).

Solve real inequalities, preserve excluded points and inspect parameter values where a two-equation system changes rank. [Explore real algebra](https://openie-dev.github.io/jmax/reference/domains.html).

Keep fractions exact, request up to 200 significant digits and check polynomial roots, series, transforms and limits. [Explore the precision study](https://openie-dev.github.io/jmax/reference/precision.html).

Train a binary neural classifier with reverse-mode differentiation, calibrate its probabilities and compare held-out predictions on CPU and GPU. [Try the packet delivery study](examples/neural_031/).

Forecast seasonal changes across gaps in a time series. Export predicted values, standard errors and an SVG with prediction intervals. [Forecast receiver power](examples/seasonal_031/).

Model time to failure, site effects and transmission reliability. Export the estimates and uncertainty diagnostics as an offline HTML report. [Run the receiver study](examples/models_031/).

Compare paired measurements, estimate power and reproduce bootstrap intervals with `jmax infer`. [Try the receiver study](examples/inference_031/).

Filter typed CSV files with `jmax query` while keeping leading zeroes, missing values and units. [Try a streaming query](examples/streaming_031/).

Use `jmax dataset` to inspect named arrays and convert between MAT, HDF5, NetCDF and R files. [Run a receiver example](examples/datasets_031/).

Move a typed table between CSV, JSON, Arrow IPC and Parquet with `jmax transcode`. Keep units, nested records and missing measurements together. [Try the four-file round trip](examples/exchange_031/).

[Analyze station telemetry in Studio](https://charlot-lang.dev/studio/?example=telemetry). Compare eight simulated readings across a leap day, including missing values and repeated dates. [Reproduce the comparison with R](examples/stations/).

[Repair flagged readings in Studio](https://charlot-lang.dev/studio/?example=repair) with snapshots, shared views and indexed writes. [Compare loop behavior with Julia and Octave](https://openie-dev.github.io/jmax/reference/arrays.html#choose-what-a-loop-sees).

[Calibrate a receiver array](examples/arrays/) in JMax 0.1.31. Inspect one station at a time in [Studio](https://charlot-lang.dev/studio/?example=bands) and compare the results with Julia.

[Solve a sparse network](examples/matrix/) in Studio or JMax 0.1.17. Inspect pivots, compare preconditioners and verify convergence against an independent reference.

[Compare fresh and repeated runs](examples/profiling/) in Notebook or Studio. See which graph operations cost time and memory, then export results with the source of any energy figures.

[Profile a dual-number calculation](examples/composition/) with two signed JMax packages. Compare the chosen methods, allocations and cold and warm execution with Julia.

[Use JMax in C, Rust or Python](examples/interop/) with the [native SDK](https://github.com/openIE-dev/jmax/releases/tag/sdk-v0.1.0). Exchange arrays and nullable tables, fit a model and predict from reordered columns.

[Restore a JMax project offline](examples/packages/) with the [jmax-pkg companion](https://github.com/openIE-dev/jmax/releases/tag/pkg-v0.2.0). Resolve signed source packages, pin the runtime and roll back a withdrawn release.

[Train and reuse a solar model](examples/learning/) in [Studio](https://charlot-lang.dev/studio/). Compare regression, classification and clustering on held-out observations and reopen the model with reordered feature columns.

[Run a solar station as a diagram or script](examples/project/) with named settings and checkpoints. [Generate a standalone Rust controller](examples/controller/) from a sampled voltage loop and compare its x86-64 and ARM64 traces.

[Inspect a switching charger or a two-clock controller](examples/hybrid/) in [Studio](https://charlot-lang.dev/studio/). Download the model, scope traces and event list to check the result independently.

[Check an integral, root, special function or interpolation boundary](https://openie-dev.github.io/jmax/reference/parity.html#numerical-boundaries).

[Fit a linear, binary or count model](https://openie-dev.github.io/jmax/reference/parity.html#regression-models) from a JSON file using `jmax lm` or `jmax glm`.

[Replay a terminal event or check a constrained optimum](https://openie-dev.github.io/jmax/reference/parity.html#solver-replay) with the new native JSON reports. Recheck older constrained results and runs that combined a stiff method with events.

Use `jmax linalg` for Hermitian eigenpairs, pivoted QR and least squares. [Try a complex example](https://openie-dev.github.io/jmax/reference/parity.html#complex-matrices-and-least-squares). Recheck older `rrqr` results at extreme scales.

> **Recompute rank, singular values and pseudoinverses from 0.1.9 and earlier.** Proportional rows could have the wrong rank. Small wide inputs could produce an all-zero pseudoinverse. Upgrade to 0.1.32 and rerun the original inputs. [Review the numerical checks](https://openie-dev.github.io/jmax/reference/parity.html).

> **Recompute studies that used loops in 0.1.8.** A four-term range sum could return 1 instead of 10. Upgrade to 0.1.32 and rerun the original inputs. [See the reproductions](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development#loop-regressions-in-018).

[Interactive dashboard](https://openie-dev.github.io/jmax/reference/dashboard.html) · [Completion blueprint](docs/src/reference/blueprint.md) · [Percentage tracker](docs/src/reference/completion.md)

**A math-native programming language for science, data, and visualization.**

[![Release](https://github.com/openIE-dev/jmax/actions/workflows/release.yml/badge.svg)](https://github.com/openIE-dev/jmax/actions/workflows/release.yml)
[![Quality](https://github.com/openIE-dev/jmax/actions/workflows/quality.yml/badge.svg)](https://github.com/openIE-dev/jmax/actions/workflows/quality.yml)
[![Docs](https://github.com/openIE-dev/jmax/actions/workflows/docs.yml/badge.svg)](https://openie-dev.github.io/jmax)


JMax combines Rust numerical kernels, symbolic mathematics, plotting and engineering notebooks. See [scientific computing coverage](docs/src/reference/parity.md) for measured results and outstanding comparisons.

Use [Studio](https://charlot-lang.dev/studio/) to explore designs in the browser. Export a notebook to run the same cells with the native CLI. The [Playground](https://charlot-lang.dev/playground/) runs single expressions.

Try the [four-file calibration project](examples/conformance/development/project-editor/) in Studio. Follow a call through two libraries, rename the function, change the calibration and restore the original project from Backups. The [walkthrough](https://openie-dev.github.io/jmax/reference/parity.html#multi-file-projects-in-studio) includes the expected results.

## Status

> Release binaries + examples + documentation. JMax is a free and open research project, released under MIT OR Apache-2.0 (see [COPYRIGHT](./COPYRIGHT)).

## What you get

| Binary | Purpose |
|---|---|
| `jmax` | The JMax CLI: REPL, file runner, formatter, MCP server |

## Install

Download [JMax 0.1.33](https://github.com/openIE-dev/jmax/releases/tag/v0.1.33) for macOS (Apple silicon or Intel), Linux (x86-64 or ARM64) or Windows (x86-64). The [installation guide](https://openie-dev.github.io/jmax/install.html) covers checksum verification and setup.

```sh
brew install openie-dev/jmax/jmax
jmax --version
```

Use `jmax notebook study.jmnb --json` for one result per cell. Run `jmax energy --max-n 16` to inspect the difference between estimated and measured energy.

## Hello, JMax

```jmax
# Solve a linear system, look at the spectrum, return the determinant.
let A = [[2.0, 1.0], [1.0, 3.0]]
let b = [5.0, 10.0]
let x = A \ b            # -> [1, 3]
let spectrum = eig(A)    # -> [3.618, 1.382]
det(A)                   # -> 5
```

```bash
jmax run examples/hello/hello.jm     # -> 5.0
```

REPL:

```bash
jmax
```

See [`examples/`](./examples/) for linear algebra, signal processing, plotting, science notebooks, and the JMax → flowG projection.

## What makes JMax different

- **2,500+ functions across 82 modules**, all in one binary, linear algebra, FFT, optimization, statistics, ML primitives, file IO, plotting, nothing else to install. The [reference](https://openie-dev.github.io/jmax/reference/builtins.html) documents the 113 most-used as top-level built-ins.
- **`.jm` files run anywhere**, same code on CPU, GPU, WGPU via flowG dispatch.
- **Energy receipts**, every workload optionally records picojoule-per-operation via the substrate-energy layer.
- **MCP server built in**, JMax exposes its computation surface as an MCP server (`jmax mcp`) so any LLM agent can route math through it.
- **Pure Rust**, no Python, no C++ shared libraries, no LAPACK or BLAS to install. JMax compiles to a single binary.

## How it fits

JMax is the **scientific-computing surface** in the openIE-dev family:

- [flowG](https://github.com/openIE-dev/flow-g), the substrate JMax compiles to
- [Lux](https://github.com/openIE-dev/lux-lang), general-purpose sibling
- [Joule](https://github.com/openIE-dev/joule-lang), energy-budgeted compiled sibling
- [JouleDB](https://github.com/openIE-dev/jouledb), the metered database for persistence

## Documentation

The documentation site and the GitHub Pages book mirror each other:

| | Website | GitHub Pages |
|---|---|---|
| Home / language | [charlot-lang.dev](https://charlot-lang.dev) | [openie-dev.github.io/jmax](https://openie-dev.github.io/jmax) |
| Docs & function reference | [docs.charlot-lang.dev](https://docs.charlot-lang.dev) | [/reference/builtins](https://openie-dev.github.io/jmax/reference/builtins.html) |
| `jmax` CLI reference | [api.charlot-lang.dev](https://api.charlot-lang.dev) | [/reference/cli](https://openie-dev.github.io/jmax/reference/cli.html) |
| Browser playground | [play.charlot-lang.dev](https://play.charlot-lang.dev) |, |

- Examples → [`examples/`](./examples/)
- Source mirror → [`openIE-dev/jmax-core`](https://github.com/openIE-dev/jmax-core)

## Releases

[GitHub Releases](https://github.com/openIE-dev/jmax/releases), tagged versions with prebuilt binaries for every supported platform, plus SHA-256 checksums.

## Community

- [Discussions](https://github.com/openIE-dev/jmax/discussions), Q&A, function requests
- [Issues](https://github.com/openIE-dev/jmax/issues), bug reports
- Security: see [SECURITY.md](./SECURITY.md)

## License

Copyright (c) 2026 Open Interface Engineering, Inc. Licensed under either of Apache License, Version 2.0 ([LICENSE-APACHE](./LICENSE-APACHE)) or the MIT license ([LICENSE-MIT](./LICENSE-MIT)), at your option, for the binaries, the documentation and the examples. Earlier releases and earlier versions of this README described the binaries as Business Source License 1.1; that no longer applies.

