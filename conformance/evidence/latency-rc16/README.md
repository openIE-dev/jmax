# Linux range preview · 1 January 2027

**68 of 72 latency comparisons passed.** All seven previously missed windows passed on this run. Four different windows missed on the second host. The misses move under shared load. This study does not establish a reliable upper bound. X03 remains open.

[Download the Linux preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.16) · [Reproduce the study and collect workflow results](../../../examples/conformance/latency-rc16/README.md) · [Previous experiment](../session-rc15/README.md)

## Which results changed?

| Shared session compared with pinned rc.15 | Framework 1 | Framework 2 | Total |
| --- | ---: | ---: | ---: |
| Previously published rc.15 | 33/36 | 32/36 | 65/72 |
| Instrumented rc.15 control | 36/36 | 31/36 | 67/72 |
| rc.16 with ordinary scheduling | 36/36 | 32/36 | 68/72 |
| rc.16 requesting a 250 μs slice | 36/36 | 31/36 | 67/72 |

The release uses ordinary scheduling. The [second host](linux2/range.score.json) missed harvest window 1 (3.599×), projection 4 (1.599×), delivery 8 (2.993×) and variance 5 (1.432×). A direct rc.15 comparison within that run also missed five times. Load varies over time. A one-window difference from the instrumented control is insufficient evidence of a sustained improvement.

On [Framework 1](linux/range.score.json), median engine CPU per 21 projection requests fell from 5.246 ms for the concurrent study’s unpinned rc.15 control to 4.503 ms for rc.16. On Framework 2, rc.16 projection used 5.839 ms of CPU and accumulated 10.979 ms of run-queue wait at the median. The latter measures summed task waits, which can overlap. It cannot be subtracted from wall time.

## Measurement and correctness

Each experiment rotates three modes over 11 rounds, four tasks, nine windows and two hosts. Two busy peers move between four physical cores. Each window contains 25 edits including the first response and three warmups. We compare the twentieth ordered time of 21 measured edits against pinned rc.15, then take the median paired ratio over the 11 rounds. Budget 1.30. No slower comparison was dropped. All 178,200 numerical replies across the three experiments matched the independent formulas.

Each raw packet includes request values and elapsed nanoseconds. Each score array records median p95 in ns, then engine CPU ns, wait ns and scheduler slices, then the same counters for the client. Linux schedstat snapshots bracket the 21 edits outside the timed calls. The engine includes persistent launcher and child threads visible at both boundaries. The earlier uninstrumented trials remain separate. An initial test setup used group-writable permissions and the installer refused it before collecting candidate timings. A subsequent installer assertion was corrected to expect the typed CLI result I64(42).

[3,157 workspace tests passed](workspace.log), with two ignored documentation examples. The [first](linux/acceptance.log) and [second](linux2/acceptance.log) hosts ran the same executable, compared 144 results bit for bit on three paths, preserved the four work boundaries and completed 11 validation suites each. Two hosts packaged the same saved build independently. A second independent compilation remains outstanding. Both [installation](linux/install.log) [runs](linux2/install.log) verified signature, refusal, recovery, rollback and reinstallation in disposable home directories.

## Pending workflows

[Collection controls](workflows.log) exercised the Windows release checksum and executable format, the archived CUDA output, synthetic RF inputs and the Wolfram export checker. Fresh native Windows, SM 110, licensed Wolfram and calibrated RF results remain outstanding. No new W05 or other acceptance credit. Never publish private measurements with this report.
