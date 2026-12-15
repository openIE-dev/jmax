# Inspect multidimensional arrays

> **Recompute results that used indexed writes inside functions.** JMax 0.1.18 could ignore an assignment such as `x[0] = 9` and return the old value. Upgrade to 0.1.19, which reports an error, and use an explicit replacement value. [Reproduce the issue and verify the fix](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/indexed-writes).

Open [Receiver array in Studio](https://charlot-lang.dev/studio/?example=bands), or select **Files → Receiver array**. The input contains 24 simulated power readings in milliwatts. The axes represent three frequency bands, four times and two stations.

## Calibrate a receiver

```text
let samples = [2,4,8,3,6,9,4,8,12,5,10,15,1,3,5,2,4,6,3,5,7,4,6,8]
let power = reshape(samples,[3,4,2])
let calibrated = power .* [1.0,0.5,2.0]
let averages = mean(calibrated,[1])
let strong = mask(calibrated,broadcast(">",calibrated,15))
calibrated
```

The first reading at station 0 is **2, 4, 8 mW**. Applying one gain per band gives **2, 2, 16 mW**. The average for band 2 is **22 mW** at station 0 and **13 mW** at station 1. Five readings exceed 15 mW. Names and comments describe the physical units in this example. The array contains real numbers.

In **Figures → Data**, switch **Axis 2** from 0 to 1 to see station 1. Choose another row or column axis to rotate the slice. The cell shading follows the range of the displayed slice. The values and coordinates stay unchanged. **CSV** exports every coordinate followed by its value. **JSON** preserves rank, shape, order and all values. Empty axes and scalar arrays retain their shapes in JSON.

## Shape and indexing

A JMax array stores axis 0 fastest. The first three samples fill the first column. For shape [3,4,2], coordinate [band,time,station] has linear offset `band + 3*time + 12*station`. JMax uses zero-based axes and indices throughout. Supply one subscript per axis, including a colon for any whole axis. A single index drops its axis, a slice preserves it, and a negative index counts from the end. The end of a slice is excluded.

| Expression | Result |
|---|---|
| `ndims(power)` | 3 |
| `shape(power)` | [3,4,2] |
| `power[2,0,-1]` | 5 |
| `power[:,:,-1]` | Last station, shape [3,4] |
| `power[::-1,1,:]` | Bands in reverse at time 1, shape [3,2] |
| `permute(power,[2,0,1])` | Station, band, time, shape [2,3,4] |
| `flatten(power)` | All 24 values in storage order |
| `to_matrix(power[:,:,0])` | Ordinary three-row, four-column matrix for existing solvers |

The fields `.shape`, `.ndims`, `.order` and `.values` expose the same metadata and linear data. Both `len` and `size` count elements. Use `ndims` for the axis count. The existing `rank` function computes matrix rank.

## Broadcasting and selection

The script layer follows [Julia’s first-axis broadcasting convention](https://docs.julialang.org/en/v1/manual/arrays/#Broadcasting). Each pair of axis lengths must agree or one must be 1. Missing axes act as trailing singletons. For shape [3,4,2], a vector of length 3 varies over bands. To vary over the four times, use shape [1,4]. A bare length-4 vector fails because the first dimension has length 3. The underlying Rust Tensor API retains row-major storage and right alignment.

Use `+`, `-`, `.*` and `./` for elementwise operations with shaped arrays. The function `broadcast(op,x,y)` accepts arithmetic strings `"+"`, `"-"`, `"*"`, `"/"`, `"^"`, `"max"`, `"min"` and the six comparisons `"<"`, `"<="`, `">"`, `">="`, `"=="`, `"!="`. Comparisons produce numeric 0 or 1. Conditions can also use explicit masks.

- `mask(power,selector)` requires matching shapes and collects selected values in first-axis-fastest order into a rank-one array.
- `mask_axis(power,0,[1,0,1])` retains bands 0 and 2 at every time and station, shape [2,4,2].
- `sum(power,[0,2])`, `mean(power,[0,2])` and `prod(power,[0,2])` keep reduced dimensions at length 1, shape [1,4,1]. Omit the axes to return a scalar. Use `reduce_axes("max",power,[2])` for the maximum over stations. The same function accepts min, sum, prod and mean.

## Limits and verification

JMax 0.1.19 supports real arrays up to 16 axes. The product of extents, counting each zero as 1 for resource checks, may be at most 262,144. Shape and broadcast limits apply before result allocation. A rank-zero shape `[]` holds one value. A zero-length axis holds no elements. Empty sums return zero and empty products return one. Mean and extrema reject an empty reduced axis. Duplicate axes, nonfinite outputs and nonbinary masks are errors.

The [replay kit](https://github.com/openIE-dev/jmax/tree/v0.1.19/examples/arrays) compares shapes and values against Julia 1.11.9. These checks cover value operations. Shared mutable views, aliasing and indexed assignment have a separate [acceptance criterion](./completion.md#track-b).
