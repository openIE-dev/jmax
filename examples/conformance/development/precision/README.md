# Exact and high-precision controls

The [0.1.29 precision study](../../../precision/) compares JMax with these 27 independent reference cases. The baseline below records the earlier 0.1.28 behavior.

Run `python3 reference.py` with Python 3.12, SymPy 1.14.0 and mpmath 1.3.0 in a separate directory. Compare the generated `reference.json` to the copy here. The generator constructs each expression directly. The expression strings in the JSON describe the mathematics using mathematical notation or SymPy syntax.

| Family | Required comparison |
|---|---|
| Rational arithmetic | Match reduced numerator and denominator exactly, including cancellation of two 80-digit operands and an odd negative power. |
| Real values | Compare to the 90-significant-digit values at two requested precisions. Include the small positive residual from subtracting two values near 10³⁵. The generator independently checks all six cases against 200-digit mpmath computations. |
| Polynomial roots | Match real and imaginary parts with one-to-one pairing, independent of output order. Check multiplicity, completeness and scaled residuals in the original polynomial. |
| Power series | Compare every exact Maclaurin coefficient in ascending order, including zeros and the coefficient at the requested order. |
| Laplace transforms | Compare the expression on its domain and the convergence boundary. Check three rational sample points against independent integration for each input. |
| Limits | Check both sides at every finite point, including removable singularities. Compare the rational function at positive infinity separately. |

Report achieved significant digits alongside the requested precision. For comparisons at 40 and 80 significant digits, require relative error ≤ 10⁻³⁸ and 10⁻⁷⁸ respectively on nonzero results. Use the corresponding absolute bound for zero components. Reject invalid requests, precision exhaustion and divergent evaluations explicitly. Agreement on the selected inputs alone cannot establish general computer algebra equivalence.

### Current numerical limits

[Observed JMax 0.1.28 Linux x86-64 results](baseline-028.txt) come from [this probe](probe.py). Run it in a folder containing the executable named `jmax`. The first line identifies the tested binary by SHA-256.

With `jmax eval`, the integer expression `1/3` truncates to zero. Use `sin(1.0/3.0)` to obtain a binary64 approximation. `sqrt(10^70+1)-10^35` cancels to zero at the available precision. The equivalent `1/(sqrt(10.0^70+1)+10.0^35)` produced `5e-36` on this build. Neither workaround supplies exact rationals or arbitrary precision. Also check whether a limit, series or transform was returned unevaluated before treating it as a result.
