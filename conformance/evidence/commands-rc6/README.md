# JMax 0.1.34-rc.6 command coverage

All **99 command names** have a successful invocation in each of the three CPU runs. The [inventory](commands.csv) joins 59 commands from the [manual and CLI guide](../release-rc6/README.md) with 40 additional fixtures. [Linux A](linux.json), [Linux B](linux2.json) and [Apple silicon](mac.json) each identify their executable by SHA-256.

The [fixtures](../../../examples/conformance/commands-rc6/cases.py) require recognizable results, including a determinant of 5, the solution (1, 3), linear program optimum of 10, numerical eigenvalue checks, finite fitted coefficients, generated SVGs and an ONNX round trip. Other checks only validate a result label, output shape or file. These checks establish command reachability. They do not exhaust parameter combinations, independent numerical comparisons, isolation, resource rejection or documentation coverage.

## Replay

Run `python3 -B examples/conformance/commands-rc6/coverage.py` from the public checkout to regenerate the table. Run `bash examples/conformance/commands-rc6/replay.sh /absolute/path/to/jmax /absolute/path/to/pkg` with the rc.6 binary and the matching [viewer files](../../../examples/conformance/commands-rc6/viewer.sha256). The viewer directory is an external prerequisite. The native CPU archives omit it. Without it, the splom command writes HTML and a data specification, but its page cannot initialize. Use `--pkg` with a directory containing only the trusted viewer files.

The [viewer check](viewer.log) used software WebGPU in Chromium and selected 34 rows across two linked views before resetting. It did not measure hardware GPU performance. To reproduce the interaction, serve the generated viewer directory on 127.0.0.1 port 19838. With Python Playwright available, set CHROMIUM_PATH to the browser binary and run the [interaction check](../../../examples/conformance/commands-rc6/check_viewer.py).

## Published assets

Both [Linux](linux-download.log) and [Mac](mac-download.log) verified the public preview against the pinned signing key and repeated installation and rollback. The [public browser suite](production.log) and [documentation checks](docs.log) passed at both viewport widths.

## Linux launcher checks

Each Linux host rejected eight inputs per command name through the common launcher, then opened help for that command in a fresh sandbox. [Linux A](linux-boundaries.json) and [Linux B](linux2-boundaries.json) each recorded 792 rejections. Run `python3 examples/conformance/commands-rc6/boundaries.py /absolute/path/to/jmax` on the supported Linux host. These rejections occur before native dispatch. They say nothing about internal solver allocations or directly invoked commands.
