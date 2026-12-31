# Introduction

[Choose an installation](./install.md) · [Run the offline study kit](./qualification.md) · [Check verified capabilities](./reference/completion.md) · [Review remaining work](./reference/completion.md#remaining-work)

[Format JMax code](https://openie-dev.github.io/jmax/reference/cli.html#format-a-source-file) in Studio or with `jmax fmt`. [Replay the 56 modules](https://github.com/openIE-dev/jmax/tree/v0.1.33/examples/conformance/development/format).

> **Recheck results that depended on `assert`.** The Linux x86-64 build of JMax 0.1.31 and an earlier Studio kernel returned a result after a failed function assertion. Validate the input independently and rerun affected calculations with JMax 0.1.32 or later, or in Studio. Test your installation with [the reproduction](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/assertions). An unhandled assertion must stop the run. [Trace an error and recover](https://github.com/openIE-dev/jmax/tree/v0.1.32/examples/conformance/development/exceptions).

[Plan a marker network](./reference/site.md). See why the site with the most usable radio paths can serve fewer markers.

[Inspect temperature and velocity in 3D](./reference/fields.md). Compare a volume, a section and a surface at the same sample.

[Find one sharp transient in a million samples](./reference/publication.md). Jump to an exact row and export a figure for print.

[Follow a port across frequency and power](./reference/smith.md). Inspect the reflection disk, rotate the sphere and recover the exported coordinates.

Find when an exponential pulse has a finite integral. Inspect each tail and replay the derivation from a JSON file. [Try conditional integration](./reference/cli.md#conditional-integration).

Solve real inequalities, preserve excluded points and inspect parameter values where a two-equation system changes rank. [Try real algebra](./reference/cli.md#real-algebra).

Keep fractions exact, request up to 200 significant digits and check polynomial roots, series, transforms and limits. [Try precision mode](./reference/cli.md#precision-mode).

Train a binary neural classifier with reverse-mode differentiation, calibrate its probabilities and compare held-out predictions on CPU and GPU. [Try the packet delivery study](./reference/cli.md#neural-classification).

Forecast seasonal changes across gaps in a time series. Export predicted values, standard errors and an SVG with prediction intervals. [Forecast receiver power](./reference/cli.md#seasonal-forecasts).

Model time to failure, site effects and transmission reliability. Export the estimates and uncertainty diagnostics as an offline HTML report. [Create a model report](./reference/cli.md#receiver-reliability-and-power).

Compare paired measurements, estimate power and reproduce bootstrap intervals with `jmax infer`. [Analyze a receiver redesign](./reference/cli.md#statistical-inference).

Filter typed CSV files with `jmax query` while keeping leading zeroes, missing values and units. [Query a power trace](./reference/cli.md#streaming-sql-queries).

Use `jmax dataset` to inspect named arrays and convert between MAT, HDF5, NetCDF and R files. [Try the receiver example](./reference/cli.md#scientific-datasets).

Move a typed table between CSV, JSON, Arrow IPC and Parquet with `jmax transcode`. Keep units, nested records and missing measurements together. [Try it with the CLI](./reference/cli.md#typed-table-conversion).

[Analyze station telemetry in Studio](https://charlot-lang.dev/studio/?example=telemetry). Compare eight simulated readings across a leap day, including missing values and repeated dates. [Read the walkthrough](./reference/parity.md#station-telemetry).

> **Recompute results that used indexed writes inside functions.** JMax 0.1.18 could ignore an assignment such as `x[0] = 9` and return the old value. Version 0.1.19 rejects this operation. Upgrade to 0.1.32 and rerun the original script. [Reproduce the issue and verify the fix](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/indexed-writes).

[Interactive dashboard](./reference/dashboard.html) · [Completion blueprint](./reference/blueprint.md) · [Percentage tracker](./reference/completion.md)

JMax is a mathematical programming language for scientific computing. Use [Studio](https://charlot-lang.dev/studio/) to compare engineering designs or [install the native CLI](./install.md) to run files and replay notebooks. Explore [multidimensional arrays](./reference/arrays.md). The handbook also covers [formula-based regression with R comparisons](./reference/parity.md#regression-models). Try [typed methods, loops and streaming sums](./reference/iteration.md). See [scientific computing coverage](./reference/parity.md).

## What you'll find here

- **[Install](./install.md)**, get the `jmax` binary on your machine
- **[Hello, JMax](./hello.md)**, first program in 30 seconds
- **[Tutorial](./tutorial/index.md)**, a 30-minute hands-on guided tour
- **[Reference](./reference/index.md)**, every feature, every flag, every API
- **[Cookbook](./cookbook/index.md)**, task-oriented recipes
- **[Design](./design/why.md)**, why JMax exists and how it fits with the rest of openIE-dev

## The openIE-dev ecosystem

JMax is one of five public openIE-dev projects. All five share a common substrate (flowG) and energy-metering layer (substrate-energy):

- **[flow-g](https://openie-dev.github.io/flow-g)**, the IR + runtime substrate
- **[lux-lang](https://openie-dev.github.io/lux-lang)**, reactive language compiling to flowG
- **[jmax](https://openie-dev.github.io/jmax)**, math-native language
- **[joule-lang](https://openie-dev.github.io/joule-lang)**, energy-budgeted compiled language
- **[jouledb](https://openie-dev.github.io/jouledb)**, energy-metered database

## License

JMax binaries, documentation and examples are licensed under MIT OR Apache-2.0 (see [COPYRIGHT](https://github.com/openIE-dev/jmax/blob/main/COPYRIGHT)).
