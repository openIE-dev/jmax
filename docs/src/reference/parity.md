# Scientific computing coverage

> **Recompute rank, singular values and pseudoinverses from 0.1.9 and earlier.** Proportional rows could have the wrong rank. Small wide inputs could produce an all-zero pseudoinverse. Upgrade to 0.1.12 and rerun the original inputs. [Review the numerical checks](https://openie-dev.github.io/jmax/reference/parity.html).

> **Recompute studies that used loops in 0.1.8.** A four-term range sum could return 1 instead of 10. Upgrade to 0.1.12 and rerun the original inputs. [See the reproductions](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development#loop-regressions-in-018).

[Completion blueprint](./blueprint.md) · [Percentage tracker](./completion.md)

JMax 0.1.12 targets reproducible scientific workflows in Rust. We track evidence for individual tasks. The percentages here count completed checks in a named set. They do not measure the fraction of a competing product implemented.

## Numerical checks

| Acceptance set | Passed | Coverage |
|---|---:|---:|
| Scalar initial value problems and error handling | 28 / 28 | 100% |
| Seeded constrained projections | 8 / 8 | 100% |
| Julia and mpmath complex matrices | 24 / 24 | 100% |
| Julia 1.11.9 singular values, ranks and pseudoinverses | 75 / 75 | 100% |
| Julia 1.11.9 comparison of matrix inverses | 60 / 60 | 100% |
| Julia 1.11.9 comparison of linear solves | 60 / 60 | 100% |
| R 4.5.2 summary statistics | 30 / 30 | 100% |
| GNU Octave 11.1.0 statistics, FFT magnitudes and solves | 39 / 39 | 100% |
| GNU Octave 11.1.0 vector and matrix selections | 19 / 19 | 100% |
| Julia 1.11.9 typed method results | 72 / 72 | 100% |
| Linux bounded-output iteration checks | 3 / 3 | 100% |
| CLI and workspace regression groups | 19 / 19 | 100% |

The [iteration and dispatch checks](./iteration.md) compare four method calls across nine input pairs in two definition orders. Additional tests reject a missing method and an ambiguous call. Three regression groups exercise nominal types and four exercise iteration and failure recovery.

For a separate Linux x86-64 measurement, GNU time reported [these peak resident memory values](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.12/memory.log) in KiB. This run launched the binary directly from Bash to avoid including a Python parent process in the recorded peak. Each million-term workload had a growth budget below 4 MiB relative to 1,000 terms. Small differences between processes can reflect startup and paging. The filter returns at most ten integers. The result does not bound memory for an unfiltered output vector.

| Workload | 1,000 inputs | 1,000,000 inputs |
|---|---:|---:|
| Generator sum | 7,804 | 7,452 |
| Accumulator loop | 7,476 | 7,764 |
| Filtered comprehension | 7,524 | 7,944 |

The Julia matrix comparison uses a fixed random seed, real matrices of orders 2, 3, 5 and 8, three row rotations per order and five scales from 10⁻¹⁰⁰ to 10¹⁰⁰. It compares the entries against Julia, checks output dimensions and verifies both residuals. The largest error across those checks was 1.776 × 10⁻¹⁵ with a tolerance of 10⁻¹⁰. The sample does not establish accuracy on arbitrary ill-conditioned inputs.

The [reproduction scripts](https://github.com/openIE-dev/jmax/tree/main/examples/conformance) run directly against a JMax executable. R and Octave each supplied 30 reference values for the mean, median, sum, sample standard deviation and sample variance across six datasets. Octave supplied five FFT magnitude spectra and four linear solves. Relative and absolute tolerances were both 10⁻¹⁰. Maximum absolute error divided by the larger of one and the absolute reference value was 6.521 × 10⁻¹⁶ for R and 5.246 × 10⁻¹⁵ for Octave.

The [selection checks](./selection.md) compare seven vector and twelve matrix results exactly. They express each case separately for GNU Octave and JMax, then check the values and nested shapes after converting Octave's row and column vectors to JMax vectors when an axis was dropped. The representation of a zero-row matrix cannot establish its original width.

Four regression groups cover scaled inverse shape, rejection of singular and rectangular inverses, polynomial versus matrix solve dispatch, and numerical reductions. Four more check vector ranges, matrix selection, invalid subscripts and recovery after editing a cached stride. Script, workspace, session and notebook cases exercise the same Rust interpreter. The interactive evaluator also has a separate numerical backend.

## Try the regression cases

Run each expression separately in the [Playground](https://charlot-lang.dev/playground/).

| Expression | Expected result |
|---|---|
| `inv([[1e-15,0.0],[0.0,1e-15]])` | A 2 × 2 diagonal matrix with entries near 10¹⁵ |
| `inv([[1,2],[2,4]])` | An error because the matrix is singular |
| `solve(x^2-4,x)` | Two real roots, −2 and 2 |
| `sum([1e16,1.0,-1e16])` | 1 |
| `mean([1e16,1.0,-1e16])` | ⅓ within floating-point precision |

Scripts return a sorted vector of distinct real roots for supported constant-coefficient linear and quadratic expressions. A negative discriminant yields an empty real vector. An identity has infinitely many solutions and produces a diagnostic. In the terminal, `jmax eval 'solve(x^2-4,x)'` formats symbolic roots as equations. A bound right-hand side in `solve(A,b)` requests a linear system solve.

If you previously used JMax 0.1.6 to invert a matrix, repeat the calculation. A failed inverse could return scalar zero in a script. Check the output shape and residual before reusing old results.

## Remaining comparisons

| Reference | Evidence needed for the next milestone | Status |
|---|---|---|
| GNU Octave | Compare higher-rank indexing, broadcasting and sparse or complex systems | Open |
| R | Reproduce a formula model with missing data, intervals and residuals | Open |
| MATLAB | Compare an instrument file through complex transforms, matching and bandwidth reporting | Open |
| MathWorks Simulink | Reproduce a feedback model with multiple sample rates and timed events | Open |
| Mathematica | Check domains, conditional roots, exclusions and assumptions | Open |
| Julia | Replay a package project with a user-defined numeric type and benchmark allocations | Open |

Equivalent results, source compatibility, package support and interactive tooling are tracked separately. A successful numerical comparison alone establishes none of the other three.

## Proof replay

JMax 0.1.12 and Lean 4.36.0 verified six polynomial identities over commutative rings. Each of six false identities had a concrete integer counterexample. The [replay script](https://github.com/openIE-dev/jmax/tree/main/examples/conformance#replay-the-lean-corpus) checked that each theorem preserved its input, ran Lean on all twelve statements and checked the counterexamples independently. The [proof records](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.12/proof.json) name the axioms used. This corpus does not cover division, floating point or general symbolic reasoning.

The [isolated replay](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.12/offline.log) uses a clean, read-only Linux container with networking disabled. It receives the executable, Lean toolchain and proof script as read-only inputs. The proof bundle must match the original byte for byte. A missing verifier and a deliberately stalled verifier both return unverified with exit 2. A counterexample returns exit 1. The timeout is 30 seconds. Check the result field as well as the exit status before accepting any claim.

## Rust verification

Charon and Aeneas translated the selected Rust kernels from the 0.1.12 engine revision into Lean models. Lean checked 144 distinct theorem reports. These include ten integer arithmetic obligations, four graph bounds obligations and the session admission rule. The latter accepts an exact fit. Changing the comparison to reject an exact fit caused the proof to fail in a separate copy. See the [source digests, tool versions and axiom reports](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.12/runtime-proofs.log).

The models abstract unused graph payloads and omit serialization and diagnostic attributes. The session theorem assumes the caller supplied the correct charge. These proofs do not establish the correctness of floating-point operations, allocation estimates, translation tools, compiled binaries or the entire runtime. Rebuilding them requires access to the private engine sources.

## Rectangular matrices and numerical rank

For `A = [[1.0,2.0,3.0],[2.0,4.0,6.0]]`, expect rank 1. Its pseudoinverse has rows `[1,2]`, `[2,4]` and `[3,6]`, all divided by 70. Scaling A by 10⁻¹⁰⁰ scales the pseudoinverse by 10¹⁰⁰. Test this by pasting the following into Studio or saving it as a script.

```text
let a = [[1e-100,2e-100,3e-100],[2e-100,4e-100,6e-100]]
pinv(a)
```

For real finite matrices the language returns exactly `min(rows, columns)` singular values in descending order. The Rust decomposition API retains its original padded wide shape for existing callers. The script and WebAssembly paths rotate scaled columns using one-sided Jacobi sweeps. The native matrix evaluator uses a direct factorization from faer. The default cutoff for both is the larger dimension times binary64 machine epsilon times the largest singular value. Values at or below it are excluded from rank and reciprocal calculations. Near the cutoff, compare results under plausible perturbations.

The [Julia suite](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/compare-spectrum.jl) uses 75 inputs with five shapes, five scales from 10⁻¹⁰⁰ to 10¹⁰⁰, and full-rank, deficient and zero cases. The [largest observed error](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.12/spectrum.log) was 3.716 × 10⁻¹⁴. The suite checks rank, the spectrum, the pseudoinverse and the four Moore–Penrose identities. The acceptance limit is 10⁻¹⁰ for each Frobenius error divided by the norm of the reference, with a floor of the smallest positive normal binary64 value. The [Rust tests](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.12/native.txt) check QR and Cholesky reconstruction, generalized symmetric-definite eigenpairs and mass orthogonality at 10⁻¹¹. The generalized tests assume symmetric inputs and a positive definite mass matrix. They exclude general nonsymmetric pencils, complex Hermitian problems and singular mass matrices.

## Complex matrices and least squares

Save one JSON request as `fit.json`. Run `jmax linalg fit.json` and read the JSON response on standard output. The native CLI accepts real numbers and complex pairs in the order `[real, imaginary]`. Matrices contain rows. Each column of `b` is one right-hand side.

```json
{"op":"lstsq","a":[[1,[0,1]]],"b":[[2]]}
```

This example asks for the shortest vector satisfying x₁ + i x₂ = 2. Expect x₁ ≈ 1 and x₂ ≈ −i. The result has schema `jmax.linalg.v1`. Each complex entry is a pair, even when real.

| Operation | Example request | How to read the result |
|---|---|---|
| Hermitian eigenpairs | `{"op":"eigh","a":[[2,[1,2]],[[1,-2],4]]}` | Ascending `values` and orthonormal columns in `vectors`. The two triangles must be exact conjugates and the diagonal must be real. |
| Pivoted QR | `{"op":"qr","a":[[1,3,4],[0,0,2]]}` | Reorder the columns of A by the zero-based `permutation` to obtain `q` times `r`. The example returns [2, 1, 0]. |
| Least squares | `{"op":"lstsq","a":[[1],[1]],"b":[[1],[3]],"rcond":1e-12}` | The solution `x` is 2. The single entry of `residual_norms` is √2. Compare `singular_values` with `cutoff` to interpret `rank`. |

The solver retains singular values strictly above `rcond` times the largest singular value. The default is binary64 epsilon times the larger matrix dimension. Vary `rcond` between 0 and 1 to check sensitivity. Excluding a positive singular value changes the problem to a truncated approximation. The implementation scales matrices before factorization. Very different scales within one input can still cause loss of precision. The CLI limits each dimension to 1,024 and each request to 8 MiB. Check the exit status before using output. Studio does not yet read this JSON format.

The [comparison program](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/compare-complex.py) uses Julia LinearAlgebra and 70-digit mpmath. It checks unitary columns, eigenpair residuals, independent column selection, QR reconstruction, minimum-norm solutions and residuals. The corpus includes repeated eigenvalues, tall and wide matrices, dependence, a zero matrix, two right-hand sides and scales from 10⁻¹⁸⁰ to 10¹⁸⁰. The error limit is 10⁻¹⁰ relative to the reference norm, scaled by the input norm for eigenpair and least-squares residuals. Zero scales use an absolute tolerance. [Review the 24 results](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.12/complex.log).

## Solver replay

### Sampling a trajectory up to an event

A decaying signal starts at 1 and falls by half in about 0.000693147 seconds. To stop there and inspect earlier samples, run

```sh
jmax ode "-1000*y" 1 --method rosenbrock --tf 1 --rtol 1e-8 --atol 1e-11 --events "y-0.5" --terminal --sample 0,0.0002 --json
```

The output uses `jmax.ode.v1`. Read each pair as time followed by state. The last pair in `events` equals `final` when `terminated` is true. Without `--terminal`, integration continues to the target. An out-of-span sample is an error, including a time beyond a terminal event. `--h0` sets the starting step magnitude. `--max-steps` limits attempted steps, including rejected steps. The JSON field `accepted_steps` counts successful steps only.

Use `--method rk45` for explicit integration and `--method rosenbrock` for stiff problems. The former uses a quartic interpolant and the latter uses cubic Hermite interpolation. Both check the signs at the ends of each accepted step, then bisect a crossing on the interpolant. An initial zero is ignored. A zero plateau fires once on entry. A tangency or multiple crossings inside one step can be missed. A solver may evaluate the right-hand side beyond an event while computing the enclosing step. The separate backward Euler mode `--stiff` cannot be combined with these adaptive controls.

The [analytic replay](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/check-ivp.py) compares y = exp(−kt) at k = 1 and 1,000, and checks the half-life against ln(2)/k. At relative tolerances 10⁻⁵ and 10⁻⁸, the maximum absolute state error and the time error multiplied by k must each be below 25 times the requested relative tolerance. This is a regression threshold for these examples. Local integration tolerances do not bound global error. The corpus also checks forward and backward terminal events, a tiny rescaling of the event function and 20 invalid requests. A Rust test checks a coupled state vector with separate fast and slow decay rates at 2,001 times. [See the CLI results](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.12/ivp.log).

### Checking a constrained optimum

Find the closest point in the unit disk to (3, 4).

```sh
jmax minimize "(x-3)^2+(y-4)^2" 0 0 --constraints "x^2+y^2<=1" --json
```

Expect (0.6, 0.8) with objective 16. The `jmax.constrained.v1` response lists variables in alphabetical order. Equality residuals and their multipliers `lambda` follow equality input order. Inequalities are normalized to h ≤ 0 and paired with nonnegative multipliers `mu`. The `gradient` field reports the objective gradient by central differences. The solver checks three diagnostics before reporting convergence.

| Field | Meaning | Default maximum |
|---|---|---:|
| `max_violation` | Largest absolute equality error or positive inequality violation | 10⁻⁸ |
| `stationarity` | Largest absolute component of the Lagrangian gradient | 10⁻⁵ |
| `complementarity` | Largest absolute multiplier times slack | 10⁻⁴ |

Require exit 0 and `converged=true` before using a result. Exit 1 indicates an invalid expression or numerical failure. For a finite candidate that fails a convergence check, exit 2 includes diagnostics. For example, `x<=0;x>=1` forces a violation of at least 0.5. Failure to converge by itself cannot prove infeasibility. Passing first-order checks cannot establish a global optimum.

The [projection replay](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/check-constrained.py) uses four seeded starting points with both an interior and exterior target. It compares positions and multipliers to the analytic solution, verifies the gradient independently, recomputes the residuals and requires an identical repeat. It also covers mixed constraints, contradictory bounds and four invalid requests. [See the results](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.12/constrained.log).
