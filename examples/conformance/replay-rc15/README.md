# Reproduce the January 1 checks

[Read the results](../../../conformance/evidence/replay-rc15/README.md) or [install the optional Linux selector](https://openie-dev.github.io/jmax/install.html#optional-linux-cpu-selection). The selector applies only to one launch. It never changes the machine's default CPU policy.

## Linux startup

Use a disposable copy of this directory on Linux x86-64 with at least two physical cores available. Verify the [rc.15 downloads](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.15) against the trusted signing key. Put the verified install.py here. Copy ../release-rc15/placement.py here as placement14.py. Run `python3 -B test_placement.py` and `python3 -B launch.py /path/to/jmax-0.1.34-rc.15-x86_64-unknown-linux-gnu.tar` with assertions enabled. The test installs into a temporary home, briefly loads one CPU and writes launch.json. It includes the cost of CPU selection and process startup. Each diagnostic sample is a separate invocation.

For the independent timing series use the [previous measurement driver](../release-rc15/measure15.sh) and its original placement14.py, performance fixtures and pinned rc.14 and rc.15 executables. These series time the engine after placement. Keep their results separate from launch.json.

## Archived examples

Work only in disposable copies. The scripts use the versions and hashes in the [inventory](../../../conformance/evidence/replay-rc15/catalog.csv). The original shell blocks remain the reference for prerequisites.

- From a public checkout run linux-replay.sh with CPU 8 available, the reference container, pinned Julia, R and Octave. Then run archive.sh with Docker and the Lean toolchain. The latter uses the verified 0.1.33 archive left by the former.
- historical.sh takes the original, corrected and receiver executables in that order. Stage the corresponding WebAssembly assets in inputs and the 0.1.9 dispatch fixtures in iteration. It checks the independent archived engine hashes before comparing results. The [historical log](../../../conformance/evidence/replay-rc15/workflows/historical.log) identifies the compared files.
- For the signed notebook, save the [recovered runner](https://openie-dev.github.io/jmax/downloads/jmax-replay-934e6f4551c4.mjs) as examples/conformance/development/history/jmax-replay.mjs and run replay.sh from the checkout root with Node 22. The script verifies the pinned SHA-256 before starting the runtime. archive.mjs is the alternative reconstruction driver for the original website sources.
- Run catalog.py and audit.py from this directory in a scratch checkout. The first advances only reviewed blocks with matching hashes and named replay results. The second pairs equal bodies in the same document in order. Review differences against the signed results before publishing any new inventory.
