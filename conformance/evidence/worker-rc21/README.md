# Native command limits and sustained Linux latency

[Inspect the latency windows](https://openie-dev.github.io/jmax/reference/latency.html) · [Reproduce the study](../../../examples/conformance/worker-rc21/README.md) · [Workflow queue](reviewed.json)

## Windows archive and numerical parity

436 of 438 archived blocks have evidence (99.5%). The portable 0.1.33 ZIP was extracted to a clean directory on Windows x64. The published archive and executable hashes matched, the version command returned 0.1.33 and the frozen review script accepted the record. [Receipt](windows/receipt.json) · [Exact response, gzip](windows/result.json.gz). The original receipt records the intake status. The reviewed queue records the subsequent decision. This evidence covers the version command. Authenticode and the installer lifecycle remain open.

The [reference comparison](comparisons.json) reuses the original MATLAB, Julia, R and Octave exports. Windows 0.1.33 agreed on 89 of 124 expressions per engine. Both Windows x64 and Linux ARM64 rc.22 agreed on 124 of 124 per engine. Each build returned 124 numeric answers and passed 496 comparisons. The Windows test build passed [300 one-unit entry refusals](windows/limits.json). Isolation requests failed closed. Only trusted local inputs are appropriate for direct execution.

The two remaining archived workflows require a licensed Wolfram result and calibrated VNA and spectrum readings. No simulated result replaces them.

## Resource budgets

On Linux ARM64 [100 direct examples](arm64/native.json) each completed twice at their combined minimum work, depth and live Rust heap limits. Reducing one budget by one unit caused the expected rejection in all 600 checks. The solver now traverses symbolic equivalence classes in a stable order. An [intermediate run](arm64/ordered-first.json) exposed variable polling work in the Lean bridge. The final build reserves the complete bounded polling allowance before spawning Lean. The proof timeout remains active.

These examples include one input per command and the REPL. They do not cover every algorithm, allocation outside the Rust allocator, browser operation or full-process memory. The ARM64 host refused namespace initialization, so there is no isolation credit for that host.

## Contention results

Both x86-64 hosts ran a single complete sequence under shared CPU load. The candidate changed only scheduling of the isolated rc.21 worker group. The caller remained on normal scheduling. All four CPUs stayed available. Both columns use the same pinned rc.15 control and the original 1.30 threshold. Previous misses are identified by load, input set, host, cycle, task and window in the [preceding rc.21 default run](../paired-rc19/totals.json).

| Peers | Worker by input set | Worker | Default in this run | Earlier misses cleared | New worker misses |
|---|---|---|---|---|---|
| Two moving | 211, 214, 205 | 630/648 | 629/648 | 2/2 | 18 |
| Two moving and eight fixed | 213, 212, 213 | 638/648 | 628/648 | 19/19 | 10 |

The experiment misses the target. All ten heavy-load misses were harvest windows. Moving-load misses included nine harvest, seven projection and two delivery windows. The ordinary launch policy stays unchanged. The [summary](totals.json) and compressed packets include all windows, with separate CPU and scheduling wait counters. Other programs used a median 13.66 of 16 cores and 22.77 of 32 cores respectively. These measurements describe shared-host contention. They cannot certify isolated host performance or a causal improvement.
