# JMax 0.1.34-rc.10 qualification

[CPU preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.10) · [Installation](../../../docs/src/install.md) · [Signed inventory](manifest.json) · [Replay drivers](../../../examples/conformance/release-rc10/)

**Stable remains 0.1.33.** This preview changes the native CPU runtime. The browser kernel was checked separately. U02, U03, W05 and X03 stay open.

## Native resource limits and data access

Rust threads share one atomic work balance. Depth is local to each thread. A synchronous MCP child reserves half the remaining work. It returns unused work on a private pipe. A lost receipt consumes the reservation. With 4,100 work units, two successive evaluations of 6 × 7 returned 42, the next hit the limit and a ping succeeded. Direct, isolated batch and isolated streaming calls behaved alike.

| Check | Linux x86-64 | Apple silicon |
| --- | --- | --- |
| Eight Rust packages | [479 passed](linux/rust.log) | [479 passed](mac/rust.log) |
| Workspace libraries and binaries | [2,856 passed](linux/workspace.log) | [2,868 passed, one failed](mac/workspace.log) |
| Direct argument filtering and MCP accounting | [99 commands](linux/job.json) | [99 commands](mac/job.json) |
| Isolated commands plus REPL | [100 passed](linux/native.json) | [100 passed](mac/native.json) |
| Separate work, depth and output refusals | [300](linux/native.json) | [300](mac/native.json) |
| Input refusals | [891](linux/boundaries.json) | [891](mac/boundaries.json) |
| Disallowed streaming tool pairs | [8,372](linux/stream.json) | [8,372](mac/stream.json) |
| Sessions, pings and recovery | [Passed](linux/protocol.json) | [Passed](mac/protocol.json) |
| Manual, CLI guide and extra cases | [141](linux/manual.json) · [46](linux/notebook-rc5-cli_guide.txt) · [40](linux/fixtures.json) | [141](mac/manual.json) · [46](mac/notebook-rc5-cli_guide.txt) · [40](mac/fixtures.json) |
| Migration and study suites | [14](linux/suites.json) | [14](mac/suites.json) |
| Projects and SDK | [Passed](linux/projects.log) | [Passed](mac/projects.log) |
| Install, rejection and rollback | [Passed](linux/activation.json) | [Passed](mac/activation.json) |

The [energy notebook](../../../examples/conformance/release-rc10/window.jmnb) needed 24,519 work units, depth 21 and 4,945 output bytes on both [Linux](linux/notebook-limits.json) and [Mac](mac2/notebook-limits.json). Direct and isolated jobs rejected the previous work and depth values and accepted the exact thresholds. Isolated output failed at 4,944 bytes and matched direct output at 4,945.

The [source inventory](meter-inventory.json) counts 9,492 function entries and 5,095 explicit loops in 41 packages, including test and conditional code. Implicit iteration, callbacks, external code, GPU work and intermediate allocations still need coverage. Counts measure source operations. Scheduling can affect which worker exhausts a shared allowance.

Use `--isolate` for the broker. Direct commands retain ordinary OS access. Synthetic private markers test known patterns only. Keep secrets out of arguments. [Disconnected Linux replay](offline/linux.log) ran unprivileged in a read-only container. [Browser regressions](browser.log) passed on the existing kernel. Embedded callers, browser persistence and other data paths still require independent review.

## Workflows

The README now shows the working REPL invocation. [Introduction](linux/readme.json) and 30 CLI reference text examples ran with expected results on [Linux](linux/cli-text.json) and [both](mac/cli-text.json) [Macs](mac2/cli-text.json). The [mixed guide](mac/neural-guide.json) used separate CPU and Metal builds. The [GPU checks](mac/gpu.json) compared 1,884 values across two seeds.

[177 commands from 52 guides](literal.json), [95 archived drivers against 15 pinned versions](archive.json) and [eight exports](exports.json) overlap. The [catalog](catalog.csv) records 438 fenced blocks. 220 still need review and 13 are data or request fixtures. A recorded block may be part of a longer workflow. Clean replay of every tutorial, migration and external prerequisite remains outstanding.

## Performance and energy

All [16 interactive budgets](interactive.json) passed. Separate 36-pair startup checks produced identical workload results. The [Linux notebook](linux/startup.json) took 2.411 ms at the median versus 2.113 ms on rc.8 and 2.413 ms on rc.9. Median paired changes were +17.7% and +3.2%. [Mac notebook](mac/startup.json) paired changes were +4.5% and −3.3%. A median of paired ratios can differ from the ratio of medians.

An independent [Linux rebuild](linux/rebuild.log) matched the [tested binary](linux/build.log). The [first](mac/build.log) and [second](mac2/build.log) Mac builds produced identical CPU executables. The solver measured [49.0 mJ](mac/solver.log) and [75.1 mJ](mac2/solver.log) using Apple process attribution. These readings exclude whole-system and GPU consumption. Both [hardware](mac/diagnostic.log) [checks](mac2/diagnostic.log) saw flat CPU rails. The original device-wide test remains failed on both hosts. Avoid interpreting an advancing GPU total as CPU work.

[Julia](julia.log) covered 60 inversions and 60 solves. [R and Octave](stats.log) covered 30 and 39 cases plus 19 Octave selections. Full independent platform, accessibility, performance and reference comparisons remain open.
