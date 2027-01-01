# Sustained Linux sessions and notebook limits · 1 January 2027

**212 of 216 sustained latency checks passed.** All four previously missed windows stayed inside budget across three consecutive cycles. Four other comparisons exceeded 1.30× the pinned control. X03 remains open. [Review the previous study](../latency-rc16/README.md) · [Run the comparisons](../../../examples/conformance/pressure-rc16/README.md) · [Install the signed launcher](https://openie-dev.github.io/jmax/install.html#linux-range-preview).

## Rebuild and execution

Framework 2 [rebuilt the Linux executable from source](linux2/rebuild.log) with Rust 1.100.0 and the frozen dependencies. Its SHA-256 matched the released rc.16 executable. All 1,039 library tests passed. The original build host had already passed 3,157 workspace tests. This establishes a second Linux build of the executable. Other platforms and independent product qualification remain open.

The optional ready.py launcher loads the execution path alone, verifies the installed rc.16 executable and retains its isolated runner. Median first response across 12 task and cycle medians per machine was 49.37 ms and 94.41 ms. Corresponding unpinned rc.15 controls were 64.11 ms and 113.75 ms. This comparison includes both version and launcher differences. The workloads shared hosts with other jobs.

## Timing under moving load

| Configuration | Framework 1 | Framework 2 | Total |
| --- | ---: | ---: | ---: |
| Short ordinary run | 36/36 | 36/36 | 72/72 |
| Startup CPU selection | 36/36 | 35/36 | 71/72 |
| Continuous ordinary launch | 106/108 | 106/108 | 212/216 |
| Experimental 2 ms scheduling slice | 106/108 | 106/108 | 212/216 |

The release retains ordinary scheduling. The CPU selector increased median startup on both hosts. Requesting a 2 ms scheduling slice left the sustained miss count unchanged. Each sustained comparison used two moving competing processes for the full 33 rounds. The original budget, controls, four tasks, nine windows, 25 edits per window and 11 paired rounds per cycle are unchanged. Each new cycle uses different physical inputs. Replayed 475,200 numerical replies across eight runs on two machines, including both controls. Every reply matched its independent formula.

| Ordinary launch miss | Cycle | Window | Ratio |
| --- | ---: | ---: | ---: |
| [Framework 1 projection](linux/cycle0.score.json) | 1 | 5 | 1.345 |
| [Framework 1 delivery](linux/cycle2.score.json) | 3 | 5 | 1.706 |
| [Framework 2 projection](linux2/cycle0.score.json) | 1 | 9 | 4.804 |
| [Framework 2 projection](linux2/cycle2.score.json) | 3 | 5 | 1.473 |

All windows in the second cycle passed. The direct unpinned rc.15 control also missed four sustained windows. These comparisons do not establish a hard latency guarantee. Raw packets are stored as gzip JSON. Score arrays retain median p95, then engine and client CPU time, wait time and scheduling counts, as in the previous study.

## File permissions, recovery and numerical comparisons

Both [Framework 1](linux/boundaries.log) and [Framework 2](linux2/boundaries.log) ran all 124 numerical notebooks through the isolated launcher. Every case refused a withheld file, one byte below the required input and one byte below the required output. The exact input and output allowances then succeeded with the original reply bytes. The source file remained unchanged. Both hosts produced identical input sizes, output sizes and reply hashes. Each launcher also passed 100 entry checks, 200 refusal cases and ten address limit checks.

All 124 outputs matched the retained MATLAB, Julia, R and Octave references and the fixed WebAssembly comparison within the study tolerances. The historical installed column refers to 0.1.33. No new commercial reference run was used. This evidence covers these workloads and paths only.

## External workflows

[Offline controls](workflow-controls.log) covered receipt checks, the Windows archive and executable layout, archived GPU data, synthetic RF and symbolic export cases. The review tool rechecks hashes and recomputes residuals from source CSVs. Native Windows execution, fresh SM 110 execution, a licensed Wolfram export and independently calibrated VNA and spectrum readings remain pending. No new acceptance credit was issued.
