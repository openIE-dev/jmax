# JMax 0.1.34-rc.7 CPU release checks

[Download the preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.7) · [Install or roll back](../../../docs/src/install.md) · [Signed inventory](manifest.json) · [Archive hashes](SHA256SUMS)

Two Linux x86-64 hosts produced matching native executables. Two Apple silicon hosts independently produced matching native executables. These checks apply to the CPU preview dated 30 December 2026. Stable remains 0.1.33.

| Per machine | Linux A | Linux B | Mac A | Mac B |
| --- | --- | --- | --- | --- |
| Rust tests in six selected packages | [403](linux/rust.log) | [403](linux2/rust.log) | [403](mac/rust.log) | [403](mac2/rust.log) |
| Successful isolated jobs | [99 + REPL](linux/native.json) | [99 + REPL](linux2/native.json) | [99 + REPL](mac/native.json) | [99 + REPL](mac2/native.json) |
| Invalid inputs refused before dispatch | [891](linux/boundaries.json) | [891](linux2/boundaries.json) | [891](mac/boundaries.json) | [891](mac2/boundaries.json) |
| Denied MCP grant pairs | [8,372](linux/continuity-rc5-permissions.txt) | [8,372](linux2/continuity-rc5-permissions.txt) | [8,372](mac/continuity-rc5-permissions.txt) | [8,372](mac2/continuity-rc5-permissions.txt) |
| CLI, MCP and WebAssembly limit cases | [8](linux/cross.json) | [8](linux2/cross.json) | [8](mac/cross.json) | [8](mac2/cross.json) |
| Manual and command reference | [141](linux/manual.json) + [46](linux/notebook-rc5-cli_guide.txt) | [141](linux2/manual.json) + [46](linux2/notebook-rc5-cli_guide.txt) | [141](mac/manual.json) + [46](mac/notebook-rc5-cli_guide.txt) | [141](mac2/manual.json) + [46](mac2/notebook-rc5-cli_guide.txt) |
| Examples including migration | [14](linux/suites.json) | [14](linux2/suites.json) | [14](mac/suites.json) | [14](mac2/suites.json) |
| No-network container | [Passed](linux/disconnected.log) | [Passed](linux2/disconnected.log) | Outside this run | Outside this run |

## What the results establish

The [native exercise](../../../examples/conformance/release-rc7/exercise.py) wraps the direct manual, guide and 40 additional fixtures. For each named command it requires a successful isolated invocation with output and checks the Lean result and MCP grant list separately. Isolated runs use finite inputs and disposable files. The [boundary tests](../../../examples/conformance/release-rc7/boundaries.py) check nine request failures per name, an unselected project file, subsequent valid work, stdin size and separate MCP permissions. This establishes coverage by name. Individual solvers, input formats, recursive paths and outputs still need exhaustive checks. The operating system can end a direct process with a signal. An early build hit its CPU limit on a high-core-count Mac. The final build caps Rayon at four workers and retained the same CPU limit.

Direct commands retain the caller's file and network rights. Use the explicit isolated job for a private directory and offline execution. This mode stages stdin through EOF and cannot replace an ongoing interactive connection. The browser uses its existing separate worker and WebAssembly controls. The [live browser suite](browser.log) includes keyboard and accessibility-tree checks. [Offline figure checks](figures.log) include two linked software-rendered projections.

[Julia](julia.log) checked 60 inverses and 60 solves. [R and Octave](stats.log) checked 30 and 39 numerical results respectively, plus 19 Octave selections. See each platform's compare.log for the timings and outputs of three alternating pairs of rc.6 and rc.7 notebook runs. The sample is small and host load varied. No speedup claim is made. Other operating systems, hardware GPU execution, older release instructions, commercial reference runs and a full accessibility and performance replay remain outside this evidence. U02, U03, W05 and X03 retain their existing acceptance thresholds.

## Reproduce

Use a clean public checkout with trusted inputs. From the root, run `bash examples/conformance/release-rc7/smoke.sh /absolute/jmax /absolute/lean /absolute/viewer`. Use Lean 4.36.0 and the [matching external viewer](../../../examples/conformance/commands-rc6/viewer.sha256). The CPU archives exclude this viewer. The remaining host tests use [replay.sh](../../../examples/conformance/release-rc7/replay.sh) with the preview, stable CPU binary, migration binary, Lean, browser module, matching WASM and an empty output path that does not yet exist. Use [disconnected.sh](../../../examples/conformance/release-rc7/disconnected.sh) with [the three archives](../../../examples/conformance/release-rc7/inputs.sha256) to replay direct commands in a network-disabled Linux container. Run native sandbox tests separately on the host.

Verify the detached manifest and checksum signatures with the [pinned signer](../notebook-rc2/allowed_signers) and namespace jmax-build. The [tracker](../../native_replay.py) checks both signatures, individual evidence and source digests, per-machine totals and executable agreement before displaying the results.
