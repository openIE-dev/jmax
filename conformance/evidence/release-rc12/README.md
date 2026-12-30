# Native notebook 0.1.34-rc.12 · 30 December 2026

[Download the CPU preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.12) · [Install and verify](../../../docs/src/install.md) · [Replay sources](../../../examples/conformance/release-rc12) · [Workflow inventory](catalog.csv)

## Mac CPU reading restored

On the tested M3 Ultra running macOS 27, the original Energy Model CPU channels stayed at zero under load. The read-only adapter now selects the AppleCLPC CPU counter across both dies and keeps other domains separate. It uses the [counter mapping documented in macmon](https://docs.rs/crate/macmon/0.13.0/source/src/clpc.rs). The mapping is restricted to macOS 27 and the AppleT6032CLPC driver. Other Macs keep their prior counter path. This private OS interface can change. A missing or flat signal is an error.

* Run `jmax energy --cpu-seconds 2` for CPU use by all processes. The [unchanged burn diagnostic](mac/workspace.log) passed. All five [build checks](mac/build.log), twelve [repeat intervals](mac/device.log) and thirty [additional consecutive intervals](mac/repeat.log) were positive. In the repeat series, each raw nJ value divided by 1,000 and rounded down equals the reported µJ. The [standalone capture](mac/sample.tsv) includes 24 deltas. Build counter.c from the replay sources with clang, CoreFoundation, IOKit and libIOReport. Filter for CLPC. An earlier development build subscribing to more channels rejected one interval. The released build requests only energy channels.
* Run `JMAX_ENERGY_DIAGNOSTICS=1 jmax energy --max-n 16` for process attribution. The solver now repeats until it measures at least 1.2 seconds of work. All five checks returned measured values. Other workloads can still report estimates.
* Run `jmax energy --device-seconds 3` for integrated PSTR power across the machine. These three scopes overlap. Never sum them. Independent meter calibration is outstanding.

## Limits and permissions

The opt-in isolated runner now deducts all granted file bytes and standard input from one allowance, including streamed records. The [boundary checks](linux/payload.json) exercise all 99 commands plus the REPL. Each refused excess file input and four synthetic sensitive strings. Exact-fit and one-byte-over cases cover REPL, session and MCP in batch and streaming modes. In six additional [fragmented stream checks](linux/fragments.json), a session or MCP client received one valid response before sending a second record one byte at a time. Exact fits passed, and neither oversized records nor escaped synthetic sensitive values produced output. Six invalid input options and five invalid CPU options were rejected. A subsequent valid job returned 42.

Each of the 100 representative isolated commands also refused independent heap, work, depth and output overruns. The [direct CLI checks](linux/entry.json) also applied a work, depth or heap limit of one to 100 argument sets. All 600 invocations per host returned the specific error twice per limit and command, without standard output. These exercise command startup. They cannot establish complete bounds inside every algorithm. The [stream checks](mac/stream_grants.json) rejected 8,372 ungranted tool pairs. [Linux disconnected replay](offline.log) used a fresh read-only container, no network and a 2 GiB limit. Direct commands retain user privileges. Marker detection is incomplete. Arbitrary native work, foreign allocations, subprocesses, embedded calls, browser execution and GPU paths do not have a universal resource or confidentiality guarantee.

## Reproduction and performance

Two Linux machines produced the same executable. Each passed 2,859 workspace tests. Apple silicon passed 2,872. The 482 selected tests on each host overlap the workspace counts. The [Linux](linux/activation.json), [second Linux](linux2/activation.json) and [Mac](mac/activation.json) installation cycles exercised signed upgrades, invalid inputs and rollback. The Mac executable uses an ad hoc signature and lacks notarization. Stable remains 0.1.33.

| Host | Notebook vs rc.11 | Notebook vs rc.8 | Session vs rc.11 |
|---|---:|---:|---:|
| [Linux](linux/startup.json) | −12.1% | +2.9% | −4.7% |
| [Second Linux](linux2/startup.json) | −1.9% | +10.4% | +29.3% |
| [Mac](mac/startup.json) | −6.9% | −8.3% | −0.6% |

These are median paired changes in elapsed time with 36 timed samples per version, after six warmups, in balanced order. Lower is faster. The second Linux host was under contention. Its first manual replay exceeded 120 seconds on the 48-cell Reynolds 200 cavity example. A four-core retry also timed out. [A single Rayon worker](linux2/cavity.json) solved the same problem in 105.6 seconds on that machine and [52.9 seconds](linux/cavity.json) on the first. Both produced the figure and converged after 18 iterations. The serial replay driver left all deadlines unchanged and completed 141 manual cases and all 100 isolated command cases. A separate [interactive comparison](interactive.json) passed 16 budgets on the first Linux host. On the second machine, [the first comparison](linux2/interactive.json) exceeded the variance tail limit (4.02× against a 1.30× cap). [The repeat](linux2/retry.json) missed the projection and variance cold-start limits. A [same-binary control](linux2/control.json) running rc.11 on both sides also missed two limits. These results are too noisy to attribute the difference to a single cause. They remain recorded as misses. Improvements over rc.11 do not establish a universal startup fix.

The 54 notebook comparisons matched rc.11. The notebook work, depth and output boundaries remained 21,361, 20 and 4,945 bytes respectively. See [Julia](julia.log), [R and Octave](statistics.log), [browser regression](browser.log) and [numerical direct and isolated cases](mac/parity.json). [The second Linux host](linux2/access.log) exercised keyboard editing, forced colors, zoom, recovery and offline startup on the live Studio. The [second browser replay](linux2/browser.log) also completed with 208 pass records. The browser engine has not changed.

## Published workflows

The four printed verification, installation, rollback and private execution blocks ran in clean temporary homes on both platforms. The manual covers 141 cases, the CLI guide 46, and the literal replay 177 commands from 52 guides. These counts overlap. The inventory covers 438 fenced blocks. Of these, 161 still require review. Classification can reflect earlier builds, prerequisites or inputs. It does not imply full clean replay.

The [nine historical data guides](historical/datasets.json) add 405 reader pairs to the 31 other pinned guide runs. [Array verification](arrays-linux.log) used 0.1.31 and [fresh Julia and Octave controls](arrays-mac.log) matched all 67 data rows after checking version headers separately. The [continuity example](continuity.log) now ships synthetic tasks that regenerate the paired result exactly. The statistics examples include all three data files. [Mac](mac/stats.log) and [Linux](linux/stats.log) ran those calculations, a conditional integral replay and the published historical performance checks, including deliberately invalid controls.

U02, U03, W05 and X03 remain active. Full acceptance also requires the other execution paths, all published workflows, cross-platform reference and accessibility tests, and reproduction of prior regressions. The [signed manifest](manifest.json) binds these receipts to their replay sources.
