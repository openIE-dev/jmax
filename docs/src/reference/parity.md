# Scientific computing coverage

[Explore recovery time in Notebook](https://charlot-lang.dev/notebook/?example=recovery). The browser kernel and Apple silicon 0.1.34-rc.1 matched 124 selected results against R, Julia and GNU Octave. [See the inputs, reference versions and remaining limits](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/survival-v1).

> **Recheck 0.1.33 results that used `clamp`.** The notebook and browser kernel ignored the upper bound in `clamp(8,1,4)` and returned 1. The corrected builds return 4. [Inspect the compatibility inventory](./inventory.html) for syntax, examples, numerical differences and exclusions across interfaces.

[Compare 115 numerical examples in GNU Octave, R, Julia and JMax](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/science-v1). The latest native research builds and Studio kernel match all 115 inputs. The original release matched 89. The [receiver notebook](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/science-v1/receiver.jmnb) combines calibration, filtering, energy and statistics. [MATLAB and Simulink results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc15) cover the recovery, RF and two-rate feedback studies. A licensed Wolfram comparison remains open.

[Migrate a radio study](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/migration) from selected MATLAB, Octave, Julia, R and Wolfram inputs. The Rust companion reports unsupported syntax before execution. [View the two-platform results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/migrate-0.1.0). This migration check covers syntax. Reference results for the numerical studies are separate.

[Format JMax code](https://openie-dev.github.io/jmax/reference/cli.html#format-a-source-file) in Studio or with `jmax fmt`. [Replay the 56 modules](https://github.com/openIE-dev/jmax/tree/v0.1.33/examples/conformance/development/format).

> **Recheck results that depended on `assert`.** The Linux x86-64 build of JMax 0.1.31 and an earlier Studio kernel returned a result after a failed function assertion. Validate the input independently and rerun affected calculations with JMax 0.1.32 or later, or in Studio. Test your installation with [the reproduction](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/assertions). An unhandled assertion must stop the run. [Trace an error and recover](https://github.com/openIE-dev/jmax/tree/v0.1.32/examples/conformance/development/exceptions).

> **Recompute rank, singular values and pseudoinverses from 0.1.9 and earlier.** Proportional rows could have the wrong rank. Small wide inputs could produce an all-zero pseudoinverse. Upgrade to 0.1.32 and rerun the original inputs. [Review the numerical checks](https://openie-dev.github.io/jmax/reference/parity.html).

> **Recompute studies that used loops in 0.1.8.** A four-term range sum could return 1 instead of 10. Upgrade to 0.1.32 and rerun the original inputs. [See the reproductions](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development#loop-regressions-in-018).

[Completion blueprint](./blueprint.md) · [Percentage tracker](./completion.md)

JMax targets reproducible scientific workflows in Rust. We track evidence for individual tasks. The percentages here count completed checks in a named set. They do not measure the fraction of a competing product implemented.

## Restore a shared study

[Open Notebook](https://charlot-lang.dev/notebook/) and choose **History**. In the [signed example](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/history), the owner and an editor each change the radio load. The reviewer compares both versions against the original, accepts the 4 W load and keeps the 12 s duration and 60 J budget. The result is 12 J. Restoring the initial calculation brings back the 30 J reserve while keeping the editor revocation.

This workflow uses signed files. The owner authorizes specific browser keys to propose changes, reviews changes and signs revisions. Confirm the latest fingerprint separately. Everyone with a file can read its entire history. Save both the history and offline engine. Keep the signing profile intact, since a backup restores the calculation but cannot recover a lost private key.

For the signed marker example, use the [archived replay engine](../downloads/jmax-replay-934e6f4551c4.mjs) in place of the original download address. Save it as `jmax-replay.mjs` and verify its SHA-256 against the runtime in [lock.json](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/development/history/lock.json) before running it. The offline runner needs Node 22 or newer. It checks the fingerprint and signatures, recomputes the selected revision in the pinned Rust WebAssembly environment and checks the result digest. The [test files and recovery commands](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/history) include source export and an independently implemented signature check.

## Inspect a radio power budget

[Open the script](https://charlot-lang.dev/studio/?example=debug) and choose **Debug**. Select line 4, enter `watts > 1.0` under **Breakpoints**, add `watts * seconds` under **Watches**, then choose **Continue**. The first call uses 24 J and the second uses 39 J. Select the caller in **Call stack** to find the 36 J budget. Step out and over to see the 3 J shortfall.

Studio records one deterministic script in a separate worker. It compares the result or error with a fresh run before showing the trace. **Back** and **Restart** move through recorded steps. **Edit line** selects the statement in the editor for a fresh run. The 15-second worker limit, 2,048-step trace limit and compact previews make this suitable for small reproductions. [Trigger an assertion and replay the browser test](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/debugger).

## Verify a notebook calculation

Open the [power budget](https://charlot-lang.dev/notebook/?example=proof) and select **Run fresh**. Expand **reserve** in **Proofs and bounds**. The radio and auxiliary load use 32.25 J at their nominal settings, leaving 5.25 J. At the allowed high load and longest duration they use 37.942 J. The budget may be as low as 36 J, so the design can fall short by 1.942 J.

To reproduce the shortfall, use 5.2 V, 0.22 A, 0.1 W auxiliary load, 30.5 seconds and a budget of 36 J. Change the numbers on the `let` lines. Keep the input annotations. Run fresh again. The proof panel flags changed inputs and affected descendants, including the reserve fraction. A new calculation does not renew the certificate. The unrelated temperature margin retains the same dependencies.

The [Rust proof companion](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/certified) takes a saved JMax notebook and creates a separate proof directory. It handles annotated scalar inputs, named intermediate quantities, addition, subtraction, multiplication and division away from zero. The checker verifies the numeric replay against exact nominal values, generates conditional rational bounds and dimension checks, then invokes Lean. Use the original notebook and trusted toolchain binaries to verify the [reference bundle](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/certify-0.1.0).

With JMax 0.1.33 and Lean 4.36.0, set `JMAX` and `LEAN` to their executable paths. Run these commands from the companion folder.

```sh
cargo build --release --locked
checker="$(printenv CARGO_TARGET_DIR || echo target)/release/jmax-certify"
"$checker" issue "$JMAX" "$LEAN" power.jmnb power-proof
"$checker" verify "$JMAX" "$LEAN" power.jmnb power-proof
```

Keep the exact source bytes. Even editing the prose invalidates the file binding. When sharing a study, include the notebook, Lean source, axiom list and certificate. The browser compares saved source with the selected receipt. A local receipt requires independent replay. The arithmetic guarantees are conditional on the assumed input domains and dimension labels. A formal proof of the physical model or binary64 rounding would need additional evidence.

## Questions about measurements

Open **Study assistant** in the [Studio](https://charlot-lang.dev/studio/) Explorer. Use the Energy example to compute the energy from interval means, then open the script for editing. You can also ask about signal margin, pooled delivery rate, energy per delivery and descriptive statistics. A fresh worker evaluates both script and notebook. A saved receipt contains your data and records the source, cells, units, assumptions and execution identity. Treat interpretations as hypotheses. Replay can check consistency. It cannot authenticate the measurements.

The planner recognizes a limited set of English expressions. On the [first held-out evaluation](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/assistant) it solved 28 of 48 valid tasks (58.3%) and declined 20. Unsupported wording, RMS, sample standard deviation, regression and loss fraction accounted for the declines. It rejected all eight invalid controls. The score applies only to these generated tasks. The underlying numerical language supports operations beyond the planner’s vocabulary.

## Multi-file projects in Studio

Download [the calibration project](https://raw.githubusercontent.com/openIE-dev/jmax/main/examples/conformance/development/project-editor/calibration.jmx) and open it in [Studio](https://charlot-lang.dev/studio/). The main script combines two identical stages, each multiplying its input by two. With a 5 W synthetic input the result is 20 W.

Choose **Symbols** to see the function signature and its comment. Select a path to jump to a declaration. Rename `gain` to `amplify` and change the factor in `增益.jm` to three. Run the main script again and expect 45 W. **Files → Backups → Restore before rename** restores the earlier source. Run again to recover the original 20 W result. The separate script keeps its own `gain` function throughout.

Use `include("folder/file.jm")` for declarations in another Studio file. Only project-relative paths are supported. Export a `.jmx` copy before clearing browser storage. See [the replay guide](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/project-editor) for backup limits, diagnostic tests and the differences from the native CLI.

## Gateway planning in Studio

[Compare three gateway alternatives](./site.md) using terrain profiles, a radio budget, outage windows, capacity, energy, access and costs. The [replay](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/site) includes an independent calculation and a GIS reader. All service figures are modeled. Field checks remain pending.

## Three-dimensional fields in Studio

[Try the field study](./fields.md) or [replay the checks](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/fields). The kernel now preserves quantities through reshape, axis permutation, slicing and matrix conversion. The Studio measurement covers rectilinear grids with ascending axes. It does not establish accuracy for a physical simulation or support for unstructured meshes.

## Million-sample line charts in Studio

[Inspect the original samples](./publication.md) and compare the visible data with [the exported files](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/studio-a9926c074714). The M05 checks cover keyboard and pointer navigation, a linked table, and SVG, PNG and PDF output in Chromium at two widths. The study uses synthetic data.

## Smith projections in Studio

[Inspect the study](./smith.md) and [independent rational controls](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/smith). The same marker links ten projections, a Smith plane, a rotatable sphere and signed power bounds. Tests exercise synthetic data. Physical VNA calibration and a complete RF Toolbox comparison are separate acceptance criteria.

## Conditional integration

[Browse the cases](./integrals.html) · [CLI examples](./cli.md#conditional-integration)

JMax 0.1.31 runs 30 two-sided pulse cases and eight additional checks on five native builds. The study compares exact values against SymPy and checks each convergent tail with mpmath. It also rejects 12 unsupported inputs and nine altered records. H05 remains open pending a direct comparison with a licensed Wolfram kernel.

## Real domains and conditional solutions

[Explore the solutions](./domains.html) · [Run the examples](./cli.md#real-algebra)

The independent SymPy 1.14.0 reference was recorded before implementation. Thirteen rational examples check full interval sets, including excluded points. Twelve function examples check domains and signed simplification under real, positive and negative assumptions. Five systems check all parameter regions and substitute rational samples in both original equations. The native replay also rejects 16 invalid or unsafe requests and then solves a regular linear equation. Rational sampling supplements exact interval comparisons. It cannot prove equivalence for arbitrary inputs.

## Precision comparisons

[Explore the recorded calculations](./precision.html) · [Reproduce on a native installation](./cli.md#precision-mode) · [Download the verifier](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/precision_031)

The study includes three rational calculations, six real constants or functions, five complex polynomial systems in one variable, four Taylor series, four Laplace transforms and five limits. The independent generator uses SymPy 1.14.0 for exact results and 90-digit values. It also checks the six real cases with mpmath 1.3.0 at 200 decimal places.

Each native replay runs the same 27 cases at 40 and 80 significant digits. The verifier checks reduced fractions, all series coefficients, transform domains and three integrated samples per transform. Nonzero decimal values must have relative error at most 10⁻³⁸ and 10⁻⁷⁸ respectively. Zero components use the same absolute limits.

For polynomial roots, JMax separates repeated factors with exact polynomial GCDs before simultaneous iteration. A linear term dominating the remaining terms on a circle proves that the corresponding square-free factor has one root inside. The verifier reconstructs each shifted polynomial with exact binomial sums, checks disk separation and counts, pairs every root to the reference and checks the scaled residual in the original polynomial. These checks cover the published inputs. They do not establish full general-purpose algebra equivalence.

## Neural calibration comparisons

[Run the network](./cli.md#neural-classification) or [inspect the independent controls](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/neural_031).

Both studies use synthetic packet delivery data. Each takes 32 updates on 128 training examples, selects among seven temperatures on 48 validation examples and scores 64 held-out examples. The independent reference uses Python 3.12, NumPy 2.2.4 and Autograd 1.8.0.

| Seed | First loss | Last loss | Temperature | Held-out log loss | Held-out ECE |
|---|---:|---:|---:|---:|---:|
| 719 | 0.715913 | 0.445320 | 1.25 | 0.565152 | 0.084747 |
| 20261215 | 0.707180 | 0.474486 | 1.00 | 0.489015 | 0.133291 |

The second model keeps its original probabilities. A lower training loss alone cannot establish calibration in the field. These synthetic examples provide no field reliability or throughput guarantee.

The replay checks every initial and final gradient, weight, training loss, temperature score, probability, reliability bin and summary metric. CPU absolute tolerance is 10⁻⁹ against Autograd and 10⁻⁸ against central differences. GPU tolerance is 10⁻⁵ against the reference and CPU. Counts, selected temperatures and accuracy must match exactly. The replay flips validation and test labels separately to detect leakage.

## Seasonal forecast comparisons

[Run the power example](./cli.md#seasonal-forecasts) or [repeat the comparison](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/seasonal_031). The verifier compares 103 values against R 4.5.2 and nlme 3.1-168 with absolute and relative tolerances of 1e−9. It checks the plotted positions of every reading, predicted mean and interval endpoint.

The simulated dataset has a daily cycle, irregular readings, missing measurements and two logging outages. Each fit sees only its training window and six future timestamps. R computes forecasts using a dense covariance matrix. JMax processes consecutive observed values with a continuous-time correlation model and solves the resulting regression using QR rotations.

| Training rows | Usable | Harmonics | Half-life | Interval | Mean absolute error | Covered |
|---|---:|---:|---:|---:|---:|---:|
| 50 | 44 | 1 | 2 hours | 90% | 1.187 mW | 5/6 |
| 67 | 59 | 2 | 2 hours | 95% | 0.207 mW | 6/6 |
| 84 | 73 | 2 | 4 hours | 99% | 0.264 mW | 6/6 |

The first window missed one observation. Each window uses a different holdout. The results establish agreement with the reference on this study. The small sample cannot establish long-run calibration or which settings will work best on another receiver.

## Receiver model comparisons

[Run the model report](./cli.md#receiver-reliability-and-power) or [inspect the R references](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/models_031). The study compares 172 numbers in 19 control groups. Time-to-event and beta-binomial checks use 1e−10 absolute and relative tolerances. The mixed model uses 2e−6 for the independent variance optimizers. The comparison covers one right-censored curve with ties, one unbalanced Gaussian random-intercept model, and three conjugate prior settings. A separate offline browser check reads all 198 displayed cells at two widths and compares them with the JSON results.

These checks do not cover covariate-dependent hazards, multilevel random slopes or general posterior sampling.

## Statistical inference

[Run the receiver study](./cli.md#statistical-inference) and [inspect the R controls](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/inference_031). The verifier compares 20 named groups against R 4.5.2 with absolute and relative tolerances of 1e−10. Each native replay also checks the digest of 98,304 resampling indices. The Linux x86-64 comparison regenerates the inputs in Python and checks all 8,192 replicate means against R. The two 95% bootstrap intervals differ at the lower bound, 0 versus −0.0833 mW. Record the seed with the result.

The comparison covers the stated methods and sample sizes. Broader R package compatibility, arbitrary formulas, extreme-tail accuracy and equivalence of random streams across languages remain separate questions. See the R documentation for [power](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/power.t.test.html), [multiplicity](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html) and [exact binomial tests](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/binom.test.html).

## Streaming queries

[Filter a power trace](./cli.md#streaming-sql-queries) or [repeat the SQLite comparison](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/streaming_031). The Linux x86-64 study runs five projections and predicates on 8,192 and 524,288 rows. For each query the operating system caps the JMax address space at 128 MiB. The large CSV occupies 565,160,097 bytes. SQLite reads a separate local database and supplies expected counts and SHA-256 digests over ordered rows. Generating input, reading the database and comparing outputs happen outside the measured child process.

| Predicate | Rows selected from 524,288 | Peak RSS on 8,192 rows | Peak RSS on 524,288 rows |
|---|---:|---:|---:|
| Power threshold and station exclusion | 79,867 | 14,020 KiB | 16,172 KiB |
| Missing power or station 003 | 40,088 | 14,012 KiB | 16,192 KiB |
| Disjoint sequence ranges with negative power | 219,184 | 14,012 KiB | 16,192 KiB |
| Station 001 with a reading | 22,010 | 14,020 KiB | 16,200 KiB |
| No matches | 0 | 14,024 KiB | 16,200 KiB |

The highest reported resident size was 15.82 MiB. Linux reports the high-water mark of the entire child process, which can include the brief interval between fork and execution. The address-space restriction applied to every JMax invocation in the study.

This measurement covers one forward scan on the stated platform. The [release ledger](./completion.md#track-e) links the individual peak resident sizes and checksums. The other native targets run a smaller functional suite.

## Scientific datasets

[Convert a receiver sweep](./cli.md#scientific-datasets) or [repeat the independent checks](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/datasets_031). Nine files from SciPy, h5py, NetCDF4, rdata, R and Octave each pass through five output formats. The reference checks all 2,880 coordinates across the 45 results, including singleton dimensions and asymmetric four-dimensional arrays. It reads the output through independent libraries. Octave and R also read a set exported from an Octave HDF5 input. No licensed MATLAB execution or comparison of application-specific metadata is implied.

## Typed file exchange

The [CLI example](./cli.md#typed-table-conversion) follows a measurement through four file types. The [independent verifier](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/exchange_031) generates every input with Python and PyArrow 19.0.1 and reads the resulting JMax files. It checks all 16 ordered pairs on six station records, a second schema with lists of channel records, an empty table and a 2,064-row batch test. Comparisons cover schema metadata, exact numeric values, Unicode code points, nested nulls and row order.

## Station telemetry

[Analyze station telemetry in Studio](https://charlot-lang.dev/studio/?example=telemetry). Compare eight simulated readings across a leap day, including missing values and repeated dates. Use **Inspect variable** to follow each step. The column `mw` holds milliwatts. Station identifiers such as `001` stay text.

| Variable | What to check |
|---|---|
| `joined` | The left join keeps all eight samples. Station 003 has no label. |
| `elapsed` | February 29 is one day after February 28. March 1 is two days after it. |
| `windows` | Station 001 visits samples 3, 4, 1 and 6 in that order. The trailing means are 4, 4, 8 and 9 mW. The missing reading occupies a position in the window. |
| `marked` | The calendar flags both February 29 readings. Only mid-band rows get code 8. These joins use typed date and ordered factor keys. |
| `summary` | Station 001 averages 22/3 mW in the mid band. Its only low reading is missing. The unused high band remains visible for every station. |

To rebuild the last step interactively, inspect **joined**, choose **Pivot table**, and check the generated expression before selecting **Apply**.

```text
pivot(joined, "station", "band", "mw", "mean")
```

Download JSON to retain the types, declared levels and missing values. CSV carries the displayed columns as data and leaves missing fields empty. Importing CSV requires you to specify the date and category types again. The comparison covers calendar days, fixed row windows and ordered categories. Time zones, elapsed-time windows and preservation of type metadata across file formats remain outside this test.

[Replay the R 4.5.2 reference and native study](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/stations). The verifier checks missing positions, ordering, labels and levels exactly. It uses absolute and relative tolerances of 1e-12 for numeric results.

## Multidimensional data

Run the [receiver array](./arrays.md) on 0.1.31. The reference checks the 53 returned arrays from 47 scripts against Julia 1.11.9, including axis alignment, shape, rank and every numeric element. JMax also rejects 19 invalid requests. The [repair study](./arrays.md#repair-readings-without-losing-the-original) covers indexed mutation, copies and views.

Rerun affected 0.1.18 studies using 0.1.31. Use a normal loop for a snapshot or `live(a)` to read the latest values. The [assignment examples](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/indexed-writes) include independent runs in Julia and GNU Octave. When the next sample changed during iteration, Julia read the new value and Octave read the original value.

## Dense and sparse algebra

[The 0.1.17 matrix study](./matrix.md) compares a grounded network with Julia, reconstructs factors and checks a deliberately stopped solve. The study covers bounded real matrices. A separate [numerical replay](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.17/matrix.log) checked 60 inverses and 60 solves. Older results below retain their original versions.

## Filter design and resampling

Open the [sensor notebook and reference script](https://github.com/openIE-dev/jmax/tree/main/examples/signal-processing) to compare the phase and group delay of two low-pass designs. A second experiment measures the power density of a two-tone signal and converts 64 Hz samples to 96 Hz.

On JMax 0.1.16, the largest absolute difference across 1,443 entries was below 8.63 × 10⁻¹¹. It occurred in FIR group delay, measured in samples. The [recorded vectors](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/filters.log) use SciPy 1.18.1 as the independent reference. Direct MATLAB toolbox comparisons remain open. The resampling cell uses the repaired built-in convolution and keeps the complete filter tail. See the [vector rules](./builtins.md#signal-processing) for limits and diagnostics.

## Recover a digital frame

In the [BPSK receiver study](https://github.com/openIE-dev/jmax/tree/main/examples/modem), inspect how the pilot peak moves with delay. Each simulated frame carries 96 data bits. A threefold repetition code expands them to 288 symbols. Keep the link budget visible while changing the noise or phase.

At 3 dB, seed 101 produced six wrong symbol decisions and the majority vote recovered the original bits. At −1 dB, seed 770 left two errors after decoding. These are single frames under different seeded conditions. The [independent replay](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/modem.log) compares NumPy and JMax using the same draws. The comparison covers acquisition at integer symbol offsets, complex equalization, bit errors and RMS error vector magnitude. It assumes constant phase over each frame.

## Linked distributions in Studio

Open [Studio](https://charlot-lang.dev/studio/), choose **Import CSV**, and load the [sample power readings](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/power.csv). Under **Data**, click **Explore**. Choose `time` for Horizontal, `power` for Measure, `margin` for Margin ± and four bins.

The points and the histogram share row numbers. The green line is the empirical cumulative distribution of the measure. Pick a bar, a point or a row number. Amber marks the selected observations and their cumulative distribution. The median changes with the selection. Arrow keys move between points or nonempty bins. Escape clears the selection. **Save rows** writes the selected records in source order, including their original row numbers. **SVG** saves both views.

For this example 11 rows have both coordinates. The four bin counts are 3, 4, 1 and 3. The full median is 11. The first bin selects rows 10, 11 and 12. The band uses the supplied absolute margins, in the measure's units. JMax makes no assumption about their confidence level. A missing, negative or overflowing margin breaks the band while leaving the point visible. A row without both coordinates is excluded. A gap in the measure at a known horizontal coordinate also breaks the band.

## Jupyter notebook exchange

Use **Open** in [Notebook](https://charlot-lang.dev/notebook/) to load [the energy example](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/energy.ipynb). Review the cells and select **Run fresh**. Six watts over seven seconds gives 42 joules. **Export .ipynb** saves JMax code and Markdown in [Jupyter notebook format](https://nbformat.readthedocs.io/en/latest/format_description.html) 4.5. The exported code cells start with empty outputs and null execution counts.

- JMax accepts notebook versions 4.0 through 4.5 and joins source fragments as supplied. A Markdown-only notebook can omit the kernel. For code, the notebook has to name the JMax kernel and the declared languages must agree. A Jupyter installation needs a compatible kernel to run that code. This export does not install one.
- The importer reads source only. It discards saved outputs, execution counts, cell IDs and metadata when it creates the local notebook. It refuses raw cells, attachments, foreign kernels and unsupported magic commands before replacing your work. Use **Switch back** to restore the previous sources.
- The example is validated with `nbformat` 5.10.4 after separate desktop and mobile downloads from the candidate and public sites. Validation checks the file format. Execution and result checks use JMax's browser kernel.

## Reopen a notebook report

Open the [solar example](https://charlot-lang.dev/notebook/?example=solar), select **Run fresh**, then use **Report**. JMax refuses to publish a report with missing or failed code results. Each format contains the editable sources. **Open** restores those sources without executing them. **Run fresh** recomputes the outputs.

| Format | Contents |
|---|---|
| Source (.jm) | Code with comments for notes, results and figure references |
| Markdown | Code and results in fenced blocks, figures included as embedded SVG images |
| Offline HTML | Static text and inline images with no runtime or network requirement |
| PDF | Paginated results, chart images, figure numbers and a notebook attachment |

The example produces a 9.18 Wh daily surplus before storage losses. The station means are 22 W and 12 W. The checks restore and rerun all four files, compare their data and confirm that corrupt source copies are rejected. An independent PDF reader also extracts the image, text and notebook attachment.

Recovery works on JMax exports up to 10 MB. Use the original text exports for recovery. Changes to their visible content invalidate the recovery checksum. PDF recovery checks only the attached notebook. These checks detect changes but do not authenticate a sender. Review imported code before running it. Reports include the notebook source and any inline data. Tables preview up to 50 rows. Use CSV for the full data.

## ThermoEdge marker and spare

[Open the study](https://github.com/openIE-dev/jmax/tree/main/examples/marker) and download `marker.jmnb`. In [Notebook](https://charlot-lang.dev/notebook/), choose **Open** then **Run fresh**. The output includes a six-row inspection sheet for two units, a planning bill of materials with eight assemblies per unit and an eleven-step installation and replacement checklist. The study checks the public reference archive and the default CAD model separately. Its online and offline replays produce identical results. Both browser widths reproduce the native CSV data.

The geometry identifies the released sign-back housing. The power estimate covers one active marker with a cold spare. The default model consumes 6.175 W or 148.2 Wh over 24 hours. **Physical qualification is pending.** All twelve inspection readings are blank and every field step remains pending. The study makes no claim about measured service, swap time, autonomy or field readiness.

## Simulated marker rollout

The [fleet example](https://github.com/openIE-dev/jmax/tree/main/examples/fleet) includes three JMax notebooks and eleven executable [Liquid Mission Lab](https://wiki.thermoedge.ai/liquid/) configurations for simulated markers. Choose **Open mission** in Liquid to evaluate a configuration. Open the corresponding notebook in JMax to recompute its energy margins. Each report is a fresh estimate over the next 12 hours. The readings are synthetic. The study has no connection to physical devices.

| Scenario | Final versions of A, B and C | Evidence |
|---|---|---|
| Reported | 13, 13, 13 | The middle node exactly meets the 24 Wh reserve |
| Paused | 12, 12, 12 | B misses the reserve by 8.1 Wh. B then A recover. C never stages the update |
| Recovery required | 12, 13, 12 | B has energy available but loses its receiver. The rollback cannot confirm B's recovery |

The Rust simulator rejects inconsistent versions, units, ordering and incomplete recovery reports. The notebooks recompute headroom from milliwatts, minutes and remaining milliwatt-hours. They preserve the original event log even after edits. The study verifies the simulation path only. A field rollout requires independent observations and authorization.
## City weather corridor

[Run the eight-site study](https://github.com/openIE-dev/jmax/tree/main/examples/city). Compare storage under a 12-hour outage, solar production with one and three equivalent hours of sun, two receiver locations, packet airtime, crew time and a three-year cost estimate.

Under the illustrative assumptions, a depot spare costs less but service misses eight reporting intervals during a replacement. On-site spares reduce that to two intervals if trained staff are already present. The direct path misses the fade allowance at two sites. The alternate receiver clears the modeled margin. Low-sun production still falls short. The report keeps the field decision on hold.

The [reference calculation](https://github.com/openIE-dev/jmax/blob/main/examples/city/check.py) compares all 24 numeric results and 16 path margins. The downloadable study keeps its pairwise reduction so it also runs on the previous CLI.

### Worst and best link margins

Run this example in [Studio](https://charlot-lang.dev/studio/) or [Notebook](https://charlot-lang.dev/notebook/). The city study has eight path losses in dB. With a 105 dB budget and a 10 dB reserve, two sites have negative margins.

```text
let loss = [82,84,86,90,91,94,96,99]
let margins = 105.0 - 10.0 - loss
[min(margins),max(margins)]
```

The result is `[-4, 13]` dB. The worst site needs another 4 dB to meet the reserve. With one vector or rectangular matrix, each function returns a single value across all elements. With two scalars, the functions compare the pair. Empty arrays, uneven rows, nonnumeric elements and nonfinite inputs are errors.

The [production replay](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/browser-extrema.log) checks both widths and verifies that a failed calculation disables export until a valid result replaces it. Native support for this reduction starts in 0.1.14.

## Solar power and tracking loss

Open the [solar study](https://github.com/openIE-dev/jmax/tree/main/examples/solar) in [Notebook](https://charlot-lang.dev/notebook/). Compare the three curves at 400 W/m². The modeled peak drops from 89.20 W at 25 °C to 75.98 W at 55 °C. The final cell separates shade, a five-minute maximum-power tracking delay and converter clipping. Raising the 150 W cap changes only the clipping and delivered terms.

The six conditions come from the [pvlib module example](https://pvlib-python.readthedocs.io/en/stable/gallery/iv-modeling/plot_singlediode.html). The [verification record](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/solar.log) compares 606 points and six peaks against pvlib, then checks twelve modeled intervals. Shade acts uniformly on one module. The sequence is synthetic and excludes substring bypass and storage. Field validation remains open.

## Harvesting, storage and reporting duty

Run the [energy study](https://github.com/openIE-dev/jmax/tree/main/examples/energy) to compare modeled thermal, vibration, optical and RF input ranges against startup thresholds. Separate simulations track hourly charge, leakage, usable capacity and brownouts. In the winter outage case, increasing panel rating from 1 to 2 mW with the same 16 mWh store and two reports per hour reduces lost service from 109 to 26 hours over fourteen days.

The [independent comparison](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/energy.log) checks every field of 27 designs. The top weighted score still falls 18 hours short of continuous service in the 72-hour outage. Inputs and costs are modeled. Field and procurement validation remain open.

## Path margins and alert delivery

The [link comparison](https://github.com/openIE-dev/jmax/tree/main/examples/links) studies eight paths. Under the stated loss allowances, the ground, aerial and low-orbit paths retain positive margins in the stress case. The tunnel, underwater and optical paths cross from positive to negative. Medium and geostationary orbits start below zero. Try raising an allowance or reducing an excess loss and replay the notebook.

A separate experiment compares radio, free-space optical, acoustic, JANUS baseline timing and guided fiber over 100 metres. Each carries 16 useful bits. Persistent blockage can defeat all three attempts. The [calculation record](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/links.log) includes active energy, delivery probability, airtime and expected delivered bits. These results use assumed probabilities. They do not demonstrate JANUS conformance or measured availability.

## Packet delivery across CPU and GPU

[Open the packet delivery lab](./accelerators.html) and train the first sample. Switch to CPU, rerun it, then compare the downloaded reports. The model estimates the chance that a message arrives given signal margin, energy reserve and network load. These two synthetic datasets illustrate how to check a design before collecting field observations.

The same Rust trainer uses native CPU, Metal, CUDA or browser WebGPU. A browser without a usable adapter can run WebAssembly on the CPU. Automatic mode reports a fallback. Explicit hardware requests fail when unavailable. A failed computation after device selection returns an error.

Each seed checks 300 values against an independent reference and 21 gradients against finite differences. The numerical limits are absolute. CPU and WebAssembly allow 1e-9 for the reference and 1e-8 for finite differences. GPU paths allow 1e-5 for both. Temperature selection and accuracy must agree exactly. The acceptance check also runs 65,536 training rows and rejects oversized input, parameters, row count, batch output and compute work.

[Replay the study](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/accelerators) or [inspect the four records](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/accelerators-0.1.0). Native commands require the experimental builds. These results establish numerical agreement for this model. They do not establish speed, power savings or performance on a commercial network.

## Interactive performance

**JMax returned the first answer fastest on all four tasks. Julia, R and GNU Octave answered repeated edits faster.** In the variance study, an edit that took 6.568 ms in JMax took 0.076 ms in Octave. This is a substantial difference for a parameter sweep.

The [fixed protocol](https://github.com/openIE-dev/jmax/tree/5affd747f2515c8d05f41d96445575f8dc6ed32f/examples/conformance/performance) uses CPU 8 of one AMD Ryzen AI Max+ 395 on Linux x86-64 with the performance governor. Each task uses eleven fresh processes per engine. Each process answers a first request, three warmup edits and 21 measured edits. The test checks all 5,500 replies against analytic results. The numbers include parsing, evaluation and exchange of a line of text. The JMax expressions sum generators. The reference scripts use vector expressions. These results apply to the listed interactive programs on this host.

Each entry gives **first answer / warm edit**, in milliseconds. The first includes process startup. Warm time is the median of eleven within-process medians.

| Task | JMax 0.1.32 | JMax 0.1.33 | Julia 1.11.9 | R 4.5.2 | Octave 11.1 |
|---|---:|---:|---:|---:|---:|
| Solar yield, 1,440 minutes | 2.471 / 0.510 | 2.728 / 0.531 | 411.441 / 0.153 | 125.940 / 0.043 | 61.577 / 0.056 |
| Tone projection, 4,096 samples | 4.378 / 2.141 | 4.644 / 2.497 | 404.026 / 0.350 | 132.596 / 0.133 | 58.975 / 0.118 |
| Delivery, 8,192 sites | 4.880 / 3.063 | 4.381 / 2.307 | 327.641 / 0.184 | 121.793 / 0.177 | 49.373 / 0.040 |
| Variance, 16,384 samples | 8.122 / 6.220 | 8.875 / 6.568 | 359.366 / 0.249 | 120.723 / 0.116 | 56.225 / 0.076 |

### Release decision

The release test pairs neighboring JMax processes and takes the median of their ratios. Dividing the two column medians above can give a different answer. For delivery the paired warm ratio is 1.052, even though the separate medians favor 0.1.33. Treat that case as variable. A value above one means more time or memory in the candidate.

| Candidate / baseline | First | Warm | Warm p95 | Peak RSS |
|---|---:|---:|---:|---:|
| Maximum allowed | 1.250 | 1.150 | 1.300 | 1.100 |
| Solar yield | 1.071 | 1.043 | 1.051 | 0.984 |
| Tone projection | 1.060 | 1.068 | 1.059 | 0.991 |
| Delivery | 1.051 | 1.052 | 1.062 | 0.992 |
| Variance | 1.045 | 1.066 | 1.062 | 0.999 |

All 16 checks passed. The warm ratios indicate slowdowns of about 4–7% against 0.1.32. The limits measure release stability. They grant no claim of speed parity. Peak RSS is the worker's high-water mark before exit. The [full results](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/performance-0.1.33/report.json) include warm p95 and memory for every engine.

To reproduce the decision, run the following from the [public checkout](https://github.com/openIE-dev/jmax) with Python 3.11 or newer. The last command challenges the check with a doubled delivery latency, a missing Octave run and an incorrect answer. Each changed copy must fail.

```sh
study=examples/conformance/performance
raw=conformance/evidence/performance-0.1.33/raw.json
python3 "$study/test_gate.py"
python3 "$study/gate.py" "$raw"
python3 "$study/challenge.py" "$raw"
```

## Native session performance on two Linux hosts

The [measurement script](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/baseline.py) pins the client and JMax to CPU 8. It uses the same Linux x86-64 release executable on two AMD Ryzen AI Max+ 395 hosts. A cold sample starts a new process and waits for the first validated answer. It does not flush the operating system's file cache. The warm session sends five untimed requests, then five batches of 64 requests each. Each timed request replaces the source with a different triangular sum and checks its exact answer. Startup and warm latency are medians. Throughput includes request construction and JSON exchange. Memory is the largest process high-water mark across the ten JMax processes.

| Host and raw data | CPU governor | Cold (ms) | Warm (ms) | Peak RSS (KiB) | Replies/s | Package energy (J) |
|---|---|---:|---:|---:|---:|---:|
| [A](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/frame-a.json) | performance | 1.537 | 0.627 | 8,596 | 1,585 | 23.74 |
| [B](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/frame-b.json) | powersave | 2.492 | 0.987 | 8,596 | 669 | 35.21 |

Package energy is the sum of five counter deltas over the timed batches. Each delta accounts for counter wrap. The measured totals include concurrent work and the client on these shared machines. They cannot establish JMax-only consumption or a governor effect. For an isolated energy claim, repeat on a dedicated machine with a matched idle control.

Run with Python 3.11 or newer on Linux with a readable package counter, using a CPU in the allowed affinity set. Replace the binary path and host label as needed. Keep the same binary hash and affinity to compare with these runs.

```sh
python3 examples/conformance/baseline.py /path/to/jmax frame-a 8 > frame-a.json
```

## Numerical boundaries

Use the native 0.1.16 CLI for these examples. Each command accepts `--json`. Successful evaluations return `ok: true`. A numerical error returns a diagnostic, exits with code 2 and omits the result. CLI usage errors may print help on standard error.

### Integrate through an endpoint or a jump

```sh
jmax quad '1/sqrt(x)' --from 0 --to 1 --tol 1e-10 --json
jmax quad 'sign(x-0.3)' --breaks 0.3 --json
jmax quad 'abs(x-0.2)+abs(x-0.8)' --breaks 0.2,0.8 --json
```

The first integral is 2. The integrand is unbounded at the left endpoint, which the interior quadrature nodes avoid. The second integral is 0.4 because the negative region has length 0.3 and the positive region has length 0.7. The third integral is 0.68. The default interval is [0, 1]. Reverse the bounds to reverse the sign.

The default Gauss–Kronrod rule divides the absolute tolerance equally among segments. Its error is an estimate. A narrow peak between nodes can escape detection. Supply known interior breaks and check convergence independently. Ordinary integration is unsuitable for the principal value of a pole. Adaptive Simpson samples endpoints. The fixed Gauss–Legendre rule uses `--points` and provides no adaptive error estimate.

### Check a root against the function

```sh
jmax root 'cos(x)-x' --bracket 0 1 --json
jmax root 'x*x-2' 1 --json
jmax root '1/(x-0.31)' --bracket 0 1 --json
```

The first solution is about 0.7390851332. The second uses Newton iteration starting at 1. The third must fail because the sign change crosses a pole. The bracketed solver accepts an exact zero or a small interval with absolute residual at most 10⁻¹². Scale the function before use. A tiny residual alone cannot prove continuity or uniqueness, and a repeated root may have no sign change.

### Detect extrapolation and invalid data

```sh
printf 'x,y\n0,0\n1,1\n2,0\n' > samples.csv
jmax interp samples.csv --method pchip --at 0.5 --json
jmax interp samples.csv --at 2.01 --json
jmax interp samples.csv --at 2.01 --outside error --json
```

The first value is 0.75. The second holds the endpoint value 0 and sets `clamped` to true. The third fails. Samples must have two finite numeric fields per row, separated by commas or whitespace. An initial `x,y` header, blank lines and whole-line `#` comments are optional. Duplicate knots are invalid. Nearest-neighbor ties choose the larger coordinate. The default spline has natural end conditions.

### Evaluate special functions

```sh
jmax scalar 'gamma(x)' --at -0.5 --json
jmax scalar 'erfc(3)' --json
jmax scalar 'lgamma(-3)' --json
```

The first gives approximately −3.5449077018. The second gives approximately 0.0000220905. The last must fail at the pole. `lgamma` is the real logarithm of the absolute value of gamma.

### Reproduce the checks

Run [check-boundaries.py](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/check-boundaries.py) with Python 3.10 or newer and mpmath 1.3.0.

```sh
python3 check-boundaries.py /path/to/jmax
```

The [recorded cases](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/boundary.log) cover eight integrals, 28 interpolation queries, 27 scalar evaluations, six roots and 45 rejected requests. References use analytic values, exact sample geometry and mpmath at 80 decimal digits. The scaled error divides the absolute difference by the larger of 1 and the absolute reference. The limit is 10⁻¹⁰ for the three tolerance-controlled integrals and 5 × 10⁻¹² for the remaining comparisons. These checks cover real scalars and one-dimensional interpolation. Complex branch cuts, arbitrary precision output and certification of every possible singularity remain outside this evidence.

## Mesh convergence

Open [the two grid studies](https://github.com/openIE-dev/jmax/tree/main/examples/mesh) in [Notebook](https://charlot-lang.dev/notebook/). The independent version solves each grid in its own cell. The shared version compares successive errors in a single workspace.

| One-dimensional problem | Endpoint conditions | Error at 4 intervals | Error at 32 intervals | Last observed order |
| --- | --- | ---: | ---: | ---: |
| Steady conduction | Both ends at 20 °C | 0.374974 | 0.005682 | 2.002 |
| Driven electromagnetic wave | Tangential electric field zero at both conducting ends | 0.065415 | 0.000956 | 2.004 |
| Viscous channel flow | No slip at both walls | 0.011389 | 0.000178 | 2.000 |

The grid-weighted L² error fell by about fourfold per halving of the spacing. Compare errors within a row because the three fields have different units. The [independent checker](https://github.com/openIE-dev/jmax/blob/main/examples/mesh/check.py) tests the discrete equations at every interior point, every endpoint and each field against its analytic solution. Each shared result must match the independent calculation. The [x86-64](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/mesh-x64.log) and [ARM64](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/mesh-arm.log) records include both fresh and incremental execution. These examples test discretization and solver behavior. They do not establish three-dimensional accuracy or agreement with instruments.

Earlier engines could charge a loop multiple times when later cells reused its output. Since 0.1.14 each loop result is reused within its evaluation frame. Distinct loops still share the iteration budget.

## Numerical checks

| Acceptance set | Passed | Coverage |
|---|---:|---:|
| R 4.5.2 formula-based least squares | 21 / 21 | 100% |
| R 4.5.2 logistic and Poisson fits | 4 / 4 | 100% |
| Scalar initial value problems and error handling | 28 / 28 | 100% |
| Seeded constrained projections | 8 / 8 | 100% |
| Julia and mpmath complex matrices | 24 / 24 | 100% |
| Julia 1.11.9 singular values, ranks and pseudoinverses | 75 / 75 | 100% |
| Julia 1.11.9 comparison of matrix inverses | 60 / 60 | 100% |
| Julia 1.11.9 comparison of linear solves | 60 / 60 | 100% |
| R 4.5.2 summary statistics | 30 / 30 | 100% |
| GNU Octave 11.1.0 statistics, FFT magnitudes and solves | 39 / 39 | 100% |
| GNU Octave 11.1.0 vector and matrix selections | 19 / 19 | 100% |
| Julia 1.11.9 typed method results | 72 / 72 | 100% |
| Linux bounded-output iteration checks | 3 / 3 | 100% |
| CLI and workspace regression groups | 19 / 19 | 100% |

The [iteration and dispatch checks](./iteration.md) compare four method calls across nine input pairs in two definition orders. Additional tests reject a missing method and an ambiguous call. Three regression groups exercise nominal types and four exercise iteration and failure recovery.

For a separate Linux x86-64 measurement, GNU time reported [these peak resident memory values](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/memory.log) in KiB. This run launched the binary directly from Bash to avoid including a Python parent process in the recorded peak. Each million-term workload had a growth budget below 4 MiB relative to 1,000 terms. Small differences between processes can reflect startup and paging. The filter returns at most ten integers. The result does not bound memory for an unfiltered output vector.

| Workload | 1,000 inputs | 1,000,000 inputs |
|---|---:|---:|
| Generator sum | 8,064 | 7,776 |
| Accumulator loop | 7,932 | 7,632 |
| Filtered comprehension | 7,740 | 7,728 |

The Julia matrix comparison uses a fixed random seed, real matrices of orders 2, 3, 5 and 8, three row rotations per order and five scales from 10⁻¹⁰⁰ to 10¹⁰⁰. It compares the entries against Julia, checks output dimensions and verifies both residuals. The largest error across those checks was 1.776 × 10⁻¹⁵ with a tolerance of 10⁻¹⁰. The sample does not establish accuracy on arbitrary ill-conditioned inputs.

The [reproduction scripts](https://github.com/openIE-dev/jmax/tree/main/examples/conformance) run directly against a JMax executable. R and Octave each supplied 30 reference values for the mean, median, sum, sample standard deviation and sample variance across six datasets. Octave supplied five FFT magnitude spectra and four linear solves. Relative and absolute tolerances were both 10⁻¹⁰. Maximum absolute error divided by the larger of one and the absolute reference value was 6.521 × 10⁻¹⁶ for R and 5.246 × 10⁻¹⁵ for Octave.

The [selection checks](./selection.md) compare seven vector and twelve matrix results exactly. They express each case separately for GNU Octave and JMax, then check the values and nested shapes after converting Octave's row and column vectors to JMax vectors when an axis was dropped. The representation of a zero-row matrix cannot establish its original width.

Four regression groups cover scaled inverse shape, rejection of singular and rectangular inverses, polynomial versus matrix solve dispatch, and numerical reductions. Four more check vector ranges, matrix selection, invalid subscripts and recovery after editing a cached stride. Script, workspace, session and notebook cases exercise the same Rust interpreter. The interactive evaluator also has a separate numerical backend.

## Try the regression cases

Run each expression separately in the [Playground](https://charlot-lang.dev/playground/).

| Expression | Expected result |
|---|---|
| `inv([[1e-15,0.0],[0.0,1e-15]])` | A 2 × 2 diagonal matrix with entries near 10¹⁵ |
| `inv([[1,2],[2,4]])` | An error because the matrix is singular |
| `solve(x^2-4,x)` | Two real roots, −2 and 2 |
| `sum([1e16,1.0,-1e16])` | 1 |
| `mean([1e16,1.0,-1e16])` | ⅓ within floating-point precision |

Scripts return a sorted vector of distinct real roots for supported constant-coefficient linear and quadratic expressions. A negative discriminant yields an empty real vector. An identity has infinitely many solutions and produces a diagnostic. In the terminal, `jmax eval 'solve(x^2-4,x)'` formats symbolic roots as equations. A bound right-hand side in `solve(A,b)` requests a linear system solve.

If you previously used JMax 0.1.6 to invert a matrix, repeat the calculation. A failed inverse could return scalar zero in a script. Check the output shape and residual before reusing old results.

## Remaining comparisons

| Reference | Evidence needed for the next milestone | Status |
|---|---|---|
| GNU Octave | Compare higher-rank indexing, broadcasting and sparse or complex systems | Open |
| R | Extend the receiver model study to random slopes, multiple predictors and competing risks | Open |
| MATLAB | Compare an instrument file through complex transforms, matching and bandwidth reporting | Verified on the synthetic one-port study |
| MathWorks Simulink | Reproduce a feedback model with multiple sample rates and timed events | Verified on the two-rate loop |
| Mathematica | Check domains, conditional roots, exclusions and assumptions | Open |
| Julia | Replay a package project with a user-defined numeric type and benchmark allocations | Open |

Equivalent results, source compatibility, package support and interactive tooling are tracked separately. A successful numerical comparison alone establishes none of the other three.

## Proof replay

JMax 0.1.16 and Lean 4.36.0 verified six polynomial identities over commutative rings. Each of six false identities had a concrete integer counterexample. The [replay script](https://github.com/openIE-dev/jmax/tree/main/examples/conformance#replay-the-lean-corpus) checked that each theorem preserved its input, ran Lean on all twelve statements and checked the counterexamples independently. The [proof records](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/proof.json) name the axioms used. This corpus does not cover division, floating point or general symbolic reasoning.

The [isolated replay](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/offline.log) uses a clean, read-only Linux container with networking disabled. It receives the executable, Lean toolchain and proof script as read-only inputs. The proof bundle must match the original byte for byte. A missing verifier and a deliberately stalled verifier both return unverified with exit 2. A counterexample returns exit 1. The timeout is 30 seconds. Check the result field as well as the exit status before accepting any claim.

## Rust verification

Charon and Aeneas translated the selected Rust kernels from the 0.1.16 engine revision into Lean models. Lean checked 144 distinct theorem reports. These include ten integer arithmetic obligations, four graph bounds obligations and the session admission rule. The latter accepts an exact fit. Changing the comparison to reject an exact fit caused the proof to fail in a separate copy. See the [source digests, tool versions and axiom reports](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/runtime-proofs.log).

The models abstract unused graph payloads and omit serialization and diagnostic attributes. The session theorem assumes the caller supplied the correct charge. These proofs do not establish the correctness of floating-point operations, allocation estimates, translation tools, compiled binaries or the entire runtime. Rebuilding them requires access to the private engine sources.

## Rectangular matrices and numerical rank

For `A = [[1.0,2.0,3.0],[2.0,4.0,6.0]]`, expect rank 1. Its pseudoinverse has rows `[1,2]`, `[2,4]` and `[3,6]`, all divided by 70. Scaling A by 10⁻¹⁰⁰ scales the pseudoinverse by 10¹⁰⁰. Test this by pasting the following into Studio or saving it as a script.

```text
let a = [[1e-100,2e-100,3e-100],[2e-100,4e-100,6e-100]]
pinv(a)
```

For real finite matrices the language returns exactly `min(rows, columns)` singular values in descending order. The Rust decomposition API retains its original padded wide shape for existing callers. The script and WebAssembly paths rotate scaled columns using one-sided Jacobi sweeps. The native matrix evaluator uses a direct factorization from faer. The default cutoff for both is the larger dimension times binary64 machine epsilon times the largest singular value. Values at or below it are excluded from rank and reciprocal calculations. Near the cutoff, compare results under plausible perturbations.

The [Julia suite](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/compare-spectrum.jl) uses 75 inputs with five shapes, five scales from 10⁻¹⁰⁰ to 10¹⁰⁰, and full-rank, deficient and zero cases. The [largest observed error](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/spectrum.log) was 3.716 × 10⁻¹⁴. The suite checks rank, the spectrum, the pseudoinverse and the four Moore–Penrose identities. The acceptance limit is 10⁻¹⁰ for each Frobenius error divided by the norm of the reference, with a floor of the smallest positive normal binary64 value. The [Rust tests](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/native.txt) check QR and Cholesky reconstruction, generalized symmetric-definite eigenpairs and mass orthogonality at 10⁻¹¹. The generalized tests assume symmetric inputs and a positive definite mass matrix. They exclude general nonsymmetric pencils, complex Hermitian problems and singular mass matrices.

## Complex matrices and least squares

Save one JSON request as `fit.json`. Run `jmax linalg fit.json` and read the JSON response on standard output. The native CLI accepts real numbers and complex pairs in the order `[real, imaginary]`. Matrices contain rows. Each column of `b` is one right-hand side.

```json
{"op":"lstsq","a":[[1,[0,1]]],"b":[[2]]}
```

This example asks for the shortest vector satisfying x₁ + i x₂ = 2. Expect x₁ ≈ 1 and x₂ ≈ −i. The result has schema `jmax.linalg.v1`. Each complex entry is a pair, even when real.

| Operation | Example request | How to read the result |
|---|---|---|
| Hermitian eigenpairs | `{"op":"eigh","a":[[2,[1,2]],[[1,-2],4]]}` | Ascending `values` and orthonormal columns in `vectors`. The two triangles must be exact conjugates and the diagonal must be real. |
| Pivoted QR | `{"op":"qr","a":[[1,3,4],[0,0,2]]}` | Reorder the columns of A by the zero-based `permutation` to obtain `q` times `r`. The example returns [2, 1, 0]. |
| Least squares | `{"op":"lstsq","a":[[1],[1]],"b":[[1],[3]],"rcond":1e-12}` | The solution `x` is 2. The single entry of `residual_norms` is √2. Compare `singular_values` with `cutoff` to interpret `rank`. |

The solver retains singular values strictly above `rcond` times the largest singular value. The default is binary64 epsilon times the larger matrix dimension. Vary `rcond` between 0 and 1 to check sensitivity. Excluding a positive singular value changes the problem to a truncated approximation. The implementation scales matrices before factorization. Very different scales within one input can still cause loss of precision. The CLI limits each dimension to 1,024 and each request to 8 MiB. Check the exit status before using output. Studio does not yet read this JSON format.

The [comparison program](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/compare-complex.py) uses Julia LinearAlgebra and 70-digit mpmath. It checks unitary columns, eigenpair residuals, independent column selection, QR reconstruction, minimum-norm solutions and residuals. The corpus includes repeated eigenvalues, tall and wide matrices, dependence, a zero matrix, two right-hand sides and scales from 10⁻¹⁸⁰ to 10¹⁸⁰. The error limit is 10⁻¹⁰ relative to the reference norm, scaled by the input norm for eigenpair and least-squares residuals. Zero scales use an absolute tolerance. [Review the 24 results](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/complex.log).

## Solver replay

### Sampling a trajectory up to an event

A decaying signal starts at 1 and falls by half in about 0.000693147 seconds. To stop there and inspect earlier samples, run

```sh
jmax ode "-1000*y" 1 --method rosenbrock --tf 1 --rtol 1e-8 --atol 1e-11 --events "y-0.5" --terminal --sample 0,0.0002 --json
```

The output uses `jmax.ode.v1`. Read each pair as time followed by state. The last pair in `events` equals `final` when `terminated` is true. Without `--terminal`, integration continues to the target. An out-of-span sample is an error, including a time beyond a terminal event. `--h0` sets the starting step magnitude. `--max-steps` limits attempted steps, including rejected steps. The JSON field `accepted_steps` counts successful steps only.

Use `--method rk45` for explicit integration and `--method rosenbrock` for stiff problems. The former uses a quartic interpolant and the latter uses cubic Hermite interpolation. Both check the signs at the ends of each accepted step, then bisect a crossing on the interpolant. An initial zero is ignored. A zero plateau fires once on entry. A tangency or multiple crossings inside one step can be missed. A solver may evaluate the right-hand side beyond an event while computing the enclosing step. The separate backward Euler mode `--stiff` cannot be combined with these adaptive controls.

The [analytic replay](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/check-ivp.py) compares y = exp(−kt) at k = 1 and 1,000, and checks the half-life against ln(2)/k. At relative tolerances 10⁻⁵ and 10⁻⁸, the maximum absolute state error and the time error multiplied by k must each be below 25 times the requested relative tolerance. This is a regression threshold for these examples. Local integration tolerances do not bound global error. The corpus also checks forward and backward terminal events, a tiny rescaling of the event function and 20 invalid requests. A Rust test checks a coupled state vector with separate fast and slow decay rates at 2,001 times. [See the CLI results](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/ivp.log).

### Checking a constrained optimum

Find the closest point in the unit disk to (3, 4).

```sh
jmax minimize "(x-3)^2+(y-4)^2" 0 0 --constraints "x^2+y^2<=1" --json
```

Expect (0.6, 0.8) with objective 16. The `jmax.constrained.v1` response lists variables in alphabetical order. Equality residuals and their multipliers `lambda` follow equality input order. Inequalities are normalized to h ≤ 0 and paired with nonnegative multipliers `mu`. The `gradient` field reports the objective gradient by central differences. The solver checks three diagnostics before reporting convergence.

| Field | Meaning | Default maximum |
|---|---|---:|
| `max_violation` | Largest absolute equality error or positive inequality violation | 10⁻⁸ |
| `stationarity` | Largest absolute component of the Lagrangian gradient | 10⁻⁵ |
| `complementarity` | Largest absolute multiplier times slack | 10⁻⁴ |

Require exit 0 and `converged=true` before using a result. Exit 1 indicates an invalid expression or numerical failure. For a finite candidate that fails a convergence check, exit 2 includes diagnostics. For example, `x<=0;x>=1` forces a violation of at least 0.5. Failure to converge by itself cannot prove infeasibility. Passing first-order checks cannot establish a global optimum.

The [projection replay](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/check-constrained.py) uses four seeded starting points with both an interior and exterior target. It compares positions and multipliers to the analytic solution, verifies the gradient independently, recomputes the residuals and requires an identical repeat. It also covers mixed constraints, contradictory bounds and four invalid requests. [See the results](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/constrained.log).

## Regression models

The native `lm` and `glm` commands take a JSON file and write one JSON object to standard output. Both examples below are synthetic. They carry no evidence about physical hardware.

### Compare two mounting configurations

Download [lm-example.json](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/lm-example.json) and run `jmax lm lm-example.json`. Each input column lists observations in the same order. Light is in W/m², and the response is electrical power in watts. The formula `watts ~ light * mount` includes the light level, the mount and their interaction. The interaction lets the slope vary by mount.

The first declared level, `post`, is the reference. The model estimates a separate intercept change and slope change for `wall`. Row 9 lacks a light measurement and appears in `omitted_rows`. At 500 W/m² the example returns the following estimates.

| Mount | Mean power | 95% confidence interval for mean | 95% prediction interval for one observation |
|---|---:|---:|---:|
| Post | 5.175 W | 4.860 to 5.490 W | 4.471 to 5.879 W |
| Wall | 3.675 W | 3.360 to 3.990 W | 2.971 to 4.379 W |

The individual interval includes observation noise. Both intervals assume a correctly specified linear mean and independent normal errors of equal variance. The model uses an unweighted direct SVD with positive residual degrees of freedom. Rank-deficient designs fail explicitly. Review the condition number and the data range before extrapolating.

### Count events with unequal observation time

Download [glm-example.json](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/glm-example.json). Run `jmax glm glm-example.json` to fit a Poisson count model with a log link. The offset column stores the natural logarithm of observation hours. An offset enters the linear predictor with coefficient one. The two prediction rows use the same temperature and 1 or 2 hours. Expect about 2.546 and 5.091 events.

The other supported family is `binomial` with a logit link and one binary observation per row. Standard errors assume dispersion one and use the inverse expected information. The output includes link-scale and response-scale predictions, residual deviance, deviance residuals, Pearson's chi-squared statistic and the maximum absolute score component. The solver uses iteratively reweighted least squares with step halving. Its stopping threshold is 10⁻⁹ on the maximum absolute proposed coefficient update. The default iteration budget is 30 and `max_iter` accepts 1 through 200.

Check the exit code and `warnings`. An exhausted iteration budget, detected complete separation or a failed line search can produce a diagnostic candidate with exit 2. Invalid input or a singular weighted design yields exit 1. Extreme probabilities can make estimation unreliable even if the algorithm stops. This implementation cannot diagnose every case of separation.

### Input contract and limits

- Supply `formula` and equal-length `data` columns. Provide optional `newdata` columns for predictions. The formula accepts simple identifiers, an intercept, addition, two-way interactions with `:`, and two-way expansion with `*`. For example, `x * site` expands to `x + site + x:site`. There is always an intercept.
- For each categorical predictor, list all allowed strings in `factors`. The first string is the reference level. Unknown levels fail even at prediction time. Other predictors and the response must be numeric.
- Use JSON `null` for missing values. The fit drops rows missing a required training value, with one-based `used_rows` and `omitted_rows`. Fitted values and residuals follow the retained order. Predictions preserve row positions and return `null` when a required predictor or offset is missing. With no new data the command predicts on the input rows, including those missing only the response.
- For `lm`, `level` defaults to 0.95. For `glm`, specify `family` and optionally name a numeric `offset` column in both datasets. The limits are 8 MiB per request, 100,000 rows, 256 expanded columns and two million design entries. The commands exclude arbitrary R code, weighted fits, random effects, custom contrasts and package-defined transformations.

### Comparisons with R

The [linear comparison](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/compare-lm.py) uses R 4.5.2 with three interval levels, two categorical baselines and missing predictors and responses. It checks coefficient labels, row selection, coefficients, standard errors, fitted values, residuals, degrees of freedom, residual scale, Student t critical values and both interval types. The [generalized comparison](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/compare-glm.py) checks 75 values per fit, including standard errors and model diagnostics, with and without offsets. It exercises deliberately shortened iteration budgets and a separated dataset.

Numeric error is the absolute difference divided by the larger of one and the absolute reference value. The limits are 10⁻⁹ for linear fits and 10⁻⁶ for generalized fits. Review the [linear results](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/lm.log) and [generalized results](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/glm-release.log) for this release.

## Stream complex samples

Open the [Studio](https://charlot-lang.dev/studio/) **I/Q monitor** from the file sidebar. Start the built-in signal to see a changing tone above a fixed −640 Hz reference. Use [this two-tone capture and generator](https://github.com/openIE-dev/jmax/tree/main/examples/iq) for a repeatable calibration check. Replay respects timestamp differences with pauses capped at one second. Save a capture before starting a new one.

### Receiver contract

Send one newline-terminated UTF-8 JSON object per frame through a user-selected Web Serial port. Files use the same lines and can begin with an optional calibration record. Omit the header on a live port. Match the baud rate and budget for every byte on the wire. At 921600 baud with 8N1 framing and 16 frames per second, each line must fit within 5760 bytes for sustained transfer. Use compact integer counts for that case.

| Field | Meaning |
|---|---|
| `seq` | Strictly increasing unsigned 32-bit integer. Start a new capture before wrap. |
| `t_us` | Strictly increasing nonnegative integer microseconds up to 2⁵³ − 1. |
| `rate_hz` | Fixed complex sample rate above zero and at most 10⁹ Hz. |
| `iq` | 512 numbers in I₀, Q₀, I₁, Q₁ order through pair 255, each within ±10¹² counts. |

For the sample file the first line is `{"schema":"jmax.iq.v1","calibration":[4,-3,0.02,0.012,10]}`. The first two values are DC offsets in counts. Subtract them and multiply each channel by its positive gain in volts per count. With the last value θ in degrees (±80° maximum), correct Q using (Q − I sin θ) / cos θ. The default is zero offsets, unit gains and zero skew. Corrections always start from the original counts.

The spectrum uses a symmetric Hann window and divides by the sum of its weights. A bin-centered complex exponential of magnitude 1 V reads 0 dB. The floor is −180 dB. Bins span −Fs/2 through Fs/2 − Fs/256. The plot measures amplitude. A power density comparison needs a different normalization.

A capture holds up to 512 frames. Files are limited to 9 MiB, lines to 16 KiB of ASCII JSON and the live queue to 32 waiting frames. The missing-sample count sums internal sequence gaps times 256. Loss outside the observed sequence interval is unknown. A malformed file leaves the current capture intact.

### Display budget

Keep the tab visible. The target is a nearest-rank 95th percentile of at most 120 ms per mode. Timing CSV measures from receipt of the complete line in the browser, or dispatch of a generated or replayed frame, through two animation-frame callbacks around the updated display. This includes browser processing and queueing. Receiver acquisition, line transmission and physical screen latency are outside the measurement. The automated check uses a simulated serial port with split lines in Chromium and exercises the actual decoder, Rust WebAssembly kernel, plots, export and replay.

### I/Q measurements for Studio 3f0dc0601167

| Build | Width | Generated p95 | Simulated port p95 | Replay p95 |
|---|---:|---:|---:|---:|
| Candidate | 390 px | 39.1 ms | 37.1 ms | 37.1 ms |
| Candidate | 1350 px | 39.1 ms | 37.4 ms | 34.8 ms |
| Production | 390 px | 39.6 ms | 37.1 ms | 34.5 ms |
| Production | 1350 px | 38.8 ms | 33.5 ms | 38.3 ms |

[Raw timings and all 256 spectral bins](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/iq-3f0dc0601167.json) cover 48 generated frames, 24 simulated port frames and 24 replay frames in each row. The reference is a direct transform of two ideal complex tones. Each calibrated bin must agree within 0.00001 dB.

## Simulate a block model

Open [Studio](https://charlot-lang.dev/studio/) and select **Block model** in Explorer. The first model charges a battery from a solar panel. Pick Battery or Power in the scope menu to inspect the two traces. The [example files and Python comparison](https://github.com/openIE-dev/jmax/tree/main/examples/diagram) also cover negative feedback and rebuilding a graph from a blank canvas.

Each wire carries a real scalar. Select the two ports in either order. You can fan an output out to multiple inputs. Each input takes a single driver. Inspect a block to change its units or replace a wire. A scope displays the signal in its chosen unit. The CSV includes every scope in block ID order. Save a model alongside its CSV to preserve the meaning of those IDs.

| Block | Rule |
|---|---|
| Source | Emit a constant in the output unit. |
| Step | Emit zero before the step time and the specified height from that time onward. |
| Gain | Multiply the input by a number and a unit, such as 0.8 Hz for a response rate. Use 1 for a dimensionless multiplier. |
| Difference | Subtract input B from input A. Both must match the output dimension. |
| Integrator | Accumulate the input over seconds, starting at the specified initial state in output units. |
| Hold | Sample the input on a clock. Keep the initial value until the first tick, then hold the last sample. |
| Relay | Start off. Switch on at or below the lower threshold and off at or above the upper threshold. Between them retain the last state. |
| Scope | Display and export a converted signal. This block has no output port. |

The Rust engine converts to SI before evaluating the graph. A power input can integrate to energy, so W into J is valid. An energy signal can display in Wh. An attempt to display that signal in V identifies the conflicting ports and suppresses export. Edits invalidate old traces. Keep the tab open to use Undo or Redo. Save a separate `.jmdg` file to transfer a diagram.

### Solver and file format

The engine orders blocks by their dependencies. Integrators supply state at each stage, allowing continuous feedback. A linear algebraic loop with constant gains is solved at each stage using scaled pivoting and a residual check. Singular or poorly conditioned systems can stop the run. Inspect the reported cycle blocks and correct their gains or introduce a physical state. Classical fourth-order Runge–Kutta updates all states together. The engine splits steps at source discontinuities, applies the old source value up to the boundary and reports the new value there. The CSV samples the uniform output grid, including both endpoints. For a fast transient, increase the step count and check convergence. The fixed-step solver has no adaptive error estimate.

### Inspect hybrid events

Select **New** → **Charge regulator**. The net power changes when the store crosses 3 J or 1 J. Open **Events** and select **Events CSV** for every old and new value, with both scope readings after the change. The first cut happens at 5/6 s between uniform samples. Change the step count to 1 to see the same ten events across just two output points.

Select **Two clock loop** to follow a command through holds with different periods. The command changes at 0.37 s, the first clock captures it at 0.64 s and the controller reacts at 0.8 s. At coincident clock ticks the holds sample a common snapshot after source steps and before hold updates. Relays then settle. The [models, exports and analytic comparisons](https://github.com/openIE-dev/jmax/tree/main/examples/hybrid) include instructions for repeating the run. The [Simulink 26.2 replay](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc15) agreed at 241 grid points and 22 events, with maximum error 4.22e−15.

At each bracketed relay crossing, the solver bisects the interval up to 56 times and restarts from the crossing. A tangency or multiple crossings with the same endpoint sign can go undetected. Reduce the step size and compare results. The run stops if it cannot settle within 32 relay rounds or exceeds 8,192 events or 65,536 crossing probes.

### Save and restore

The JSON schema identifier is `jmax.diagram.v1`. The root contains `schema`, `name`, `duration` in seconds, `steps`, `blocks` and `wires`. Blocks have an ID such as `b1`, a label, integer coordinates `x` and `y`, a lowercase kind, unit and numeric value. Steps add `at` in seconds and gains add `factor` for the multiplier unit. Holds add the first tick `at` and `period` in seconds. The minimum period is 1 ns. Relays add `low` and `high` in the input unit `sense`. Their output is `value` when on and zero when off. A wire names its source and destination by ID in `from` and `to` with destination `port` set to `a` or, for subtraction, `b`. Each non-scope block has one output. A bad schema, duplicate driver or missing block reference leaves the current diagram intact.

Limits are 128 KiB per file, 64 blocks, 128 wires, 16 scopes, 1–4096 steps and a duration from 1 ns through 10⁹ s. Layout coordinates span 0–3000 horizontally and 0–2000 vertically. Inputs may be disconnected in a draft. Connect them before running. The browser check covers saving, local restoration, reopening the file, moving blocks, correcting a unit error and comparing all 523 sample times across the three models. Independent cross-tool and hardware qualification remain open.

## Use Studio offline

In [Studio](https://charlot-lang.dev/studio/), open **Explorer → Workspace settings** or press **Alt + Shift + 0**. Select **Save offline** while connected. Wait for **Ready offline** and bookmark the Studio page. A disconnected visit loads the saved app and its WebAssembly engine. The offline copy indicator distinguishes it from a connected visit.

Studio saves edits in this browser separately from the application. Download a project with **Ctrl or Command + S** before changing devices or clearing storage. **Remove copy** deletes the application cache. If the browser removes a file, reconnect and use **Save offline** again. **Restart engine** keeps source text and clears the active result. Rerun the script to recalculate.

### Keyboard navigation

Press Tab then Enter to skip to the editor. Hold Alt and Shift and use 1 for Files, 2 for Editor, 3 for Output, 4 for Figures and 5 for Variables. Use Ctrl or Command with Enter to run. Dismiss suggestions, then press Escape followed by Tab to leave the editor. Use arrow keys on the dividers to resize panes. Workspace settings includes high contrast and text sizes from 14 to 26 pixels.

The [recovery study](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/studio-access) verifies keyboard operation, accessibility names, zoom and offline recovery in Chromium. Spoken feedback and other browsers need separate checks.

## Work with nested models

Open **Block model → New… → Solar station · Project**. Select **Project → Subsystems → Harvester** to see where converter power leaves the subsystem. Use **Show on canvas** to highlight the selected branch. To reuse the branch, enter a new name and select **Copy branch**. The copy has new IDs, its own parameters and the same incoming connections. External destinations still use the original outputs.

Choose **Overcast** for a 48 W panel step at 15 seconds. At 60 seconds the battery reaches 0.592 Wh. Change the active set to **Base values** to see 1.46667 Wh. Under **Project → Versions**, restore **Commissioning** and run the model. Its earlier 75% converter and single-level subsystem yield 1.35 Wh.

**Project → Script** exposes the same design as editable model commands. Change the overcast panel value to 72 W and run the script for 0.838 Wh. The [project, script and headless runner](https://github.com/openIE-dev/jmax/tree/main/examples/project) include every exported sample and a standard-library Python check. The script format is specific to the model editor and runner. Native 0.1.16 installers do not include a model command.

Save a plain graph as `.jmdg`, a project with hierarchy, presets or snapshots as `.jmdp`, and a model script as `.jmds`. Open accepts all three. A script or project can hold eight versions, 16 presets per model, 32 subsystems in up to eight levels and 1 MiB overall. Numeric parameters can differ between presets. Layout and connections are shared until you create a separate version. The solver uses the flattened graph. An organizational boundary adds no signal delay.

## Generate a sampled controller

The [Rust controller example](https://github.com/openIE-dev/jmax/tree/main/examples/controller) takes a saved two-clock voltage model and generates a standalone Rust library. The generator follows the wiring and requires the supported proportional feedback topology. Save the graph in Studio, then run the generator outside the browser. Only the control law, initial hold values and schedules go into the library. A separate test harness supplies measurements from a simulated plant.

The two published studies compare the JMax model, native x86-64 software loop and native ARM64 execution with a closed-form rational solution. The controller traces matched byte for byte across machines. Checks include coincident clock order, 98 scope samples per signal and 45 model events across the two cases. The comparison covers arithmetic and logical time only. Physical I/O, wall-clock timing and the independent Simulink comparison remain unverified.

### Validate and reuse a solar model

In [Studio](https://charlot-lang.dev/studio/), choose **Machine learning**, select an estimator and press **Load example → Train and validate**. Save the final model, reload the page and predict with the [reordered batch](https://github.com/openIE-dev/jmax/blob/main/examples/learning/batch.csv). Each of the 90 simulated observations is held out exactly once. The final model uses all rows.

| Example | Out-of-fold score | Largest absolute discrepancy against scikit-learn |
|---|---|---|
| Power, ridge regression | 4.44922 W RMSE | 5.12 × 10⁻¹³ W |
| Curtailment, binary logistic | 67 correct out of 90 | 2.05 × 10⁻¹¹ in probability |
| Operating regimes, k-means | 0.13336 mean squared standardized distance | 1.81 × 10⁻¹⁵ in squared distance |

[Run the studies and independent checks](https://github.com/openIE-dev/jmax/tree/main/examples/learning). Both engines used the same validation rows. The scikit-learn comparison covers 90 held-out and nine final predictions for each method. Cluster IDs are local to a fit. These are random splits of synthetic data. They establish no field accuracy or future forecasting performance. Native installers at 0.1.16 predate this source command.

[Candidate and production traces](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/diagram-3f0dc0601167.json) · [Graph build and file replays](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/diagram-3f0dc0601167.log)

[Hybrid event traces](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/hybrid-3f0dc0601167.json) · [Solver build and example checks](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/hybrid-3f0dc0601167.log)

[Project and script round trips](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/project-3f0dc0601167.json) · [Native and headless comparisons](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/project-3f0dc0601167.log)

[Generated controller and target traces](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/controller-3f0dc0601167.json) · [Builds and comparisons](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/controller-3f0dc0601167.log)

[Learning runs and predictions](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/learn-3f0dc0601167.json) · [Native, browser and scikit-learn comparisons](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/learn-3f0dc0601167.log)

### Signed package study

The [offline project example](./packages.md) resolves three packages from nine signed candidates. A simulated solar model returns 288 W before the update, 304 W afterward and 288 W after revocation and rollback. The fixed published catalog selects the 304 W version. All five companion builds produced the same assembled JMax source.

In four fresh containers the only inputs were the companion, runtime, policy and bundle. The network namespace had only loopback. Each restore reproduced the corresponding lock and 304 W result. Debian 12 ARM64 rejected the runtime's glibc requirement before creating the project. This exercise used the individual runtime archives. An installer that supplies different executable bytes requires its own lock.

[Inspect the captured bundles](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/packages-0.1.0.json) or [review the platform and signature checks](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/packages-0.1.0.log).

## Native data exchange

[S04 uses the native SDK](./interop.md) on macOS and Linux for ARM64 and x86-64, plus Windows x86-64. The Intel Mac run used Rosetta. Each run passed data through C, Rust, Python and back to C. The three clients exercised separate ownership of handles, buffers and diagnostics. Process-local handles stayed inside the owning process.

| Step | Result |
|---|---|
| C matrix product | Rows of 22, 28 and 49, 64 |
| Rust broadcast and column sums | 73 and 96 |
| Rust and Python grouping | 192, 60 and 6 for the two named sites and the empty label |
| Model interchange | Nine named predictions each for ridge, logistic and k-means, compared with the earlier learning study |
| C final read | All three groups recovered, no live tokens |

The Linux x86-64 replay also checked NumPy copies and ran the C client with address, undefined behavior and leak sanitizers. The sanitizer result covers the instrumented C client. The SDK uses copied buffers and supports dense real arrays and nullable numeric and text columns. Broader type interoperability and zero-copy sharing remain outside these measurements.

[Review the output values](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/bridge-0.1.0.json) and [inspect ownership checks and archive hashes](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/bridge-0.1.0.log).

## Numeric packages and Julia dispatch

[Reproduce the S03 comparison](./composition.md) with a two-package solar calculation. The runtime and companion returned 295 W on five targets. Three argument combinations produce sensitivities of 1, 1.625 and −0.875. The outputs agree with Julia 1.11.9. Both systems rejected calls with missing or ambiguous methods.

On one AMD Ryzen AI Max+ 395 Linux host, the joint derivative took a median of 7.234 µs and 144 allocation requests for a warm JMax interpretation. Julia took 0.060 µs and reported one allocation at its invocation boundary. JMax compilation plus first interpretation took 129.675 µs. Julia first invocation with specialization took 7,334.871 µs. Both exclude process launch and package loading. This example exposes a warm execution gap. The memory counters cover different allocators, and a single calculation cannot predict performance on larger studies.

[Inspect the six cases and raw samples](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/composition-0.2.0.json) or [check artifact hashes and dispatch errors](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/composition-0.2.0.log).

## Run a notebook across seeded jobs

The [Rust batch companion](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/parallel) runs a scalar notebook for each seed. It passes a deterministic sample and seed into the template, starts a fresh JMax CLI for each job, then sums in seed order. Build the companion with Cargo and use a trusted, self-contained notebook. Assign one coordinator to each output folder.

In the example directory, use the following command with the path to JMax 0.1.33 in `JMAX`. It runs 128 jobs starting at seed 128 with six workers.

```sh
cargo run --release --locked -- "$JMAX" radio.jmnb 128 128 6 ./run
```

Create `run/CANCEL` for cooperative cancellation. Current jobs finish before the coordinator stops. Copy the stopped folder to another machine with the same CLI binary and notebook. Remove the marker and repeat with the desired worker count. The recorded transfer reused 32 completed jobs and ran the other 96. Both Linux x86-64 machines returned 321.3945944607258 modeled joules and identical output hashes. This test uses synthetic durations. It does not validate physical radio performance.
