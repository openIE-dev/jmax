# Module formatting and source maps

Download [JMax 0.1.33](https://github.com/openIE-dev/jmax/releases/tag/v0.1.33) or use [Studio](https://charlot-lang.dev/studio/). Open [calibration.jm](calibration.jm) and compare the formatted result with [expected.jm](expected.jm). The second pass must leave the file unchanged. [diagnostics.jm](diagnostics.jm) intentionally fails during execution. [invalid.jm](invalid.jm) must fail during parsing.

### Reproduce the native checks

Run `python3 verify_format.py /absolute/path/to/jmax` in this directory. On Windows, use `py -3.12 -X utf8 verify_format.py C:\path\to\jmax.exe`. This script requires Python 3.10 or later. It uses temporary files and checks each program against the recorded browser output in [kernel.log](kernel.log).

### Reproduce the browser checks

Download the matching public runtime into this directory, verify the two SHA-256 digests below and run the checks with Node.js.

```sh
curl -fL https://charlot-lang.dev/wasm/jmax_wasm.ed52cef218e3.js -o kernel.mjs
curl -fL https://charlot-lang.dev/wasm/jmax_wasm_bg.7182d2f32863.wasm -o jmax_wasm_bg.wasm
shasum -a 256 kernel.mjs jmax_wasm_bg.wasm
node check.mjs > observed.log
diff -u kernel.log observed.log
```

```text
ed52cef218e3469ea16604c83647c63669e5fe18c741740ebd6533311e5d86ad  kernel.mjs
7182d2f328630bee103a474171828a5483e8a43aea6efcb5b7b36524016ebdcd  jmax_wasm_bg.wasm
```

The [corpus](corpus.json) preserves 48 source files from the public JMax repository at commit `f98436f` and eight bundled Studio scripts. Some files share content. The 56 file checks cover parsing, exact output, edit replay and idempotence. A separate set of 257 generated calibrations checks numerical values in both evaluation modes before and after formatting. These checks do not certify arbitrary MATLAB or Octave syntax, every imported library, or a complete language migration.

## Format a source file

In [Studio](https://charlot-lang.dev/studio/), open a JMax file and choose **Format** or press **Alt + Shift + F**. On macOS, Alt is Option. Undo restores all spacing in one step. Formatting does not execute a script. If the parser reports an error, fix it in the original source and try again.

In JMax 0.1.33, try the same [two-instrument calibration](https://github.com/openIE-dev/jmax/tree/v0.1.33/examples/conformance/development/format). Run these commands from the example directory.

```sh
jmax fmt calibration.jm > clean.jm
jmax fmt --check clean.jm
jmax run clean.jm
jmax fmt --json calibration.jm > changes.json
```

The readings are 10 and 6. Their difference is 4. The source retains both section markers, the literal containing a # sign, scientific notation and escaped quotes. Use a different output filename. Redirecting into the input file can erase it before JMax starts.

| Command | Result |
|---|---|
| `jmax fmt file.jm` | Write the formatted module to standard output. Omit the filename or pass `-` to read standard input. |
| `jmax fmt --check file.jm` | Exit 0 for clean input, 1 for needed changes, 2 for a parse or read error. |
| `jmax fmt --json file.jm` | Return `source`, `edits` and `anchors`. The input file stays unchanged. |

The formatter aligns blocks with two spaces and adjusts spacing between tokens. It preserves comments, blank lines, line endings and the spelling of literals. It rechecks the tokens, reparses and compares syntax trees with the original locations restored. A second pass should produce zero edits.

An edit replaces a half-open range `[from, to)` in the **original** source, counting UTF-16 code units from zero. Apply the list in reverse order. An anchor pairs an original token location with its formatted location. Lines and columns start at one and count Unicode scalar values. For example, in `diagnostics.jm` the error moves from line 2, column 5 to line 2, column 3. The call from `scale` moves from column 13 to 10 on line 6. The outer call stays at line 8, column 1. These locations let an editor trace an error back to the original file.

### Enter a matrix by rows

```text
let A = [1, 2; 3, 4]
A * A
```

This gives `[[7, 10], [15, 22]]`. A semicolon separates rows. Commas separate entries within each row. Rows must have equal length. Use `[[1, 2], [3, 4]]` for older JMax installations. Spaces alone do not separate matrix entries.
