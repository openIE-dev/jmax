# JMax 0.1.34-rc.8 qualification

[CPU preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.8) · [Installation and isolation](../../../docs/src/install.md) · [Signed inventory](manifest.json) · [Replay scripts](../../../examples/conformance/release-rc8/)

These results cover the December 30 preview. Stable stays at 0.1.33. The notebook browser kernel and study kits are separately versioned.

| Check | Linux A | Linux B | Apple silicon A | Apple silicon B |
| --- | ---: | ---: | ---: | ---: |
| Rust tests in seven packages | [445](linux/rust.log) | [445](linux2/rust.log) | [445](mac/rust.log) | [445](mac2/rust.log) |
| Isolated commands plus REPL | [100](linux/native.json) | [100](linux2/native.json) | [100](mac/native.json) | [100](mac2/native.json) |
| Invalid input combinations denied | [891](linux/boundaries.json) | [891](linux2/boundaries.json) | [891](mac/boundaries.json) | [891](mac2/boundaries.json) |
| MCP tool pairs denied in direct mode | [8,372](linux/continuity-rc5-permissions.txt) | [8,372](linux2/continuity-rc5-permissions.txt) | [8,372](mac/continuity-rc5-permissions.txt) | [8,372](mac2/continuity-rc5-permissions.txt) |
| MCP tool pairs denied in isolated streams | [8,372](linux/stream.json) | [8,372](linux2/stream.json) | [8,372](mac/stream.json) | [8,372](mac2/stream.json) |
| Concurrent sessions and ping responses | [2 and 100](linux/protocol.json) | [2 and 100](linux2/protocol.json) | [2 and 100](mac/protocol.json) | [2 and 100](mac2/protocol.json) |
| Manual checks | [141](linux/manual.json) | [141](linux2/manual.json) | [141](mac/manual.json) | [141](mac2/manual.json) |
| Additional CPU examples | [40](linux/fixtures.json) | [40](linux2/fixtures.json) | [40](mac/fixtures.json) | [40](mac2/fixtures.json) |
| Study suites | [14](linux/suites.json) | [14](linux2/suites.json) | [14](mac/suites.json) | [14](mac2/suites.json) |

Each host also ran 46 CLI guide checks. These groups overlap. The two independent builds on each platform produced byte-identical CPU executables. The [second Linux build](linux2/build.log) passed [445 Rust tests](linux2/rust.log), the [streaming permissions matrix](linux2/stream.json) and the [study suites](linux2/suites.json). Both Linux hosts ran the downloaded-format CPU archive without network access, including installation, rollback and replay ([A](offline/linux.log), [B](offline/linux2.log)).

## Startup

The CLI defers worker pool initialization until a parallel sparse operation needs it. Common calls take a short parser path into the usual typed checks. The table gives the median of paired rc.8 / rc.7 elapsed times. Lower is faster. Each command had 36 measured rounds per build in balanced order with a warm file cache and a fresh process.

| Command | [Linux A](linux/startup.json) | [Linux B](linux2/startup.json) | [Mac A](mac/startup.json) | [Mac B](mac2/startup.json) |
| --- | ---: | ---: | ---: | ---: |
| Evaluate | 0.615 | 0.479 | 0.864 | 0.968 |
| Notebook | 0.637 | 0.728 | 0.886 | 0.850 |
| JSON session | 0.609 | 0.571 | 0.875 | 0.848 |

[Linux B](linux2/startup.json) was under heavy load. Shared-host load varied. Mac B's unpaired evaluation median rose from 13.73 to 14.32 ms. In a separate pinned-core Linux [interactive study](interactive.json), all 16 budgets passed across four tasks. First answers took 34–47% less time and peak memory fell about 25%. Warm response times changed little. See the [reference and timing log](stats.log) and [Julia controls](julia.log).

## Replaying workflows

- In a disposable public checkout, run the release-rc8 smoke.sh with absolute paths to the CPU executable, trusted Lean installation and viewer directory. The larger replay.sh also takes the stable executable, migration tool, browser module and WASM. Its adapter updates pins in temporary copies.
- [177 commands](literal.json) ran from 52 current and versioned example files using rc.8. Repetitions include identical commands across versions. Run literal.py from the checkout root with the CPU executable as its argument. It stages fixtures in temporary directories and never invokes a shell.
- [95 archived drivers](archive.json) ran on the original 15 releases from 0.1.17 through 0.1.31. Copy archive.py, archive.sh and archives.sha256 to a disposable checkout root. Put the listed archives under in/ and prefetch the pinned Python image before running archive.sh. This tests historical reproducibility separately from current compatibility.
- A separate neural-gpu build ran two seeds on each Mac with 1,884 CPU/Metal comparisons per host ([A](mac/gpu.json), [B](mac2/gpu.json)). The preview archives contain CPU builds only. [Offline figures](figures.log), [browser workflows](workflows.log) and the [live browser checks](browser.log) have their own scope.

## Remaining acceptance work

U02 still needs per-algorithm bounds for implicit inputs, recursion, work and deterministic errors. OS limits can terminate a process. U03 requires further review of direct, embedded, browser and assistant paths, including redaction. Isolation is opt-in. Only JSON sessions and MCP support live sandbox streams. W05 requires a clean run for every published workflow. The [catalog](catalog.csv) maps current run records back to fenced examples. 292 blocks still need review and one CLI block has mixed prerequisites. These include repeated examples, inputs and output blocks. A recorded case does not imply that every instruction on its page was validated. X03 requires independent reproduction of the entire release, including every reference, performance, accessibility and regression check. The tracker retains all four as open.
