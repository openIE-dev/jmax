# Typed dispatch and iteration checks

JMax 0.1.9 resolves calls based on declared and inferred argument types. It can distinguish two structures with identical fields, choose a more specific overload, and diagnose missing and ambiguous calls.

```text
struct Voltage:
  value: float
struct Current:
  value: float
fn power(v: Voltage, i: Current) -> float:
  v.value * i.value
fn power(i: Current, v: Voltage) -> float:
  power(v, i)
let v = Voltage(4.0)
let i = Current(3.0)
[power(v, i), power(i, v)]
```

Both results should be 12. A positional constructor takes fields in declaration order. Overloads use exact types or the explicit wildcard `Any`. A candidate wins only when it is at least as specific on every argument and more specific on at least one. This check covers static dispatch. Dynamic specialization, parametric types, type hierarchies and compatibility with Julia packages remain open.

[Calibrate two instruments with numeric closures](closures/README.md). Compare two evaluation modes with Julia on 297 cases.

## Reproduce the development checks

Use the JMax 0.1.9 CLI. Run the following command from this directory with Julia 1.11 or newer.

```sh
julia --startup-file=no compare-methods.jl /path/to/jmax
```

For the WebAssembly check, use a temporary directory containing `methods-wasm.mjs` and the matching 0.1.9 build of `jmax_wasm.js` and `jmax_wasm_bg.wasm`. Run with Node.js.

```sh
cp jmax_wasm.js kernel.mjs
node methods-wasm.mjs
node iterate-wasm.mjs
```

The Julia check ran 72 exact comparisons across two declaration orders and checked missing and ambiguous calls. The WebAssembly check exercises evaluation, sessions and notebook steps including error recovery. See [development results](./results.txt) for the earlier compiler check and the [release tracker](https://openie-dev.github.io/jmax/reference/completion.html#track-a) for acceptance.

## Loop regressions in 0.1.8

**Recheck numerical results that depend on loops inside functions.** These cases reproduce the original defect. Run each file independently with `jmax run`. The [released binary results](./loops/observed-0.1.8.txt) are retained for comparison with current builds.

| File | Expected | Observed in 0.1.8 |
|---|---|---|
| [Count to four](./loops/counted-fn.jm) | 4 | 1 |
| [Sum an inclusive range](./loops/range-fn.jm) | 10 | 1 |
| [Sum a vector](./loops/iterator-fn.jm) | 6 | 0 |
| [Collect a mapped range](./loops/selection-fn.jm) | [3,4,5,6] | Unsupported operation |

The 0.1.8 top-level parser also rejects loops outside functions. Do not rely on 0.1.8 for these workflows.
