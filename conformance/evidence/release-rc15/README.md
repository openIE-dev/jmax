# JMax notebook preview 15

[Download](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.15) · [Install and roll back](https://openie-dev.github.io/jmax/install.html) · [Replay instructions](../../../examples/conformance/release-rc15/README.md) · [Tracker](https://openie-dev.github.io/jmax/reference/dashboard.html)

Stable remains 0.1.33. The preview targets Linux x86-64 with glibc 2.39 or later and Apple silicon. The Mac application is ad hoc signed. It has no notarization. The release signature authenticates the archives and installer separately.

## What changed

An isolated batch shares one byte allowance across standard output and standard error. Both platforms restrict open file descriptors and disable child process core dumps. Linux limits virtual address space per process, including mapped memory. The default 2 GiB limit is omitted for an explicit Lean toolchain. A user can set a Linux ceiling from 64 MiB to 2 GiB. Direct commands keep their existing permissions. This work leaves full accounting for every algorithm, browser and embedded execution path open.

## What passed

| Host | Original outputs | Isolated launcher | Numerical comparison | Installation |
| --- | --- | --- | --- | --- |
| Linux 1 | [11 suites](linux/results) | [Guard](linux/guard.json) | [96 cases](linux/equivalence.json) | [Rollback](linux/cycle.json) |
| Linux 2 | [11 suites](linux2/results) | [Guard](linux2/guard.json) | [96 cases](linux2/equivalence.json) | [Rollback](linux2/cycle.json) |
| Apple silicon | [11 suites](mac/results) | [Guard](mac/guard.json) | [96 cases](mac/equivalence.json) | [Rollback](mac/cycle.json) |

The two Linux builds produced identical executable hashes. The hosts agreed on result bytes across three modes and on four work thresholds. Each launcher ran 200 refusal checks, ten address-limit cases and four protocol checks. Each activation replay exercised four installation guide blocks. Two stable-to-preview cycles and five rejection cases ran per host. These receipts cover packaged executables. The original complete Cargo transcripts were in temporary storage and are excluded from the signed record.

## Timing under shared load

Each Linux host ran 16 comparisons on each of two fixed CPUs and 16 after automatic placement. Linux 1 passed 48 of 48. Linux 2 passed 36 of 48. Its nine fixed-CPU misses affected harvest, projection, delivery and variance. All three placement misses involved variance. Placement adds about one second outside the session timing.

Each delivery run used five groups of eleven paired tail measurements and parallel identical-binary controls. A group misses when its median ratio exceeds 1.30. Linux 1 passed all ten groups. Linux 2 missed two without an added competitor and one with it. The control results also varied widely. These data leave the cause unresolved.

| Host | CPU 8 | CPU 9 | Placement | No added load | Added load |
| --- | --- | --- | --- | --- | --- |
| Linux 1 | [8](linux/current8.json) | [9](linux/current9.json) | [Selected](linux/interactive.json) | [Pairs](linux/idle.json) | [Pairs](linux/pressure.json) |
| Linux 2 | [8](linux2/current8.json) | [9](linux2/current9.json) | [Selected](linux2/interactive.json) | [Pairs](linux2/idle.json) | [Pairs](linux2/pressure.json) |

## Workflow coverage

The [frozen inventory](catalog.csv) has supporting evidence for 421 of 438 blocks. The [18 additions](workflows) cover independent scientific comparisons, regression, Lean, distribution upgrades, terrain, GIS, package composition, historical project and browser recovery, and four CPU and GPU studies. Julia and mpmath ran on Apple silicon. R and GNU Octave ran on Linux. The original USGS current tile changed, so the terrain replay uses the archived revision and compares every byte of the original study. The GPU receipts identify the Radeon adapter and Vulkan API. The remaining 17 blocks require separate review. The full current manual still needs a clean end-to-end replay.
