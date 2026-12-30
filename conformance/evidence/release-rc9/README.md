# JMax 0.1.34-rc.9 qualification

[CPU preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.9) · [Installation and examples](../../../docs/src/install.md) · [Signed inventory](manifest.json) · [Test sources](../../../examples/conformance/release-rc9/)

**Preview only.** Stable remains 0.1.33. The Mac hardware run missed both CPU energy channels. The GPU channel advanced. Do not use its total as evidence of CPU consumption. No changes were made to the deployed browser kernel.

## Execution limits

The native CLI enables counters shared by its Rust dependencies. The [syntax inventory](meter-inventory.json) records 9,492 function entries and 5,095 explicit loop sites across 41 source packages. This includes tests and conditionally compiled bodies. It is a count of source sites. A fused numeric generator reserves work in advance. An initial implementation counted inside its tight loop and exceeded nine performance budgets.

| Test on the released CPU binaries | Linux x86-64 | Mac arm64 |
| --- | --- | --- |
| Eight selected Rust packages | [478 passed](linux/rust.log) | [478 passed](mac/rust.log) |
| Workspace libraries and binaries | [2,855 passed](linux/workspace.log) | [One failure](mac/workspace.log) |
| Isolated jobs, including REPL | [100 passed](linux/native.json) | [100 passed](mac/native.json) |
| Work, depth and output refused separately | [300 of 300](linux/native.json) | [300 of 300](mac/native.json) |
| Direct and isolated threshold comparisons | [Matched](linux/meter.json) | [Matched](mac/meter.json) |
| Broker input refusals | [891](linux/boundaries.json) | [891](mac/boundaries.json) |
| Disallowed streaming MCP tool pairs | [8,372](linux/stream.json) | [8,372](mac/stream.json) |
| Separate sessions and 100 live pings | [Passed](linux/protocol.json) | [Passed](mac/protocol.json) |
| Manual, CLI and extra cases | [141](linux/manual.json) · [46](linux/notebook-rc5-cli_guide.txt) · [40](linux/fixtures.json) | [141](mac/manual.json) · [46](mac/notebook-rc5-cli_guide.txt) · [40](mac/fixtures.json) |
| Study suites and migration | [14](linux/suites.json) | [14](mac/suites.json) |
| Printed installation examples | [3](linux/install.json) | [3](mac/install.json) |
| Pinned project and SDK workflows | [Passed](linux/projects.log) | [Passed](mac/projects.log) |

The three per-job refusals set each ceiling to one. This checks enforcement on valid commands, including early refusal. In a separate test, meter.py located the exact minimum work and depth for a simple expression, file and range sum. Each succeeded at the boundary and failed one unit below it in three successive direct trials and in isolation. All thresholds matched between platforms. They are implementation measurements that can change between releases. The broker also screened escaped JSON markers in files, batch input and live sessions.

**U02 and U03 remain open.** Limits apply per thread and process. The index excludes constant and async bodies, generated or macro code, implicit iterator steps, external code and some broker paths. CPU and allocator limits remain backstops. OS limits can terminate a job by signal. The normal native command inherits user permissions. Use explicit isolation. Direct library consumers and browser workers have independent controls. Pattern-based filtering cannot guarantee removal of every secret.

## Reproduction and workflows

The [second Linux build](linux-rebuild.log) matched the [first executable](linux/build.log). A [network-disabled Linux installation](offline/linux.log) covered the release tar, downgrade, reinstall and CPU workflows. Both hosts used here for the paired controls ran the published installer and its negative cases. The two Mac hosts had matched on an earlier build. Disk limits prevented repeating the final change on the second Mac.

The [Mac hardware failure](mac/hardware.log) repeated when run alone. Extending the diagnostic sample from 200 ms to 1.3 s still produced zero for both CPU channels. The diagnostic retains the original test message. The [Metal classifier](mac/gpu.json) passed 1,884 comparisons on a separate experimental executable. It is outside the CPU downloads.

The [literal CLI replay](literal.json) ran 177 commands in 52 example files with a network-disabled Linux container. The [catalog](catalog.csv) records 280 fenced blocks for review and one mixed CLI block. It includes outputs and duplicates. Historical results for [95 original drivers](archive.json), [browser snippets](workflows.log) and [figures](figures.log) carry forward from rc.8 on their pinned runtimes. The [live site regression](browser.log) was rerun. The SDK and signed example projects use their original 0.1.33 and rc.5 releases.

**W05 and X03 remain open.** Complete the remaining instructional paths, independent platform replay, assistive technology checks and reference matrix before claiming full coverage.

## Performance

[Linux](linux/startup.json) and [Mac](mac/startup.json) each ran 36 measured rounds per command in balanced order with warm filesystem caches. Paired notebook startup ratios relative to rc.8 were 1.165 on Linux and 1.001 on Mac. The Linux median of the raw rc.9 times was 2.685 ms. The extra accounting has a cost. The separate [Linux interactive study](interactive.json) passed all 16 existing budgets with one CPU, 11 alternating pairs per task and four workloads. [R and Octave](stats.log) and [Julia](julia.log) references passed. These are selected workloads and numerical controls.

To reproduce the checks, use a disposable checkout and the release-rc9 directory. Run smoke.sh with the executable, trusted Lean installation and viewer bundle paths. Run meter.py with the executable, and install_examples.py with the executable and docs/src/install.md. The broader replay.sh takes the preview, stable, migration, Lean, JavaScript module, WASM and results paths. Use the pinned recovery inputs for disconnected.sh. Run catalog.py after the recorded command sets have been collected.
