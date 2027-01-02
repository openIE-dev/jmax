# Recheck rc.24 against the same 1,296 windows

From the root of the public repository, use Python 3.11 or later with assertions enabled and OpenSSH.

    python3 -B examples/conformance/latency-rc24/test_windows.py
    python3 -B examples/conformance/latency-rc24/compare_windows.py
    python3 -B examples/conformance/latency-rc24/continuity.py
    python3 -B conformance/track.py --check

The comparison reconstructs each available packet from raw samples and verifies the saved scores. It joins the results to rc.23 by pressure, study, host, cycle, workload and window. A missing packet stays pending. Use `compare_windows.py --require-all` for a nonzero exit if either pressure test has any missing or failing windows. A cleared miss cannot offset a new one. Once all 36 packets are present, run `recheck.py` and `changes.py` in this directory for the full breakdown.

## Measure on Linux

Run on both original x86-64 hosts with at least four available physical cores. Use a fresh directory on each host. Copy these scripts, [performance](../performance), [placement.py](../release-rc15/placement.py), the verified rc.15 installer as install.py, its Linux archive as linux.tar and the [rc.24 preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.24) Linux executable as jmax. Run `bash run.sh`. Retain each .score.json and compress each original JSON packet with gzip -n. Keep the tier subdirectories under linux for the 32 GB host and linux2 for Framework 2. Store replications separately from the signed measurements.

Each study rotates four launch modes, four workloads and three cycles of 11 rounds. Each of nine windows has four warmups and 21 measured edits. Compare the optional streaming worker and default launcher separately to the pinned rc.15 control. The worker requests a 100 microsecond time slice. The caller keeps its own scheduling settings. The pass limit is 1.30 times the control at the median of the 11 paired p95 ratios. Both tests have two moving peers. Tier 2 adds two fixed peers on each of four cores.

## Check numerical behavior

The continuity check compares the 124 answers on both native Linux builds with four live browser runs across Studio and Notebook. The symbolic controls include 38 exact replies, 12 unsupported expressions and nine altered records. The workflow checks replay the scientist and engineer controls and the simulated RF example against a retained MATLAB export. These checks do not establish participant usability, calibrated RF parity or platform signing.

Use `python3 -B examples/conformance/latency-rc24/limits_native.py /path/to/jmax` with the pinned ARM64 binary. It runs the existing offline permission checks, exercises eight refusals followed by a valid computation on each native path, verifies the UTF-8 byte limit for two file consumers, and confirms an oversized append leaves the previous session intact.

Run `python3 -B examples/conformance/latency-rc24/reference_grid.py` to reconstruct all 3,472 absolute errors against the four saved product exports. The three native runs and four worker runs share 124 cases. Each comparison uses the original shape and per-case tolerance. The four exports retain their original versions.

## Windows preview

The Windows AMD64 evidence is a local build with Rust 1.100.0 and protoc 35.1. The retained numerical report and command-limit record identify its SHA-256. To repeat those checks, place the pinned executable, [cases.json](../survival-v1/cases.json), [controls.json](../../../conformance/evidence/inventory-v1/controls.json) and [entry_cases.json](../release-rc13/entry_cases.json) in a clean directory. Run `check_windows.py jmax.exe` with Python, followed by [windows_limits.py](../worker-rc21/windows_limits.py) with the executable and its pinned SHA-256. The test checks the explicit refusal of unsupported isolation on Windows. It does not establish Windows sandbox support or installer trust.
