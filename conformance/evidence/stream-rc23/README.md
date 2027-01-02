# JMax rc.23 under CPU contention

[Explore the measured windows](https://openie-dev.github.io/jmax/reference/latency.html) · [Compare every prior miss](changes.json) · [Repeat the checks](../../../examples/conformance/stream-rc23/README.md)

The updated notebook checks each input against the same set of sensitive-content rules in one scan. Both Linux x86-64 builders produced the same executable. The original workloads, control, four permitted cores, priority and 1.30 threshold are unchanged. These are observations on shared machines. They do not establish a hard real-time guarantee.

| CPU load | Worker | Default | Previous misses cleared | Repeated | New |
|---|---:|---:|---:|---:|---:|
| Two moving peers | 633/648 | 640/648 | 15 | 3 | 12 |
| Plus eight fixed peers | 646/648 | 643/648 | 10 | 0 | 2 |

Previous refers to the [rc.21 worker study](../worker-rc21/README.md). Each window is identified by load, input set, host, cycle, task and window number. The default column uses the same rc.23 binary with normal scheduling. No winning mode was selected after observing individual windows.

Each window uses the median of 11 paired ratios of p95 reply times. Each p95 uses 21 timed replies after four warmups. The 36 raw packets include 1,425,600 numerical replies across four modes. The replay checks the inputs, values, scheduling and recomputed scores against the retained observations.

The moving-load run on the second host was interrupted before it saved a scored packet. Its full set restarted with the same inputs. Additional verification jobs ran on separate cores of that shared host. No completed score was replaced.

## Which version to use

Use rc.24 for Linux scripting. On rc.23, 36 commands printed an error for a missing file grant but returned success. The [rc.24 comparison](status24/refusals.json) checks all 100 isolated examples, 600 budget refusals and 56 missing grants. The [installer checks](status24/lifecycle.json) and [reference checks](comparisons.json) cover the corrected build. Only rc.23 was timed in this study. Both builds are previews.

## Where time went

The CPU column compares the median ratio of worker CPU time to the prior worker at the same window. The last column is the worst paired latency ratio against the pinned rc.15 control. A value below one favors the new build.

| Peers | Task | Passed | CPU vs previous | Worst vs control |
|---|---|---:|---:|---:|
| 2 | Harvest | 157/162 | 0.771× | 12.535× |
| 2 | Projection | 154/162 | 0.752× | 2.716× |
| 2 | Delivery | 160/162 | 0.773× | 2.749× |
| 2 | Variance | 162/162 | 0.793× | 1.135× |
| 10 | Harvest | 160/162 | 0.809× | 2.743× |
| 10 | Projection | 162/162 | 0.901× | 1.027× |
| 10 | Delivery | 162/162 | 0.903× | 0.665× |
| 10 | Variance | 162/162 | 0.948× | 0.884× |

### Outstanding windows

Times below are median milliseconds per 25-reply window, shown as worker / control. Engine CPU and runnable wait are summed over the process group. The client column is time the caller waited to run. These counters describe scheduling pressure and cannot by themselves identify the cause of a single slow reply.

| Peers | Input set, host, cycle, task, window | Status | Ratio | Engine CPU | Engine wait | Client wait |
|---|---|---|---:|---:|---:|---:|
| 2 | confirm, linux2, 2, projection, 1 | new | 2.716× | 4.760 / 5.726 | 7.308 / 4.707 | 1.702 / 1.143 |
| 2 | fresh, linux, 1, projection, 7 | new | 1.568× | 4.306 / 5.536 | 5.022 / 5.531 | 1.308 / 1.747 |
| 2 | fresh, linux, 1, projection, 9 | new | 2.618× | 4.332 / 5.608 | 6.601 / 6.048 | 2.362 / 1.490 |
| 2 | fresh, linux, 2, harvest, 1 | new | 12.535× | 1.767 / 2.337 | 19.625 / 3.085 | 2.087 / 0.520 |
| 2 | fresh, linux, 2, harvest, 6 | new | 6.506× | 1.722 / 2.280 | 18.727 / 2.396 | 1.365 / 0.721 |
| 2 | fresh, linux, 2, harvest, 8 | new | 3.099× | 1.681 / 2.278 | 5.684 / 4.773 | 1.476 / 0.700 |
| 2 | fresh, linux, 3, delivery, 4 | repeated | 2.749× | 3.141 / 7.217 | 19.024 / 7.332 | 1.838 / 1.417 |
| 2 | fresh, linux, 3, delivery, 6 | new | 1.412× | 3.034 / 7.118 | 5.148 / 5.459 | 0.920 / 2.163 |
| 2 | fresh, linux, 3, projection, 5 | new | 2.006× | 4.332 / 5.622 | 16.459 / 5.763 | 4.126 / 0.734 |
| 2 | fresh, linux2, 1, projection, 2 | new | 1.442× | 4.806 / 5.968 | 8.890 / 3.552 | 2.551 / 2.169 |
| 2 | fresh, linux2, 2, harvest, 6 | new | 2.789× | 2.175 / 2.560 | 3.564 / 2.593 | 1.098 / 0.998 |
| 2 | fresh, linux2, 2, projection, 1 | repeated | 1.560× | 5.323 / 5.796 | 3.992 / 2.781 | 1.622 / 2.390 |
| 2 | fresh, linux2, 3, projection, 4 | new | 1.668× | 4.555 / 5.738 | 7.437 / 7.107 | 2.814 / 1.260 |
| 2 | original, linux, 1, harvest, 3 | new | 1.498× | 1.077 / 2.286 | 3.423 / 1.939 | 0.766 / 1.479 |
| 2 | original, linux, 1, projection, 1 | repeated | 1.398× | 4.569 / 5.680 | 10.468 / 7.048 | 3.139 / 2.993 |
| 10 | fresh, linux2, 3, harvest, 6 | new | 1.358× | 2.039 / 2.662 | 6.349 / 3.729 | 6.121 / 6.857 |
| 10 | original, linux2, 1, harvest, 1 | new | 2.743× | 1.922 / 2.757 | 4.015 / 5.880 | 6.814 / 3.565 |

## Native checks and limits

The [native results](comparisons.json) cover 124 cases on ARM64 and both x86-64 hosts, compared with four retained exports per host. On each x86-64 host the same cases also ran in isolation with exact input, output, work, depth and heap limits. Each transport rejected all 620 one-unit deficits. Recovery used a new process. The [ARM64 direct controls](arm64/native.json) cover 100 commands and three budgets. Unmetered external work, other algorithms and browser execution remain separate questions.

Each Linux x86-64 installer exercised 100 isolated entries, 200 early refusals, four protocol recoveries and a modified binary. The [archive inventory](distribution.json) covers four signed preview downloads. macOS notarization and Intel testing, and a Windows platform-signed installer lifecycle, remain open.

The [statistical](arm64/science-result.json) and [design](arm64/marker-result.json) examples are automated controls. There are no participant records. The [RF comparison](arm64/rf-study.json) uses a simulated one-port fixture and retained MATLAB output. The [integral study](arm64/arm-integrals.json) checks 38 exact results. Neither supplies the missing calibrated measurements or licensed Wolfram export. The [workflow queue](../worker-rc21/reviewed.json) remains at 436 of 438 archived blocks.

The ledger retains 108 of 120 criteria. [Signed evidence](manifest.json) covers the records and reproduction scripts. Independent acceptance remains pending.
