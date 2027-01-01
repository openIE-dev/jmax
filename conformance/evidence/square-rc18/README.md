# Linux session results · 1 January 2027

**With Linux scheduling, rc.18 passed 216/216 original, 216/216 alternate and 216/216 all-new latency comparisons.** The release provides two signed launchers. Use ready18.py to leave CPU selection to Linux. The optional placed18.py samples load at startup. Use the same policy for the complete set of tests.

[Linux release](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.18) · [Install](https://openie-dev.github.io/jmax/install.html#linux-square-preview) · [Reproduce](../../../examples/conformance/square-rc18/README.md) · [Scores](totals.json)

| Policy | Inputs | Framework 1 | Framework 2 | Total | Median ratio | Worst ratio |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Linux scheduling | original | 108/108 | 108/108 | 216/216 | 0.1383 | 1.0047 |
| Linux scheduling | confirm | 108/108 | 108/108 | 216/216 | 0.1219 | 1.0553 |
| Linux scheduling | fresh | 108/108 | 108/108 | 216/216 | 0.4253 | 1.1235 |
| Startup placement | original | 108/108 | 105/108 | 213/216 | 0.7033 | 5.3151 |
| Startup placement | confirm | 108/108 | 108/108 | 216/216 | 0.7842 | 1.0582 |
| Startup placement | fresh | 108/108 | 108/108 | 216/216 | 0.9461 | 1.0424 |

Every ratio is the median of eleven paired p95 ratios against the CPU-selected rc.15 control. The 1.30 ceiling applies to each of four workloads in every window. Each study covers three consecutive cycles of nine moving-load windows on each of two hosts. Two competing processes rotate over four physical cores. Each study starts a new pair. The 36 raw packets include both control modes, with 1,069,200 checked numerical replies. Competing jobs varied between runs, so timing is specific to these hosts and individual runs. The data cannot establish a causal advantage for one scheduler under every load.

Original and alternate repeat 25 inputs after the first window, using disjoint sequences. Fresh uses 7,425 unique inputs per task and host in each mode. The previous [rc.17 study](../session-rc17/README.md) used the same scoring and vectors.

## Previously missed windows under Linux scheduling

| Framework | Task | Cycle | Window | Original | Alternate | Fresh |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | projection | 1 | 5 | 0.3552 | 0.3134 | 0.9139 |
| 1 | delivery | 3 | 5 | 0.2120 | 0.2112 | 0.8565 |
| 1 | variance | 1 | 8 | 0.1126 | 0.1117 | 0.4160 |
| 1 | variance | 3 | 4 | 0.1140 | 0.1178 | 0.4188 |
| 2 | projection | 1 | 9 | 0.3677 | 0.4173 | 0.8381 |
| 2 | projection | 3 | 5 | 0.3604 | 0.3614 | 0.8469 |

### All misses in the new runs

Each item names its input set. The prefix free indicates the Linux scheduler. The remaining items used the startup selector.

- original · Framework 2, cycle 3, harvest, window 8 · 5.3151×
- original · Framework 2, cycle 3, variance, window 4 · 1.3775×
- original · Framework 2, cycle 3, variance, window 8 · 1.3776×

## What changed in Rust

When a numeric range is raised to a literal power of exactly two, the scalar plan computes the base once and multiplies its value by itself. Dynamic exponents and other powers retain the general implementation. All 72 tested groups agreed with independent summation and their earlier answers across 216 expressions per path. Other power implementations can round differently. Three execution paths preserved the earlier 144 reference values and the 83 mixed history responses. A fresh target reproduced the Linux executable. Framework 1 passed 3,159 workspace tests with two ignored examples. Framework 2 passed 1,041 library tests. Both hosts built the same archive and tested rollback and reinstallation.

## Assistant and notebook boundaries

All 124 isolated notebook cases matched the retained MATLAB, Julia, R and Octave controls. Both hosts reproduced exact simultaneous work, depth, live Rust heap, input and output thresholds. Withholding the approved file or the notebook tool independently prevented access. The assistant notebook tool returned the exact native responses on both batch and streaming paths after restoring the grants. Five range lengths also passed repeated work, depth and heap boundary checks using the assistant calculator.

The simpler calculator accepted 99 of 124 expressions. For these 25 examples use the notebook tool with an explicit read grant. They remain visible in the [calculator results](linux/assistant.json).

`accuracy`, `convolve`, `copy`, `cumsum`, `diff`, `flatten`, `len`, `mask`, `max_drawdown`, `mse_loss`, `ndims`, `npv`, `shape`, `size`, `smith_gamma`, `smith_sphere`, `softmax`, `spmv`, `syntax/compound`, `syntax/conditional`, `syntax/fn`, `syntax/let`, `syntax/plot value`, `to_matrix`, `unique`

These controls do not complete foreign memory accounting, all browser paths or every assistant workflow. The [four outstanding native and measurement workflows](workflows.json) match the current documentation by content. Archived or synthetic controls remain separate from original Windows, CUDA, Wolfram and instrument observations. The acceptance score remains 108/120.
