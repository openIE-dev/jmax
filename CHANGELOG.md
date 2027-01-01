# Changelog

All notable changes to this release surface are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [Semantic Versioning](https://semver.org/).

## Reference studies and shared Linux sessions · 2027-01-01 UTC

- Verified the RF Toolbox and multirate Simulink comparisons. [Results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc15) include all 124 numerical cases and the four remaining archived workflows.
- Published an optional signed Linux session launcher. It keeps the inherited CPU set by default. Seven sustained latency comparisons remain above budget.

## Preview tools and documentation · 2027-01-01 UTC

[Linux startup and notebook recovery](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/replay-rc15) · The optional preview launcher now samples CPU load in about 30 ms. Nine additional archived examples passed, bringing workflow coverage to 430 of 438. Overall acceptance remains 106 of 120.

## 0.1.34-rc.15 · 2026-12-31 UTC

- Set a Linux address-space limit per isolated process and cap descriptors and core dumps on Linux and Apple silicon. See the [installation guide](docs/src/install.md) for the Lean exception.
- Enforce one combined output budget for both pipes in a captured batch. Verify ten address-limit cases per host and recovery after refusal.
- [Review the signed comparisons](conformance/evidence/release-rc15/README.md) for the 96 numerical cases, Linux timing misses and 18 more archived workflow blocks. The [tracker](docs/src/reference/completion.md) remains at 106 of 120. Stable is 0.1.33.

## 0.1.34-rc.14 · 2026-12-31 UTC

- Evaluate long native range sums in groups of up to 16 while retaining accumulation order. The two Linux hosts produced identical executables.
- Use the signed installer’s opt-in isolated launcher to verify the active binary before a job. The [installation guide](docs/src/install.md) distinguishes the direct CLI, protected runner and optional Linux CPU selection.
- [Review qualification results](conformance/evidence/release-rc14/README.md) for the fixed-CPU passes, timing misses during compilation and the one-second placement cost. Stable remains 0.1.33. The Apple silicon preview has an ad hoc signature without notarization.
- [Review remaining work](https://openie-dev.github.io/jmax/reference/completion.html#remaining-work) for all open criteria. The 60 additional documentation checks leave 35 archived blocks to review.

## 0.1.34-rc.13 · 2026-12-31 UTC

- Reserve work before fixed sparse solver loops and account for matrix rows and stored entries. Screen sensitive input split across lines.
- [Inspect the sparse solver and execution checks](conformance/evidence/release-rc13/README.md) and [separate browser results](conformance/evidence/browser-rc13/README.md).

## 0.1.34-rc.12 · 2026-12-30 UTC

- Restore a raw Mac CPU reading on the tested M3 Ultra with AppleCLPC. Keep process, CPU and whole-device readings distinct. [See the measurement and reproduction notes](conformance/evidence/release-rc12/README.md).

## 0.1.34-rc.11 · 2026-12-30 UTC

- Read typed notebook results directly and integrate whole-system input power on supported Macs. [Compare notebook startup and measurement scopes](conformance/evidence/release-rc11/README.md).

## 0.1.34-rc.10 · 2026-12-30 UTC

- Share work accounting across Rust threads and reserve a bounded share for synchronous MCP children. [Review the native limits and platform results](conformance/evidence/release-rc10/README.md).

## 0.1.34-rc.9 · 2026-12-30

- Lower the native work, call-depth or output budget for individual isolated jobs. Fused range sums reserve their work before entering the numeric loop.
- Stream the text REPL in a private workspace. Screen escaped JSON fields in staged files, batch input and live requests.
- See the [qualification report](conformance/evidence/release-rc9/README.md) for the Mac CPU energy counter failure and other coverage limits.

## 0.1.34-rc.8 · 2026-12-30

- Start compute workers only for large sparse matrix operations. Common evaluation, notebook and session commands skip construction of the full help tree and use the same validation as other commands.
- Keep an offline JSON session or MCP connection open with `--isolate --stream`. Each connection has a private working directory and explicit file grants.
- Check dimensions and work estimates before starting selected simulations. Bound piped REPL input and recover at the next record.
- [Replay evidence](conformance/evidence/release-rc8/) includes 95 historical checks, Metal studies on two Macs and measured startup times.

## 0.1.34-rc.7 · 2026-12-30

- Added native offline jobs on Apple silicon and Linux x86-64. Select files by name, grant proof tools separately and collect results from standard output.
- Bound the Rust heap, CPU time, file growth and open descriptors. Limited the Rayon pool to four workers after a many-core simulation hit its CPU budget.
- Added direct and isolated checks for 99 commands and the REPL. [Read the coverage and limits](conformance/evidence/release-rc7/).

## 0.1.34-rc.6 · 2026-12-30

- Added solver work estimates, bounded REPL history, additional credential filters and Unix resource limits on MCP child processes.
- Added an optional Linux offline launcher with read-only file selection and a separate network namespace.
- Checked 99 command signatures and 92 tool schemas against 0.1.33. The only command flag changes are the MCP grants introduced in earlier previews. See the [CPU qualification record](conformance/evidence/release-rc6/).
- The signed project, study and recovery kits remain pinned to their original versions.

## 0.1.34-rc.5 · 2026-12-29

- Added [offline installation and recovery](https://github.com/openIE-dev/jmax/releases/tag/recovery-0.1.34-rc.5) for both CPU preview targets. The kit checks the active binary and carries 0.1.33 for rollback. [View the versioned acceptance matrix](conformance/evidence/delivery-rc5/README.md).

- Published [portable solar and typed dispatch projects](https://openie-dev.github.io/jmax/reference/projects.html) for both versions and an optional offline Linux runner. Fixed the plotting example so both versions render nine samples.

- Added a separate [offline study kit](https://openie-dev.github.io/jmax/qualification.html) with signed checksums for Linux x86-64 and Apple silicon. The kit combines the existing CPU preview with the Rust migration tool, one-port bandwidth analysis, stricter trace validation and a 241-point Octave controller reference.

- Reject malformed matrices, nonfinite values, overflowing sparse coordinates and multiply linked Unix MCP inputs. Check the input limits before running large studies.
- Resolved Cargo manifest warnings, moved the direct image dependency behind GPU rendering and gave the Rust reference examples distinct names.
- Replayed 187 CPU guide commands per platform, 124 fresh comparisons with Julia, R and Octave, and an Apple Metal study. [Signed release evidence](conformance/evidence/notebook-rc5/).

## 0.1.34-rc.4 · 2026-12-29

- Corrected wide matrix condition numbers and reduced memory use for compact spectral computations. Added size limits to native spectral file input and stricter Unix MCP file checks.
- Replaced chrono and paste in the notebook and legacy CLI dependency graphs. Rust callers using Column::Date now receive time::Date. The JMax Arrow profile omits unused calendar and timezone APIs.
- Replayed 141 selected guide commands and 124 saved numerical controls. [Signed evidence and platform coverage](conformance/evidence/notebook-rc4/).

## 0.1.34-rc.3 · 2026-12-29

- Bound session records, multiline source, notebook, Touchstone and export reads. Reject invalid UTF-8 and discard oversized blocks through the next terminator.
- Added offline preview installation and rollback for Linux x86-64 and Apple silicon. Repeated builds matched and 99 command declarations and 92 MCP schemas matched rc.2. Studio continues to use the rc.2 kernel.
- Applied Apache-2.0 OR MIT under Open Interface Engineering, Inc. to the 41 first-party packages. [Release evidence and platform coverage](conformance/evidence/notebook-rc3/).

## 0.1.34-rc.2 · 2026-12-29

- Added automatic offline recovery and repair in Studio, a [bounded Linux runner](examples/conformance/offline-linux/) and [release verification records](conformance/evidence/recovery-rc2/) for U04 and X04.

- Updated the shared Rust notebook dependencies and preserved the browser API.
- Published a [radio runtime proof and editable notebook](examples/conformance/window-v1/), a [one-port comparison](examples/conformance/rf-window-v1/) and two [moderated study kits](examples/conformance/sessions-v1/).
- Added [signed replay evidence and the preview acceptance matrix](conformance/evidence/notebook-rc2/). The stable installers are unchanged.

## 0.1.33, 2026-12-15

- Set explicit permissions on Linux packages. [Review package reconstruction, rollback and command compatibility](examples/conformance/0.1.33/).
- Add [module formatting](examples/conformance/development/format/) to Studio and the CLI, including a source map, a check mode and one-step undo in the editor.
- Support semicolon-separated matrix rows and correct source positions after multiline strings.

## 0.1.32, 2026-12-15

- Fix silently skipped assertions inside functions. Recheck affected results from 0.1.31 with the [reproduction](examples/conformance/development/assertions/).
- Add numeric closures, [lexically scoped handlers and call traces](examples/conformance/development/exceptions/). Recover failed writes to local scalars and arrays.

## 0.1.31, 2026-12-15

- Add [conditional integration](examples/integrals/) and `replay-integral` to the native CLI. Unsupported definite integrals now fail instead of echoing the input successfully.

## 0.1.30, 2026-12-15

- Reject polynomial solves that could hide invalid roots by canceling variable denominators or negative powers. Recheck affected results from 0.1.29.
- Add [real algebra](examples/domains/) with exact inequality boundaries, domain-aware simplification and rank-dependent solutions of two linear equations.

## 0.1.29, 2026-12-15

- Add [precision mode](examples/precision/) to `jmax eval`. Use `--digits 80` for exact fractions and interval-checked real values. Ordinary integer division still truncates.
- Report complex root disks with multiplicities, Taylor coefficients, Laplace convergence conditions and exact finite limits.

## 0.1.28, 2026-12-15

- [Train and calibrate a binary classifier](examples/neural/) from three explicit data splits. Reports include the loss history, gradients, probabilities and reliability bins.
- Use `--backend gpu` on macOS or x86-64 Linux to run forward and reverse passes on hardware. CPU is the default.

## 0.1.27, 2026-12-15

- [Forecast seasonal changes](examples/seasonal/) at explicit timestamps, including missing observations and irregular gaps.
- Export mean forecasts and prediction intervals as JSON and SVG. Existing output paths are protected in seasonal mode.

## 0.1.26, 2026-12-15

- [Model receiver reliability and power](examples/models/) with Kaplan–Meier curves, random-intercept models and beta-binomial forecasts.
- Export `jmax infer` results with `--html` for offline review. Check group effects, uncertainty bounds and predictive mass.

## 0.1.25, 2026-12-15

- [Compare measurements](examples/inference/) using exact and asymptotic tests, effect sizes, power, multiplicity adjustments and seeded bootstrap intervals.
- Validate a batch before reporting results and keep local file access outside MCP.

## 0.1.24, 2026-12-15

- [Filter and project typed CSV data](examples/streaming/) in a single pass. Rename fields, preserve units and use SQL null semantics.
- Reject malformed rows, invalid projections and existing output paths. Keep file queries outside MCP.

## 0.1.23, 2026-12-15

- [Inspect and convert scientific arrays](examples/datasets/) across MAT, HDF5, NetCDF, RDS and RData. Export a selected array as a JMax script.
- Check axis order and singleton dimensions independently on nine input layouts. Reject duplicate names, shape mismatches and existing destinations.

## 0.1.22, 2026-12-15

- [Transcode typed tables](examples/exchange/) between JSON, CSV with a schema file, Arrow IPC and Parquet. Preserve missing values, nested fields, units and source metadata.
- Reject incompatible input and protect existing output files. Local file conversion stays outside the MCP tool list.
- Initialize the Studio RF matrix readout even while its plot is hidden.

## 0.1.21, 2026-12-15

- Parse calendar dates, compute day offsets and declare ordered categorical levels. Use typed keys for joins, sorting and filtering.
- Compute grouped trailing statistics and pivot tables with stable ties, missing measurements and unused levels.
- [Explore station telemetry](https://charlot-lang.dev/studio/?example=telemetry) and export typed JSON or CSV. [Compare five tables with R 4.5.2](examples/stations/).

## 0.1.20, 2026-12-15

- Write through an index, a slice or a vector of destinations. Overlapping writes read a snapshot and repeated destinations use the last supplied value.
- Bind shared views explicitly with `view`. Ordinary assignments and slices preserve independent values. Vector loops read snapshots by default and support `live` for updates during iteration.
- [Repair readings in Studio](https://charlot-lang.dev/studio/?example=repair) and [replay the Julia and GNU Octave comparisons](examples/arrays/). Recompute affected 0.1.18 functions.

## 0.1.19, 2026-12-15

- Functions now report unsupported assignment targets. In 0.1.18 an indexed write could appear to succeed and leave the old value in place. Recompute affected results with an explicit replacement value.
- Added [script and notebook checks](examples/conformance/development/indexed-writes/) for all five native builds. Studio also checks recovery after an error. Indexed mutation remains open under B05.

## 0.1.18, 2026-12-15

- Added first-axis broadcasting, shape-preserving reductions, permutation, masks, negative indices, slices and rank-zero arrays through rank 16 in scripts and Studio.
- Added a receiver example, slice controls, full coordinate CSV export and complete JSON records.
- Corrected roundoff on integral linspace grids. Rerun equality masks and indexing studies generated with earlier versions.
- Added Julia reference values and cross-platform replay checks in [examples/arrays](examples/arrays/).

## 0.1.17, 2026-12-15

[Inspect sparse systems and dense factors](examples/matrix/) in Studio and scripts. The solver reports the recomputed residual and stopping reason. The browser now supports QR and Cholesky, including the `chol` alias, and checks the 2-norm condition number.

## Notebook and Studio profiling, 2026-12-15

[Compare isolated runs](examples/profiling/), inspect exclusive graph costs, and export results with optional power estimates or user-supplied readings. The native runtime is unchanged.

## jmax-pkg 0.2.0, 2026-12-15

Use namespaced structs and overloads in signed packages. Export verified source and [measure compilation and interpretation](examples/composition/) with the new source and profile commands. Each project must supply a single zero-argument main. The separate runtime remains 0.1.16.

## JMax native SDK 0.1.0, 2026-12-15

The [SDK](examples/interop/) includes C, Rust and Python interfaces to JMax tensors, nullable tables and portable learning models. Its tensor library preserves zero-length axes when broadcasting with a singleton. The standalone runtime remains at 0.1.16.

## jmax-pkg 0.1.0, 2026-12-15

A [separate package companion](examples/packages/) for JMax 0.1.16 supports local signed source catalogs, version constraints, locked offline restores, explicit trust policies and rollback. Downloads cover Linux and macOS on ARM64 and x86-64, plus Windows x86-64.

## Studio machine learning, 2026-12-15

Train ridge regression, binary logistic classification and k-means with seeded cross-validation. Save a fitted model and score a named CSV batch in a new session. [Three studies](examples/learning/) include independent scikit-learn comparisons. The native learning command requires a source build. Released installers remain at 0.1.16.

## Model projects and controller examples, 2026-12-15

Studio now supports [nested model projects](examples/project/), parameter sets, saved versions and editable model scripts. A separate [generator](examples/controller/) exports the supported two-clock feedback controller as a Rust library. The examples include native x86-64 and ARM64 traces with a simulated plant. Native installer versions are unchanged.

## Studio web update, 2026-12-15

The [block editor](https://charlot-lang.dev/studio/) now supports independent sample clocks, hysteretic relays and linear algebraic feedback. Inspect and export switch times between plotted samples. [Two editable models](examples/hybrid/) include reference traces and an analytic checker. The independent Simulink comparison remains open. Native installers remain at 0.1.16.

## [0.1.16](https://github.com/openIE-dev/jmax/releases/tag/v0.1.16), 2026-12-15

JMax 0.1.16 fixes `convolve` on literal and generated vectors in the native runtime and browser. Try `convolve([1,2,3],[2,-1])`. The complete result is `[2,3,4,-3]`. Each pair of input elements costs one step from the shared two-million-step budget. Reusing the same saved result incurs no additional convolution charge. The output is capped at one million samples.

The [editable filter notebook](https://github.com/openIE-dev/jmax/tree/v0.1.16/examples/signal-processing) compares FIR and IIR filters, phase, group delay, spectral density and 64 to 96 Hz resampling with SciPy. Empty inputs, nonfinite samples, invalid shapes and overflows produce errors. Existing scripts that use the explicit sum still work.

[Installation and checksum instructions](https://openie-dev.github.io/jmax/install.html) · [Verification tracker](https://openie-dev.github.io/jmax/reference/dashboard.html)

The Mac package has a Developer ID signature and no notarization ticket. The Intel slice was cross-compiled. Windows files are unsigned. Linux requires glibc 2.39 or newer.

## [0.1.15](https://github.com/openIE-dev/jmax/releases/tag/v0.1.15), 2026-12-15

JMax 0.1.15 fixes repeated work when a saved user function result feeds multiple expressions. A stored sum over 700,000 terms can now be used three times without spending the iteration budget three times. Independent calls still count separately, and each comprehension item recomputes its own result.

The release includes [energy](https://github.com/openIE-dev/jmax/tree/v0.1.15/examples/energy), [solar](https://github.com/openIE-dev/jmax/tree/v0.1.15/examples/solar) and [communications](https://github.com/openIE-dev/jmax/tree/v0.1.15/examples/links) studies with executable comparison scripts. Their assumptions are modeled. No physical qualification is claimed.

[Installation and checksum instructions](https://openie-dev.github.io/jmax/install.html) · [Verification tracker](https://openie-dev.github.io/jmax/reference/dashboard.html)

The Mac package has a Developer ID signature and no notarization ticket. The Intel slice was cross-compiled. Windows files are unsigned. Linux requires glibc 2.39 or newer.

## [0.1.14](https://github.com/openIE-dev/jmax/releases/tag/v0.1.14), 2026-12-15

Check what happens at an endpoint, a discontinuity or a pole before trusting a numerical result.

- Split a definite integral at known jumps with `jmax quad --breaks`. Gauss–Kronrod now reports failure when it cannot meet the requested tolerance. The CLI no longer silently switches rules.
- Use `jmax root --bracket` to require a sign-changing interval and a small residual. Newton iteration remains available with a starting guess.
- Evaluate special functions directly with `jmax scalar`. Gamma, log-gamma and digamma use the distance to the nearest integer near negative poles.
- Interpolation identifies clamped queries. Add `--outside error` to reject them. Malformed sample rows now fail visibly.
- Use `min(values)` and `max(values)` across a finite vector or rectangular matrix in native scripts, Studio and Notebook.

[Compare grid refinement](https://openie-dev.github.io/jmax/reference/parity.html#mesh-convergence) for conduction, an electromagnetic wave and channel flow. The runtime now reuses captured loop results so referencing a finished computation does not consume the iteration budget again.

The [worked examples](https://openie-dev.github.io/jmax/reference/parity.html#numerical-boundaries) include 69 comparisons and 45 cases that must be rejected. The CLI checks have finite coverage. They cannot detect every singularity or certify continuity. [Track the open work](https://openie-dev.github.io/jmax/reference/dashboard.html).

The macOS binaries and installer are Developer ID signed. Apple notarization remains unconfirmed. The Intel build was cross-compiled and has not run on Intel hardware. Windows downloads are unsigned. Linux requires glibc 2.39 or newer.

## [0.1.13](https://github.com/openIE-dev/jmax/releases/tag/v0.1.13), 2026-12-14

Two native commands fit statistical models from named JSON columns.

- `jmax lm study.json` fits ordinary least squares with named factors, two-way interactions, explicit reference levels, missing row reports and intervals for means and individual observations.
- `jmax glm study.json` fits binary logistic or Poisson regression with an optional offset. Check the convergence flag and warnings. Exit 2 means the fit is diagnostic only.

[Run the examples](https://openie-dev.github.io/jmax/reference/parity.html#regression-models) · [Acceptance dashboard](https://openie-dev.github.io/jmax/reference/dashboard.html) · [Reproduce the R comparisons](https://github.com/openIE-dev/jmax/tree/v0.1.13/examples/conformance)

These commands implement a limited formula grammar. They do not run R source or load R packages.

The macOS binaries and installer are Developer ID signed. Apple notarization remains unconfirmed. The Intel build was cross-compiled. Windows downloads are unsigned. Linux requires glibc 2.39 or newer. Verify SHA256SUMS before installation.

## [0.1.12](https://github.com/openIE-dev/jmax/releases/tag/v0.1.12), 2026-12-14

This release fixes two ways a solver could give a misleading answer.

- A terminal event now stops integration on the step where the crossing is detected. Samples inside the final partial step remain available. The native CLI supports `--events`, `--terminal`, `--sample`, tolerances and JSON output for RK45 and Rosenbrock. Recheck results from earlier runs that combined a stiff method with events. The old command could silently select RK45.
- Constrained optimization now requires feasibility, approximate stationarity and complementary slackness. Review older results where feasibility alone was taken as convergence. With `--json`, exit 2 reports a diagnostic candidate that missed the convergence criteria.

```sh
jmax ode "-1000*y" 1 --method rosenbrock --events "y-0.5" --terminal --sample 0,0.0002 --json
jmax minimize "(x-3)^2+(y-4)^2" 0 0 --constraints "x^2+y^2<=1" --json
```

[Examples and limits](https://openie-dev.github.io/jmax/reference/parity.html#solver-replay) · [Acceptance dashboard](https://openie-dev.github.io/jmax/reference/dashboard.html) · [Reproduce the comparisons](https://github.com/openIE-dev/jmax/tree/v0.1.12/examples/conformance)

The macOS binaries and installer are Developer ID signed. Apple notarization remains unconfirmed. The Intel build was cross-compiled. Windows downloads are unsigned. Linux requires glibc 2.39 or newer. Verify SHA256SUMS before installation.

## [0.1.11](https://github.com/openIE-dev/jmax/releases/tag/v0.1.11), 2026-12-14

JMax now reads real and complex matrices from JSON. Save the following as `fit.json` and run `jmax linalg fit.json`.

```json
{"op":"lstsq","a":[[1,[0,1]]],"b":[[2]]}
```

The equation has many solutions. The minimum-norm solution is 1 and −i. The output includes the numerical rank, singular values, cutoff and one residual norm per right-hand side. Use `eigh` for Hermitian eigenpairs or `qr` for column-pivoted QR. These operations are available through the native CLI and Rust API.

- Recheck older `rrqr` results for very small and very large inputs. Squaring entries could lose the pivot order and report the wrong rank. Invalid files and tolerance values now return a failure status.
- A stalled Lean process could leave `reason --lean` waiting indefinitely. The CLI now returns an unverified result on timeout. Exit 2 also indicates a missing verifier. An explicit counterexample returns exit 1.

[Examples and checks](https://openie-dev.github.io/jmax/reference/parity.html) · [Acceptance dashboard](https://openie-dev.github.io/jmax/reference/dashboard.html) · [Reproduce the comparisons](https://github.com/openIE-dev/jmax/tree/v0.1.11/examples/conformance)

The macOS binaries and installer are Developer ID signed. Apple notarization remains unconfirmed. The Intel build was cross-compiled. Windows downloads are unsigned. Linux requires glibc 2.39 or newer. Verify SHA256SUMS before installation.

## [0.1.10](https://github.com/openIE-dev/jmax/releases/tag/v0.1.10), 2026-12-14

**Recompute studies that used rank, singular values or a pseudoinverse on earlier releases.** In 0.1.9 the evaluator could give rank 2 for two proportional rows and return an all-zero pseudoinverse for a small, wide matrix. A script could also return the wrong singular values for small inputs.

- Use `pinv(A)` in scripts, sessions and notebooks. Singular values from `svd(A)` are now in descending order with length equal to the smaller dimension. Wide inputs no longer expose extra padded values through the language.
- Rank and pseudoinverse use a cutoff of `max(rows, columns) × machine epsilon × largest singular value`. Near this cutoff two algorithms can disagree. Check sensitivity before relying on the result.
- The `svd`, `rank` and `pinv` file commands now reject malformed and nonfinite inputs. Check the exit status before importing results. The two commands that print real values use scientific notation.

## [0.1.9](https://github.com/openIE-dev/jmax/releases/tag/v0.1.9), 2026-12-14

**Recompute any 0.1.8 study that used loops inside functions.** A four-term range sum could return 1 instead of 10. 0.1.9 corrects the four [published failures](https://github.com/openIE-dev/jmax/tree/v0.1.9/examples/conformance/development/loops) and supports loops at the top level.

- Debian package revision 0.1.9-1 preserves the original 0.1.9 programs and includes the complete notices in `/usr/share/doc/jmax/copyright` on minimal Ubuntu images. Verify each revised package with its own `.deb.sha256` file.
- Iterate over ranges, vectors and matrix rows. Carry local calculations and multiple updated variables through successive steps. Loop bodies currently support local bindings and assignments.
- Use `sum(i for i in 1..=1000000)` for a streaming sum. The result is 500000500000. The interpreter permits two million steps per evaluation and one million collected results per comprehension.
- Declare named structures, select positional methods by argument type and diagnose missing or ambiguous calls. The compiler uses static dispatch.

## [0.1.8](https://github.com/openIE-dev/jmax/releases/tag/v0.1.8), 2026-12-14

JMax 0.1.8 adds checked vector and matrix selection in Rust, Studio, the Playground and the command line.

- Take a window with `x[1:4]`, reverse a signal with `x[::-1]` or select a matrix column with `A[:,1]`.
- Keep a two-dimensional result with `A[:,1:2]`. A single index removes an axis.
- Invalid indices and zero steps now report errors. **Rerun older studies that may have used out-of-bounds indices.** Earlier scripts could substitute zero and the interactive numeric evaluator could silently select the wrong sample.

## [0.1.7](https://github.com/openIE-dev/jmax/releases/tag/v0.1.7), 2026-12-14

- Reject singular inverses and preserve matrix shape across small and large scales. Recompute results from 0.1.6 if a matrix inverse returned scalar zero.
- Return a nonzero process status on evaluation errors.
- Distinguish real polynomial roots in scripts from matrix solves and symbolic CLI output.
- Use compensated sums and means and support vector and matrix products with `prod`.
- Publish [scientific computing checks](docs/src/reference/parity.md) and their limits.

## [0.1.6], 2026-12-14

### Added
- Replay notebooks with `jmax notebook`, run persistent sessions, import Touchstone files and generate symbolic reasoning packets.
- Evaluate generated frequency bands and resolve narrow transmission-line resonances.
- Request hardware energy readings on supported solvers with `--measure-energy`. Short windows, missing readings and software estimates stay labelled as estimates.

### Changed
- License: MIT OR Apache-2.0 for the binaries, documentation and examples, replacing Business Source License 1.1.

## [0.1.0], 2026-07-05

First public release of the JMax binary, a single self-contained tool spanning symbolic math, numerics, simulation, statistics, and visualization (83 subcommands), pure Rust, no BLAS/LAPACK/SciPy.

### Added
- **Numerical linear algebra**: dense LU/QR/Cholesky/SVD; symmetric, general (`eigvals`), sparse Lanczos + shift-invert (`eigs`), and generalized (`geneig`) eigenproblems; general eigenvectors; rank-revealing pivoted QR (`rrqr`); sparse direct solvers (`lusolve`); matrix functions `expm`/`sqrtm`/`logm`; `nmf`, `lowrank`.
- **Tensors**: N-dimensional arrays with broadcasting, `einsum`, and Tucker/HOSVD + CP/PARAFAC decompositions.
- **Roots & optimization**: `fsolve`, nonlinear least squares (`lsq`), constrained and global (`--global`, Differential Evolution) minimization, LP/QP.
- **ODEs, BVPs, SDEs**: adaptive RK45 + stiff solvers; boundary value problems by shooting, Hermite–Simpson collocation, adaptive mesh + continuation, and Chebyshev spectral collocation; stochastic ODEs.
- **Quadrature & interpolation**: 1-D/2-D/3-D adaptive Gauss–Kronrod (`quad`/`quad2`/`quad3`); splines/PCHIP/RBF; Chebyshev spectral methods (`cheb`).
- **Statistics & data**: regression, ANOVA/t-test/Wilcoxon/Levene/Friedman, KDE, bootstrap; time-series forecasting (AR/ARIMA/Holt–Winters); Kalman filter + RTS smoother; dataframes.
- **Signal processing**: FFT, spectrogram, biquad filters, discrete wavelet transform.
- **Simulation**: 2-D/3-D FEM (heat, elasticity, modal, transient), incompressible Stokes/Navier–Stokes, topology optimization, adjoint inverse design, Lattice-Boltzmann CFD.
- **Symbolic**: CAS (`eval`), symbolic ODEs (`dsolve`), polynomial systems via Gröbner bases (`solve-system`), identity verification (`verify`).
- **Visualization**: publication-quality SVG charts, PCA/random projection, interactive SPLOM, animation; WebGPU/interactive bundles.
- Multi-platform prebuilt binaries (macOS arm64/x86_64, Linux x86_64/aarch64 musl, Windows x86_64) with SHA-256 checksums.
- Documentation site at openie-dev.github.io/jmax; runnable examples; browser playground at play.charlot-lang.dev.

[Unreleased]: https://github.com/openIE-dev/jmax/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/openIE-dev/jmax/releases/tag/v0.1.0
