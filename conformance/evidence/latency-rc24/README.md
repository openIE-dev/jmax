# JMax rc.24 verification

[Review the windows](https://openie-dev.github.io/jmax/reference/latency.html) · [Reproduce the study](../../../examples/conformance/latency-rc24) · [Inspect all locations](windows.json)

The published Linux x86-64 rc.24 worker ran against the pinned rc.15 control on the same two Framework hosts used for rc.23. The worker requests a 100 microsecond scheduling slice. The default launcher is scored separately. The 1.30× limit, nine windows, four workloads and three input sets are unchanged.

**The worker missed the qualification target.** It cleared 15 of the 17 earlier misses. Two repeated and 29 new misses appeared, leaving 31 overall. All 36 packets and 1,425,600 numerical replies passed the replay checks. The [transition report](changes.json) and [window map](totals.json) preserve every miss.

The moving-peer workload passed 618 windows with the optional worker and 632 with the default launcher. Six failed in both modes. Under additional fixed load the worker passed 647 and the default passed 636. Each mode is scored separately.

Of the 30 moving-peer misses, 22 were on fresh inputs and 19 involved energy harvesting. Both repeated misses occurred on the 32 GB host with fresh harvest inputs in cycle 2, windows 1 and 8. Across both loads, 20 of the 31 misses reached five of the six required pairs. The worker had a higher median engine queue wait than the control in 22 of 31 misses. Queue time alone does not account for every failure.

| CPU load | rc.23 passed | rc.24 passed | Cleared | Repeated | New misses | Pending | Prior misses pending |
|---|---:|---:|---:|---:|---:|---:|---:|
| Two moving peers | 633/648 | 618/648 | 13 | 2 | 28 | 0 | 0 |
| Plus eight fixed peers | 646/648 | 647/648 | 2 | 0 | 1 | 0 | 0 |

Each location retains the same load, input set, machine, cycle, task and window. A miss elsewhere counts even if an earlier miss cleared. Select a measured window in the interactive study for the eleven raw pairs. The score uses the median of the paired ratios. CPU time and scheduler wait totals are descriptive and cannot establish the cause of a miss on their own.

## Host contention

These are stress results on shared computers. The scheduling guard reserved the GPU slot and allowed other CPU work. The timing samples do not establish performance on an idle machine. [Host measurements](environment.json) summarize other processes over the full run. They cannot attribute a delay to a specific process.

| Host | Logical CPUs | Median busy elsewhere | Peak busy elsewhere | Samples |
|---|---:|---:|---:|---:|
| linux | 16 | 14.46 | 15.27 | 237 |
| linux2 | 32 | 29.72 | 31.57 | 259 |

## Breakdown by input set

| Host | Input set | Moving peers | Plus fixed peers |
|---|---|---:|---:|
| linux | original | 106/108 | 108/108 |
| linux | confirm | 104/108 | 108/108 |
| linux | fresh | 98/108 | 108/108 |
| linux2 | original | 107/108 | 107/108 |
| linux2 | confirm | 107/108 | 108/108 |
| linux2 | fresh | 96/108 | 108/108 |

## Misses

| Load | Study | Host | Cycle | Task | Window | Earlier | Current | Pairs met |
|---|---|---|---:|---|---:|---:|---:|---:|
| tier0 | fresh | linux | 3 | harvest | 1 | 0.998× | 5.020× | 4/11 |
| tier0 | fresh | linux2 | 3 | projection | 9 | 0.283× | 4.324× | 4/11 |
| tier0 | fresh | linux | 2 | harvest | 8 | 3.099× | 3.774× | 3/11 |
| tier0 | fresh | linux | 1 | harvest | 6 | 0.792× | 3.635× | 5/11 |
| tier0 | fresh | linux2 | 2 | projection | 3 | 0.345× | 3.292× | 4/11 |
| tier0 | fresh | linux2 | 3 | harvest | 6 | 0.909× | 3.207× | 5/11 |
| tier0 | confirm | linux | 3 | harvest | 9 | 0.515× | 3.010× | 3/11 |
| tier0 | fresh | linux2 | 3 | projection | 8 | 0.376× | 3.008× | 5/11 |
| tier2 | original | linux2 | 2 | harvest | 5 | 0.174× | 2.782× | 5/11 |
| tier0 | fresh | linux2 | 3 | harvest | 8 | 0.363× | 2.645× | 5/11 |
| tier0 | fresh | linux | 2 | projection | 6 | 0.351× | 2.593× | 5/11 |
| tier0 | fresh | linux | 1 | harvest | 1 | 1.017× | 2.491× | 5/11 |
| tier0 | fresh | linux2 | 2 | harvest | 4 | 0.663× | 2.393× | 4/11 |
| tier0 | original | linux | 3 | harvest | 3 | 0.412× | 2.372× | 5/11 |
| tier0 | fresh | linux | 2 | harvest | 1 | 12.535× | 2.271× | 5/11 |
| tier0 | fresh | linux | 1 | harvest | 2 | 0.760× | 2.262× | 5/11 |
| tier0 | confirm | linux | 2 | harvest | 5 | 0.510× | 2.190× | 5/11 |
| tier0 | original | linux | 3 | harvest | 1 | 0.987× | 2.143× | 5/11 |
| tier0 | fresh | linux | 2 | projection | 8 | 1.199× | 2.141× | 4/11 |
| tier0 | fresh | linux2 | 3 | variance | 1 | 0.495× | 2.085× | 5/11 |
| tier0 | fresh | linux2 | 1 | harvest | 9 | 0.554× | 2.072× | 5/11 |
| tier0 | original | linux2 | 2 | harvest | 5 | 1.153× | 2.000× | 4/11 |
| tier0 | confirm | linux2 | 2 | harvest | 1 | 0.888× | 1.961× | 3/11 |
| tier0 | fresh | linux2 | 3 | projection | 6 | 0.817× | 1.909× | 5/11 |
| tier0 | fresh | linux | 3 | harvest | 2 | 0.059× | 1.849× | 4/11 |
| tier0 | confirm | linux | 3 | harvest | 1 | 0.998× | 1.601× | 4/11 |
| tier0 | confirm | linux | 2 | projection | 1 | 0.848× | 1.567× | 5/11 |
| tier0 | fresh | linux2 | 2 | delivery | 7 | 0.638× | 1.485× | 5/11 |
| tier0 | fresh | linux | 1 | harvest | 8 | 0.808× | 1.457× | 5/11 |
| tier0 | fresh | linux2 | 1 | projection | 5 | 0.447× | 1.438× | 5/11 |
| tier0 | fresh | linux2 | 3 | variance | 4 | 0.317× | 1.342× | 5/11 |

## Numerical and workflow checks

Linux ARM64, Linux x86-64, Windows AMD64 and four live browser runs passed [3,472 comparisons](reference-grid.json) against the original MATLAB, Julia, R and Octave exports across 124 cases. Browser checks ran in fresh Chromium contexts at 390 and 1,280 pixels with the network disabled after the workers loaded. Native ARM64 and x86-64 also agreed on 38 symbolic results.

The Windows development binary passed 76 CLI tests and 300 limit refusals across 100 commands. It explicitly declined unsupported isolation and recovered in a clean process. Windows signing and installer acceptance remain open.

On ARM64, eight invalid inputs were each followed by a successful calculation through the CLI, MCP and persistent session. The permission replay used synthetic inputs and confirmed 14 refusals, scoped export and recovery. Seven statistical controls and eleven marker controls passed. The simulated RF comparison used a retained MATLAB export. Participant reviews, a licensed Wolfram run and calibrated instrument measurements remain outstanding.
