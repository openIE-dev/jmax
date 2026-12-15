# Replaying the JMax manual

The preview executed 141 commands on each of Linux x86-64 and Apple silicon macOS. Criterion W05 still requires a full run of all published guides, examples and migration workflows on clean machines. These results cover a subset in isolated working directories on existing hosts.

| Build | Commands passing on each host | Standalone HTML figures working |
| --- | ---: | ---: |
| Public 0.1.33 archives | 136 / 141 | 0 / 5 |
| Research preview | 141 / 141 | 5 / 5 |

Run from the repository root with Python 3.10 or later, the native executable and the actual Lean 4.36.0 binary. Choose a fresh output directory for each run.

    python3 -B examples/conformance/manual-v1/replay.py /path/to/jmax /path/to/lean /tmp/preview
    python3 -B examples/conformance/manual-v1/replay.py /path/to/0.1.33/jmax /path/to/lean /tmp/archive --published

The runner reads the hello, tutorial, cookbook, numerics, simulation, selection, iteration, matrix and arrays chapters plus the optimization and symbolic example guides. It retains each command and fixture signature, status, output excerpt and SVG filenames. Each invocation starts with a fresh working directory, home and temporary files. The search path is empty of tools except for the Lean directory during verification. The tests supply deterministic example data. Never interpret an energy example as a physical measurement.

All cases check process status and diagnostics. Selected numerical, symbolic and file outputs have additional checks, including a Lean proof, FFT peaks, table totals, fit coefficients, axis labels and XML parsing. This is smoke coverage for the remaining commands. The historical release timing comparison requires other binaries and is excluded. The published mode records missing viewer packages as gaps even if the CLI exits successfully. Read the states in result.json.

With Python Playwright 1.60 and Chromium installed, open the exported bundles offline.

    python3 -B examples/conformance/manual-v1/viewer.py /tmp/preview

The browser check exercises six panels across five figures at widths of 390 and 1350 pixels. It checks local images, zoom, keyboard and pointer pan, drag selection, reset, link targets and JSON data. Chromium can open local links directly, so this checks each file rather than assuming a browser download dialog. Both sets of exports were checked in Linux Chromium. The viewer report uses fw1 for Linux exports and macpeer for macOS exports.

The [evidence manifest](../../../conformance/evidence/manual-v1/manifest.json) records the source revisions and hashes. Changes to a tested page require a fresh replay and review of the manifest.
