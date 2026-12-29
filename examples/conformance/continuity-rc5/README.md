# Reproduce the project and interface checks

Use the [published guide](https://openie-dev.github.io/jmax/reference/projects.html) and [results](../../../conformance/evidence/continuity-rc5/). Run from this source directory at tag projects-0.1.34-rc.5. Use absolute paths for the stable and preview executables, the jmax-pkg tool, and the SDK extraction root. The release examples are public synthetic data.

```sh
python3 -B assemble.py projects.zip
python3 -B replay.py projects.zip "$sdk" "$tool" "$stable" "$preview"
python3 -B compatibility.py "$stable" "$preview"
python3 -B permissions.py "$preview"
python3 -B examples.py "$stable"
python3 -B examples.py "$preview"
```

The assembler uses the original catalogs for stable. Preview manifests opt in to the exact preview. The checked-in preview catalogs were created by executing each example's publish.py against those manifests with a fresh disposable demonstration key. The assembler checks each signed payload against its source. Run verify_catalog.py on the extracted projects for independent signature checks with OpenSSL 3. Use the included README for the full rejection checks and Julia comparisons. Use the SDK's own tests/run.sh for the C, Rust and Python client replay.

For the Linux-only runner, prepare the pinned image from the guide and run the following.

```sh
python3 -B test_offline.py offline.py "$preview" "$tool" projects.zip
```

The two notebook checkers in examples/modem and examples/signal-processing accept the executable path as their only argument. Run each check.py with NumPy and SciPy available. The adjacent conformance/check-boundaries.py uses mpmath.
