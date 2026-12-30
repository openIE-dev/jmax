# JMax 0.1.34-rc.6 CPU qualification

[Download](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.6) · [Install and roll back](../../../docs/src/install.md) · [Replay](../../../examples/conformance/release-rc6/replay.sh)

Three hosts ran the same native study on 30 December 2026. Both Linux builds produced the same executable. The two macOS builds used different target directories on one Apple silicon machine. See [builds](builds.log), [signed checksums](SHA256SUMS) and the [evidence manifest](manifest.json).

| Per host | Linux A | Linux B | Apple silicon |
| --- | --- | --- | --- |
| Selected Rust tests | [402](linux/rust.log) | [402](linux2/rust.log) | [402](mac/rust.log) |
| Manual and CLI commands | [141](linux/manual.json) + [46](linux/notebook-rc5-cli_guide.txt) | [141](linux2/manual.json) + [46](linux2/notebook-rc5-cli_guide.txt) | [141](mac/manual.json) + [46](mac/notebook-rc5-cli_guide.txt) |
| Example suites and migration | [14](linux/suites.json) | [14](linux2/suites.json) | [14](mac/suites.json) |
| Denied MCP permission pairs | [8,372](linux/continuity-rc5-permissions.txt) | [8,372](linux2/continuity-rc5-permissions.txt) | [8,372](mac/continuity-rc5-permissions.txt) |
| Shared CLI, MCP and WebAssembly limit cases | [8](linux/cross.json) | [8](linux2/cross.json) | [8](mac/cross.json) |
| No-network container replay | [Passed](linux/disconnected.log) | [Passed](linux2/disconnected.log) | No container run |
| Optional namespace launcher | [99 help paths](linux/surface.json) | [99 help paths](linux2/surface.json) | Linux only |

The [API comparison](linux/api.json) covers 99 command signatures and 92 MCP schemas. Each Linux host also captured 320 warm requests and nine cold sessions on CPU 8. The raw [first](linux/metrics.json) and [second](linux2/metrics.json) records include unrelated package energy use. The manual heat examples reported different energy use with matching model output. The browser [Chromium run](browser.log) covers mobile and desktop widths on a local build.

## What these checks establish

- U02 covers selected solver costs, bounded Unix tool children, login-independent browser calculation slots where Web Locks are available, and rejection followed by successful work. Coverage of every recursive path, temporary allocation and output producer remains open.
- U03 covers each MCP grant against each other tool, private snapshots, credential examples and a Linux namespace launcher. Pattern matching cannot recognize every secret. Native jobs run directly outside the launcher retain OS user permissions. The help inventory verifies entry to the launcher, separate from the numerical tests.
- W05 covers the selected manual, CPU reference, migration and example scripts. The GPU command, legacy versions and interactive procedures still need separate runs.
- X03 covers the CPU targets above. Independent Mac hardware, complete reference parity, accessibility, all historical regressions and the full performance comparison remain outstanding. No participant study was performed.

## Reproduce

Use a disposable checkout. Supply an absolute path to the matched executable, 0.1.33 executable, pinned study kit migration binary, Lean 4.36.0, browser binding as an ES module, WebAssembly file and a new results directory to the replay script, in that order. Use Bash, Python 3.11+ with mpmath 1.3.0 and Node. The disconnected script takes a directory with the three archives named in inputs.sha256 and expects its pinned Python image locally. Use the scripts from the checkout root. The rc.5 names in several reports identify the reused test drivers. The embedded binary hashes identify what ran.
