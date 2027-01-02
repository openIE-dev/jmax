# JMax rc.25 verification in progress

[Signed Linux preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.25) · [Inspect individual windows](https://openie-dev.github.io/jmax/reference/latency.html) · [Replay the checks](../../../examples/conformance/typed-rc25)

**Performance qualification remains open.** Each load needs all 648 windows to pass. Every rc.24 window retains the same load, host, study, cycle, calculation and position. The optional worker must meet the 1.30× p95 limit in six of eleven paired observations. The default launcher has its own scores. The second host is still collecting data.

| Load | Passed | Observed | Pending | Cleared | Repeated | New misses |
|---|---:|---:|---:|---:|---:|---:|
| tier0 | 318 | 324 | 324 | 16 | 0 | 6 |
| tier2 | 431 | 432 | 216 | 1 | 0 | 1 |

Tier 0 has two moving peers. Tier 2 adds eight fixed peers. An application restart interrupted two unfinished studies before they produced packets. The first host retained all nine completed tier 2 packets and resumed with tier 0. The second host had no completed packets before the restart. The first host CPU record describes the resumed segment.

Both Linux hosts built the same executable and passed install, rollback and reinstall checks. All 100 command examples passed on isolated Linux x86-64 and direct ARM64. The browser and three native configurations passed 3,472 comparisons to retained reference exports. The [history test](linux/history.json) records a known false positive when an incomplete expression produces a diagnostic resembling a credential assignment. Correct the input and restart the session.

The private development build has a separate parser fix. Stable 0.1.33 remains available. Hardware calibration, licensed references, participant evidence, full isolation, platform distribution and independent review remain open.
