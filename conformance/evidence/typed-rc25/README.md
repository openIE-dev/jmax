# JMax rc.25 verification

[Explore every window](https://openie-dev.github.io/jmax/reference/latency.html) · [Reproduce the study](../../../examples/conformance/typed-rc25) · [Download the preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.25)

The optional rc.25 worker passed **632/648** windows with two moving peers and **647/648** with eight additional fixed peers. It cleared 29 of the 31 earlier misses. 2 repeated and 15 new misses appeared, leaving 17 total. Both tests require 648/648. X03 remains open.

## Matched results

Each location is fixed by load, input set, physical host, cycle, calculation and window. The limit is the median of eleven paired p95 ratios at or below 1.30× against the pinned rc.15 control. Each p95 uses 21 replies after four warmups. The rc.25 worker requests a shorter scheduling slice. The default launcher is scored independently. [All 1,296 locations](windows.json) · [Changes from rc.24](changes.json) · [Study totals](totals.json)

| Load | rc.24 worker | rc.25 worker | Default rc.25 | Cleared | Repeated | New |
|---|---:|---:|---:|---:|---:|---:|
| Two moving peers | 618 | 632 | 642 | 28 | 2 | 14 |
| Plus eight fixed peers | 647 | 647 | 644 | 1 | 0 | 1 |

14 of the 17 misses passed five of the six pairs needed for a majority. In 15 misses, median engine CPU time was lower than the control. Engine queue time was higher in 11 misses and client wait was higher in 13. These are overlapping observations across each measured window. They cannot establish the cause of an individual slow reply.

## Collection history

Both Framework hosts built the identical x86-64 executable. The local application restarted after the first host completed all three fixed-load studies. No partial study had emitted a packet. All nine completed packets were retained, including their failures. The first host resumed with moving peers only. On the second host the original fixed-load study completed after restart. The next study stopped at the peer-liveness assertion after 31 of 33 rounds. Its load generators had a 1,500-second safety timer. No packet was scored. For the five remaining studies the generators were given a 3,600-second safety timer and each study had its own slot. The workload, round count, CPU sets, peer counts, per-reply timeout and pass threshold stayed fixed. All 36 complete packets passed raw replay across four modes, including 1,425,600 replies with warmups. These results measure shared systems under contention. [Host observations](environment.json)

| Host | Segment | Completed load | Median other CPUs busy | Incomplete rounds excluded |
|---|---|---|---:|---:|
| linux | Initial | tier2 | 12.97 | 26 |
| linux | Resumed | tier0 | 13.94 | 0 |
| linux2 | Initial | None | 29.43 | 8 |
| linux2 | Resumed | tier2 original | 30.11 | 31 |
| linux2 | Separate slot | tier2 confirm | 29.86 | 0 |
| linux2 | Separate slot | tier2 fresh | 29.53 | 0 |
| linux2 | Separate slot | tier0 original | 30.49 | 0 |
| linux2 | Separate slot | tier0 confirm | 30.18 | 0 |
| linux2 | Separate slot | tier0 fresh | 29.66 | 0 |

## Native and browser checks

- Both Linux x86-64 hosts verified preview installation, rollback, reinstalls and the 100 command entry checks. Linux ARM64 and x86-64 agreed on 38 symbolic outputs. Each rejected 12 unsupported inputs and rejected nine altered records.
- The [reference grid](reference-grid.json) includes 3,968 comparisons across 124 expressions, four retained MATLAB, Octave, Julia and R exports and eight observed configurations. The duplicate build on the second host adds no extra configuration.
- [Direct ARM64](arm64/direct.json) and [isolated x86-64](linux/isolated.json) exercised 100 examples each. Both reduced work, heap and depth separately by one unit, twice. x86-64 also tested withholding file access for 56 examples. The ARM64 host could not initialize Bubblewrap networking. Its direct checks cannot qualify operating system isolation.
- The [isolated session suite](linux/json-limits.json) checked 1,240 budget refusals and recovery. [Multi-edit histories](linux/history.json) add 60 repeated checks across three transcripts, two transports and five budgets. These examples leave full algorithm and foreign allocation coverage open.
- [Notebook and Studio](worker-results.json) ran offline after loading their public workers, at 390 and 1280 pixels. Each repeated eight deterministic resource refusals and valid follow-up calculations twice. These are the deployed browser engines, which have separate versions from the native preview.
- [Apple Silicon](mac-arm64/native-report.json) passed the 124 calculations, 38 symbolic outputs, 1,240 single-expression budget refusals, 60 multi-edit checks and permission checks. The Intel executable passed architecture and ad hoc signature checks only. Neither Mac build has a trusted distribution signature or notarization.
- The [Windows build](windows/native-report.json) passed the numerical controls and [300 limit checks](windows/windows-limits.json). Windows isolation and trusted platform installers remain open. Simulated RF and scripted study controls do not supply calibrated instrument data, a Wolfram execution or human participation.

## Every missed worker window

The ratio and vote count use the eleven paired observations. The timing columns give separate medians in microseconds. Queue times cover the measured edits in each window.

| Load | Set | Host | Cycle | Calculation | Window | Change | Ratio | Pairs met | Control p95 | Worker p95 | Engine wait | Client wait |
|---|---|---|---:|---|---:|---|---:|---:|---:|---:|---:|---:|
| tier0 | confirm | linux2 | 2 | harvest | 1 | Repeated | 4.6433 | 3 | 165.53 | 809.97 | 5155.96 | 2198.11 |
| tier0 | fresh | linux2 | 2 | harvest | 6 | New | 3.0578 | 5 | 122.00 | 607.33 | 3477.99 | 1332.63 |
| tier0 | original | linux2 | 2 | harvest | 5 | Repeated | 2.2770 | 5 | 194.40 | 851.10 | 4583.59 | 2161.22 |
| tier0 | fresh | linux | 2 | harvest | 9 | New | 2.2021 | 5 | 140.09 | 333.74 | 2540.93 | 793.18 |
| tier0 | fresh | linux | 2 | projection | 4 | New | 2.1354 | 5 | 318.88 | 765.10 | 6030.54 | 1455.89 |
| tier0 | fresh | linux | 2 | harvest | 2 | New | 2.0652 | 5 | 138.75 | 695.08 | 3094.30 | 1751.70 |
| tier0 | confirm | linux2 | 1 | harvest | 8 | New | 1.9539 | 4 | 162.79 | 405.69 | 4832.37 | 3432.27 |
| tier0 | fresh | linux2 | 1 | harvest | 5 | New | 1.9120 | 5 | 189.30 | 1346.92 | 4481.29 | 5469.23 |
| tier2 | confirm | linux | 3 | harvest | 4 | New | 1.7913 | 5 | 145.50 | 497.60 | 1960.97 | 4211.08 |
| tier0 | original | linux2 | 1 | harvest | 2 | New | 1.7853 | 5 | 188.55 | 410.20 | 2929.10 | 706.23 |
| tier0 | confirm | linux2 | 2 | projection | 1 | New | 1.7290 | 5 | 381.25 | 753.41 | 5750.76 | 2018.12 |
| tier0 | original | linux2 | 1 | harvest | 1 | New | 1.5889 | 4 | 161.99 | 394.54 | 4842.40 | 2245.20 |
| tier0 | original | linux2 | 3 | projection | 7 | New | 1.5162 | 5 | 438.85 | 647.41 | 4779.29 | 1919.07 |
| tier0 | original | linux | 2 | harvest | 1 | New | 1.5092 | 5 | 186.63 | 991.56 | 6017.11 | 574.89 |
| tier0 | original | linux2 | 2 | harvest | 1 | New | 1.4151 | 5 | 205.63 | 304.25 | 2952.97 | 1527.51 |
| tier0 | fresh | linux | 3 | projection | 1 | New | 1.3825 | 5 | 1391.93 | 1223.41 | 7332.98 | 312.44 |
| tier0 | original | linux | 3 | projection | 1 | New | 1.3090 | 5 | 347.43 | 822.92 | 6445.34 | 631.30 |

## Known limitation

An incomplete expression such as `1+` triggers a false positive in isolated rc.25 diagnostic screening. The session stops with a generic message. Both transports returned 42 on a fresh valid request. See [history checks](linux/history.json).
