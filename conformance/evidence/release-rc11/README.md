# JMax notebook CPU preview 0.1.34-rc.11

[Get the preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.11) · [Replay drivers](../../../examples/conformance/release-rc11) · [Acceptance dashboard](https://openie-dev.github.io/jmax/reference/dashboard.html)

## What changed for notebook users

The native notebook now reads typed results directly. In [Linux](linux/notebooks.json) and [macOS](mac/notebooks.json) trials all 54 output comparisons matched rc.10 byte for byte. They include stateful and fresh runs, plots, suppression and generated numerical cells. On the window fixture, the minimum work allowance fell from 24,519 to 21,361 and depth fell from 21 to 20. The 4,945-byte output boundary stayed the same.

| Notebook launch | rc.8 median | rc.10 median | rc.11 median | Paired change vs rc.10 | vs rc.8 |
|---|---:|---:|---:|---:|---:|
| [Linux x86-64](linux/startup.json) | 1.692 ms | 1.986 ms | 1.820 ms | −12.7% | +5.0% |
| [Apple silicon](mac/startup.json) | 10.242 ms | 10.729 ms | 10.783 ms | −0.2% | +5.2% |

Each host ran all three versions in balanced order with six warmups and 36 timed samples per version. The last columns use median paired ratios, which can differ from ratios of medians. Smaller is faster. Mac notebook timing was essentially unchanged. Mac eval took 3.3% longer in paired comparisons with rc.10. The [Linux interactive trial](interactive.json) passed all 16 budget comparisons against the published rc.10. These measurements describe the tested machines and workloads.

## What the Mac measures

Run `jmax energy --device-seconds 5` locally on a supported Mac. The new sampler integrates whole-system input power from AppleSMC PSTR at roughly four readings per second. It checks elapsed time, rejects invalid or unchanging samples and refuses remote tool calls. [Initial reading](mac/build.log) and [three repeats](mac/device.log) on one M3 Ultra ranged from 550 to 615 J over 4.10–4.13 seconds. This includes background activity. Accuracy against an independent power meter is unverified.

The separate solver study reported one measured process value and three estimates. The raw [CPU rail test](mac/workspace.log) still failed. [Both CPU channels](mac/rails.log) remained at zero for 24 samples each. [Mac](mac/device_limits.json) and [Linux](linux/device_limits.json) also refused invalid windows, conflicting options and requests in tool-child mode. PSTR cannot supply a missing CPU breakdown. No device value or estimate counts as a successful CPU reading.

## Acceptance evidence and gaps

| Criterion | Executed on Linux and macOS unless specified | Remaining work |
|---|---|---|
| U02 | [Linux](linux/native.json) and [Mac](mac/native.json) ran 99 commands and the REPL in isolation. Each refused independent work, depth, output and heap overruns. Each direct invocation refused a one-byte heap. | Live Rust heap accounting is per process. Verify unmetered iterator work, foreign allocations, embedded, browser and accelerator paths. |
| U03 | Each host rejected 297 synthetic sensitive inputs and 8,372 disallowed tool pairs. [Linux isolation](linux/boundaries.json), [Mac isolation](mac/boundaries.json) and [disconnected Linux CPU replay](offline.log) passed. | The broker is opt-in. Direct commands retain local permissions. Marker matching does not guarantee secret detection in arbitrary data. |
| W05 | Each host ran 141 manual cases, 46 CLI guide cases, 40 fixtures, 30 text examples, 177 commands from 52 guides and 14 suites. Linux replayed 31 more archived workflows with their pinned versions across [models](historical/models.json), [inference](historical/inference.json), [streaming](historical/streaming.json) and [exchange](historical/exchange.json). | [Inventory](catalog.csv) has 438 entries, 189 marked review. Other entries include data, historical results and partial coverage. Counts overlap. A historical success does not certify current compatibility. |
| X03 | [Independent Linux build](linux2/rebuild.log) matched the executable digest. Each of three hosts passed 480 selected Rust tests. [Linux workspace](linux/workspace.log) passed 2,857. Mac passed 2,869 with one failure. Both platforms ran 642 CPU neural comparisons. [R and Octave](statistics.log), [Julia](julia.log) and the [existing production browser](browser.log) were checked separately. | Complete independent reproduction, earlier startup baseline, raw Mac CPU counters and full reference, accessibility and regression matrix remain open. |

The native packages carry signed checksums. The Mac executable is ad hoc signed and unnotarized. The stable installer and browser engine retain their existing versions. Both platforms exercised preview activation, five invalid activations and rollback to stable 0.1.33. Run the public conformance tracker to verify the pinned manifest, signatures and receipt checks. The tracker awards credit only for entire criteria.

## Repeating the checks

Use a disposable checkout with Python assertions enabled. Obtain the CPU executables from the signed releases. In the replay directory, run `python3 notebooks.py OLD NEW` with absolute paths for rc.10 and rc.11, then `python3 device_limits.py NEW` and `python3 privacy.py NEW surface.json`. The startup driver takes rc.8, rc.10, rc.11 and the window notebook in order. On Linux its CPU affinity requires logical CPU 8. The interactive driver takes rc.10, rc.11 and the path to examples/conformance/performance.

Run replay.sh from the repository root with paths to the preview, stable executable, migration helper, Lean, browser module, WebAssembly and a fresh output directory. It writes adapted versions of the older replay scripts. For extended.py, stage the examples tree alongside archives.sha256 and put pinned Linux packages in the in directory. Run each of the four families separately. See the driver for the R container digest, PyArrow version and Chromium requirements.

To check the saved evidence alone, use `python3 -B conformance/track.py --check` from the release checkout. The manifests cover replay inputs and receipts. This integrity check does not rerun hardware experiments.
