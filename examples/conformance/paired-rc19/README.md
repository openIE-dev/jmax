# Reproduce the Linux matrix preview

Use an empty private directory on Linux x86-64 with Python 3.11 or newer, OpenSSH and bubblewrap. Keep assertions enabled. Follow the verification steps for [rc.20](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.20) and [rc.19](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.19) in separate directories. The [measurements](../../../conformance/evidence/paired-rc19/README.md) include both versions.

1. Copy the verified rc.20 executable as jmax and the verified rc.19 executable as jmax19. Add dense_edges.py, json_limits.py, stream_edges.py, [cases.json](../survival-v1/cases.json), [controls.json](../../../conformance/evidence/inventory-v1/controls.json) and [native.json](../../../conformance/evidence/session-rc15/studies/native.json).
2. Run `python3 -B dense_edges.py`, `python3 -B stream_edges.py` and `python3 -B json_limits.py`. Compare dense.json and json-limits.json to the reports. The exact limits include command startup and source parsing.
3. For the installer checks, place the verified rc.20 installer, tar and signed checksums in dist. In the parent directory put the pinned allowed_signers, [entry_cases.json](../release-rc13/entry_cases.json), guard20.py as guard.py, verify20.sh and the verified stable Linux archive. Run `bash verify20.sh`. These tests use disposable homes.
4. For the project and integral controls, use a scratch copy of the public repository with rc.20 installed under a temporary HOME. Place install.py in that checkout's root. Run `python3 -B examples/conformance/paired-rc19/projects.py` and `python3 -B examples/conformance/paired-rc19/pulse.py /path/to/jmax --save pulse58.json`. Use the [RF fixture instructions](../rf-window-v1/README.md) separately.

## Literal cubes and exact-budget comparisons

Repeat with [rc.21](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.21) as jmax and verified copies of rc.20 and rc.19 as jmax20 and jmax19. Use json_limits21.py as json_limits.py and guard21.py as guard.py. Run the same controls, then `python3 -B cubes.py`. This compares ordered products with independent summation and the earlier executable under a relative tolerance of 2 × 10⁻¹⁵. The impulse to infer a speedup from fewer operations should be checked against the observed times.

From a public checkout, `python3 -B examples/conformance/paired-rc19/parity21.py /path/to/jmax` reruns the 124 native answers under all five exact budgets and compares them with each retained export. Omit the path to check the saved results. Use parity.py for rc.20. The reference programs were not rerun for this comparison.

## Replay scheduling

Run `python3 -B examples/conformance/paired-rc19/recheck.py` in the public checkout. This checks all 108 packets, fixed inputs, four modes, numerical answers, scheduling records, previous misses, new misses and medians. Add `--require-all` for strict qualification of the latest candidate. The normal replay validates the record even when its result is a failure. Add `--references-only` for the Julia, R and Octave tables alone. Use `python3 -B examples/conformance/paired-rc19/receipts.py` to check the archived workflow records and `--require-all` to require completion.

To collect new observations use a private working directory on an approved Linux host. Run each study in a clean folder. Use a host measurement slot and preserve workload conditions and results, including failures.

- Place the verified Linux rc.15 tar as linux.tar and its installer as install.py with [placement.py](../release-rc15/placement.py), vectors.py and a copy of [performance](../performance). The four physical cores are selected from the allowed CPU set.
- Copy the verified candidate executable as jmax and its matching installer as plain19.py, plain20.py or plain21.py. For rc.19 use pair19.py, continuous.py and score.py. For rc.20 and rc.21 use locality.py plus the corresponding continuous20.py and score20.py or continuous21.py and score21.py, naming them continuous.py and score.py in the scratch directory.
- For each load, run `python3 -B continuous.py original 2`, then `python3 -B score.py original?.json`. Save the three raw and score pairs before changing conditions. Repeat for confirm and fresh. The 2 adds two fixed competitors on each core. Repeat with 0 for moving peers alone. A complete panel requires both machines.
- Run test_pair.py and test_locality.py on Linux. To test an installed client's behavior, place client20.py or client21.py beside the matching signed installer and archive in a private folder, then run the matching test_client.py or test_client21.py. These are dedicated expression-only clients. Individual settings are scoped to the calling thread and children. The rc.19 experiment is a separate diagnostic. Linux can treat a restored numeric slice as an explicit setting even when it equals the default.

The client-side experiments run one request at a time. Each role gets all 25 requests, with four initial replies and 21 timed replies per window. The first response includes process startup. The twentieth ordered duration out of 21 is the p95. Pair before taking the median. Compare against the pinned control using the unrounded 1.30 ceiling. The CPU and queue counters represent a whole window, not a single request.

## Check for displaced misses

From the public checkout run `python3 -B examples/conformance/paired-rc19/history.py` to verify [the per-window history](../../../conformance/evidence/paired-rc19/history.csv). The file includes all 1,296 identities for each of four studies. Each number compares a paired p95 with the pinned control. A value above 1.30 is a miss. The last column compares rc.20 and rc.21. Filter for `new` even when the aggregate score improved. Run `test_history.py` for the displaced-miss, threshold and malformed-record controls.
