# Work limits for dense matrices in JMax rc.20

[Download the signed Linux preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.20) · [Reproduce the measurements](../../../examples/conformance/paired-rc19/README.md)

Two independent Linux x86-64 builds produced SHA-256 `a2e746e77ebeaacc481c2dcda7447d64e6fce731824ca942173f49000de84160`. The [workspace suite](workspace20.log) passed 3,162 tests with two ignored. The other machine passed [73 linear algebra tests](linalg.log). Stable 0.1.33 and earlier previews stay in their own folders.

## What changes for a script

A 49 × 50 times 50 × 49 product inside a trace used to require 3,688 units. The new minimum is 123,738. The additional 120,050 units account for the product before dispatch to the external library. The 48 × 48 control kept its existing small-loop charge. The [eight cases](dense.json) also include LU solve, inverse, Cholesky, eigenvalues, QR and SVD. Each returned the same output as rc.19, refused a limit one unit below the new minimum without an answer and recovered at the minimum. The two machines returned identical records.

The [124 JSON cases](json-limits.json) combine five budgets in batch and streaming modes. Both machines agreed on the limits, response hashes and 1,240 single-budget refusals. The [frame controls](boundaries20.log) include empty final delimiters, LF and CRLF. The [signed package](installer20.log) passed 100 command entries, 200 refusals, restoration to 0.1.33 and reinstallation. Two synthetic projects with the same filename passed [24 denied requests and 24 replays](projects.json).

## Scope

These are CLI admission costs. They do not establish deterministic limits for all implicit work, all external memory, browser evaluation or every embedding. The [symbolic](pulse58.json) and [RF](rf58.json) controls use existing test inputs. They cannot replace a licensed system comparison or calibrated measurements. See [test output](controls.log). The preview leaves operating system scheduling at its default and makes no latency guarantee.

## Literal cube regression

The [rc.21 Linux preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.21) adds an ordered product for literal cubes in eligible floating-point sums. [110 range checks](cubes.json) passed, with four rounded differences within tolerance. Both machines reproduced the binary. The initial workspace test still expected a literal three to call generic power. The dedicated cube test now checks three and the generic control checks four. Only the test fixture changed in the rerun. The executable hash stayed identical. The [workspace rerun](workspace21.log) passed 3,163 tests, with two ignored. The [rollback](installer21.log) and [budget controls](boundaries21.log) passed.

## Paired latency results

[Explore every window](https://openie-dev.github.io/jmax/reference/latency.html) · [Compare all four studies by window](history.csv) · [Raw scores and timing counters](totals.json) · [Replay scripts](../../../examples/conformance/paired-rc19/README.md)

**Latest rc.21 results**. With two moving peers 636/648 passed, 2 repeated misses and 10 new misses. With eight additional fixed peers 627/648 passed, 2 repeated misses and 19 new misses.

| Study | Peers | Passed | Input sets, each of 216 | Cleared | Repeated | New | Default passed | Median vs default |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| rc.19 paired slices | Two moving | 647/648 | 216 / 216 / 215 | 9 | 0 | 1 | 646/648 | 1.002× |
| rc.19 paired slices | Moving + eight fixed | 538/648 | 190 / 178 / 170 | 7 | 3 | 107 | 630/648 | 4.030× |
| rc.20 same CPU | Two moving | 622/648 | 216 / 212 / 194 | 8 | 1 | 25 | 640/648 | 1.023× |
| rc.20 same CPU | Moving + eight fixed | 633/648 | 214 / 216 / 203 | 10 | 0 | 15 | 632/648 | 0.972× |
| rc.21 same CPU | Two moving | 636/648 | 215 / 214 / 207 | 24 | 2 | 10 | 646/648 | 0.983× |
| rc.21 same CPU | Moving + eight fixed | 627/648 | 215 / 215 / 197 | 13 | 2 | 19 | 629/648 | 0.984× |

The three input sets are original, alternate and all new. Each window uses the median of 11 paired p95 ratios against the pinned rc.15 control. A value above 1.30 fails. We compare the same host, pressure, input set, cycle, task and window. For rc.21 the previous run is rc.20. For the first two rows of experiments the previous run is the [rc.18 study](../fair-rc18/README.md). Default uses the identical executable without the client scheduling option. Median vs default compares paired p95 values directly. Lower is faster.

The rc.19 trial requested short slices for the client and its children. It shared the machines with other jobs. The same-CPU trials held the fleet GPU and browser slot. All four slot records reported competing CPU use. During rc.21 the one-minute load average went from 6.5 to 12.5 on the 16-CPU machine and from 85.4 to 24.7 on the 32-CPU machine. These measurements cover contention only. A quiet-host benchmark would require a separate run. Job and scheduler conditions varied over time. Do not attribute all changes between runs to one optimization. The prereleases use default scheduling unless you explicitly opt in.

Across all three experiments 108 packets contain 4,276,800 replies. The replay checks each against the saved Julia, R and Octave calculations. Accounting covers CPU time and queue waits for the worker group and client. No window is discarded, reclassified or retried to obtain a pass. A single missed window fails strict qualification.

## Where the misses moved

Default scheduling on rc.21 passed 646 of 648 windows with two moving peers and 629 of 648 with eight more fixed peers. Both scores exceeded those of the optional same-CPU client. Neither qualifies. The optional client missed six projection, three variance and three harvest windows under moving load. Under the heavier load it missed 12 harvest, eight projection and one delivery window.

Across the four studies, 1,113 of 1,296 identities passed every time. Of the other 183, 165 missed once, 15 missed twice and three missed three times. None failed every time. Recheck all windows when evaluating the next change. Retesting only the most recent failures would overlook this movement.

## Linux rc.21

[Signed preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.21) · [Workspace tests](workspace21.log) · [Installer checks](installer21.log) · [Cube checks](cubes.json)

Eligible floating-point range sums evaluate a literal cube with two ordered multiplications. The [110 comparisons](cubes.json) span signs, extreme scales and both scalar and tiled lengths. Four rounded differently, within a relative tolerance of 2 × 10⁻¹⁵. The initial test generator formatted 10⁻⁹⁹ as zero using fixed decimals. The retained study round-trips each f64 input. Both builds produced SHA-256 `641f383ad40fd007c6710b7955246e5c755cdd21c538ea247becc3e07ed9ed0d`.

The [rc.20](parity.json) and [rc.21](parity21.json) exact-budget reports agree. The 124 cases passed all 496 comparisons with the retained MATLAB R2026b Update 4, Julia 1.11.9, R 4.5.2 and Octave 11.1.0 results. The largest absolute difference was 1.11 × 10⁻¹⁶. These saved exports cover the specified cases only.

## Workflow records

[Reviewed queue](reviewed.json) · [Archived block mapping](workflows.json) · [Manual inventory](manual-current.csv)

435 of 438 archived blocks have evidence (99.3%). The source mapping preserves the four original review entries. The reviewed queue records their current disposition separately. The [CPU replay](../session-rc15/workflows/cpu.log) is retained. The [fresh Metal report](metal.json) matches the original. The [new CUDA receipt](cuda/receipt.json) identifies the original SM 110 executable. The [new report](cuda/result.json) passed the two seed checks, CPU control, strict failure and automatic fallback. The report matches the archived JSON values exactly.

Windows execution, licensed Wolfram output and calibrated VNA and spectrum observations remain pending. There are no new participant records. No individual benchmark or workflow replay closes an entire acceptance criterion.
