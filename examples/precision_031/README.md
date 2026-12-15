# JMax 0.1.31 numerical comparison

## Precision mode

Use `jmax eval --digits` when integer division or floating-point cancellation would change a result. [Explore all 27 calculations](https://openie-dev.github.io/jmax/reference/precision.html) or [download the comparison](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/precision_031). These examples run in the native CLI.

```sh
jmax eval --digits 40 'sin(1/3)'
jmax eval --digits 80 'sqrt(10^70+1)-10^35'
jmax eval --digits 80 '(-37/41)^57'
jmax eval --digits 40 'roots((x^2+1)^2,x)'
jmax eval --digits 40 'taylor(exp(-x)*cos(2*x),x,0,12)'
jmax eval --digits 80 'laplace(exp(-2*t)*sin(3*t),t,w)'
jmax eval --digits 40 'limit((1-cos(x))/x^2,x,0)'
```

In ordinary `eval`, `1/3` uses integer division and equals zero. In precision mode, it stays the exact fraction `1/3` and the sine is about 0.3271946968. The second example resolves a positive difference of about 5 × 10⁻³⁶ between numbers near 10³⁵. Ordinary evaluation lost this difference. Precision mode is opt-in. Existing scripts and notebook arithmetic retain their semantics.

Read the JSON field `kind` in each `jmax.precision.v1` result. Keep numeric strings intact when loading reports. Converting them to binary64 discards precision.

| Kind | Result and scope |
|---|---|
| `rational` | Reduced `exact` fraction and rounded `decimal`. Whole numbers, decimals, scientific notation, +, −, *, / and integral powers use rational arithmetic. |
| `real` | The `decimal` value and `working_places` used for outward-rounded intervals. Both endpoints must agree at the requested significant digits. Supports `pi`, `sqrt`, `log`, `ln` and `exp`, `sin`, `cos` with arguments of magnitude at most 32 for the last three. |
| `roots` | For a nonconstant rational polynomial through degree 12, each distinct root has real and imaginary coordinates, multiplicity and integer center coordinates. Divide `center` by `center_scale` to recover the exact center. Each disk has radius 10⁻⁽ᵈ⁺⁸⁾ for d requested digits. A coordinate within this radius of zero displays as zero. |
| `series` | `series(f,x,c,n)` and `taylor(f,x,c,n)` give coefficients in ascending powers of x − c, including zeros through order n ≤ 64. Centers must be rational. Supports rational expressions regular at the center, exp, sin and cos at argument zero and log at argument one. |
| `laplace` | Multiply a polynomial through degree 12 by optional real exponentials and one sine or cosine. Arguments must be rational multiples of time. Numerator and denominator coefficients use ascending powers of the transform variable. The answer for the example is 3 / (w² + 4w + 13) for Re(w) > −2. |
| `rational` for `limit` | At rational points, compare analytic series of the numerator and denominator through denominator order 32. At `oo` or `-oo`, compare polynomial degrees and leading terms through degree 64. A pole or unresolved denominator returns an error. |

Choose 2–200 significant digits. Rounding uses nearest with ties to even. Bounds include 4096 ASCII input bytes, 512 characters per number, decimal exponents within ±1024, integral powers within ±4096, 16384 bits for bounded rational intermediates and up to 1024 decimal places of interval work. Expression complexity, root convergence and coefficient sizes have separate limits. Precision mode can reject an expression even when its exact mathematical value exists. For example, interval subtraction of two independent enclosures of `pi` cannot determine significant digits of their zero difference.

## Independent controls

The study includes three rational calculations, six real constants or functions, five complex polynomial systems in one variable, four Taylor series, four Laplace transforms and five limits. The independent generator uses SymPy 1.14.0 for exact results and 90-digit values. It also checks the six real cases with mpmath 1.3.0 at 200 decimal places.

Each native replay runs the same 27 cases at 40 and 80 significant digits. The verifier checks reduced fractions, all series coefficients, transform domains and three integrated samples per transform. Nonzero decimal values must have relative error at most 10⁻³⁸ and 10⁻⁷⁸ respectively. Zero components use the same absolute limits.

For polynomial roots, JMax separates repeated factors with exact polynomial GCDs before simultaneous iteration. A linear term dominating the remaining terms on a circle proves that the corresponding square-free factor has one root inside. The verifier reconstructs each shifted polynomial with exact binomial sums, checks disk separation and counts, pairs every root to the reference and checks the scaled residual in the original polynomial. These checks cover the published inputs. They do not establish full general-purpose algebra equivalence.

## Reproduction

Use Python 3.11+ for the verifier and report generator. Write to a new HTML file.

```sh
python3 verify_precision.py "$(command -v jmax)" --save precision-results.json
python3 report.py precision-results.json study.html
```

To regenerate the reference, run `reference.py` in a separate folder using Python 3.12 and the pinned dependencies above. Compare the resulting file with `reference.json`. The browser test requires Playwright 1.60.0 and Chromium. Run `python3 render.py /path/to/chromium` after saving the numerical results to generate `precision.html` and two screenshots.
