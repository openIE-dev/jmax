# Indexing and slicing

Use square brackets to extract a sample, a window or a rectangular region. JMax counts from zero. A negative index counts back from the end, so `x[-1]` reads the last sample. A range uses `start:stop:step` and excludes the stop. A scalar index removes one dimension. A range keeps that dimension even when it selects a single value.

## Work with a signal

Run this script in the [Playground](https://charlot-lang.dev/playground/) or save it as `window.jm` and run `jmax run window.jm`.

```text
let x = [2.0,5.0,11.0,17.0,23.0]
let stride = 2
x[1::stride]
```

This selects the second and fourth samples and returns `[5.0,17.0]`. Try replacing the last line with one of these expressions.

| Expression | Result | Interpretation |
|---|---|---|
| `x[:3]` | `[2,5,11]` | First three samples |
| `x[-2:]` | `[17,23]` | Last two samples |
| `x[::-2]` | `[23,11,2]` | Every other sample, starting at the last |
| `x[4:1:-1]` | `[23,17,11]` | Descend until just before index one |
| `x[:-1:-1]` | `[]` | Explicit stop at the last sample |
| `x[3:1]` | `[]` | Empty forward window |
| `x[-99:99]` | `[2,5,11,17,23]` | Clip endpoints to the available samples |

With a positive step, omitted bounds span the beginning through the end. With a negative step they span the last element through the first. Leaving the stop blank permits a reverse slice to include element zero.

## Preserve rows and columns

```text
let A = [[2.0,3.0,5.0,7.0],[11.0,13.0,17.0,19.0],[23.0,29.0,31.0,37.0]]
A[::2,1:]
```

The first axis chooses rows and the second chooses columns. A single subscript on a matrix selects rows. This example returns `[[3,5,7],[29,31,37]]`. The equivalent Octave expression uses one-based indices and includes the last selected index.

| JMax | GNU Octave | JMax value |
|---|---|---|
| `A[1]` or `A[1,:]` | `A(2,:)` | `[11,13,17,19]` |
| `A[:,2]` | `A(:,3)` | `[5,17,31]` |
| `A[:,2:3]` | `A(:,3:3)` | `[[5],[17],[31]]` |
| `A[1:2,:]` | `A(2:2,:)` | `[[11,13,17,19]]` |
| `A[-1,-2]` | `A(end,end-1)` | `31` |
| `A[::2,1:]` | `A(1:2:end,2:end)` | `[[3,5,7],[29,31,37]]` |

A JMax vector has no row or column orientation. Keep both axes as ranges for a two-dimensional result. Use `jmax run` for machine-readable nested arrays. The interactive evaluator formats numeric matrices for display.

## Diagnose an invalid selection

Scalar indices must lie inside their axis. Out-of-range indices, noninteger bounds, zero steps and extra axes produce errors. The CLI exits unsuccessfully. Correct the subscript and rerun the cell before exporting results.

If a script used an out-of-range index on JMax 0.1.7 or earlier, rerun it. An older execution path could substitute zero. In the interactive numeric evaluator some negative or fractional indices could silently select the wrong element.

## Limits of the checks

The [reference suite](https://github.com/openIE-dev/jmax/tree/main/examples/conformance) checks exact values and nested shapes after accounting for the distinct vector conventions. A zero-row result serializes as `[]` and carries no column count in that representation. A three-row result with no columns serializes as `[[],[],[]]`. Do not infer the missing column count from an empty JSON array. Higher ranks, logical masks, view aliasing and indexed assignment have separate [acceptance criteria](./completion.md#track-b).
