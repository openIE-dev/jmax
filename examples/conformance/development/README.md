# Typed dispatch on the development branch

JMax 0.1.8 does not include this feature. The development compiler at revision `b73ac7516` resolves calls based on declared and inferred argument types. It can distinguish two structures with identical fields, choose a more specific overload, and diagnose missing and ambiguous calls.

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

## Reproduce the development checks

Use a development build of the JMax CLI. Run the following command from this directory with Julia 1.11 or newer.

```sh
julia --startup-file=no compare-methods.jl /path/to/development/jmax
```

For the WebAssembly check, use a temporary directory containing `methods-wasm.mjs` and the matching development build of `jmax_wasm.js` and `jmax_wasm_bg.wasm`. Run with Node.js.

```sh
cp jmax_wasm.js kernel.mjs
node methods-wasm.mjs
```

The Julia check ran 72 exact comparisons across two declaration orders and checked missing and ambiguous calls. The WebAssembly check exercises evaluation, sessions and notebook steps including error recovery. See [development results](./results.txt). The [release tracker](https://openie-dev.github.io/jmax/reference/completion.html#track-a) keeps A02 open until release verification.

## Loop regressions in 0.1.8

**Recheck numerical results that depend on loops inside functions.** These cases are outside the accepted workflows. Run each file independently with `jmax run`. The [released binary results](./loops/observed-0.1.8.txt) demonstrate why the iteration criterion remains open.

| File | Expected | Observed in 0.1.8 |
|---|---|---|
| [Count to four](./loops/counted-fn.jm) | 4 | 1 |
| [Sum an inclusive range](./loops/range-fn.jm) | 10 | 1 |
| [Sum a vector](./loops/iterator-fn.jm) | 6 | 0 |
| [Collect a mapped range](./loops/selection-fn.jm) | [3,4,5,6] | Unsupported operation |

The top-level parser also rejects loops outside functions. Do not rely on 0.1.8 for these workflows.
