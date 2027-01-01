# Sustained interactive replay and notebook limits

Use a fresh checkout, Linux x86-64, Python 3.11 or later and verified release files. Run only on an approved test host. The standalone ready.py launcher requires the rc.16 installer and leaves scheduling to Linux. The other launchers are experiments.

## Verify the retained results

From this folder run `python3 -B recheck.py` to reconstruct all 16 timing packets, recheck all numerical responses and compare the two sets of notebook results with the retained MATLAB, Octave, Julia and R outputs. Run `python3 -B test_pool.py` and `python3 -B test_review.py` for the scheduling and receipt controls.

## Collect fresh results

Use a disposable directory per test. Verify the published signatures and checksums before unpacking. Copy the performance folder beside score.py, the rc.15 Linux tar as linux.tar, the corresponding install.py, placement.py and interactive.py, and the signed rc.16 Linux executable as jmax. Use a host with four physical cores available and Linux scheduler statistics enabled. Use a private umask of 077.

- For initial comparisons copy sessions.py and linux-session.py. Run `python3 -B sessions.py queues` then `python3 -B sessions.py ordinary`. Score both packets using `python3 -B score.py queues.json ordinary.json`. The selector checks three observations from [Linux scheduler statistics](https://docs.kernel.org/scheduler/sched-stats.html) at startup. A missing observation preserves the original CPU mask.
- For the sustained test copy continuous.py and ready.py. Run `python3 -B continuous.py` and `python3 -B score.py cycle?.json`. The same two competing processes stay active for all 33 rounds. Each cycle contains 11 rounds with 275 new edits per task, each repeated in nine successive measurement windows. The two peers change cores before each window. Every mode sees the same four physical CPUs and peer pattern.
- For the separate scheduler experiment in a new directory copy experiment.py as ready.py and repeat the sustained run. This requests a 2 ms fair-scheduler slice for the launcher. It checks its CPU set, priority and nice level. The report renames those three cycle files to slice0, slice1 and slice2. The public launcher has no scheduling changes.

For the notebook replay, use the conformance and examples directories from the repository, ready.py, boundary.py, validate.py, checks.sh and the rc.16 installer and its own signed archive as linux.tar. Supply latency-rc16/guard.py, release-rc13/entry_cases.json, the session-rc15/studies folder as studies, and the original loader.mjs and survival.wasm used for the session study. Run `bash checks.sh`. Only the saved commercial and scientific reference outputs are reused.

## Verify external workflow receipts offline

Run the [four collectors](../latency-rc16/README.md) first. Keep their outputs outside the checkout. Use `python3 -I review.py OUTPUT` for Windows and Wolfram. Append the exact CUDA executable for CUDA, or the two original CSVs in prediction and measurement order for RF. The review command reads files, validates the report and checks its source hashes. It never launches a supplied executable. A passing receipt still requires independent provenance review.
