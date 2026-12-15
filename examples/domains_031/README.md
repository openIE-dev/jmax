# JMax 0.1.31

## Real algebra

Use these commands in the native CLI. [Explore 30 recorded cases](https://openie-dev.github.io/jmax/reference/domains.html) or [download the study](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/domains_031). Results are JSON. Each coefficient is an exact rational string in ascending powers. An empty coefficient list denotes zero.

```sh
jmax eval 'reduce_real(x/x-1,x,eq)'
jmax eval 'reduce_real((x^2-1)/(x-1),x,ge,closed(-2,2))'
jmax eval 'reduce_real(x^2-2,x,lt)'
jmax eval 'refine_real(sqrt(x^2),x,negative)'
jmax eval 'solve_system(a*x+y-1,x+a*y-1,x,y,a)'
```

**Recompute equations with canceled denominators from 0.1.29.** The ordinary solver could return all values for the first example. It now rejects variable denominators, negative powers and fractional powers in polynomial solves. The new command keeps zero excluded. The second result is [−1, 1) ∪ (1, 2]. Canceling a factor leaves the original hole in the domain.

### Read a result

* `reduce_real(f,x,relation[,assumption])` compares f to zero using `eq`, `ne`, `gt`, `ge`, `lt` or `le`. Subtract the right side before comparing rational functions. Read `domain` for permitted inputs and `solution` for the subset satisfying the comparison.
* `refine_real(f,x[,assumption])` returns a reduced fraction in `argument` and the operation to apply to it. For negative x, √(x²) becomes −x. For an unrestricted real x it becomes |x|. The `excluded` field lists original algebraic exclusions. Check `domain` for the complete restrictions, including those introduced by logarithms and radicals.
* Use `real`, `positive`, `negative`, `nonnegative`, `nonpositive`, `nonzero` or a rational interval such as `left_open(-2,3)`. Also available are `open`, `closed` and `right_open`.
* Each interval gives the lower and upper endpoints followed by two inclusion flags. Equal closed endpoints mean a single point. Empty lists mean empty sets. Endpoints named `root_N` refer to the unique root of the stated polynomial in the rational bracket under `algebraic`. This preserves irrational boundaries.
* `solve_system(f,g,x,y,a)` solves f = g = 0 for x and y with real parameter a. Each branch gives a region in `when`. Unique values follow the input variable order. With one free variable, the dependent variable equals offset + slope × free. With two, every pair works. In the last example, x = y = 1/(a+1) except at ±1. At 1 every pair satisfying x+y = 1 works. At −1 no pair works.

### Scope and method

Denominator zeros are retained before polynomial cancellation. A Sturm chain separates the real roots of all critical factors. Exact signs determine open gaps and individual boundaries, including repeated roots. System branches use the determinant, augmented minors and remaining nonzero pivots.

Use rational functions or one outer `abs`, `sqrt`, `log`, `ln` or reciprocal square root. Systems require two affine equations with polynomial parameter coefficients. Intermediate products and combined boundary polynomials are limited to degree 12. The algorithm can stop earlier for large coefficients, closely spaced roots, unsupported syntax or exhausted arithmetic budgets. The precision grammar accepts up to 4,096 ASCII bytes. These commands are available in native evaluation only.

## Independent controls

The independent SymPy 1.14.0 reference was recorded before implementation. Thirteen rational examples check full interval sets, including excluded points. Twelve function examples check domains and signed simplification under real, positive and negative assumptions. Five systems check all parameter regions and substitute rational samples in both original equations. The native replay also rejects 16 invalid or unsafe requests and then solves a regular linear equation. Rational sampling supplements exact interval comparisons. It cannot prove equivalence for arbitrary inputs.
## Reproduction

Use Python 3.11 or later. Run `python3 verify_domains.py /path/to/jmax --save domains-results.json` in this folder. Then run `python3 render.py /path/to/chromium` with Playwright 1.60.0 for the offline explorer and browser checks. The verifier expects a new output file.

Rebuild the reference in a separate directory by running `uv run --python 3.12 --no-project --with sympy==1.14.0 --with mpmath==1.3.0 python reference.py`. Compare the resulting reference.json with domains.json.
