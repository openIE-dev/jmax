# Reproducing Linux notebook sessions

Use a clean checkout at the release revision with Python 3.11 or later, assertions on, and a Linux x86-64 host with four physical cores, scheduler statistics and permission to run two competing processes. Keep the signed release inputs from rc.15 and rc.17 separate. Verify both archives and installers before use.

## Offline checks

Run `python3 -B recheck.py` from this directory to reconstruct 36 raw timing packets, recheck each numerical reply and compare the two notebook runs to the four retained reference sets. The repository command `python3 -B conformance/track.py --check` validates the signed manifest and tracker.

For a new timing study copy the sibling performance directory and the rc.15 placement.py, install.py and Linux tar (as linux.tar) into an empty directory. Copy vectors.py, the verified rc.17 executable as jmax and both sets of experiment files from here. Set umask 077. Keep each experiment in its own directory so packets are never overwritten.

| Policy | Runner | Scorer | Launcher |
| --- | --- | --- | --- |
| Linux scheduling | continuous.py | score.py | ready.py |
| Sample CPU load on startup | local_continuous.py | local_score.py | local.py |

Invoke the corresponding runner as `python3 -B RUNNER original`, repeat with confirm and fresh, then run `python3 -B SCORER original?.json confirm?.json fresh?.json`. The runner installs rc.15 temporarily and stages the verified candidate in a different private directory. Each study starts its own pair of CPU peers. For customer use the signed downloads are called ready17.py and placed17.py respectively.

## Numerical and resource checks

Run history.py and equivalence.py with the rc.16 and rc.17 executable paths in order. Run accept.py with the new executable and an empty output directory. To repeat the combined limits study put controls.json from conformance/evidence/inventory-v1, cases.json from examples/conformance/survival-v1, the matching host's bounds.json and the tested jmax in the working directory. Run `python3 -B budgets.py`. Heap means live Rust allocations. It excludes foreign allocations and total resident memory.

## Four external workflows

Use [the collection commands](../latency-rc16/README.md) on the required systems. Then run `python3 -B workflows.py` to reconcile each original block with today's documents. Add the following options for reports already collected. Paths are local and the command never uploads results.

| Option | Arguments in order |
| --- | --- |
| --windows | Windows receipt directory |
| --cuda | CUDA receipt directory and exact SM 110 executable |
| --wolfram | Wolfram receipt directory |
| --rf | RF receipt directory, predictions CSV and measured CSV |

Add `--require-all` for a nonzero exit when any report is missing. Missing, duplicated or edited source blocks require reconciliation. Matching results still require provenance review. Run `python3 -B test_workflows.py` to exercise incomplete, changed, duplicated and mismatched submissions.
