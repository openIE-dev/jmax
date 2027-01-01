# Linux startup and workflow replay · 1 January 2027

[Installation](https://openie-dev.github.io/jmax/install.html#optional-linux-cpu-selection) · [Test drivers](../../../examples/conformance/replay-rc15) · [Original timing results](../release-rc15/README.md) · [Signed inventory](manifest.json) · [Signature](manifest.json.sig)

## Time to the first answer

The optional selector checks activity on allowed CPUs and their sibling threads twice, normally over 30 ms total. Direct startup was fastest on both Linux hosts. Use the selector when you want to place a longer interactive session on a quieter core. It cannot reserve that core.

| Host and load | Direct | Previous selector | New selector |
| --- | ---: | ---: | ---: |
| [1](linux/launch.json), existing load | 49.01 ms | 1,063.92 ms | 96.28 ms |
| 1, competing process | 45.74 ms | 1,060.06 ms | 89.09 ms |
| [2](linux2/launch.json), existing load | 91.53 ms | 1,125.35 ms | 157.43 ms |
| 2, competing process | 113.96 ms | 1,187.75 ms | 178.16 ms |

Each cell is the median of 11 launches through the verified rc.15 installer. We rotated execution order and timed the isolated calculation of 6 × 7 through process exit. In the competition runs two separate cores were allowed and a CPU-bound process occupied one. The diagnostic selection field describes a separate sample. Each host also rejected excess work, a missing file and a modified executable.

## Timing under shared load

The unchanged rc.14 and rc.15 engines passed all 48 comparisons per host on repeat. Each host ran four workloads on CPU 8, CPU 9 and a CPU chosen by the **original** selector. Each placement has 11 paired rounds for cold time, warm time, p95 latency and peak memory. All 20 delivery tail groups passed on repeat, ten per host. Each group contains 11 pairs. The [first run](../release-rc15/linux2/) missed 12 comparisons and three groups on host 2. Engine timing excludes selection. These repeats do not establish consistent latency under contention or a causal effect of the new launcher.

## Examples and recovery

The [438 archived blocks](catalog.csv) now have evidence for 430 (98.2%). [Current documents](manual.csv) have 428 identical covered blocks, two changed installation commands that match the three signed rc.15 activation records and eight blocks requiring review. The two archived versions of those commands appear as removed or edited. A matching body identifies a prior result. End-to-end replay on clean systems is still required for W05.

- [Linux](workflows/linux.log) reproduced the 0.1.16 measurement, 345 reference values and three negative controls, [220 interactive blocks and 5,500 replies](workflows/performance/report.json), and 141 offline commands. The [reference comparison](workflows/common/summary.json) preserves older mismatches and rejected inputs.
- [Historical kernels](workflows/historical.log) reproduced 0.1.9 dispatch, both inventory runs and the 115-case receiver replay on native and WebAssembly engines.
- [Marker replay](workflows/history.log) verified all six results and source recovery. The [runner](https://openie-dev.github.io/jmax/downloads/jmax-replay-934e6f4551c4.mjs) reconstructed from website revision d15553e matches the original [lock file](../../../examples/conformance/development/history/lock.json). Use this mirror in place of the retired URL in the signed example.

No new acceptance points are claimed. [Review the open work](https://openie-dev.github.io/jmax/reference/completion.html#remaining-work).
