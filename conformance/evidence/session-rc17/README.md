# JMax Linux session study · 1 January 2027

**With CPU placement the Linux session preview passed 216/216 original, 216/216 alternate and 214/216 all-new latency comparisons under moving load.** The four misses in the [previous study](../pressure-rc16/README.md) all cleared. The original and alternate runs each test the entire grid. Every miss from either policy appears below.

[Signed release](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.17) · [Installation](https://openie-dev.github.io/jmax/install.html#linux-session-preview) · [Reproduction](../../../examples/conformance/session-rc17/README.md) · [Totals](totals.json)

| Launcher | Input sequence | Framework 1 | Framework 2 | Passed | Median ratio | Worst ratio |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Startup placement | Original edits | 108/108 | 108/108 | 216/216 | 0.3885 | 1.0250 |
| Startup placement | Alternate edits | 108/108 | 108/108 | 216/216 | 0.3753 | 1.0856 |
| Startup placement | All-new edits | 106/108 | 108/108 | 214/216 | 0.8695 | 2.2880 |
| Linux scheduling | Original edits | 107/108 | 108/108 | 215/216 | 0.2300 | 4.3941 |
| Linux scheduling | Alternate edits | 108/108 | 108/108 | 216/216 | 0.2345 | 1.2401 |
| Linux scheduling | All-new edits | 107/108 | 108/108 | 215/216 | 0.8145 | 2.9222 |

The ratio compares the candidate p95 with the CPU-selected rc.15 control. Each window uses the median of eleven paired ratios. The original 1.30 ceiling applies independently to every task, cycle and window. Each row covers 2 hosts × 3 cycles × 4 workloads × 9 windows. A cycle contains 132 sessions including the pinned and unpinned controls. Each session has 225 answers. The 36 packets contain 1,069,200 checked replies. Each study kept two peers busy across four physical cores, rotating the busy pair between windows. Other host work varied. The two launchers ran in separate trials, so the data cannot isolate a causal effect of placement or guarantee future timing.

## What changed

The native session can reuse 64 successful pure numeric range sums. It compares all bounds, ordered operations, operands and literal bits. A hit still pays the work and iteration charges. Ordinary scheduling first missed a projection window with elevated run-queue wait. The second launcher uses the same startup CPU sampling policy as the pinned control, including its fallback when the counters show no suitable CPU. It chose a single CPU in 32 of 1,188 sessions on Framework 1 and 350 on Framework 2. Median first-answer times across task and cycle medians were 85.86 and 69.14 ms, compared with 58.33 and 38.46 ms using Linux scheduling.

The original and alternate sessions each return to 25 earlier inputs after the first window. Alternate edits use a disjoint range. The fresh study changes every input across all nine windows, with 7,425 different inputs per workload and host for each mode. Use that row when evaluating new sweeps. The two peer processes and all three execution modes were included in each trial.

### All misses

- original · Framework 1, cycle 1, projection, window 1 · 4.3941×
- fresh · Framework 1, cycle 3, projection, window 8 · 2.9222×
- localfresh · Framework 1, cycle 1, variance, window 8 · 1.8816×
- localfresh · Framework 1, cycle 3, variance, window 4 · 2.2880×

## Correctness and resource costs

Framework 1 passed 3,158 Rust tests with two ignored examples. Framework 2 rebuilt the same executable in a temporary empty target and passed 1,040 library tests. An initial test tried an infinite capture that was rejected before evaluation. The corrected test starts with a finite capture and checks failure during arithmetic. Both hosts built identical archives and verified installation, rollback and reinstallation.

On each host, 144 expressions preserved their f64 bits on three paths. All 83 session frames matched rc.16 across direct, isolated batch and isolated streaming modes, including eviction, reset, changed operands, error and recovery. A doubled sum required 22,066 work units in both versions.

All 124 fixed notebooks passed on each host with five simultaneous limits. The three computed thresholds (work, call depth and live Rust heap bytes) matched across hosts. Repeated deficits of one unit were refused with no result. Separate runs withheld the input file and reduced each byte limit. Native and browser outputs matched the retained MATLAB, Julia, R and Octave controls. These results cover the named notebook path. Broader CLI, browser, assistant, foreign allocation and permission coverage remains open.

## External workflows

The [reconciled queue](workflows.json) locates all four outstanding blocks by content in the current manual. [Control checks](workflow-controls.log) covered the Windows archive, archived CUDA report, symbolic exporter and synthetic RF inputs. Original native execution, new GPU measurements, licensed Wolfram output and calibrated measurements are pending. The tracker counts 434 of 438 archived blocks and 108 of 120 accepted criteria.
