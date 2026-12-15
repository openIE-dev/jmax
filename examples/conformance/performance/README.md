# Interactive performance protocol v1

Compare JMax 0.1.33 with 0.1.32, Julia 1.11.9, R 4.5.2 and GNU Octave 11.1.0 on Linux x86-64. This study covers complete expression edits in persistent command-line processes. Performance depends on the runtime, expression implementation, parser and text transport. The times include all four. Avoid using these numbers to rank compiled kernels, production devices, other toolboxes or GPUs.

## Frozen before measurement

[budget.json](budget.json) declares the limits. For every workload, pair each candidate process with the adjacent baseline process in its round. Divide candidate by baseline for each metric. Take the median of eleven ratios. Any excess rejects the entire comparison, even if other workloads improve. A failure must remain visible until investigated. Do not delete slow samples, substitute repeats or change the policy after collecting times.

| Metric in one process | Maximum ratio |
|---|---:|
| Spawn to first answer, file caches allowed | 1.25 |
| Median warm reply | 1.15 |
| Nearest-rank 95th percentile of warm replies | 1.30 |
| Resident high-water mark before process exit | 1.10 |

These are project regression limits. Warm median has the tightest time allowance because it measures sustained edits. Startup and tail allow more scheduling variation. Peak memory is per worker, excluding the client. Reject incorrect results, missing records or changed test inputs independently of speed. Absolute and relative tolerances are both 1e-10. Values below a ratio of one favor the candidate. Comparisons to other runtimes are descriptive. Never average different workloads into a winner.

## Tasks

| Edit | Result checked independently |
|---|---|
| Vary peak watts over 1,440 one-minute samples of a synthetic half-sine | Watt-hours checked using the finite sine sum |
| Change the frequency of two tones separated by 0.25 radians over 4,096 samples | Normalized in-phase projection equals cos(0.25) |
| Change a spatial gradient in loss across 8,192 sites with three independent attempts | Mean delivery probability checked by the sum of cubes |
| Recalibrate 16,384 evenly spaced samples | Sample variance around a supplied center checked by the arithmetic progression identity |

All inputs are deterministic. The edit index runs from 0 to 274 for each engine and task. The client builds each expression before timing. Both JMax binaries receive identical JSON replacements. Julia, Octave and R evaluate equivalent vector expressions through line-oriented adapters. Each worker returns a scalar. Timing stops at receipt of the line, before Python checks the answer. The first request measures a new process. Three further edits are excluded from warm timings. All 21 remaining edits count. Alternate the order of the two JMax processes between rounds and rotate them among the references. Report each engine's median of process metrics separately from the median of paired ratios. No page-cache flush, idle-host guarantee or energy comparison is implied.

## Run

Use a Linux x86-64 host with CPU 8 available, Docker, Python 3.11+ and the x86-64 GNU/Linux releases of [0.1.32](https://github.com/openIE-dev/jmax/releases/tag/v0.1.32) and [0.1.33](https://github.com/openIE-dev/jmax/releases/tag/v0.1.33). Verify the release hashes and place the extracted binaries at `./jmax32` and `./jmax33`. Set `julia_home` to the extracted Julia directory and `IMAGE` to a local image containing Python 3, Rscript and octave-cli at their standard paths. The worker container is read-only, network-disabled and limited to CPU 8. The test harness runs only its fixed generated expressions. Do not feed arbitrary source to the adapters.

```sh
python3 test_gate.py
sh run.sh --smoke
sh run.sh > raw.json && python3 gate.py raw.json > report.json
```

The last command must exit zero. Review `regressions` when it exits one. Keep the raw output with the report. To assess a subsequent release, put the approved baseline at `./jmax32` and the new candidate at `./jmax33`. Review the recorded version strings and hashes before accepting a new pair. A new budget requires a new protocol version.
