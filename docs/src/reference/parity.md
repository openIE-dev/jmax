# Scientific computing coverage

> **Recompute studies that used loops in 0.1.8.** A four-term range sum could return 1 instead of 10. Upgrade to 0.1.9 and rerun the original inputs. [See the reproductions](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development#loop-regressions-in-018).

[Completion blueprint](./blueprint.md) · [Percentage tracker](./completion.md)

JMax 0.1.9 targets reproducible scientific workflows in Rust. We track evidence for individual tasks. The percentages here count completed checks in a named set. They do not measure the fraction of a competing product implemented.

## Numerical checks

| Acceptance set | Passed | Coverage |
|---|---:|---:|
| Julia 1.11.9 comparison of matrix inverses | 60 / 60 | 100% |
| Julia 1.11.9 comparison of linear solves | 60 / 60 | 100% |
| R 4.5.2 summary statistics | 30 / 30 | 100% |
| GNU Octave 11.1.0 statistics, FFT magnitudes and solves | 39 / 39 | 100% |
| GNU Octave 11.1.0 vector and matrix selections | 19 / 19 | 100% |
| Julia 1.11.9 typed method results | 72 / 72 | 100% |
| Linux bounded-output iteration checks | 3 / 3 | 100% |
| CLI and workspace regression groups | 15 / 15 | 100% |

The [iteration and dispatch checks](./iteration.md) compare four method calls across nine input pairs in two definition orders. Additional tests reject a missing method and an ambiguous call. Three regression groups exercise nominal types and four exercise iteration and failure recovery.

For a separate Linux x86-64 measurement, GNU time reported the following peak resident memory in KiB for independent processes. Each million-term workload had a growth budget below 4 MiB relative to 1,000 terms. Small differences between processes can reflect startup and paging. The filter returns at most ten integers. The result does not bound memory for an unfiltered output vector.

| Workload | 1,000 inputs | 1,000,000 inputs |
|---|---:|---:|
| Generator sum | 7,432 | 6,624 |
| Accumulator loop | 7,472 | 7,164 |
| Filtered comprehension | 7,672 | 7,356 |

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

JMax 0.1.9 and Lean 4.36.0 verified six polynomial identities over commutative rings. Each of six false identities had a concrete integer counterexample. The [replay script](https://github.com/openIE-dev/jmax/tree/main/examples/conformance#replay-the-lean-corpus) checked that each theorem preserved its input, ran Lean on all twelve statements and checked the counterexamples independently. The [proof records](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.9/proof.json) name the axioms used. This corpus does not cover division, floating point or general symbolic reasoning.

## Rust verification

Charon and Aeneas translated the selected Rust kernels from the 0.1.9 engine revision into Lean models. Lean checked 144 distinct theorem reports. These include ten integer arithmetic obligations, four graph bounds obligations and the session admission rule. The latter accepts an exact fit. Changing the comparison to reject an exact fit caused the proof to fail in a separate copy. See the [source digests, tool versions and axiom reports](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.9/runtime-proofs.log).

The models abstract unused graph payloads and omit serialization and diagnostic attributes. The session theorem assumes the caller supplied the correct charge. These proofs do not establish the correctness of floating-point operations, allocation estimates, translation tools, compiled binaries or the entire runtime. Rebuilding them requires access to the private engine sources.
