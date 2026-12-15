# Conditional integration of a two-sided pulse

H05 remains open. This directory records the independent reference and the original 0.1.30 CLI behavior. The [0.1.31 study](../../../integrals/) now replays 38 JMax derivations. The native Wolfram kernel comparison is pending.

## Question

For a real coefficient a and real center b, when does a pulse have finite area? What happens to its absolute moments if the pulse shifts in time?

For each nonnegative integer n consider the integral of |t − b|ⁿ exp(a |t − b|) over the real line. At n = 0 the weight is identically one. This extends the half-line example in Wolfram's [GenerateConditions documentation](https://reference.wolfram.com/language/ref/GenerateConditions.html) using a real [piecewise expansion](https://reference.wolfram.com/language/ref/PiecewiseExpand.html).

1. Write the distance as b − t below b and t − b elsewhere. Check equality at b.
2. On the left substitute t = b − u and reverse the integration limits. On the right substitute t = b + u. Both integrals become identical half-line moments in u.
3. At n = 0 and a ≠ 0 the finite integral from zero to T is (exp(a T) − 1)/a. At a = 0 the integral is T. The infinite limit exists precisely when a < 0.
4. Integration by parts for positive n gives Mₙ = −n Mₙ₋₁ / a on each half-line. The total is 2 n! / (−a)ⁿ⁺¹. The center has dropped out. At a ≥ 0 neither tail converges.

For example, at a = −1/8 and b = −7/2 the area is 16. Shifting the center cannot rescue a divergent pulse.

## Independent checks

The [reference generator](reference.py) checks both substitutions, the two signs of the rate and the zero case. It integrates both halves independently with mpmath at 90 decimal digits. The [record](reference.json) contains 18 finite and 12 divergent cases. For each finite case both the left/right difference and the total error must be within 10⁻⁷² times the exact total. The generator checks the limits directly for divergent cases.

**A reference disagreement matters here.** With SymPy 1.14.0 and a declared real coefficient, the raw convergence predicate for the half-line exponential evaluated to false for both signs. See `raw_predicate_audit`. For a = −1 the integrand is exp(−u), with integral 1. Use the finite-interval derivation and the two independent numerical tails to check the sign. Do not silently discard the condition.

The reference was generated twice on Linux x86-64 with Python 3.12.15, SymPy 1.14.0 and mpmath 1.3.0. There are no random inputs. Run the following in a working copy of this directory.

```sh
uv run --no-project --python 3.12.15 --with sympy==1.14.0 --with mpmath==1.3.0 python reference.py
python3 test_export.py
```

Expected SHA-256 for reference.json is `b2d3dd836f22b0ecd84e2aa10d8c036af2b27a4bcc4ddb7df7733dff3719c548`. The export checker tests use synthetic packets to exercise missing metadata, incorrect values and incomplete coverage.

## Wolfram Language replay

Run [pulse.wls](pulse.wls) on a licensed kernel from a clean output directory. The script requires an explicit convergence condition, checks the piecewise identity and the substitutions, and records the kernel version, system, symbolic output and cases. Mathics3 9.0.0 parsed 20 statements in a syntax check. That check provides no numerical or Mathematica acceptance credit.

```sh
wolframscript -file pulse.wls
python3 check_wolfram.py wolfram-results.json
```

## JMax baseline and acceptance

The [0.1.30 probe](probe.py) runs beside a Linux x86-64 executable named `jmax`. Its [output](baseline-030.txt) includes the executable digest. Ordinary evaluation echoes the two definite integrals unevaluated with a successful process status. Precision mode rejects those operations.

Acceptance requires a native JMax study that preserves the convergence condition, split at the center, both substitutions and the recurrence in an exported derivation. Replay every step and verify its input and output. Check the 30 cases and additional translated centers, a changed sign, a missing branch, an invalid exponent, and a divergent tail. Reject altered steps and unevaluated results. Keep the Wolfram kernel comparison explicit in the evidence.
