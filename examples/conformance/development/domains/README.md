# Domain checks for real algebra

**Known problem in JMax 0.1.29**. In ordinary CLI evaluation, `solve(x/x-1,x)` returns `all values of x`. The original denominator excludes zero. Check the original denominator before accepting any symbolic result that canceled a factor. Keep its zeros excluded even when the reduced equation becomes an identity. The precision evaluator declines this request.

## Reproduce the observation

Run `python3 probe.py` beside the unpacked 0.1.29 Linux x86-64 executable. Compare the binary hash, process status and answer with [the recorded run](baseline-029.txt). A zero exit status can also accompany an unevaluated expression. The probe includes exploratory syntax for cases that have no dedicated command yet.

## Independent reference

Run `uv run --python 3.12 --no-project --with sympy==1.14.0 --with mpmath==1.3.0 python reference.py` in this directory. Compare the result with [reference.json](reference.json). Two fresh Python processes with different hash seeds produced the same SHA-256 digest, `c654a69910d6e52862db292d999a8ffb1a133001c3ddc7b6ce939675cb062083`.

* The 13 rational examples store numerator and denominator separately before cancellation. The identity case writes x/x − 1 as (x − x)/x. Each interval records its lower and upper endpoints followed by two inclusion flags. An empty list means the empty set. A closed interval of length zero is one point.
* The 12 assumption checks compare four functions over the reals, positive inputs and negative inputs. The real square root of x² appears as Abs(x) in the reference. Its signed form depends on the assumption.
* The five two-equation systems store the parameter region of unique solutions. At determinant zeros the ranks of the coefficient and augmented matrices distinguish inconsistent systems from families of solutions.

The [0.1.30 replay](../../../domains/) tests these cases and the solver guard. To qualify, compare the full domain and solution set including excluded points and interval boundaries. Check each parameter branch by substitution in the original equations. Require an explicit failure when there is insufficient information to justify an answer. These reference cases alone earn no credit.
