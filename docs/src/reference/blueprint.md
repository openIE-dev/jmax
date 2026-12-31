# JMax completion blueprint

[See remaining work and acceptance evidence](./completion.md#remaining-work). The tracker counts verified outcomes. A successful preview build, test count or documentation replay alone cannot close an entire criterion.

> **Recheck 0.1.33 results that used `clamp`.** The notebook and browser kernel ignored the upper bound in `clamp(8,1,4)` and returned 1. The corrected builds return 4. [Inspect the compatibility inventory](./inventory.html) for syntax, examples, numerical differences and exclusions across interfaces.

> **Recheck results that depended on `assert`.** The Linux x86-64 build of JMax 0.1.31 and an earlier Studio kernel returned a result after a failed function assertion. Validate the input independently and rerun affected calculations with JMax 0.1.32 or the updated Studio kernel. Test your installation with [the reproduction](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/assertions). An unhandled assertion must stop the run. [Trace an error and recover](https://github.com/openIE-dev/jmax/tree/v0.1.32/examples/conformance/development/exceptions).

> **Recompute results that used indexed writes inside functions.** JMax 0.1.18 could ignore an assignment such as `x[0] = 9` and return the old value. Version 0.1.19 rejects this operation. Upgrade to 0.1.32 and rerun the original script. [Reproduce the issue and verify the fix](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/indexed-writes).

> **Recompute rank, singular values and pseudoinverses from 0.1.9 and earlier.** Proportional rows could have the wrong rank. Small wide inputs could produce an all-zero pseudoinverse. Upgrade to 0.1.32 and rerun the original inputs. [Review the numerical checks](https://openie-dev.github.io/jmax/reference/parity.html).

> **Recompute studies that used loops in 0.1.8.** A four-term range sum could return 1 instead of 10. Upgrade to 0.1.32 and rerun the original inputs. [See the reproductions](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development#loop-regressions-in-018).

**Scope v1 · 24 workstreams · 120 acceptance criteria**

[Filter the dashboard](./dashboard.html) · [View the percentage tracker](./completion.md) · [Open the architecture diagram](../architecture.html) · [Download the tracker](./completion.csv)

A researcher should be able to take a measurement, explore a model, derive a result, check its assumptions and hand another person a study they can run again. A ThermoEdge engineer should be able to use the same tools to decide which design delivers the required signal within a power, cost and deployment budget.

## What 100% means

Every [criterion](./completion.md#acceptance-criteria) must pass in the declared scope. Each letter identifies a workstream. Each workstream contains five acceptance tests. A verified test earns one point, worth 20% of its workstream. Overall completion is the number of verified points divided by 120. Weights are equal across outcomes. Points measure accepted capabilities, not person-hours or feature counts.

- The dashboard counts distinct accepted outcomes across the named releases. Each verified row lists its tested version. The release history reports each full baseline separately. A partial study cannot certify a complete release or satisfy final acceptance.
- **Open** means evidence is absent or incomplete. **Active** identifies current work. **Blocked** records an external dependency. **Regressed** reopens a previously accepted check. All four earn zero points.
- **Verified** requires the named outcome, a relevant release, executable evidence or a recorded external verification, and review of the result. Scope determines the surface under test. A library result verifies only a library criterion. A user workflow requires the actual CLI or application, including failures and recovery.
- Preserve the denominator when a tool, license, instrument or operating system is unavailable. Any material change to scope needs a new version, an explanation, and a mapping to the previous criteria. A regression immediately removes credit.
- Track source compatibility, matching numerical outcomes, package interoperability and the interactive experience independently. A 100% score would certify this scope only. Claims of complete compatibility require an explicit versioned inventory and disclosure of exclusions.
- The last point, X05, requires every earlier point, an independent report, no open critical defects and a verified public release. One unresolved criterion prevents 100%.

## Architecture and contracts

The [six-layer diagram](../architecture.html) shows the target architecture. These contracts guide the implementation and identify where two surfaces could silently diverge.

| Layer | Responsibility | Required handoff |
|---|---|---|
| 1 · Data and measurements | Ingest tables, traces, signals and instrument records | Values, dimensions, units, times, reference planes, uncertainty, provenance and license |
| 2 · Execution and verification | Evaluate the flowG graph on native Rust and WebAssembly. Check proof obligations separately | Typed values or explicit errors, residuals, execution backend, precision, proof state and measured or estimated resource costs |
| 3 · Language and packages | Parse JMax, resolve types, shape rules, functions and environments | Stable syntax, source locations, versioned operations and a locked dependency set |
| 4 · Domain libraries | Compose numerical, statistical, symbolic, simulation and communications methods | Documented domains, solver settings, tolerance policy and independent comparisons |
| 5 · Workbench | Edit, inspect, debug, visualize and replay a study | Source, parameters, figures, datasets, dependency graph and a portable report |
| 6 · Engineering applications | Translate studies into energy, signal and delivery decisions | Operating envelope, candidate ranking, limitations, deployment plan and testable predictions |

The interactive evaluator and compiled scripts currently have distinct execution paths. A result that changes with the entry point is a defect unless the difference is explicit, such as a symbolic expression versus numeric roots. New array operations should share selection and bounds logic across both paths. A failed evaluation must leave the last valid state recoverable.

## Delivery sequence

The sequence follows dependency order. Independent checks can proceed in parallel. A phase closes only when every assigned criterion is verified.

| Phase | Workstreams | Exit decision |
|---|---|---|
| 1 · Foundations | A, B, C, U, V | Language, arrays and solvers give reliable values and errors. Supported installations can be verified, updated and removed. |
| 2 · Scientific workflows | D, E, F, H, I, K, L, M, N, O | Researchers can reproduce a numerical, statistical, symbolic or signal result from data to report. |
| 3 · Extension and scale | G, J, P, R, S, T | Models, packages, compute backends and assistant tools compose under explicit resource and verification limits. |
| 4 · Customer studies | Q, W | An independent user completes each customer study, explains the result and restores the project. |
| 5 · Independent acceptance | X | A second environment reproduces the declared workload inventory and the final release. |

## Reference studies

| Study | Starting material | Completion evidence |
|---|---|---|
| Octave and MATLAB arrays | A non-square matrix, a strided signal, sparse and complex systems | Check indexing convention, orientation, shape, empty slices, invalid bounds, residuals and saved results. |
| R statistics | A table with absent rows, categories, repeated observations and known coefficients | Compare retained rows, model matrix, estimates, uncertainty, predictions and diagnostics under named methods. |
| MATLAB engineering | A common Touchstone file, calibration data and a specified operating band | Compare complex traces, phase, matching, tolerance sweeps, bandwidth and report values on the same grid. |
| Simulink | A sampled controller and a continuous plant with feedback and events | Compare event order, solver convergence, sample times, state trajectories and deployable output. |
| Mathematica | Equations, inequalities and integrals with explicit domains | Check excluded values, branch conditions, identities, counterexamples and equivalence after substitution. |
| Julia | A clean environment with user-defined number types and multiple packages | Compare dispatch, extension behavior, solve accuracy, allocations, first-run time and steady-state performance. |
| Python, notebooks and AI | A seeded study with a local dataset, notebook and tool calls | Restore the environment, rerun the notebook, trace each generated claim, reject unauthorized access and reproduce the report. |

For each study, record the exact reference version, machine, seed, input digest and method. Choose tolerances and performance budgets before examining results. Discrete values, shapes, units and error categories must match exactly after explicit conversion. Use absolute and relative error for numeric values and normalized residuals for solves. For ill-conditioned problems, report conditioning and forward and backward errors. Record independent hardware measurements separately from simulated results.

## ThermoEdge acceptance study

1. **Energy** — Import weather or measured irradiance, harvesting curves, storage and duty cycles. Report daily energy, cold starts, storage shortfalls and sensitivity to environmental uncertainty.
2. **Signals** — Import complex network data and topology. Configure the band, reference impedance, channel and receiver requirements. Resolve narrow peaks and both resonance edges. Show numerical ties, uncertainty and tolerance sensitivity.
3. **Delivery** — Compare coverage, autonomy, cost and useful bits delivered across candidate media. Produce a deployment and replacement plan with assumptions and failure scenarios.
4. **Reproduction** — Give an independent operator the model, source, inputs, environment, raw results and report. Verify that replay preserves the decision and its limits. Use the released marker design for the design study. Keep unmeasured physical performance pending.

## Operating cycle

Pick the first unmet dependency, preserve a failing case, implement the shared behavior and add independent comparisons. Run the relevant release suite, publish only verified artifacts, check production and update the [evidence ledger](https://github.com/openIE-dev/jmax/tree/main/conformance). Record the failing case and reopen the criterion whenever a later result contradicts it.

The [scientific coverage page](./parity.md) records numerical details and reproducible comparisons. The [tracker](./completion.md) is the authoritative list of acceptance decisions.
