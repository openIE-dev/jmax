# Conditional integration

Use the native CLI to integrate a real exponential on the positive half-line or a two-sided pulse centered at b. A negative exponent coefficient gives decay. For a nonzero pulse, a zero or positive coefficient gives a divergent integral.

```sh
jmax eval 'integrate(exp(a*x),x,0,oo)'
jmax eval 'integrate(x^2*exp(-abs(x-3)),x,-oo,oo)'
jmax eval --digits 80 'integrate(abs(t-b)^2*exp(a*abs(t-b)),t,-oo,oo)' > integral.json
jmax replay-integral integral.json --expect 'integrate(abs(t-b)^2*exp(a*abs(t-b)),t,-oo,oo)'
```

The first integral equals −1/a for a < 0. The second equals 22. In the last example, split at b and substitute u = b − t on the left and u = t − b on the right. Each side contributes 2/(−a)³ for a < 0. The total is 4/(−a)³. Test each side before adding. For example, `x*exp(abs(x))` is odd but both tails diverge.

Read `status` first. For `conditional`, the value applies only when `condition` holds. Expand `steps` to see the substitutions and moment recurrence. Replay recomputes the record at the stored precision and compares the input and outputs. This checks reproducibility. A formal proof would need an independent proof checker.

Supported weights are polynomials through degree 32, subject to the substitutions above. The rate may be rational or affine in one real parameter. Unsupported definite integrals now return an error. The two-argument antiderivative command is unchanged.

## Independent comparisons

JMax 0.1.31 runs 30 two-sided pulse cases and eight additional checks on five native builds. The study compares exact values against SymPy and checks each convergent tail with mpmath. It also rejects 12 unsupported inputs and nine altered records. H05 remains open pending a direct comparison with a licensed Wolfram kernel.

From this directory, use Python 3 and the native JMax 0.1.31 executable. The first command uses the included controls. The optional browser run requires the Linux x86-64 study result, Playwright 1.60.0 and Chromium.

```sh
python3 verify_integrals.py /path/to/jmax --save integral-results.json
python3 render.py /path/to/chromium /path/to/jmax
```

[Control generation and kernel procedure](../conformance/development/conditional/). The supplied `test_export.py` exercises the importer using synthetic data. It cannot verify Wolfram output. To perform the outstanding comparison in a clean directory containing these files, run `wolframscript -file pulse.wls` and then `python3 check_wolfram.py wolfram-results.json`.
