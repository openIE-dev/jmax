# Built-in functions

> **Recheck 0.1.33 results that used `clamp`.** The notebook and browser kernel ignored the upper bound in `clamp(8,1,4)` and returned 1. The corrected builds return 4. [Inspect the compatibility inventory](./inventory.html) for syntax, examples, numerical differences and exclusions across interfaces.

[Array operations](./arrays.md) include `reshape`, `permute`, `shape`, `ndims`, `mask`, `mask_axis`, `broadcast`, `reduce_axes`, `flatten` and `to_matrix`.

JMax has several evaluation paths. A function can be available in native
`jmax eval` before scripts, the [browser](https://charlot-lang.dev/studio/)
or the Rust library expose the same operation. See [measured coverage](./parity.md)
for tested cases and [matrix decompositions](./numerics.md#matrix-decompositions)
for the factor outputs.

## Receiver power from sampled data

Use the [receiver notebook](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/science-v1/receiver.jmnb)
with the current Studio kernel or the matching native preview. These
synthetic codes each represent a quarter second. Calculate energy from
the original power to avoid bias from the filter's initial zero history.

```text
let codes = [2,5,3,6,4,2,1,3]
let watts = polyval([0.25,0.5,0.0625],codes)
let filtered = fir_filter(watts,[0.5,0.25,0.25])
let smooth = sma(filtered,3)
let reference_w = [2.0,3.5,4.0,4.5,3.0,2.5]
let energy_j = sum(watts) * 0.25
[energy_j, percentile(smooth,0.9), variance(smooth), cov(smooth,reference_w), corr(smooth,reference_w)]
```

Expect 5.375 J, 3.5859375 W, 0.5173583984375 W², approximately
0.6596354167 W² and a correlation of 0.9804019969. These are the
[reference results](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/science-v1).

| Function | Convention |
|---|---|
| `polyval(c,x)` | Constant coefficient first, unlike Octave's descending order. The query can be a scalar or vector. |
| `fir_filter(x,b)` | Causal, zero initial history, one output for each input. The first tap multiplies the current sample. |
| `sma(x,w)` | Complete windows only. An integer width from 1 to n gives n−w+1 results. |
| `variance(x)`, `cov(x,y)`, `covariance(x,y)` | Sample statistic with divisor n−1. Supply at least two values and equal lengths for paired data. |
| `corr(x,y)`, `correlation(x,y)`, `pearson(x,y)` | Pearson correlation. Constant samples are undefined. For `corr(matrix)` put observations in rows. |
| `percentile(x,q)` | Use 0 to 1, including endpoints. Interpolate between adjacent sorted values at zero-based index (n−1)q. |
| `cross(a,b)` | Right-handed cross product of two real three-element vectors. |
| `erf(x)`, `erfc(x)` | Use `erfc` directly for small upper tails, including `erfc(8)` near 1.12243e−29. |
| `ln(x)`, `gamma(x)`, `lgamma(x)`, `ln_gamma(x)` | The latter two compute the natural logarithm of the absolute gamma value. Poles and results outside the finite real domain raise an error. |
| `factorial(n)` | Integer argument from 0 to 170. The result is floating point. |


## Linear Algebra

[Inspect matrix factors and sparse solves](./matrix.md) in Studio or JMax scripts from 0.1.17.

| Signature | Description |
|---|---|
| `A * B` | Matrix multiply. Use * operator on matrices. |
| `A \ b` | Solve linear system Ax = b. NxN via LU decomposition. |
| `eig(A)` | Eigenvalues of a symmetric matrix via QR algorithm. |
| `svd(A)` | Singular values. Scripts and WebAssembly use a one-sided Jacobi iteration. |
| `qr(A)` | Upper factor R. Use `qr_q(A)` for the full Q in scripts. |
| `cholesky(A)` | Lower factor, also spelled `chol(A)`. A must be symmetric positive definite. |
| `inv(A)` | Matrix inverse. Singular or rectangular inputs produce an error. |
| `det(A)` | Determinant via LU decomposition. |
| `trace(A)` | Sum of diagonal elements. |
| `rank(A)` | Matrix rank via SVD. |
| `A'` | Matrix transpose. Use postfix apostrophe. |
| `eye(n)` | Identity matrix. |
| `zeros(m, n)` | Zero matrix. |
| `ones(m, n)` | All-ones matrix. |
| `linspace(start, end, n)` | N evenly spaced values. |

## Statistics

| Signature | Description |
|---|---|
| `sum(data)` | Compensated sum of the entries. |
| `prod(data)` | Product of the entries. |
| `mean(data)` | Arithmetic mean with compensated summation. |
| `std(data)` | Standard deviation (sample). |
| `var(data)` | Variance (sample). |
| `median(data)` | Median value. |
| `percentile(data, p)` | P-th percentile (0-1). |
| `correlation(x, y)` | Pearson correlation coefficient. |
| `covariance(x, y)` | Sample covariance. |
| `t_test(a, b)` | Welch's two-sample t-test. Returns p-value. |
| `chi_squared(observed, expected)` | Chi-squared test statistic. |
| `linear_regression(x, y)` | OLS. Returns [intercept, slope, r_squared]. |
| `normal_cdf(x)` | Standard normal CDF. |
| `normal_pdf(x)` | Standard normal PDF. |

## Signal Processing

| Signature | Description |
|---|---|
| `fft(signal)` | Fast Fourier Transform (Cooley-Tukey). Returns magnitude spectrum. |
| `ifft(spectrum)` | Inverse FFT. |
| `convolve(a, b)` | Full linear convolution of two nonempty, finite numeric vectors. See the [resampling notebook](https://github.com/openIE-dev/jmax/tree/main/examples/signal-processing). |
| `fir_filter(signal, coeffs)` | FIR filter. |
| `spectrogram(signal, win, hop)` | STFT magnitude spectrogram. |
| `hann(n)` | Hann window of length n. |
| `hamming(n)` | Hamming window of length n. |
| `blackman(n)` | Blackman window of length n. |

### Linear convolution

In 0.1.16 or later, try this in a notebook or the Playground.

```text
let x = [i for i in 1..4]
let h = [2.0,-1.0]
convolve(x,h)
```

The result is `[2,3,4,-3]`. Samples beyond each end are zero. Inputs of lengths N and M produce N + M − 1 samples, including the tail. The direct kernel consumes N × M steps from the same two-million-step budget as loops. The limit for the output is one million samples. Save a result before reading it repeatedly in the same evaluation. Separate calls are charged individually.

An empty vector, nested matrix, scalar operand, nonfinite sample or nonfinite result raises a diagnostic. Check the lengths, magnitudes and shapes before retrying. Version 0.1.15 rejected generated lists. The example README links to the comparison and provides the older explicit sum.

## Machine Learning

| Signature | Description |
|---|---|
| `relu(x)` | Rectified linear unit. max(0, x). |
| `sigmoid(x)` | 1 / (1 + exp(-x)). |
| `tanh_act(x)` | Hyperbolic tangent activation. |
| `gelu(x)` | Gaussian error linear unit. |
| `swish(x)` | x * sigmoid(x). |
| `softmax(logits)` | Softmax over a vector. Numerically stable. |
| `cross_entropy(pred, target)` | Cross-entropy loss. |
| `mse_loss(pred, target)` | Mean squared error loss. |
| `accuracy(pred, target)` | Classification accuracy. |

## Symbolic Math

| Signature | Description |
|---|---|
| `sin(x)` | Sine. |
| `cos(x)` | Cosine. |
| `tan(x)` | Tangent. |
| `asin(x)` | Arcsine. |
| `acos(x)` | Arccosine. |
| `exp(x)` | e^x. |
| `log(x)` | Natural logarithm. |
| `log2(x)` | Base-2 logarithm. |
| `log10(x)` | Base-10 logarithm. |
| `sqrt(x)` | Square root. |
| `abs(x)` | Absolute value. |
| `floor(x)` | Floor. |
| `ceil(x)` | Ceiling. |
| `round(x)` | Round to nearest integer. |

## Finance

| Signature | Description |
|---|---|
| `black_scholes_call(S, K)` | Black-Scholes call option price. T=1yr, r=5%, sigma=20%. |
| `black_scholes_put(S, K)` | Black-Scholes put option price. |
| `sma(data, window)` | Simple moving average. |
| `ema(data, span)` | Exponential moving average. |
| `sharpe(returns, risk_free)` | Sharpe ratio. |
| `max_drawdown(prices)` | Maximum drawdown. |
| `npv(rate, cash_flows)` | Net present value. |
| `irr(cash_flows)` | Internal rate of return. |

## Bioinformatics

| Signature | Description |
|---|---|
| `smith_waterman(seq1, seq2)` | Local alignment score. |
| `needleman_wunsch(seq1, seq2)` | Global alignment score. |
| `gc_content(seq)` | GC content ratio (0-1). |
| `reverse_complement(seq)` | DNA reverse complement. |
| `translate_dna(seq)` | Translate DNA to protein. |

## Data Analysis

| Signature | Description |
|---|---|
| `sort(data)` | Sort a vector ascending. |
| `unique(data)` | Remove duplicates. |
| `cumsum(data)` | Cumulative sum. |
| `diff(data)` | First differences. |
| `len(data)` | Length of a vector or array. |

## Visualization

| Signature | Description |
|---|---|
| `plot line data` | Line chart. |
| `plot scatter data` | Scatter plot. |
| `plot bar data` | Bar chart. |
| `plot histogram data` | Histogram with automatic binning. |
| `plot heatmap matrix` | Heatmap with Viridis colormap. |
| `plot surface matrix` | [3D height plot](./fields.md) with index coordinates. |
| `plot surface x,y,matrix` | Height plot on ascending coordinate vectors. |
| `plot surface x,y,z,t` | Rectilinear scalar volume with movable slices. Add `vx,vy,vz` for vectors. |
| `plot contour matrix` | Contour plot with marching squares. |
| `plot boxplot data` | Box-and-whisker plot. |
| `plot violin data` | Violin plot with KDE. |
| `plot radar data` | Radar/spider chart. |

## Calculus & Autodiff

| Signature | Description |
|---|---|
| `d/dx(f)` | Exact symbolic differentiation. |
| `integrate(f, x)` | Rule-based symbolic integration (linearity, power rule, standard functions). |
| `expand(e)` | Distribute products and expand integer powers of sums. |
| `simplify(e)` | Canonical simplification via equality-saturation (e-graph). |
| `solve(expr, x)` | Linear and quadratic polynomials. See [real versus symbolic results](./parity.md). |
| `grad(f, point)` | Gradient by reverse-mode automatic differentiation. |
| `hessian(f, point)` | Full Hessian by second-order AD. |

## Optimization

| Signature | Description |
|---|---|
| `minimize(f, x0)` | Unconstrained minimization — gradient descent or Newton (AD Hessian). |
| `root(f, x0)` | Find a root by Newton's method (AD derivative). |
| `fit(model, data)` | Levenberg-Marquardt nonlinear least-squares curve fitting. |
| `lp(c, A, b)` | Linear program by two-phase simplex (Bland anti-cycling). |
| `qp(G, a, C, d)` | Quadratic program — equality (KKT) or inequality (active-set). |

## Differential Equations

| Signature | Description |
|---|---|
| `ode("dy/dt", y0)` | Adaptive Dormand-Prince RK45 integrator. |
| `ode(…, --stiff)` | Implicit backward-Euler for stiff systems; Jacobian via AD. |

## Hypothesis Tests

| Signature | Description |
|---|---|
| `anova(g1, g2, …)` | One-way ANOVA F-test for equal group means. |
| `wilcoxon(a, b)` | Wilcoxon signed-rank test (paired, nonparametric). |
| `mann_whitney(a, b)` | Mann-Whitney U test (independent samples). |
| `levene(g1, g2, …)` | Levene/Brown-Forsythe test for equal variances. |
| `friedman(blocks)` | Friedman repeated-measures test. |
| `ks_two_sample(a, b)` | Two-sample Kolmogorov-Smirnov test. |

## Dataframes

| Signature | Description |
|---|---|
| `df file.csv` | Typed columnar dataframe from CSV (with type inference). |
| `groupby(key, value, op)` | Group-by aggregation: sum, mean, count, min, max. |
| `pivot(index, cols, value)` | Pivot table. |
| `join(other, on)` | Inner, left, or outer join. |
| `--to-parquet out` | Write real Parquet (validated against Apache Arrow). |

## Units

| Signature | Description |
|---|---|
| `convert(v, from, to)` | Dimensional unit conversion with compound units and metric prefixes. |
| `Quantity{value, dim}` | Dimension-tracked arithmetic (SI base dimensions). |


## Array updates

See [copies, views and writes](./arrays.md#copies-views-and-writes) for usage and bounds.

| Form | Meaning |
|---|---|
| `copy(x)` | Take a snapshot of the current value. |
| `let v = view(x[1:])` | Share updates with a named array over the selected positions. |
| `for y in live(x):` | Read the current value at each step of a fixed-length vector loop. |

## Typed tables

Start with the [station telemetry example](./parity.md#station-telemetry). Each transform returns a table. Quote column names and statistics.

| Form | Meaning |
|---|---|
| `as_date(t,"day")` | Convert ISO YYYY-MM-DD text to Gregorian dates. Empty entries stay missing. Invalid days raise an error. |
| `factor(t,"band","mid","low","high")` | Declare distinct levels in comparison order. Include every observed category. |
| `day_offsets(t,"day","2024-02-28","days")` | Append a signed day count relative to the origin. |
| `join_on(t,sites,"station","left")` | Match on a shared key with the same type and factor order. Fill or remove missing keys first. Also accepts `inner` and `outer`. |
| `grouped_window(t,"station","day","mw",2,"mean","window")` | Sort by group and order key with stable ties. Aggregate the current and preceding rows within the group, skipping missing measurements. |
| `pivot(t,"station","band","mw","mean")` | Use the first key for rows and the second for columns. Keep declared levels and leave absent combinations missing. |

Window width must be a positive integer. The row count times the smaller of width and row count may be at most 5,000,000. Pivot output is limited to 50 columns including the row key and 50,000 cells. Choose distinct output names.
