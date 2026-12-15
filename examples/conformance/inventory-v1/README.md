# JMax compatibility inventory v1

[Search the inventory](https://openie-dev.github.io/jmax/reference/inventory.html) or [read the records](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/inventory-v1). This edition freezes scope v1 immediately before inventory acceptance. The live [dashboard](https://openie-dev.github.io/jmax/reference/dashboard.html) records later changes.

**Recheck results from JMax 0.1.33 that use clamp.** The released notebook and browser engine returned the lower bound for all three-argument scalar calls in our reproducer. In particular, `clamp(8,1,4)` produced 1. The corrected kernel and native research builds returned 4. Identify the executable by its hash. The CLI preview still uses the 0.1.33 version string.

## Coverage contract

- Each ecosystem profile describes the input language, interfaces, workflow families, relevant packages and reasons for exclusions. The filter follows the workstreams assigned to that profile. U through X apply across families. The migration entries link to [the source conversion contract](../development/migration/). Julia, GNU Octave and R have reference executions for those cases. MATLAB, Mathematica and Simulink retain their outstanding direct comparisons.
- Each of the 120 workflow rows includes the acceptance text, previous result and evidence or a reason for withholding credit. In this snapshot X01 itself is pending review to avoid citing its own result. Historical evidence remains specific to its tested build.
- The declaration index merges the release compiler and evaluator names, runtime operations, 309 entries in 16 import modules, browser discovery and the built-in function guide. Internal operations and aliases can appear here. The grammar section lists lexical tokens, keywords and syntax tree variants. A listing proves a declaration only. Untested forms are excluded from numerical counts because signatures and implementation coverage vary by interface.
- All 99 public top-level command help records and 92 MCP input schemas were collected from the Linux release. Seven commands are excluded from MCP by its visibility rules. The raw schema records describe discovery only. The 17 WebAssembly declarations include the generated initialization function.
- The fixed numerical cases compare native notebook and browser workspace results independently against scalar and array expectations. Each result must have the expected shape, finite entries and absolute error at most 1e-12. The normal CDF approximation uses 1e-9 at zero. `mask` is flattened and `spsolve` is inspected through its solution field. Array reshaping follows the first axis first. The Smith center is the north pole. The tests distinguish rejection from a wrong value.
- The preview corrects scalar clamp, dot product, vector norm, transpose, matrix product, trace and constructors including aliases. Dimensions must be positive integers with at most one million output entries. The notebook also charges the shared evaluation budget. The preview matches 100 controls. The remaining 15 rejected cases retain their inputs and diagnostics. No untested overload, toolbox, file format or external implementation receives credit by association.

## Replay

Use Python 3.10 or newer with assertions enabled. From this directory in a public checkout, the following commands require no network access or additional packages.

```sh
records=../../../conformance/evidence/inventory-v1
python3 judge.py "$records"
python3 check.py "$records"
```

To collect new records, copy this directory as `suite` in a clean working directory, create `result` and supply the target executable. Place its matching browser bindings at `kernel.mjs` and `jmax_wasm_bg.wasm`. The release identifiers and checksums are in the manifest. The WebAssembly runner uses Node.js and the real workspace export. For browser interaction use the hosted page or the offline copy. Do not mix results from different kernels.

```sh
mkdir -p result
python3 suite/controls.py
python3 suite/interfaces.py /path/to/release/jmax
python3 suite/native.py /path/to/release/jmax
node suite/browser.mjs
```

For the corrected builds, run the following in a separate directory with the corresponding browser files. The negative controls include reversed bounds, wrong arity, oversized matrices, invalid dimensions, vector lengths and recovery.

```sh
mkdir -p result
python3 suite/controls.py
python3 suite/native.py /path/to/preview/jmax
node suite/browser.mjs
python3 suite/regression.py /path/to/preview/jmax
node suite/guard.mjs
```

Compare those two `native.json` and `browser.json` pairs with the release and `next-` records. The public index uses frozen declarations and their Rust source digests. Regenerating that source snapshot requires private repository access. The reference tools' entire package catalogs are outside the scope of this JMax inventory because they do not have one-to-one JMax execution contracts.
