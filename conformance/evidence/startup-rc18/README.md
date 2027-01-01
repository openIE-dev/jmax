# Startup placement under sustained contention

1 January 2027 · [Installation](https://openie-dev.github.io/jmax/install.html#linux-square-preview) · [Reproduce](../../../examples/conformance/startup-rc18/README.md) · [Every exception](totals.json)

Startup-only placement passed the three previously missed windows. The full studies scored 209/216 original, 211/216 alternate and 196/216 all-new. Other misses remain under heavy load.

The optional start18.py launcher selects a core only while checking the installed Linux executable. Before the isolated session starts, the launcher restores the incoming CPU set. All measured candidate sessions ended with the four permitted cores. The rc.18 executable is unchanged. Keep ready18.py as the default. The [previous study](../square-rc18/README.md) ran under different host conditions and cannot establish a causal improvement.

| Input set | Linux 1 | Linux 2 | Total | Median ratio | Worst ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| original | 108/108 | 101/108 | 209/216 | 0.256 | 3.881 |
| confirm | 108/108 | 103/108 | 211/216 | 0.214 | 1.838 |
| fresh | 108/108 | 88/108 | 196/216 | 0.567 | 2.630 |

The original run uses the original edits. Confirm changes the edit sequence. Fresh supplies distinct inputs throughout. Each study contains 178,200 checked replies across two hosts and three modes. Two competing processes move between cores every window. Other host work continues. Linux 2 had substantial additional load. Load averages describe the whole host and do not identify a cause.

Each score is the median of 11 paired ratios of within-window p95 latency for the candidate versus the pinned rc.15 control. The 1.30 ceiling, four initial observations outside each p95, 21 measured replies, three cycles and nine successive windows are unchanged. The full first reply and scheduler counters remain in the compressed packets. No slow window was replaced.

## Previously missed original windows

- linux2, cycle 3, harvest, window 8 went from 5.315 to 0.622.
- linux2, cycle 3, variance, window 4 went from 1.377 to 0.396.
- linux2, cycle 3, variance, window 8 went from 1.378 to 0.039.

## Current exceptions

Times are median cumulative milliseconds waiting in the scheduler queue for the measured part of a window. Engine totals include broker and worker threads. They are not individual request latencies. See totals.json for both sides of every comparison.

| Study | Host | Cycle | Workload | Window | Ratio | Engine wait, ms | Client wait, ms |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| original | linux2 | 1 | projection | 1 | 1.480 | 27.04 | 5.64 |
| original | linux2 | 2 | delivery | 1 | 1.606 | 21.43 | 6.53 |
| original | linux2 | 3 | harvest | 1 | 3.881 | 6.80 | 5.52 |
| original | linux2 | 3 | harvest | 2 | 3.402 | 9.88 | 2.85 |
| original | linux2 | 3 | harvest | 3 | 2.453 | 7.07 | 3.89 |
| original | linux2 | 3 | projection | 1 | 3.144 | 7.87 | 4.39 |
| original | linux2 | 3 | delivery | 1 | 1.691 | 19.04 | 5.11 |
| confirm | linux2 | 1 | harvest | 1 | 1.422 | 15.48 | 5.94 |
| confirm | linux2 | 1 | projection | 1 | 1.838 | 14.61 | 4.23 |
| confirm | linux2 | 1 | delivery | 1 | 1.607 | 18.82 | 6.31 |
| confirm | linux2 | 2 | projection | 3 | 1.362 | 6.22 | 2.17 |
| confirm | linux2 | 3 | delivery | 1 | 1.626 | 38.40 | 5.26 |
| fresh | linux2 | 1 | harvest | 2 | 2.337 | 6.22 | 3.71 |
| fresh | linux2 | 1 | harvest | 3 | 1.893 | 3.84 | 3.45 |
| fresh | linux2 | 1 | projection | 1 | 1.697 | 15.72 | 8.27 |
| fresh | linux2 | 1 | projection | 3 | 2.305 | 11.77 | 2.06 |
| fresh | linux2 | 1 | projection | 8 | 1.932 | 18.00 | 7.68 |
| fresh | linux2 | 1 | delivery | 3 | 1.422 | 16.22 | 4.51 |
| fresh | linux2 | 1 | delivery | 5 | 1.504 | 31.61 | 6.33 |
| fresh | linux2 | 1 | delivery | 6 | 1.902 | 42.49 | 8.34 |
| fresh | linux2 | 2 | harvest | 5 | 2.630 | 9.99 | 5.44 |
| fresh | linux2 | 2 | projection | 1 | 1.368 | 22.76 | 4.96 |
| fresh | linux2 | 2 | delivery | 4 | 1.436 | 12.34 | 5.31 |
| fresh | linux2 | 2 | delivery | 8 | 1.462 | 13.64 | 4.42 |
| fresh | linux2 | 3 | harvest | 6 | 1.539 | 18.89 | 2.65 |
| fresh | linux2 | 3 | harvest | 7 | 1.656 | 6.06 | 6.61 |
| fresh | linux2 | 3 | projection | 3 | 1.592 | 18.10 | 5.95 |
| fresh | linux2 | 3 | projection | 6 | 1.595 | 71.32 | 19.95 |
| fresh | linux2 | 3 | projection | 9 | 1.470 | 11.63 | 4.35 |
| fresh | linux2 | 3 | delivery | 4 | 1.678 | 41.34 | 8.76 |
| fresh | linux2 | 3 | delivery | 8 | 1.484 | 16.20 | 8.40 |
| fresh | linux2 | 3 | variance | 4 | 1.800 | 53.08 | 6.94 |

## Other checks

- [Browser workers](worker-results.json) matched the 124 reference outputs in each of four offline contexts after loading the public app. Studio accepted 1,500,000 source characters. Notebook accepted a serialized document of 10,000,000 characters. Each refused one additional character twice, withheld a synthetic private marker, recovered and started a new project without the prior binding. Studio also checked eight sweep entries and the aggregate character boundary.
- [Assistant budgets](linux/assistant-budgets.json) matched across both Linux hosts. [One-frame trials](linux2/frames.json) tested 124 notebooks on one host in batch and streaming mode with all five limits applied together. Reducing each allowance by one yielded 1,240 refusals. Each was followed by a successful run in a fresh process. These checks do not establish limits for every algorithm, native allocation or interface.
- [141 commands](linux/manual.json) passed in fresh directories. The [current inventory](manual-current.csv) still matches 432 unchanged covered blocks, two separately checked installation changes and [four pending workflows](workflows.json). The Windows archive and recorded CUDA result were checked as controls. Native Windows execution, a fresh SM 110 run, licensed Wolfram output and calibrated instrument traces remain pending. No new acceptance credit.
