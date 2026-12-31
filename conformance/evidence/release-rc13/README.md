# JMax 0.1.34-rc.13 · Sparse solvers and execution limits

[Download the preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.13) · [Installation and rollback](https://openie-dev.github.io/jmax/install.html) · [Replay programs](../../../examples/conformance/release-rc13/) · [Signed inventory](manifest.json)

The native preview targets Linux x86-64 with glibc 2.39 or newer and Apple silicon. Stable stays at 0.1.33. The Mac executable uses an ad hoc signature and lacks notarization. The browser kernel is unchanged.

## Linux performance

The solver now charges fixed-size operations once before starting each loop. Dot products count toward the work limit. Sparse matrix multiplication uses one worker by default. Setting RAYON_NUM_THREADS requests up to four. Scheduling changes the elapsed time but should preserve the work count for the same inputs.

| Cavity, 48 grid, Reynolds 200 | Default | One worker | Four workers |
|---|---:|---:|---:|
| [Linux 1](linux/solver.json) | 7.98 s | 7.14 s | 9.48 s |
| [Linux 2](linux2/solver.json) | 37.72 s | 36.65 s | 50.28 s |
| [Apple silicon](mac/solver.json) | 12.44 s | 28.83 s | 27.77 s |

All nine solves converged in 18 Picard iterations and produced byte-identical SVGs. The [previous single-worker Linux 1 result](../release-rc12/linux/cavity.json) was 52.94 s. This is a comparison of individual runs on shared hosts. Machine load varied, including between default and explicit one-worker runs. The previous Linux 2 default run timed out at 120 seconds.

The [fixed CPU comparison on Linux 1](linux/fixed.json) and [Linux 2](linux2/fixed.json) met all 16 budgets against rc.12. Each uses 11 pairs for four workloads, with the existing startup, warm, tail and memory limits. The extra placement experiment selected a CPU before timing, using one second of host activity. On Linux 2, cold harvest startup exceeded 1.25× in the [candidate comparison](linux2/placed.json) at 1.43× and the [identical-binary control](linux2/control.json) at 2.08×. This result remains unresolved. No samples or budget overruns were removed.

A separate 80-pair first-response diagnostic records worker and parent CPU and run-queue times. The median wall clock changed from 0.662 to 0.683 ms on [Linux 1](linux/scheduler.json) and 4.709 to 3.365 ms on [Linux 2](linux2/scheduler.json). These counters can overlap. They cannot attribute the earlier misses to a single cause. In the independent 36-pair startup runs, the notebook took 7.0% longer on [Linux 1](linux/startup.json), 7.0% less time on [Linux 2](linux2/startup.json) and 1.9% longer on [Mac](mac/startup.json). Each change is a median of paired ratios.

## U02 and U03

On all three hosts the 20-grid solve rejected 21,798,845 units and succeeded at 21,798,846, twice per worker setting across default, one, two and four workers. Its figure also matched rc.12. The threshold is specific to that problem.

- [Direct entry](linux/entry.json) checked 600 startup refusals per host. [Isolated replay](linux/native.json) covered one successful case and four distinct budget failures for each of 99 commands plus the REPL.
- [Streaming permissions](mac/stream_grants.json) rejected 8,372 ungranted tool pairs and checked recovery for all 92 tools. [Input checks](linux2/payload.json) and [fragmented streams](linux2/fragments.json) cover file and record boundaries.
- [Linux](linux/fields.json) and [Mac](mac/fields.json) each rejected 1,500 additional synthetic credential assignments and 45 JSON keys separated from their values. A subsequent isolated calculation returned 42.

Isolation remains opt-in. Entry tests cannot prove every algorithm stops within a deterministic budget. Foreign allocations, subprocesses, browser and embedded paths still require independent scrutiny. Direct execution retains caller permissions. The marker filter can both miss secrets and withhold ordinary strings.

## W05 and X03

The [catalog](catalog.csv) contains 438 fenced blocks. The review queue fell from 161 to 118. The 43 additions include [15 example blocks](linux/guides.json) on both platforms, [nine Linux lessons and checks](linux/lessons.json), [four pinned historical blocks](history.json) six stable proof and batch blocks, and nine additional native and reference examples. Classifications include earlier results, example inputs and individual commands. They are not a count of complete workflows.

Using stable 0.1.33, [Lean checked 22 theorems](linux/lean.json). The [second Linux host](linux2/resumed.json) reused 33 checkpoints and finished the remaining 95 jobs. All 128 outputs, the sum and the mean matched the [uninterrupted run](linux/solution.json). These are engineering replays. No participant study is implied.

The two Linux builds have the same executable SHA-256. [Julia](julia.log) passed 120 matrix comparisons. [R and Octave](statistics.log) passed 30 and 39 numerical cases respectively, plus 19 Octave selections. The [Mac CPU log](mac/cpu.log) contains 30 positive raw intervals and three process-level solver measurements. Raw nJ divided by 1,000 and rounded down matched all 30 reported µJ values. The [Linux disconnected test](linux/offline.json) ran in a read-only container with networking disabled. The [Mac](mac/activation.json) and [Linux](linux/activation.json) installer tests verified switching between the preview and stable version and rejected five invalid operations.

All four criteria remain active. The supported preview targets are a subset of the release matrix. Full cross-platform reproduction, historical regression coverage, accessibility and complete workflow replay remain outstanding.

The full Rust release workspace passed [3,153 tests on Linux](linux/workspace.log) and [3,166 on Apple silicon](mac/workspace.log). Two documentation tests were marked ignored on each. [Linux 2](linux2/workspace.log) also passed 3,153 tests. Each host passed 409 selected tests. These overlap the workspace counts. The [live Studio run](browser.log) includes 208 pass records. The [second host](linux2/access.log) also exercised keyboard navigation, forced colors, offline startup and renderer recovery.

## Follow-up qualification

The published binaries and their checksums have not changed. This signed report adds independent checks after publication. Both hosts downloaded the public release, checked the signature and archive, installed the preview and restored stable. See the [Linux](linux/download.log) and [Apple silicon](mac/download.log) results.

A workspace test build can replace Cargo's executable at the same path. We discarded preliminary Linux 1 observations carrying the other digest and repeated those measurements with the published bytes. The [snapshot driver](../../../examples/conformance/release-rc13/frozen.py) now verifies the platform digest before starting a trusted replay, supplies a private copy, and checks it afterward. The driver is for reproducible tests. It does not isolate arbitrary scripts.

[Linux](linux/extra.json) and [Mac](mac/extra.json) checked typed dispatch, captured values, matrix multiplication and assertion failure followed by recovery. The direct runner reported the assertion condition. The isolated runner withheld that detail. Both returned no calculation output on failure.

The [migration example](../../../examples/conformance/release-rc13/migrate.sh) converted five sample formats. The recovered calculation and linear model matched byte for byte between direct and isolated execution on each host. Between [Linux](linux/model.json) and [Mac](mac/model.json), the coefficients and predicted means matched exactly. Three prediction standard errors near zero differed by less than 1e-30. These conversions use fixture files. They do not demonstrate general compatibility with the source languages. A [separate replay](linux/reference.log) reproduced the historical performance report, station table and seasonal reference with R 4.5.2 and nlme 3.1-168.

On the same alternate CPU that missed the startup limit, [55 additional cold-start pairs](linux2/diagnostic.json) gave a median ratio of 1.093 for rc.13 versus rc.12 and 1.006 for the same-binary control. Two of five 11-pair groups still exceeded 1.25. The longer result cannot establish reliable startup under contention.

On the second Linux host a [live browser run](linux2/first.log) timed out after 30 seconds at the 390-pixel margin refinement in Studio. The [retry](linux2/retry.log) restarted Studio and the remaining routes at both widths with the original assertions and timeouts. It completed the previously missed step. This is a split run, and the cause of the original timeout remains open.
