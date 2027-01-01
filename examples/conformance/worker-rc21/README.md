# Replaying the Linux scheduler and native checks

Use an unmodified public checkout with Python 3.11 or later and OpenSSH. At the repository root run

    python3 -B conformance/track.py --check
    python3 -B examples/conformance/worker-rc21/compare.py
    python3 -B examples/conformance/worker-rc21/recheck.py

The second command compares each recorded native reply with the original expression and all four retained exports. The third reconstructs the 36 raw packets, checks 1,425,600 replies and compares 1,296 window identities with the previous rc.21 default run. Add `--require-all` to the last command to require every ratio to pass. It currently exits unsuccessfully.

## Repeating the pressure test

Use two Linux x86-64 hosts with four available physical cores each and support for both isolated execution and the scheduling hint. In a clean working directory copy this folder, [performance](../performance), [placement.py](../release-rc15/placement.py), the verified rc.15 archive as linux.tar and its installer as install.py. Place the verified rc.21 executable there as jmax and its installer as plain21.py. Run `bash run.sh` once on each host. Keep every packet, with no replacement windows. Collect each host under linux or linux2, retaining the score files and compressing the raw JSON files with gzip -n. Use a separate copy of the study directory for any fresh measurement. The signed public results must remain unchanged.

The caller keeps its scheduling settings. The optional worker requests 100 microseconds only for streaming JSON sessions, retains four cores and uses the same sandbox and executable as the default. The recorded scheduling counters must confirm the request. Ordinary launches remain unchanged. Compare the pinned rc.15 control with each mode separately. A median of 11 paired p95 ratios over 1.30 misses. Each comparison uses 21 timed replies following four warmups.

## Native inputs

Place the cases.json and [controls.json](../../../conformance/evidence/inventory-v1/controls.json) files used by [survival-v1](../survival-v1/verify.py) in a clean directory and run `python -B check_native.py PATH_TO_JMAX` there. The script checks the platform and binary hash. For Windows threshold checks add [entry_cases.json](../release-rc13/entry_cases.json) and run `python -B windows_limits.py PATH_TO_JMAX SHA256`. These are entry checks. They do not exercise the interior of every algorithm.

For direct Linux ARM64 command tests copy exercise.py into an empty folder with these inputs relative to examples/

- conformance/release-rc13/entry_cases.json and conformance/manual-v1/inputs.py
- conformance/glm-example.json, conformance/lm-example.json and conformance/development/accelerators/input-719.json
- datasets/receiver.json, models/deployment.json, learning/ridge.json, streaming/power.csv and streaming/power.schema.json
- conformance/science-v1/receiver.jmnb as study.jmnb and the viewer directory as pkg, checked against [viewer.sha256](../commands-rc6/viewer.sha256)

Set JMAX_STUDY_LEAN to an extracted Lean 4.36.0 distribution. Run `python3 -B exercise.py PATH_TO_JMAX native SHA256`. This uses temporary synthetic projects, reads the precise build hash before and after, searches for three minima and tests one-unit refusals and recovery twice. No customer data is required.
