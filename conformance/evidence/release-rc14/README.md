# JMax notebook preview 14

[Download the preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.14) · [Install and roll back](../../../docs/src/install.md) · [Replay drivers](../../../examples/conformance/release-rc14/) · [Signed file inventory](manifest.json)

## Native execution

Both x86-64 Linux hosts independently built the same executable, SHA-256 `8a195f41ef79b2a0d16694020b8bb8eb048d024e12cd67d5f5150d5e03c487c8`. The release workspace passed 3,154 tests on each Linux host and 3,167 on Apple silicon. Each run ignored two documentation tests. The Mac binary is ad hoc signed and has no notarization.

The evaluator batches up to 16 independent range samples. It still reduces in source order. All three hosts matched the previous numerical result bits for 96 expressions across direct, isolated and streaming sessions. Work cutoffs for the four boundary cases were unchanged. This covers the tested range evaluator.

| Host | Workspace | Version comparison | Download and rollback | Isolated launcher | Native checks |
| --- | --- | --- | --- | --- | --- |
| Linux 1 | [Tests](linux/workspace.log) | [Equivalence](linux/equivalence.json) | [Public download](linux/download.log) | [Guard](linux/guard.json) | [11 suites](linux/results/) |
| Linux 2 | [Tests](linux2/workspace.log) | [Equivalence](linux2/equivalence.json) | [Public download](linux2/download.log) | [Guard](linux2/guard.json) | [11 suites](linux2/results/) |
| Apple silicon | [Tests](mac/workspace.log) | [Equivalence](mac/equivalence.json) | [Public download](mac/download.log) | [Guard](mac/guard.json) | [11 suites](mac/results/) |

Each host downloaded the published build, verified the signed checksums and exercised installation and rollback. The opt-in launcher rechecks the installed executable and requires explicit inputs. Each host rejected two invalid requests at each of 100 entry points. Work, recursion and heap limits returned the expected codes twice per entry. The MCP permission matrix rejected 8,372 cross-tool requests and recovered for all 92 tools. The tests use synthetic inputs. This leaves implicit work, foreign allocations and isolation outside the protected paths open for U02 and U03.

## Linux measurements

The [original budgets](../../../examples/conformance/performance/budget.json) apply to every comparison. Each run measures four workloads, 11 pairs per workload, the first response, median warm latency, warm p95 and peak memory. Lower ratios are better. The delivery tail limit is 1.30. The separate CPU 9 series alternates 55 comparisons against the candidate with 55 comparisons of the baseline against itself. Each series has five consecutive groups of 11. The latter control can show scheduling variability even with identical executables. No sample was dropped.

The CPU 9 delivery tail [previously reached 2.654](../browser-rc13/README.md). In this release the direct comparison to rc.13 passed all ten additional delivery groups. Comparing to rc.12 during compilation exposed two group misses on Linux 2. Its identical-binary control also missed two groups. These observations cannot establish a bound under arbitrary contention.

| Host | Comparison | CPU 9 | CPU 8 | Older automatic selection | Median delivery tail ratio on CPU 9 | Groups within limit |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Linux 1 | rc.13 | [16/16](linux/current9.json) | [16/16](linux/current8.json) | [16/16](linux/interactive.json) | [0.873](linux/current-tail.json) | 5/5 |
| Linux 1 | rc.12 during build | [16/16](linux/original/current9.json) | [16/16](linux/original/current8.json) | [16/16](linux/original/interactive.json) | [0.890](linux/original/current-tail.json) | 5/5 |
| Linux 1 | rc.12 after build | [16/16](linux/after/current9.json) | [16/16](linux/after/current8.json) | [16/16](linux/after/interactive.json) | [0.886](linux/after/current-tail.json) | 5/5 |
| Linux 2 | rc.13 | [16/16](linux2/current9.json) | [14/16](linux2/current8.json) | [14/16](linux2/interactive.json) | [0.785](linux2/current-tail.json) | 5/5 |
| Linux 2 | rc.12 during build | [14/16](linux2/original/current9.json) | [15/16](linux2/original/current8.json) | [16/16](linux2/original/interactive.json) | [1.218](linux2/original/current-tail.json) | 3/5 |
| Linux 2 | rc.12 after build | [16/16](linux2/after/current9.json) | [16/16](linux2/after/current8.json) | [14/16](linux2/after/interactive.json) | [0.889](linux2/after/current-tail.json) | 5/5 |

After compilation, both fixed CPU runs passed every measure on both machines. The previous automatic policy missed projection and delivery cold starts on Linux 2. The [optional launcher](../../../examples/conformance/release-rc14/README.md) now ranks cores by the busiest of four observations of sibling activity. Three more placements on [Linux 1](linux/run1/) and [Linux 2](linux2/run1/) passed all 96 measures. The one-second selection precedes measurement and is extra startup time. The measurements use the native session protocol. The isolated launcher itself passed separate functional tests, including a fixed affinity and a refused work request.

Retained pre-change measurements appear in perf8.json, perf9.json and tail.json under each host. Current files compare rc.14 with rc.13. The original and after folders compare rc.14 with rc.12, first during the rebuild on Linux 2 and then following compilation. Placement uses the recorded CPU activity before the run. This is a two-engine diagnostic. X03 also requires broader performance, accessibility, reference and regression checks.

## Documentation replay

[Catalog](catalog.csv) · [Per-workflow receipts](workflows/) · [Original review queue](../browser-rc13/catalog.csv)

60 of 95 previously unreviewed blocks now have evidence. That leaves **35 of 438** to review in the frozen inventory. The 403 blocks with evidence include static outputs verified against results, repeated instructions, historical engines and individual steps. This count measures coverage of the inventory. W05 still requires clean end-to-end execution of the current published workflows. The four current preview installation blocks were checked separately.

- The R and Octave dataset checks used the same synthetic files across Linux and macOS. SQLite reproduced five ordered query counts and hashes at both sizes. Julia checked 72 dispatch cases. The integral study verified 38 examples at two browser widths.
- Offline project restoration used the original signed preview and companion. The Debian package installed in a disposable Ubuntu container. The Mac archive used a temporary home. Hardware WebGPU and WebAssembly both ran on Apple silicon.
- The earlier browser attempts recorded missing PDF tooling and a station runtime mismatch. The reruns used a local Poppler package and the required 0.1.20 binary. Solar passed on macOS. The R fixture ran inside the Linux reference container.
- The historical engine URL returned 404. The [native marker replay](../../../examples/conformance/release-rc14/marker.mjs) verifies the archived signatures and pinned revision, applies the recorded conflict choice and runs all six revisions on the new engine. It recovered 30, 30, 14, 12, 12 and 30 joules on both platforms. Only the pinned revision block received credit. The original engine replay remains open.
