# Verify startup CPU selection on Linux

Use the signed rc.18 x86-64 preview and Python 3.11 or later. Keep assertions enabled. The new [launcher](start18.py) samples CPU counters during interactive startup. When an eligible core has idle time, verification runs there. The original allowed CPU set must be restored before launching the isolated session. If the system cannot select a core, verification still runs. A failed restoration stops the launch. Other commands skip CPU selection.

## Reproduce the measurements

1. Follow [the earlier timing setup](../square-rc18/README.md) for the rc.15 control, placement.py, performance directory and verified rc.18 jmax executable. Use continuous.py, vectors.py, score.py and start18.py from this directory. Use a private, empty working directory per machine.
2. Run `python3 -B continuous.py original`, then `python3 -B continuous.py confirm`, then `python3 -B continuous.py fresh`. Keep the peer processes and session order unchanged. Run `python3 -B score.py original?.json confirm?.json fresh?.json`. The label shared is the startup-only launcher, pinned is the previous rc.15 selector and direct is the rc.15 installer control.
3. From the repository root, `python3 -B examples/conformance/startup-rc18/recheck.py` reconstructs every archived score and compares the queue measurements and previously missed windows. `python3 -B conformance/track.py --check` checks the manifest and tracker. Run `python3 -B test_start.py` from this folder after installing rc.18 in a disposable home with at least two permitted CPUs.

## Workflow checks

- Put the verified rc.18 executable in a private working directory as jmax. Copy controls.json from conformance/evidence/inventory-v1, cases.json from examples/conformance/survival-v1 and bounds.json from conformance/evidence/square-rc18/linux. Run meter.py and then frames.py there with Python. Each test uses temporary project files. The first searches for minimum limits with a notebook request and a ping. The second uses a single request to make partial responses detectable.
- For live_workers.py add the matching native.json to the same directory and use Playwright with CHROMIUM_PATH set to Chromium. It loads the worker URL observed on each public page in a new context, then disconnects that context before evaluating the cases. This exercises the worker, separate from full editor interactions.
- Run `python3 -B examples/conformance/manual-v1/replay.py /path/to/jmax /path/to/lean results --published` on a build host using Lean 4.36.0 and the verified rc.18 binary. This checks executable examples in new directories.
- Run audit.py from a scratch working directory to regenerate manual-current.csv. Use [the four workflow checks](../session-rc17/README.md) to attach private results on the relevant machines. Keep raw measurements private. Control results alone do not count as observations.

A successful evidence replay means the saved scores are reproducible. Append `--require-all` to recheck.py to also require 216/216 for every study. That command exits unsuccessfully if a single paired window exceeds the original ceiling.
