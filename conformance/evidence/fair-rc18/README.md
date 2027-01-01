# JMax Linux sessions under CPU contention

[Explore every window](https://openie-dev.github.io/jmax/reference/latency.html) · [Reproduce the checks](../../../examples/conformance/fair-rc18/README.md) · [Raw summary](totals.json)

## Did any misses move?

**Two moving peers** · 639/648 passed. Of the 32 earlier misses, 32 passed and 0 missed again. Another 9 windows missed.

**Two moving peers plus eight fixed peers** · 638/648 passed. Of the 32 earlier misses, 31 passed and 1 missed again. Another 9 windows missed.

Both comparisons use the [previous 32 misses](../startup-rc18/totals.json) as the starting set. The strict target is zero misses anywhere. Keep ready18.py as the default for rc.18. The signed fair18.py is an optional experiment for interactive JSON sessions. A 100 μs scheduling interval is a request to Linux. It does not guarantee a deadline. Each recorded launcher and worker retained the regular scheduling policy and priority. The candidate kept all four CPUs.

| Competition | Inputs | 32 GB | Framework 2 | Combined | Missed again | Other misses | Median | Worst | First reply ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Moving | original | 108/108 | 108/108 | 216/216 | 0 | 0 | 0.172× | 0.989× | 54.9 |
| Moving | confirm | 108/108 | 106/108 | 214/216 | 0 | 2 | 0.158× | 4.356× | 75.7 |
| Moving | fresh | 107/108 | 102/108 | 209/216 | 0 | 7 | 0.454× | 6.085× | 74.2 |
| Fixed + moving | original | 106/108 | 107/108 | 213/216 | 1 | 2 | 0.150× | 2.312× | 320.1 |
| Fixed + moving | confirm | 107/108 | 107/108 | 214/216 | 0 | 2 | 0.130× | 2.964× | 274.3 |
| Fixed + moving | fresh | 105/108 | 106/108 | 211/216 | 0 | 5 | 0.297× | 3.783× | 140.6 |

Each ratio compares rc.18 with pinned rc.15. The score is the median of 11 paired p95 ratios, with 21 measured replies after the initial four replies in each window. The ceiling is 1.30 at full precision. Direct rc.15 is retained as an additional control. First-reply times include launch and are reported separately. The all-new set uses distinct coefficients across every window. The original and alternate sets repeat coefficients across successive windows as before.

## Host continuity

All 32 earlier misses were on Framework 2 (linux2). Its operating system restarted after two completed studies under the heavier load. Their raw records survived. The three alternate score files were empty after the restart. Recomputing from the intact records matched all 36 logged mode and task summaries. The next study had printed two rounds, with no complete packet on disk. It restarted from the beginning. No completed packet was replaced. Host load changed substantially after the restart. Each packet includes CPU pressure readings before and after its study.

The other machine (linux) is a 32 GB Framework replacing unavailable Framework 1. Window identity there means matching tasks and inputs on different hardware. Results from the heavier load are a stress test. Neither panel isolates the effect of the launcher from changing background load.

## Independent numerical replay

All 1,069,200 timed replies agreed with separate [Julia, Octave and R runs](reference/summary.json) spanning 29,700 distinct input pairs per language. The absolute and relative tolerances were each 1e-10. These cover four interactive workloads. Full product equivalence remains open.

## Rust qualification

The [release workspace](workspace19.log) passed 3,160 tests, with two ignored examples. Two Linux telemetry checks initially failed on visible but unreadable energy counters. The final adapter checks all RAPL domains before selecting the backend. An inaccessible counter can now trigger the labelled fallback estimate. The CLI excludes that estimate from measured energy. No counter permissions changed.

An independent build passed 1,041 evaluator tests and 20 telemetry tests on Framework 2. Its first output from a different build layout did not match the release digest. Only the signed archive and the binary pinned in [the package record](stream19.json) are distribution artifacts. The [installer check](installer19.log) includes rollback to 0.1.33 and reinstallation in the separate preview slot.

## Service and workspace checks

- [Streaming preview 19](stream19.json) reserves end-of-input work before any reply. An rc.18 single-frame run of abs(0.4) with 361 work units could emit the answer and exit with a work error. The new build checks both transports, no final newline, LF and CRLF, plus partial progress in two-frame streams. [Native budgets](json-limits.json) include simultaneous input, output, work, depth and heap ceilings for 124 numerical cases, with a separate 64 MiB process address ceiling. Every one-unit deficit is followed by a fresh process. These are separate from the rc.18 latency runs.
- [Two assistant projects](projects.json) used different notebooks with the same filename. Across 24 cycles, unapproved reads failed and the original snapshots stayed fixed until reopening. [Launcher controls](launcher.log) include 100 command entries and 200 rejections.
- [Live browser worker checks](slots.json) loaded Notebook and Studio at 390 and 1280 pixels. After disconnection, all four shared slots were held. Each worker refused a job, then recovered with one slot free. The 40 further refusals cover input limits, private test strings and malformed inputs. This exercises the real workers with synthetic messages.
- [Current inventory](manual-current.csv) matches 432 unchanged blocks, two separately verified installation edits and [four pending workflows](workflows.json). The existing [control checks](workflows.log) include symbolic and simulated RF comparisons. Windows execution, a fresh SM 110 run, a licensed Wolfram reference and independently calibrated instrument traces remain outstanding. The [private study reviewer](study-review.log) checks numerical controls only. Both participant sessions are still needed.

## Window history

The table includes every previous or current miss. Wait times are median cumulative queue time across the 21 measured replies per session, shown separately for the candidate engine including its broker and for the client. They are not per-request latency. See the explorer for the paired control measurements.

| Competition | Inputs | Host | Cycle | Task | Window | Outcome | Ratio | Reply p95 ms | Engine wait ms | Client wait ms |
| --- | --- | --- | ---: | --- | ---: | --- | ---: | ---: | ---: | ---: |
| Moving | original | Framework 2 | 1 | projection | 1 | cleared | 0.950426× | 0.3065 | 2.8630 | 0.7734 |
| Moving | original | Framework 2 | 2 | delivery | 1 | cleared | 0.975523× | 0.3794 | 3.4989 | 0.9171 |
| Moving | original | Framework 2 | 3 | harvest | 1 | cleared | 0.827222× | 0.1878 | 1.8296 | 0.7438 |
| Moving | original | Framework 2 | 3 | harvest | 2 | cleared | 0.097471× | 0.1250 | 1.7480 | 0.7299 |
| Moving | original | Framework 2 | 3 | harvest | 3 | cleared | 0.068456× | 0.0983 | 1.2499 | 0.6750 |
| Moving | original | Framework 2 | 3 | projection | 1 | cleared | 0.830511× | 0.3333 | 3.6387 | 1.1698 |
| Moving | original | Framework 2 | 3 | delivery | 1 | cleared | 0.741926× | 0.3846 | 3.8989 | 1.1064 |
| Moving | confirm | Framework 2 | 1 | harvest | 1 | cleared | 0.742937× | 0.1855 | 1.2848 | 1.0625 |
| Moving | confirm | Framework 2 | 1 | projection | 1 | cleared | 0.793910× | 0.2993 | 2.8959 | 0.9159 |
| Moving | confirm | Framework 2 | 1 | delivery | 1 | cleared | 1.113692× | 0.3458 | 3.1260 | 1.1819 |
| Moving | confirm | Framework 2 | 2 | projection | 3 | cleared | 0.376868× | 0.1747 | 2.5221 | 1.1306 |
| Moving | confirm | Framework 2 | 3 | harvest | 5 | other miss | 4.355879× | 0.6368 | 7.8302 | 3.0828 |
| Moving | confirm | Framework 2 | 3 | harvest | 6 | other miss | 1.470727× | 0.2611 | 3.8340 | 1.4922 |
| Moving | confirm | Framework 2 | 3 | delivery | 1 | cleared | 0.765985× | 0.3813 | 3.2768 | 0.8705 |
| Moving | fresh | 32 GB | 2 | harvest | 1 | other miss | 1.315394× | 0.1386 | 0.9930 | 0.6486 |
| Moving | fresh | Framework 2 | 1 | harvest | 2 | cleared | 0.357749× | 0.6156 | 5.6590 | 2.7531 |
| Moving | fresh | Framework 2 | 1 | harvest | 3 | cleared | 0.527466× | 0.2037 | 2.7081 | 1.1114 |
| Moving | fresh | Framework 2 | 1 | harvest | 4 | other miss | 1.841821× | 0.6879 | 5.8127 | 2.6576 |
| Moving | fresh | Framework 2 | 1 | harvest | 9 | other miss | 5.226039× | 0.8651 | 9.2064 | 3.7456 |
| Moving | fresh | Framework 2 | 1 | projection | 1 | cleared | 1.151593× | 0.5562 | 6.2264 | 1.1643 |
| Moving | fresh | Framework 2 | 1 | projection | 2 | other miss | 2.766543× | 0.7947 | 7.2704 | 3.4615 |
| Moving | fresh | Framework 2 | 1 | projection | 3 | cleared | 0.602619× | 1.4676 | 5.8428 | 2.6066 |
| Moving | fresh | Framework 2 | 1 | projection | 8 | cleared | 0.447076× | 0.3206 | 4.1703 | 1.8974 |
| Moving | fresh | Framework 2 | 1 | delivery | 3 | cleared | 0.206707× | 0.3322 | 2.8654 | 0.8744 |
| Moving | fresh | Framework 2 | 1 | delivery | 5 | cleared | 0.901090× | 1.2727 | 7.8991 | 3.0422 |
| Moving | fresh | Framework 2 | 1 | delivery | 6 | cleared | 0.634233× | 1.1921 | 7.7516 | 2.0724 |
| Moving | fresh | Framework 2 | 2 | harvest | 1 | other miss | 6.085009× | 0.9117 | 6.3775 | 2.1908 |
| Moving | fresh | Framework 2 | 2 | harvest | 5 | cleared | 0.960661× | 0.3352 | 2.4136 | 0.9651 |
| Moving | fresh | Framework 2 | 2 | harvest | 7 | other miss | 2.708032× | 0.8407 | 5.1466 | 2.5852 |
| Moving | fresh | Framework 2 | 2 | projection | 1 | cleared | 0.606350× | 0.3552 | 3.5639 | 0.9761 |
| Moving | fresh | Framework 2 | 2 | delivery | 4 | cleared | 0.528724× | 0.8420 | 8.1913 | 3.6050 |
| Moving | fresh | Framework 2 | 2 | delivery | 8 | cleared | 0.879082× | 0.7584 | 5.2055 | 1.4845 |
| Moving | fresh | Framework 2 | 3 | harvest | 6 | cleared | 0.650831× | 0.1539 | 1.8400 | 1.1446 |
| Moving | fresh | Framework 2 | 3 | harvest | 7 | cleared | 0.789727× | 0.1412 | 1.7193 | 0.8117 |
| Moving | fresh | Framework 2 | 3 | projection | 3 | cleared | 0.252432× | 0.2753 | 2.7116 | 0.9154 |
| Moving | fresh | Framework 2 | 3 | projection | 6 | cleared | 0.297087× | 0.3154 | 2.6379 | 0.8275 |
| Moving | fresh | Framework 2 | 3 | projection | 8 | other miss | 1.429140× | 1.0944 | 8.9868 | 3.2564 |
| Moving | fresh | Framework 2 | 3 | projection | 9 | cleared | 0.870596× | 0.2863 | 3.5621 | 0.9211 |
| Moving | fresh | Framework 2 | 3 | delivery | 4 | cleared | 0.161495× | 0.3213 | 4.0856 | 0.9298 |
| Moving | fresh | Framework 2 | 3 | delivery | 8 | cleared | 0.743478× | 1.0973 | 5.7956 | 2.2041 |
| Moving | fresh | Framework 2 | 3 | variance | 4 | cleared | 0.301250× | 0.4924 | 3.0430 | 1.1864 |
| Fixed + moving | original | 32 GB | 2 | harvest | 1 | other miss | 1.531612× | 0.4435 | 4.0917 | 2.2788 |
| Fixed + moving | original | 32 GB | 2 | harvest | 4 | other miss | 2.311956× | 0.3791 | 3.0711 | 1.5379 |
| Fixed + moving | original | Framework 2 | 1 | projection | 1 | repeated | 1.324396× | 4.8994 | 27.3176 | 7.7288 |
| Fixed + moving | original | Framework 2 | 2 | delivery | 1 | cleared | 0.877111× | 6.5394 | 37.6101 | 9.2752 |
| Fixed + moving | original | Framework 2 | 3 | harvest | 1 | cleared | 0.574492× | 1.8869 | 20.4126 | 6.9504 |
| Fixed + moving | original | Framework 2 | 3 | harvest | 2 | cleared | 0.143227× | 0.9278 | 8.1099 | 5.2815 |
| Fixed + moving | original | Framework 2 | 3 | harvest | 3 | cleared | 0.231997× | 1.2545 | 4.0956 | 7.4324 |
| Fixed + moving | original | Framework 2 | 3 | projection | 1 | cleared | 0.683973× | 5.9487 | 33.8426 | 11.4340 |
| Fixed + moving | original | Framework 2 | 3 | delivery | 1 | cleared | 0.632431× | 6.6471 | 34.6621 | 9.1290 |
| Fixed + moving | confirm | 32 GB | 3 | harvest | 2 | other miss | 1.688011× | 0.6164 | 2.4337 | 1.4242 |
| Fixed + moving | confirm | Framework 2 | 1 | harvest | 1 | cleared | 0.706142× | 1.3863 | 7.3901 | 4.4881 |
| Fixed + moving | confirm | Framework 2 | 1 | harvest | 4 | other miss | 2.963851× | 1.0617 | 3.9630 | 5.3359 |
| Fixed + moving | confirm | Framework 2 | 1 | projection | 1 | cleared | 0.742446× | 6.0837 | 34.8224 | 9.0513 |
| Fixed + moving | confirm | Framework 2 | 1 | delivery | 1 | cleared | 0.971527× | 8.2003 | 51.5971 | 15.5310 |
| Fixed + moving | confirm | Framework 2 | 2 | projection | 3 | cleared | 0.263288× | 0.9353 | 3.9980 | 3.3639 |
| Fixed + moving | confirm | Framework 2 | 3 | delivery | 1 | cleared | 0.546831× | 5.8624 | 34.5227 | 6.9071 |
| Fixed + moving | fresh | 32 GB | 1 | harvest | 2 | other miss | 1.375489× | 0.5040 | 4.0825 | 2.3299 |
| Fixed + moving | fresh | 32 GB | 2 | harvest | 3 | other miss | 1.302050× | 0.1726 | 3.9717 | 1.8291 |
| Fixed + moving | fresh | 32 GB | 3 | harvest | 1 | other miss | 1.553385× | 0.3165 | 3.9976 | 1.4869 |
| Fixed + moving | fresh | Framework 2 | 1 | harvest | 2 | cleared | 0.865133× | 0.0991 | 2.4463 | 1.2198 |
| Fixed + moving | fresh | Framework 2 | 1 | harvest | 3 | cleared | 0.925648× | 0.1002 | 2.7812 | 1.2399 |
| Fixed + moving | fresh | Framework 2 | 1 | projection | 1 | cleared | 0.182364× | 0.2743 | 4.9663 | 2.9598 |
| Fixed + moving | fresh | Framework 2 | 1 | projection | 3 | cleared | 0.310195× | 0.8605 | 7.0647 | 2.8588 |
| Fixed + moving | fresh | Framework 2 | 1 | projection | 7 | other miss | 3.607431× | 0.9916 | 7.3142 | 3.0252 |
| Fixed + moving | fresh | Framework 2 | 1 | projection | 8 | cleared | 0.210553× | 0.9917 | 5.7000 | 3.0628 |
| Fixed + moving | fresh | Framework 2 | 1 | delivery | 3 | cleared | 0.308535× | 1.1986 | 6.3671 | 3.3272 |
| Fixed + moving | fresh | Framework 2 | 1 | delivery | 5 | cleared | 0.136492× | 0.9927 | 6.7319 | 3.1411 |
| Fixed + moving | fresh | Framework 2 | 1 | delivery | 6 | cleared | 0.273307× | 0.9720 | 5.5641 | 3.3187 |
| Fixed + moving | fresh | Framework 2 | 2 | harvest | 5 | cleared | 0.596257× | 0.0911 | 2.2622 | 1.3859 |
| Fixed + moving | fresh | Framework 2 | 2 | projection | 1 | cleared | 0.268149× | 0.8324 | 5.6607 | 2.9599 |
| Fixed + moving | fresh | Framework 2 | 2 | projection | 7 | other miss | 3.783179× | 0.8279 | 5.9474 | 3.3430 |
| Fixed + moving | fresh | Framework 2 | 2 | delivery | 4 | cleared | 0.217322× | 0.6931 | 5.3092 | 3.2234 |
| Fixed + moving | fresh | Framework 2 | 2 | delivery | 8 | cleared | 0.458877× | 0.9045 | 6.1597 | 3.3128 |
| Fixed + moving | fresh | Framework 2 | 3 | harvest | 6 | cleared | 1.081360× | 0.0986 | 3.2621 | 1.2281 |
| Fixed + moving | fresh | Framework 2 | 3 | harvest | 7 | cleared | 1.075904× | 0.1103 | 2.8308 | 1.8264 |
| Fixed + moving | fresh | Framework 2 | 3 | projection | 3 | cleared | 0.062340× | 0.1977 | 4.5078 | 3.0458 |
| Fixed + moving | fresh | Framework 2 | 3 | projection | 6 | cleared | 0.307730× | 0.8247 | 6.6757 | 2.7849 |
| Fixed + moving | fresh | Framework 2 | 3 | projection | 9 | cleared | 0.315747× | 0.2896 | 5.7690 | 3.2725 |
| Fixed + moving | fresh | Framework 2 | 3 | delivery | 4 | cleared | 0.270915× | 0.9032 | 8.0330 | 3.1498 |
| Fixed + moving | fresh | Framework 2 | 3 | delivery | 8 | cleared | 0.485867× | 1.0072 | 8.6133 | 3.8748 |
| Fixed + moving | fresh | Framework 2 | 3 | variance | 4 | cleared | 0.192955× | 0.9787 | 6.0384 | 3.1209 |
