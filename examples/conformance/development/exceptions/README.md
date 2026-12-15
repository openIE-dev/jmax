# Recover a failed calibration in JMax 0.1.32

Download a [native build](https://github.com/openIE-dev/jmax/releases/tag/v0.1.32). From this directory, run `python3 verify_exceptions.py /absolute/path/to/jmax` with Python 3.10 or newer. On Windows use `py -3.12 -X utf8 verify_exceptions.py C:\path\to\jmax.exe`. The 17 checks exercise both successful and failing programs. [lexical.jm](lexical.jm) combines independent closures, a name shadowed inside a handler, a nested rethrow and recursive factorial. Its expected vector is `[10, 6, 4, 42, 7, 120]`.

To repeat the browser kernel checks with Node.js, download these two files into this directory, verify the digests, then run `node exceptions.mjs`. That checks both direct evaluation and repeated execution within one workspace. The [Julia comparison](../closures/) uses the same kernel with `compare.mjs`, `amplifier.jm` and `julia.csv` from that directory.

```sh
curl -fLO https://charlot-lang.dev/wasm/jmax_wasm.92bddd4f582c.js
mv jmax_wasm.92bddd4f582c.js kernel.mjs
curl -fL https://charlot-lang.dev/wasm/jmax_wasm_bg.2a9e341dcab9.wasm -o jmax_wasm_bg.wasm
shasum -a 256 kernel.mjs jmax_wasm_bg.wasm
```

```text
92bddd4f582cfa383f7a0f87e93626e55b46d3b24bd06bdc02f5aabe13895bfb  kernel.mjs
2a9e341dcab96e150182514755660c48d4f3a6867c18b6463a302b8e6ffe391b  jmax_wasm_bg.wasm
```

## Recover a failed calibration

Run [diagnostics.jm](https://github.com/openIE-dev/jmax/blob/v0.1.32/examples/conformance/development/exceptions/diagnostics.jm) in Studio or JMax 0.1.32. The reading is negative. The trace identifies the failed assertion in `validate` at line 2, column 3, then the calls from `adjust` at 6:10 and the script at 8:1. The CLI exits with status 1 and leaves standard output empty.

Now protect the two writes and try a fresh reading.

```text
fn validate(x: f64) -> f64:
  assert x > 0.0, "nonpositive power"
  return x

fn adjust(x: f64) -> f64:
  return validate(x) * 1.25

let mut readings = [2.0, 4.0]
let status = try:
  readings[0] = 99.0
  readings[1] = adjust(-1.0)
  1.0
catch issue:
  0.0

let retry = adjust(8.0)
[status, readings[0], readings[1], retry]
```

The result is `[0, 2, 4, 10]`. The first write to 99 was tentative. When validation failed, the handler saw the original readings. The last value comes from the independent retry. Change `adjust(-1.0)` to `adjust(2.0)` to commit both writes and get `[1, 99, 2.5, 10]`.

Use `catch:` if you don't need the message. In `catch issue:` the message is local to the handler. Use `raise issue` to pass it up, or `raise "bad sample"` to report a problem. The two branches must have compatible values. Use the protected block as a statement or the whole right side of a binding.

This covers numeric closures with snapshot captures and direct calls. The trace follows JMax calls. A handler can catch failed assertions, explicit raises and trapped integer division errors. Recursion depth, iteration limits and invalid operations still stop the run. Rollback covers JMax bindings in the protected block. It cannot reverse external effects. These examples do not establish general higher-order dispatch, typed exception hierarchies, shared mutable captures or equivalence to Julia.
