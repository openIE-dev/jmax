# Iteration and typed methods

**Recompute earlier studies.** In 0.1.8 a loop inside a function could return the result after one step. A sum from 1 through 4 returned 1. The examples here require JMax 0.1.9 or later. Use the [regression files](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/loops) to check an installation.

## Keep two calibrations independent in Studio

A numeric closure keeps the values it captured when you created it. In [Studio](https://charlot-lang.dev/studio/), try these two instruments. The second calibration leaves the first intact.

```text
# Use independent calibration curves for two measurements.
fn calibrate(gain: f64, offset: f64):
  return |sample| gain*sample + offset
let west = calibrate(1.25, -0.5)
let east = calibrate(0.75, 0.5)
[west(2.0),east(2.0),west(8.0),east(8.0)]
```

The output is `[2.0, 2.0, 9.5, 6.5]`. The readings agree at input 2 and diverge at input 8. The [Julia comparison](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/closures) checks 297 cases. The example uses positional real scalar arguments. It requires a newer kernel than the 0.1.31 installers.

## Check a precondition before trusting a result

A failed assertion must stop evaluation. Try the [two-file reproduction](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/assertions). If the negative case returns −4, the installation ignored the condition. Recheck any previous work that relied on it. The second file should return 4. Ordinary assertions here do not establish catchable exceptions or a full call stack.

## Accumulate measurements

Save the block below as `energy.jm`, then run `jmax run energy.jm`. You can also paste the block into the [Playground](https://charlot-lang.dev/playground/) and select numeric evaluation.

```text
let watts = [1.0,2.0,3.0]
let seconds = 2.0
let joules = 0.0
for sample in watts:
  joules += sample * seconds
joules
```

The samples span two seconds each. The total is 12 joules. The variable names describe the units in this example. The operands are plain numbers.

A `for` loop reads elements in sequence. A `while` loop evaluates its condition before every step, including the first. Each assignment sees preceding assignments from that iteration. A loop that never enters its body leaves the accumulator unchanged.

```text
let n = 0
while n < 4:
  n += 1
n
```

This returns 4. Define each accumulator before the loop. Loop bodies accept local bindings, assignments, indexed updates and conditional branches. A normal vector loop reads a snapshot. [Use live iteration](./arrays.md#choose-what-a-loop-sees) to observe changes to upcoming elements. Nested loops, `break`, `continue` and early returns remain unsupported.

## Iterate without creating an input vector

| Expression | Result |
|---|---|
| `[x + 2 for x in [1..=4]]` | `[3,4,5,6]` |
| `[x for x in 1..4]` | `[1,2,3]` |
| `[x for x in 7..=1 step -2]` | `[7,5,3,1]` |
| `[i for i in 1..=1000000 if i % 500000 == 0]` | `[500000,1000000]` |
| `sum(i for i in 1..=1000000)` | `500000500000` |
| `sum([i for i in 2..2])` | `0` |

Use `..` for an exclusive endpoint and `..=` to include an endpoint reached by the stride. Ranges require integers and a nonzero stride. Omitting the stride gives a forward step of one. A reversed interval with a positive stride is empty.

A range stores its endpoints, step and endpoint rule. Each input is produced on demand. A comprehension collects accepted scalar results. The `sum` generator consumes terms directly and uses compensated floating-point accumulation. This generator form is specific to reductions in `sum`. It does not expose a resumable generator object.

The interpreter allows up to 2,000,000 iteration steps per evaluation, counting rejected filter inputs too, and at most 1,000,000 collected results per comprehension. Exceeding either limit fails evaluation. Output storage grows with the number of collected results. The [memory check](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/compare-iteration.py) measures bounded outputs separately from the input range.

## Reading a saved function result

The [browser engine](https://charlot-lang.dev/playground/) evaluates a shared function call once per execution frame. One variable can feed several expressions. Two separate calls still consume their own iteration budgets. A call in a comprehension runs again for each item.

```text
fn triangular(count: int) -> float:
  sum(k for k in 1..=count)
let a = triangular(700000)
[a,a,a]
```

The browser and JMax 0.1.15 return 245000350000 three times. The native 0.1.14 executable can reject this example with an iteration limit error because it repeats the call for each use. On that release, placing the sum directly in the binding avoids the extra evaluations. This distinction is covered by the [native and browser replay](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.15/function-reuse.log).

### Reproduce the comparison

On one shared Linux x86-64 host, the 27-design [energy study](https://github.com/openIE-dev/jmax/tree/main/examples/energy) took a median of 11.81 s with 0.1.14 and 1.30 s with 0.1.15. All six runs returned identical parsed output, including chart data and intermediate variables. Each timing starts a fresh process and includes reading the notebook and writing JSON. This is a single-host observation for one workload. Host load and operating-system caches can vary.

The [measurement log](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.15/shared-timing.log) records the inputs, binary hashes and all timings. Run from the root of the [examples repository](https://github.com/openIE-dev/jmax) with both executables available.

```sh
python3 examples/conformance/compare-shared.py /path/to/0.1.14/jmax /path/to/0.1.15/jmax examples/energy/energy.jmnb
```

## Choose a method by type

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

Both calls return 12. Structures with identical fields have distinct names and types. Constructors take positional values in declaration order. Declare the result type explicitly for a function returning a named structure.

The compiler checks all argument types when selecting an overload. A formal parameter accepts its declared type, or any type with the explicit wildcard `Any`. The winner must be at least as specific as every other matching method on every argument and more specific on at least one. Declaration order never resolves a tie.

For example, `f(Voltage, Any)` and `f(Any, Current)` both match a voltage followed by a current. Supply `f(Voltage, Current)` to resolve the ambiguity. Neither original signature matches two plain numbers. The compiler diagnoses both ambiguous calls and missing methods.

This is static dispatch based on the inferred or declared types available when compiling the call. The comparison with Julia covers positional methods, exact type matches, wildcards, ties and missing methods. Dynamic specialization, parametric types, package compatibility and method dispatch on array shape remain open.
