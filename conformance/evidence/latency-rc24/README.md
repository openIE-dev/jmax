# JMax rc.24 verification

[Review the windows](https://openie-dev.github.io/jmax/reference/latency.html) · [Reproduce the study](../../../examples/conformance/latency-rc24) · [Inspect all locations](windows.json)

The published Linux x86-64 rc.24 worker ran against the pinned rc.15 control on the same two Framework hosts used for rc.23. The worker requests a 100 microsecond scheduling slice. The default launcher is scored separately. The 1.30× limit, nine windows, four workloads and three input sets are unchanged.

**In progress.** This snapshot contains 108 of 1,296 measured windows. A pending window contributes no pass.

| CPU load | rc.23 passed | rc.24 passed | Cleared | Repeated | New misses | Pending | Prior misses pending |
|---|---:|---:|---:|---:|---:|---:|---:|
| Two moving peers | 633/648 | 0/648 | 0 | 0 | 0 | 648 | 15 |
| Plus eight fixed peers | 646/648 | 107/648 | 1 | 0 | 1 | 540 | 1 |

Each location retains the same load, input set, machine, cycle, task and window. A miss elsewhere counts even if an earlier miss cleared. Select a measured window in the interactive study for the eleven raw pairs. The score uses the median of the paired ratios. CPU time and scheduler wait totals are descriptive and cannot establish the cause of a miss on their own.

## Misses

| Load | Study | Host | Cycle | Task | Window | Earlier | Current | Pairs met |
|---|---|---|---:|---|---:|---:|---:|---:|
| tier2 | original | linux2 | 2 | harvest | 5 | 0.174× | 2.782× | 5/11 |

## Numerical and workflow checks

Both native Linux builds and the four live browser runs passed [2,976 comparisons](reference-grid.json) against the original MATLAB, Julia, R and Octave exports across 124 cases. Browser checks ran in fresh Chromium contexts at 390 and 1,280 pixels with the network disabled after the workers loaded. Native ARM64 and x86-64 also agreed on 38 symbolic results.

On ARM64, eight invalid inputs were each followed by a successful calculation through the CLI, MCP and persistent session. The permission replay used synthetic inputs and confirmed 14 refusals, scoped export and recovery. Seven statistical controls and eleven marker controls passed. The simulated RF comparison used a retained MATLAB export. Participant reviews, a licensed Wolfram run and calibrated instrument measurements remain outstanding.
