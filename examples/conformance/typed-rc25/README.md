# Recheck rc.25 against the same 1,296 windows

From the root of the public repository, use Python 3.11 or later with assertions enabled and OpenSSH.

    python3 -B examples/conformance/typed-rc25/test_windows.py
    python3 -B examples/conformance/typed-rc25/compare_windows.py
    python3 -B examples/conformance/typed-rc25/continuity.py
    python3 -B conformance/track.py --check

The comparison reconstructs each available packet from raw samples and verifies the saved scores. It joins the results to rc.24 by pressure, study, host, cycle, workload and window. A missing packet stays pending. Use `compare_windows.py --require-all` for a nonzero exit if either pressure test has any missing or failing windows. A cleared miss cannot offset a new one. Once all 36 packets are present, run `recheck.py` and `changes.py` in this directory for the full breakdown.

## Measure on Linux

Run on both original x86-64 hosts with at least four available physical cores. Use a fresh directory on each host. Copy these scripts, [performance](../performance), [placement.py](../release-rc15/placement.py), the verified rc.15 installer as install.py, its Linux archive as linux.tar and the [rc.25 preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.25) Linux executable as jmax. Run `bash run.sh`. Retain each .score.json and compress each original JSON packet with gzip -n. Keep the tier subdirectories under linux for the 32 GB host and linux2 for Framework 2. Store replications separately from the signed measurements.

Each study rotates four launch modes, four workloads and three cycles of 11 rounds. Each of nine windows has four warmups and 21 measured edits. Compare the optional streaming worker and default launcher separately to the pinned rc.15 control. The worker requests a 100 microsecond time slice. The caller keeps its own scheduling settings. The pass limit is 1.30 times the control at the median of the 11 paired p95 ratios. Both tests have two moving peers. Tier 2 adds two fixed peers on each of four cores.

## Check numerical behavior

The continuity check compares the 124 answers on both native Linux builds with four live browser runs across Studio and Notebook. The symbolic controls include 38 exact replies, 12 unsupported expressions and nine altered records. The workflow checks replay the scientist and engineer controls and the simulated RF example against a retained MATLAB export. These checks do not establish participant usability, calibrated RF parity or platform signing.

Use `python3 -B examples/conformance/typed-rc25/limits_native.py /path/to/jmax` with the pinned ARM64 binary. It runs the existing offline permission checks, exercises eight refusals followed by a valid computation on each native path, verifies the UTF-8 byte limit for two file consumers, and confirms an oversized append leaves the previous session intact.

Run `python3 -B examples/conformance/typed-rc25/reference_grid.py` to reconstruct all 3,968 absolute errors against the four saved product exports. The four native runs and four worker runs share 124 cases. Each comparison uses the original shape and per-case tolerance. The four exports retain their original versions.

## Windows preview

The Windows AMD64 evidence is a local build with Rust 1.100.0 and protoc 35.1. The retained numerical report and command-limit record identify its SHA-256. To repeat those checks, place the pinned executable, [cases.json](../survival-v1/cases.json), [controls.json](../../../conformance/evidence/inventory-v1/controls.json) and [entry_cases.json](../release-rc13/entry_cases.json) in a clean directory. Run `check_windows.py jmax.exe` with Python, followed by [windows_limits.py](../worker-rc21/windows_limits.py) with the executable and its pinned SHA-256. The test checks the explicit refusal of unsupported isolation on Windows. It does not establish Windows sandbox support or installer trust.

## Verify sessions and resource limits

Run `history.py /path/to/jmax` on a Linux x86-64 host with Bubblewrap and unprivileged namespaces. The test compares a direct session with isolated batch and streaming sessions. Each transcript includes a failed replacement, a fresh evaluation, undo, a reset, an unbound name and a final successful calculation. For each transport it finds the work, depth, heap, input and output limits. The exact five limits must work together. Reducing any one by one unit must fail twice and allow a clean recovery. The streaming path may already have returned complete earlier frames.

To repeat the single-expression budget checks, copy the executable as `jmax`, the numerical inputs from the Windows section above, and `json_limits.py` into a temporary directory. Generate the native values there and run the test.

    python3 -c 'import json; print(json.dumps({k:r["value"] for k,r in json.load(open("native-report.json"))["answers"].items()}))' > native.json
    python3 -B json_limits.py

For command checks, copy the files in [commands](commands) and `exercise.py` together. Set JMAX_STUDY_LEAN to the root of a Lean 4.36.0 installation. Run `python3 -B exercise.py /path/to/jmax isolated SHA256` with the actual Linux x86-64 SHA-256 from the signed record. The ARM64 study uses `direct` in place of `isolated`. A successful direct check carries no claim about operating system isolation.

## Browser checks

Run `live_workers.py` in a temporary directory with cases.json, controls.json and the x86-64 native-report.json. Install Playwright for Python and set CHROMIUM_PATH to the Chromium executable. The script uses the worker URLs loaded by the public Notebook and Studio, then takes the browser context offline. Each worker evaluates the numerical cases and exercises resource errors, recovery, input boundaries and binding reset. The published WebAssembly kernels have their own versions.

## Interrupted measurements

The local application restarted during data collection. The entire first host tier 2 study had been collected. The other two partial studies had no complete packet. We kept all completed packets, ran only tier 0 on the first host and ran both tiers on the second. The first and resumed host observations are separate in environment.json. Independent repeats should preserve the raw packets from each run and never substitute windows between runs.

## Incomplete expressions

The isolated rc.25 transport withholds the parser diagnostic for `1+` because its wording resembles a credential assignment. The history test checks this refusal and recovery separately on both transports. It uses an unresolved variable to exercise a failed edit within each continuing transcript. Keep content filtering enabled.

## Apple builds

The ad hoc ARM64 rc.25 executable was built with Rust 1.100.0 and libprotoc 37.1. Its SHA-256 is `92414383655fbd5a4ce5e866625730a4b1e24caad5dc19501b766e2bb61d27e8`. The Intel build has SHA-256 `889cd34036f302da000908852da198c873e91b4c055e3ef61919092f745e96a1`. We verified the Mach-O architecture and local signature of each. Only the ARM64 build ran the numerical and isolation checks. The macOS resource tests omit the Linux-only address-space flag. Work, heap, depth, input and output are checked on both systems.

## Additional host slots

On Framework 2 the original fixed-load study completed. During the next study, the 1,500-second peer timer expired before all 33 rounds finished. The runner detected the stopped peer and wrote no score. For subsequent studies use one slot per study and the 3,600-second load-generator lifetime in continuous.py. The harness terminates those processes at the end of each study and verifies that all remain active until the last reply. Keep the slot lifetime independent of individual reply deadlines.
