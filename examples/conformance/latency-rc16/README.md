# Reproduce the Linux range experiment

Use an approved Linux x86-64 build host with four available physical cores, scheduler statistics and Python 3.11+. Work in a fresh folder. Copy sessions.py, score.py, slice.py and the sibling performance directory there. Supply the signed rc.15 install.py, interactive.py and placement.py alongside the signed rc.15 Linux archive named linux.tar. Verify all signatures and SHA-256 lists before running. Use the rc.16 executable from the signed Linux-only release for NEW.

Run each command separately. Move shared.json to the indicated file after each run. Results from earlier runs are never dropped. The control accepts the original packet format without a candidate field.

    python3 -B sessions.py
    mv shared.json control.json
    python3 -B sessions.py "$NEW"
    mv shared.json range.json
    python3 -B sessions.py "$NEW" --short
    mv shared.json short.json
    python3 -B score.py control.json range.json short.json

Only the last run needs Linux fair scheduler slice support via glibc. This experiment requests 250 μs on the launcher and checks the scheduling class, priority, nice level and CPU mask. The distributed installer uses the default scheduler. For the two ABI controls, run equivalence.py OLD NEW and accept.py NEW RESULTS from this checkout. The latter reuses the rc.13 fixtures. For the installer controls use verify.sh in a temporary directory with a fresh copy of the five release files under dist, the previously trusted allowed_signers above it, guard.py, entry_cases.json from release-rc13 and the verified 0.1.33 Linux archive.

## Collect the outstanding workflow results

Run from this directory in a clean checkout. Each OUTPUT must be a new private path outside the checkout. The command leaves original reports and a receipt with input and output hashes. Check provenance before crediting a result. Keep all private calibration data and commercial exports private.

| Environment | Command |
| --- | --- |
| Clean Windows x64 and PowerShell | python -B workflow.py windows OUTPUT |
| Wolfram kernel with a valid license | python3 -B workflow.py wolfram OUTPUT |
| SM 110 under the approved GPU lock | python3 -B workflow.py cuda OUTPUT /absolute/path/to/jmax |
| Independent VNA and spectrum readings | python3 -B workflow.py rf OUTPUT predictions.csv measurements.csv |

For RF, use the [trace format](../rf-window-v1/README.md) and include both quantities in each file. Confirm detector, calibration validity, reference plane and assumptions independently. For CUDA, collect a fresh CPU control and the device run together. Compare with the signed historical CPU and Metal receipts. Never treat a copied GPU result or a synthetic fixture as a new measurement. Windows archive verification is separate from Windows signing and installer qualification.
