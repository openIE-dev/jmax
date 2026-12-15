# Cookbook

Use `jmax run recipe.jm` for a numerical script saved as `recipe.jm`.
Run commands beginning with `jmax` in a terminal. Start in a fresh folder.
The final expression supplies the printed value.

## Solve a linear system

```jmax
let A = [[2.0, 1.0], [1.0, 3.0]]
let b = [5.0, 10.0]
A \ b            # → [1, 3]
```

## Eigenvalues, determinant, inverse

```jmax
let A = [[2.0, 1.0], [1.0, 3.0]]
eig(A)           # eigenvalues (symmetric QR)
det(A)           # determinant (LU)
inv(A)           # inverse (Gauss–Jordan)
```

## Summary statistics

```jmax
let x = [4.0, 8.0, 15.0, 16.0, 23.0, 42.0]
# For six sorted samples the 90th percentile lies at zero-based index 4.5.
let p90 = x[4] + 0.5 * (x[5] - x[4])
[mean(x), std(x), median(x), p90]
```

Expect 18, 13.49073756, 15.5 and 32.5. For unsorted data use the
general function `percentile(x,0.9)` in the current Studio kernel or
the native preview. The 0.1.33 release script runner lacks that function.

## Fit a line

```jmax
let xs = [1.0, 2.0, 3.0, 4.0, 5.0]
let ys = [2.1, 3.9, 6.2, 7.8, 10.1]
linear_regression(xs, ys)    # → [intercept, slope, r_squared]
```

## FFT of a signal

```jmax
# One second at 256 Hz. Exclude the duplicate endpoint.
let sig = [sin(2.0*3.141592653589793*5.0*i/256.0) for i in 0..256]
let mag = fft(sig)
[mag[5], mag[251]]
```

The positive and negative frequency bins both have magnitude 128
up to floating-point rounding. The transform is unnormalized.

## Symbolic calculus

Use the symbolic evaluator so that `x` remains a free variable.

```bash
jmax eval "d/dx (sin(x)*x^2)"
jmax eval "integrate(x^2,x)"
jmax eval "expand((x+1)^2-x^2)"
jmax eval "solve(x^2-1,x)"
```

The derivative is `2*x*sin(x) + cos(x)*x^2`. The integral is `x^3/3`
up to an additive constant. Expansion gives `1+2*x` and the two roots
of the final equation are ±1.

## Gradient-based optimization

Use the Newton solver on the Rosenbrock function. Both coordinates
should converge to 1.

```bash
jmax minimize "(1-x)^2 + 100*(y-x^2)^2" -1.2 1 --newton
```

## Black–Scholes option price

```jmax
black_scholes_call(100.0, 105.0)   # S=100, K=105, T=1yr, r=5%, σ=20%
```

## A dataframe group-by (CLI)

Save this table as `sales.csv`. The repeated NY rows should sum to 210.

```csv
city,revenue
NY,120
LA,200
NY,90
SF,150
```

```bash
jmax df sales.csv --groupby city --value revenue --agg sum
```

## Plot a chart

Save as `revenue.jm` and run `jmax plot revenue.jm`. The bars use
one-based row labels in `plot_0.svg`.

```jmax
let vals = [120.0, 200.0, 90.0, 150.0]
plot bar vals, title="revenue"
```

JMax plots `line`, `scatter`, `bar`, `histogram`, `density`, `heatmap`,
`boxplot`, `violin`, `contour`, `polar`, `stem`, 3-D `scatter`, and 3-D
`surface` — see the [visualization reference](../reference/builtins.md#visualization).

## Convert units

```bash
jmax convert 60 km/hour m/s     # → 16.667 m/s
```

## Verify an identity

Install Lean 4 and put `lean` on PATH. A successful proof prints both
a zero residual and `Lean "verified"`. With Lean unavailable a CAS
residual of zero alone leaves the proof unverified.

```bash
jmax verify "(x+1)^2 == x^2 + 2*x + 1"   # CAS self-check + emitted Lean 4 theorem
```
