# Reproduce the Linux literal-square study

Run on an approved Linux x86-64 host with four physical cores, Python 3.11 or newer, assertions enabled and OpenSSH. Use the verified rc.15 installer and archive for controls. The new executable is in the signed rc.18 archive. The installed preview lives in jmax-square-lab.

## Timing

From this folder run `python3 -B recheck.py` for offline replay. It rechecks the 36 raw packets, reconstructs the scores and compares both notebook runs with the four retained numerical references. From the repository root, `python3 -B conformance/track.py --check` verifies the manifest signature and scorecard.

For a fresh measurement use two private empty directories. In each, put the sibling performance directory, the rc.15 installer as install.py, the rc.15 Linux archive as linux.tar, the signed rc.15 CPU selector as placement.py, the verified rc.18 executable as jmax and the vectors.py file from this folder.

| Policy | Launcher | Runner | Scorer |
| --- | --- | --- | --- |
| Linux scheduling | ready.py | free_continuous.py | free_score.py |
| CPU selection at startup | local.py | continuous.py | score.py |

Copy the indicated files into each directory. Use umask 077 and run `python3 -B RUNNER original`, then confirm and fresh as separate invocations. Run `python3 -B SCORER original?.json confirm?.json fresh?.json`. Each invocation starts its own pair of competing processes. The public launcher names are ready18.py and placed18.py respectively.

## Numeric and assistant checks

- Run squares.py, history.py and equivalence.py with paths to the verified rc.17 and rc.18 executables in that order. The first checks squares against direct multiplication and independent summation. It also checks individual products against exact rational arithmetic.
- Run accept.py with the rc.18 executable and a new output directory. Its inputs are the frozen rc.13 test drivers.
- For budgets.py, assistant.py and assistant_notebook.py, put jmax, the host's bounds.json, controls.json from conformance/evidence/inventory-v1 and cases.json from examples/conformance/survival-v1 into a private working directory. Run each with Python. The notebook test stages one synthetic file at a time, with independent tool and file grants. The calculator and notebook have different input surfaces.
- To repeat the external workflow review, use [the receipt checker](../session-rc17/README.md) on the original evidence system. The tests in this folder do not manufacture Windows, CUDA, Wolfram or instrument receipts.
