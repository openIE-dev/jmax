# Reproduce the rc.23 checks

Use an unmodified public checkout with Python 3.11 or later and OpenSSH. At the repository root run

    python3 -B conformance/track.py --check
    python3 -B examples/conformance/stream-rc23/compare.py
    python3 -B examples/conformance/stream-rc23/recheck.py

The second command compares each recorded native reply with the original expression and all four retained exports. The third reconstructs the 36 raw packets, checks 1,425,600 replies and compares 1,296 window identities with the rc.21 worker run. Add `--require-all` to the last command to require every ratio to pass.

## Repeating the pressure test

Use two Linux x86-64 hosts with four available physical cores each and support for both isolated execution and the scheduling hint. In a clean working directory copy this folder, [performance](../performance), [placement.py](../release-rc15/placement.py), the verified rc.15 archive as linux.tar and its installer as install.py. Place the verified rc.23 executable there as jmax. The published plain23.py matches the signed installer. Run `bash run.sh` once on each host. Keep every packet, with no replacement windows. Collect each host under linux or linux2, retaining the score files and compressing the raw JSON files with gzip -n. Use a separate copy of the study directory for any fresh measurement. The signed public results must remain unchanged.

The caller keeps its scheduling settings. The optional worker requests 100 microseconds only for streaming JSON sessions, retains four cores and uses the same sandbox and executable as the default. The recorded scheduling counters must confirm the request. Ordinary launches remain unchanged. Compare the pinned rc.15 control with each mode separately. A median of 11 paired p95 ratios over 1.30 misses. Each comparison uses 21 timed replies following four warmups.

## Native inputs

Place the cases.json and [controls.json](../../../conformance/evidence/inventory-v1/controls.json) files used by [survival-v1](../survival-v1/verify.py) in a clean directory and run `python -B check_native.py PATH_TO_JMAX` there. The script checks the platform and binary hash.

For direct Linux ARM64 command tests copy [exercise.py](../worker-rc21/exercise.py) into an empty folder with these inputs relative to examples/

- conformance/release-rc13/entry_cases.json and conformance/manual-v1/inputs.py
- conformance/glm-example.json, conformance/lm-example.json and conformance/development/accelerators/input-719.json
- datasets/receiver.json, models/deployment.json, learning/ridge.json, streaming/power.csv and streaming/power.schema.json
- conformance/science-v1/receiver.jmnb as study.jmnb and the viewer directory as pkg, checked against [viewer.sha256](../commands-rc6/viewer.sha256)

Set JMAX_STUDY_LEAN to an extracted Lean 4.36.0 distribution. Run `python3 -B exercise.py PATH_TO_JMAX native SHA256`. This uses temporary synthetic projects, reads the precise build hash before and after, searches for three minima and tests one-unit refusals and recovery twice. No customer data is required.


## Check for displaced misses

Run `python3 -B examples/conformance/stream-rc23/changes.py --require-all` to require every worker window on both loads. This checks the whole set, including previously successful windows. The strict option on recheck.py additionally requires default scheduling to pass. Run changes.py without flags to validate the saved comparison, including any failures. The per-task engine CPU ratios are medians of matched observations from two different runs. Background traffic can affect the comparison.

## Budget and installer replay

1. Put the Linux x86-64 rc.23 executable in a private folder as jmax. Copy the two numerical input files from the native test. Save the answers object from [parity.json](../../../conformance/evidence/stream-rc23/linux/parity.json) as native.json. Run `python3 -B json_limits.py` there. The checker finds the minimum accepted work, depth and heap, adds the byte counts, then exercises all five limits together in both modes. Each refusal is followed by a fresh process with the full budget.
2. At the repository root run `python3 -B examples/conformance/stream-rc23/parity.py` to recompare recorded values, or append the absolute executable path to exercise the isolated stream. Run `python3 -B examples/conformance/stream-rc23/pulse.py /path/to/jmax` to repeat 38 symbolic checks.
3. To run verify23.sh, place the five signed Linux release files in dist. Put a previously trusted allowed_signers, [entry_cases.json](../release-rc13/entry_cases.json), the verified 0.1.33 Linux tar.gz, guard.py, worker23.py and its [signature](../../../docs/src/downloads/worker23.py.sig) beside that folder. Run in a new temporary folder. The installer test changes a disposable binary to check rejection.
4. Run `python3 -B distributions.py TRUSTED_SIGNERS RC15_DIR RC22_DIR RC23_DIR RC24_DIR` from this directory. Supply the macOS, Windows and both Linux release folders in that order. This checks the JMax signature, pinned package hashes, expected contents, CPU architecture and software inventories without executing the archives. Separate platform signing and installation checks are needed.

## Private study notes

Follow the [moderator guide](../sessions-v1/README.md). Keep records outside the checkout. With permission, use a participant code, a separate row per step, UTC times including Z, numeric active seconds and the original notebook SHA-256 on each row. Leave help and failure notes empty when there were none. Enter the correction hash only on rows with a revision.

Run `python3 -B observations.py scientist SHEET.csv ORIGINAL.jmnb` or use engineer for the marker exercise. Append `--revision REVISED.jmnb` when applicable. The local summary checks dates, file identity and consistency. It omits free text and participant codes. It rejects the published control notebooks. A reviewer still needs to establish consent, independence, task outcome and the participant's explanation. Run `python3 -B test_observations.py` for synthetic checks.

## Check the rc.24 command status fix

The moving-load run on the second x86-64 host was interrupted before it produced a scored packet. The restarted set used the original workload, baselines and limits. Independent validation ran on other CPUs on the same host. These are observations under load, with no guarantee of an idle host.

Only rc.23 was measured for latency here. That build can return a successful shell status on a missing input grant. Use rc.24 for scripting. Run `python3 -B examples/conformance/stream-rc23/status24/review.py` to compare the same command names and inspect the 36 corrected exits. The emit example grants access to its source and creates model.onnx. Only the ingest example needs that model as input. The direct and isolated runs each exercise 100 examples. These tests do not establish every possible algorithm or input is covered.

To repeat the corrected isolation test, use the native input files above and [the updated exercise](status24/exercise.py). Set JMAX_STUDY_LEAN as above and run the command below on a compatible Linux x86-64 system with namespace isolation enabled. Replace PATH_TO_JMAX with the verified rc.24 executable.

    python3 -B exercise.py PATH_TO_JMAX isolated b619d411b2e327363b935af25c8e1bb3feb81766519d52f3b5e7d9bf0a0aba17

The report is isolated.json. Keep it in the scratch directory. For the rc.24 numerical and lifecycle tests use the corresponding files in [status24](status24/) with the rc.24 installer and worker. The signing identity must match the one you previously trusted.
