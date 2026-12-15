# Studio project editing and recovery

Open [Studio](https://charlot-lang.dev/studio/), download [calibration.jmx](https://raw.githubusercontent.com/openIE-dev/jmax/main/examples/conformance/development/project-editor/calibration.jmx) and choose **Open**. Start in a new browser profile to avoid duplicate project paths. All measurements in this example are synthetic.

1. Run `实验/功率.jm`. Two successive stages double 5 W to 10 W and then 20 W. The separate script has its own `gain` and returns 15 W.
2. Open **Symbols**. Check the typed signature, help from the comment and file location. Choose the location to jump to the definition. Ctrl + Space completes a name, Shift + F1 opens help, F12 follows a definition and F2 starts a rename.
3. Rename `gain` to `amplify`. Three files change. The comment, string and unrelated script stay intact. Renaming to `convert` would conflict and must fail. Edit the factor in `增益.jm` from 2 to 3. The output becomes 5 × 3 × 3 = 45 W.
4. Introduce a syntax error in that library. **Symbols** on the main file links to the diagnostic. Use **Files → Backups → Restore before rename** to undo the project change. Recalculate to see 20 W.

Studio resolves `include("folder/file.jm")` relative to the including file. Put it on a separate top-level line. Reachable libraries may contain declarations and includes. A dependency loads once, even through several paths. Missing files, parent traversal, URLs, cycles and cross-file function conflicts stop the run. Only direct, unqualified, unambiguous function references are eligible for project rename. Other bindings can require a manual edit. File renames do not rewrite include paths. For sweeps, copy the executed source from the report into one script. Native CLI 0.1.33 does not resolve these Studio paths.

**Backups** keeps one explicit checkpoint, a pre-rename copy and the previous automatic save in the same browser profile. Restore replaces the project and clears results. Switching files also saves the active selection. A checksum detects accidental damage. It provides no authentication. A damaged save is available for download. When browser storage is full or changed elsewhere, download the project before closing. Export a separate `.jmx` to protect against clearing site data or losing the device.

## Replay

Use a temporary directory with Node and Chromium. The browser test uses isolated profiles, including one with deliberately damaged storage. The live URL tests the current site. Consult the evidence linked from [the tracker](https://openie-dev.github.io/jmax/reference/completion.html) for the exact browser and kernel hashes of the original study.

```sh
npm install --no-save playwright@1.65.2
npx playwright install chromium
node run.mjs
```

For a kernel-only replay, download the pinned files named in the study manifest and verify their SHA-256 digests. Save the JavaScript as `kernel.mjs` and the WebAssembly as `jmax_wasm_bg.wasm` beside `check.mjs`. Run `node check.mjs`. The script initializes the kernel with the local bytes. It verifies the arithmetic, file boundaries, symbol locations, rename guards, diagnostics and mapped errors independently of the editor UI.

Run `node storage.mjs` for isolated failure tests on the backup code. The test supplies a memory-backed storage adapter, denies writes at four different steps and checks the surviving copies. It also verifies that an unrecoverable primary remains available for export.
