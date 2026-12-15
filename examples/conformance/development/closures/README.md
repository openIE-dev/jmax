# Keep two calibrations independent

[Try the program in Studio](https://charlot-lang.dev/studio/) · [View the source](amplifier.jm) · [Track the remaining language work](https://openie-dev.github.io/jmax/reference/completion.html#track-a)

Paste the program into a new script or import `amplifier.jm`. The first instrument has gain 1.25 and offset −0.5. The second has gain 0.75 and offset +0.5. Both read 2 at input 2. At input 8 they read 9.5 and 6.5. The second calibration must leave the first intact.

```text
# Use independent calibration curves for two measurements.
fn calibrate(gain: f64, offset: f64):
  return |sample| gain*sample + offset
let west = calibrate(1.25, -0.5)
let east = calibrate(0.75, 0.5)
[west(2.0),east(2.0),west(8.0),east(8.0)]
```

Each call to `calibrate` returns a function. Its argument `sample` is supplied later. The numeric values of `gain` and `offset` are captured when the function is created. A later reassignment in the enclosing scope leaves that snapshot unchanged. For example, the following expression returns 6.

```text
let mut gain = 2.0
let f = |x| gain*x
gain = 9.0
f(3.0)
```

These examples use positional real scalar arguments. A factory should return its numeric lambda directly, with no explicit return annotation. Try calling `f(3.0,4.0)` to see the arity diagnostic, then restore the single argument. Referring to a missing binding or declaring a duplicate parameter is also an error.

## What the comparison covers

[Julia reference](reference.jl) uses a `let` binding for the snapshot, since other capture semantics can differ. We tested gains from −2 to 2 by eighths and inputs from −2 to 2 by halves. Each of the 297 cases compares two independent calibrations and a snapshot after reassignment. The chosen values are exactly representable in binary. [The comparison](compare.mjs) requires exact agreement for 891 numbers in direct evaluation and again in a persistent workspace.

These checks cover the browser kernel and one command-line build from source. Existing 0.1.31 installers predate this change. See the [0.1.32 recovery checks](../exceptions/) for the follow-up. The checks do not establish general higher-order dispatch, shared mutable environments, exception handling, stack locations or full lexical scope compatibility with Julia.

## Replay the checks

Use the recorded kernel to rerun the examples independently of later Studio releases. Download both files and compare the hashes below before running Node.js.

```sh
curl -fsSLo kernel.mjs https://charlot-lang.dev/wasm/jmax_wasm.0057faa3ea57.js
curl -fsSLo jmax_wasm_bg.wasm https://charlot-lang.dev/wasm/jmax_wasm_bg.16bedb063f4f.wasm
shasum -a 256 kernel.mjs jmax_wasm_bg.wasm
```

```text
0057faa3ea579a6a743992be2619d686139a489bfaf4471538f26fa8e5d75e33  kernel.mjs
16bedb063f4ffaf7d9dd9c62af45b773431a7d773fc3b481cc185d9f0d8f4fc6  jmax_wasm_bg.wasm
```

```sh
node check.mjs
node compare.mjs
julia --startup-file=no reference.jl > regenerated.csv
cmp julia.csv regenerated.csv
```

[Recorded checks](observed.txt) include the revisions, core regression run and production replay.
