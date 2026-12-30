# Workflow audit

From a clean public checkout run `python3 examples/conformance/workflows-rc5/catalog.py > inventory.csv`. The file locates Markdown fences in the book, example tree and root README. Recorded cases can cover part of a block. A review row can be expected output, an older release, an interactive task or an untested instruction. Inline commands and web-only instructions still require review. Row counts are not acceptance credit.

Run `node examples/conformance/workflows-rc5/web.mjs engine` with the deployed jmax_wasm.js, jmax_wasm_bg.wasm and budget-v1.js in engine/. This exercises the Studio workspace API for seven examples including both Smith coordinate round trips and an extremely small matrix. The independent Linux replay and performance steps are described in the [evidence](../../../conformance/evidence/delivery-rc5/README.md).
