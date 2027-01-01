# JMax acceptance ledger

[MATLAB and Simulink results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc15) · 108 of 120 acceptance criteria verified (90%). The two new studies cover RF tolerance and multirate feedback. Evidence covers 434 of 438 archived examples. [Run a shared Linux session](https://openie-dev.github.io/jmax/install.html#shared-linux-sessions).

**[Release status](https://openie-dev.github.io/jmax/reference/completion.html)** · [Remaining work](https://openie-dev.github.io/jmax/reference/completion.html#remaining-work) · [Download the tracker](https://openie-dev.github.io/jmax/reference/completion.csv)

Stable **0.1.33** and native preview **0.1.34-rc.15** are separate downloads. The [signed preview report](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/release-rc15/README.md) covers Linux x86-64 and Apple silicon. The browser has its [own verification record](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/browser-rc13/README.md).

[Explore the verified radio runtime study](https://charlot-lang.dev/notebook/?example=window). [Notebook rc.2 evidence](../conformance/evidence/notebook-rc2/) covers 124 selected numerical cases, 141 manual commands and two native builds. The [tracker](https://openie-dev.github.io/jmax/reference/dashboard.html) records 108 of 120 criteria verified. [Review the clean builds and production recovery test](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/recovery-rc2).

[Explore recovery time in Notebook](https://charlot-lang.dev/notebook/?example=recovery). The browser kernel and Apple silicon 0.1.34-rc.1 matched 124 selected results against R, Julia and GNU Octave. [See the inputs, reference versions and remaining limits](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/survival-v1).

[Search the compatibility inventory](https://openie-dev.github.io/jmax/reference/inventory.html) for supported forms, outstanding differences and reproducible inputs. **Recheck 0.1.33 calculations that used clamp.** The notebook and browser kernel returned 1 for `clamp(8,1,4)`. The corrected builds return 4. [Inspect the evidence](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/inventory-v1).

[Compare 115 numerical examples in GNU Octave, R, Julia and JMax](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/science-v1). The latest native research builds and Studio kernel match all 115 inputs. The original release matched 89. The [receiver notebook](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/science-v1/receiver.jmnb) combines calibration, filtering, energy and statistics. [MATLAB and Simulink results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc15) cover the recovery, RF and two-rate feedback studies. A licensed Wolfram comparison remains open.

[Train a packet delivery model](https://openie-dev.github.io/jmax/reference/accelerators.html) in your browser or [replay the independent checks](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/accelerators) for CPU, Metal, WebGPU and CUDA. The lab accepts local JSON and exports a scored report.

[Compare JMax with Julia, R and GNU Octave](https://openie-dev.github.io/jmax/reference/parity.html#interactive-performance) on four workloads. [Replay the regression check](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/performance) against the [raw timings and answers](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/performance-0.1.33).

[Migrate a radio study](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/migration) from selected MATLAB, Octave, Julia, R and Wolfram inputs. The Rust companion reports unsupported syntax before execution. [View the two-platform results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/migrate-0.1.0). This migration check covers syntax. Reference results for the numerical studies are separate.

The [blueprint](../docs/src/reference/blueprint.md) defines the scoring policy. The [generated tracker](../docs/src/reference/completion.md) and CSV come from the same inputs.

- `scope-v1.json` fixes 24 workstreams and 120 outcomes. Dependencies describe sequencing, not retroactive credit for upstream tasks.
- `baseline.json` identifies the release, source revisions and SHA-256 hashes of the evidence files. The files contain selected terminal records from the release run. They are not independently signed attestations.
- `checks.json` fixes the required log fragments for each reviewed criterion. Approve changes against the actual outcome before collecting results. A passing record borrowed from another criterion cannot substitute for its requirements.
- `history/` retains previous scorecards, rule sets and release metadata. Generation rechecks their evidence and recomputes gains and losses against the same denominator. The [dashboard](https://openie-dev.github.io/jmax/reference/dashboard.html) embeds the reviewed rows and can be used offline.
- `revisions/` preserves earlier browser deployments within a native release. Each snapshot keeps the previous web commit, criteria and evidence hashes. The release table recalculates each score. Browser changes require fresh candidate and production runs at both viewport widths plus an exact comparison of the published files.
- `results.json` maps verified criteria to required log fragments. Missing criteria are open. Use a state of `active`, `blocked` or `regressed` for incomplete work. Blocked and regressed entries require a reason.
- Review every acceptance decision. The script checks integrity and required log text. Reviewers must still check that the test exercises the actual named behavior. Evidence links point to the first relevant line of each file. The ledger lists the remaining markers.
- At a new baseline retain prior evidence directories, collect fresh receipts, change the version and hashes, and revalidate each result. Remove unsupported claims or mark them regressed. Do not transfer pass counts between versions merely because the code looks similar.
- Change a scope only through a new version with a migration table and preserved prior score. Do not erase or split failed checks to change the score.

Run on an approved build host with Python 3.11 or newer.

```sh
python3 conformance/track.py
python3 conformance/track.py --check
python3 conformance/test_track.py
```

With Playwright and Chromium installed, run `python3 conformance/check_dashboard.py` against the generated file or append the published dashboard URL. It checks selection, navigation, evidence, stable percentages and mobile layout.

The [reference scripts](../examples/conformance) reproduce the Julia, GNU Octave and R comparisons. Native test records also cover private Rust packages. A passing library test never certifies a full product workflow.

### Studio revisions and complex sample evidence

Within a native release, the baseline records the installer source in `rust` and the Studio build in `web`. The I/Q kernel has its own `iq_rust` source revision. Its WebAssembly digest must match the production receipt. If a browser revision replaces a same-name file, preserve its previous bytes under the earlier snapshot’s `evidence/` directory. Snapshot validation reads these overrides first and checks every digest against that snapshot's manifest.

N04 requires a simulated serial transport, gap and calibration recovery, candidate and production runs at both widths, a signed-bin direct transform comparison and a 120 ms display p95 in every mode. The I/Q JSON stores raw [sequence, timestamp in microseconds, display time in milliseconds] rows and spectrum values in increasing frequency order. These results cover browser timing with generated input. Qualification of physical receivers requires separate measurements.

### Typed block diagrams

R01 binds the graph engine to `diagram_rust`, the Studio commit and the deployed WebAssembly digest. Each candidate and production run constructs a model from a blank canvas and exercises two more examples. The checker validates block IDs, layout, scales, wiring, the two scope columns for solar power and charge, the analytic feedback response and an independent unit conversion. Run [the comparison script](../examples/diagram/) against downloaded scope data to repeat the numerical checks. The [R02–R05 criteria](../docs/src/reference/completion.md#track-r) separately require multirate behavior, hybrid events, hierarchy and controller deployment.

### Hybrid simulation

R03 uses the same Rust revision and deployed kernel as R01. The [two hybrid examples](../examples/hybrid/) include the exported traces and event lists. The tracker recomputes both trajectories with rational time and state updates. It checks every sample and transition to absolute tolerance 1e−10, repeats the relay check on one output interval, checks the algebraic solve and bisection counts and requires four diagnostics. Both widths must pass in candidate and production runs, including a separate replay of the published files. R02 passed against Simulink 26.2 at 241 grid points and all 22 event times.

### Model projects and scripts

R04 checks a [solar project](../examples/project/) with two nested subsystems, a saved commissioning version and an overcast parameter set. The browser test constructs the project, copies a branch, edits the script, rejects invalid references, restores the checkpoint and opens both file formats at two widths. The scorecard checks the graph, layout, membership, wiring and active parameters, then recomputes each power and energy value over four scenarios. The evidence includes matching headless exports, a native Rust comparison and both deployed engine digests. This criterion gives no credit for external simulator agreement or controller deployment.

### Generated controller

R05 uses a [two-clock proportional controller](../examples/controller/) with a simulated integrator on a Linux x86-64 software loop and a Linux ARM64 target. For two clock arrangements the verifier compares integer schedules, JMax events and both native traces with an independent closed-form reference. It requires separate binary hashes, common generated source, reproducibility from the deployed engine, fault checks and byte-identical controller traces. The scope is a generated library for this graph family. No physical hardware loop or time-deadline qualification is claimed.

G03 and G04 bind three [learning examples](../examples/learning/) to the native source revision, the deployed kernel and the browser runs at both widths. The tracker reconstructs seeded validation sets and checks training-only scaling, convex optimality or centroids, held-out metrics and batch predictions. The evidence includes separate scikit-learn fits, saved model imports, reordered headers, shape errors and recovery. It covers these numeric pipelines only.

S01 and S02 use [jmax-pkg 0.1.0](https://github.com/openIE-dev/jmax/releases/tag/pkg-v0.1.0) alongside the pinned 0.1.16 engine. The [example](../examples/packages/) includes the signed catalog, source, policy, an independent OpenSSL verifier, the update and rollback scenario, and a network-disabled Linux replay. These tests cover JMax source extensions and local registries. The 63-point snapshot predates the companion release. The website and engine stayed at their previous revisions.

### Native bindings

S04 uses [SDK 0.1.0](https://github.com/openIE-dev/jmax/releases/tag/sdk-v0.1.0). Follow the [cross-language example](../examples/interop) from an extracted archive. Compare the BRIDGE_DATA line to the matching platform in [the recorded runs](evidence/0.1.16/bridge-0.1.0.json). The validator recomputes the matrix product, broadcast sums and nullable groups, then checks predictions against the previous learning study. The [log](evidence/0.1.16/bridge-0.1.0.log) identifies the client sources, tested builds, downloads and ownership checks. The C sanitizer and optional NumPy runs used Linux x86-64. Intel Mac tests used Rosetta.

### Numeric package composition

S03 uses [jmax-pkg 0.2.0](https://github.com/openIE-dev/jmax/releases/tag/pkg-v0.2.0) and the pinned runtime. Replay the [two-package study](../examples/composition) with Julia 1.11.9. The [raw results](evidence/0.1.16/composition-0.2.0.json) include the assembled JMax programs, Julia sources, locks and six profiles per target. The [execution log](evidence/0.1.16/composition-0.2.0.log) contains OpenSSL verification records, digests and rejection tests. The validator checks all samples and recomputes medians for the shared Linux x86-64 host. S03 measures composition and reports performance differences. It confers no speed guarantee.

### Browser execution profiles

K04 uses the [solar prefix study](../examples/profiling/) on the browser build recorded under `profile_web` and `profile_rust`. Older studies keep the revisions on which their detailed receipts were collected. The new run rechecks the browser suite and deployed bytes, including notebook and PDF validation. The [independent checker](profile_reference.py) verifies exclusive costs, fresh and repeated results across both viewport sizes and environments, source hashes, cache reuse and energy provenance. Meter input is simulated. Trace times include instrumentation cost and provide no hardware performance guarantee.

### Matrix study and release attribution

The full baseline is 0.1.16. The separate [matrix study](../examples/matrix/) on 0.1.17 verifies C05. The [partial ledger](partial/0.1.17) records repeats against the new release using the same rules and updated evidence. Check the new results with the full score function, including its independent validators. The dashboard and CSV combine distinct outcomes and name the tested release in every verified row. The history table retains the original baseline. Each later partial release shows both the number verified on that build and the cumulative total. An outcome counts once. The newest verified evidence appears on each row. Regressions withdraw credit. Earlier outcomes still awaiting a new run retain their original version.

Keep the repository's examples/matrix directory alongside conformance. The checker uses the same numerical verifier as the downloadable study. It checks the input hashes, the Julia reference, native and WebAssembly outputs, four Studio captures, five distinct native binary receipts, archive checksums and the deployed kernel. The raw native sample is from Linux x86-64. The other platforms report their replay results and binary hashes. The Intel Mac binary ran under translation.

When the next full baseline is ready, preserve this partial study, collect fresh evidence for each accepted outcome and include C05 through the normal results ledger. Never add the partial score to another release or carry a failed result forward.

### Multidimensional arrays

The [0.1.18 replay](partial/0.1.18/) includes B04 and 39 repeated checks. The [receiver study](../examples/arrays/) uses a pinned Julia 1.11.9 run. It covers rank zero, ranks one through six and a rank-16 case. The comparison requires exact values for the integer and binary-fraction fixtures, including empty output shapes. In particular a vector varies over the first dimension of a cube. Masking an integer grid tests whether interpolation accidentally crosses an equality boundary.

Run the tracker from a checkout containing examples/arrays, examples/exchange, examples/stations and examples/matrix. The checker recomputes the comparison from native Linux and WebAssembly output, validates the platform binary hashes and archive receipts, checks both Studio deployments at both widths, and verifies every CSV coordinate against Julia. Intel macOS ran under translation. Indexed mutation and shared views remain separate in B05.

The dashboard attributes each criterion to the newest accepted evidence from the full baseline and ordered partial releases. Missing required evidence stops publication. Explicit failures withdraw credit. The release history compares full baselines only. To qualify a new full release, replay the complete inventory, including the partial studies.

### Assignment diagnostics in 0.1.19

The [0.1.19 replay](partial/0.1.19/) repeats 40 workflows. B04 uses the 0.1.18 comparison with only its required executable version changed. Its additional [assignment checks](../examples/conformance/development/indexed-writes/) must identify the same five binaries and pass recovery checks at both viewport widths before and after deployment. Rerun any 0.1.18 function that assigned to an array element with an explicit replacement value. B05 still requires mutation and aliasing semantics. Rejecting an unsupported operation earns no additional credit.

### Indexed changes in 0.1.20

The [0.1.20 replay](partial/0.1.20/) records B05 and repeats 40 previously accepted workflows. Its [executable study](../examples/arrays/) compares the values seen during iteration with both Julia 1.11.9 and GNU Octave 11.1.0. The final stored array alone cannot distinguish the two behaviors. The ledger checks independent snapshots, aliases, overlapping and repeated destinations, and the original, corrected and difference arrays exported from Studio at both widths. The five native executable hashes must match those recorded for B04. This evidence covers the named workflow. MATLAB equivalence and mutations across function boundaries remain unverified.

### Typed station tables in 0.1.21

The [0.1.21 replay](partial/0.1.21/) adds E02 and repeats 41 prior workflows. The [station study](../examples/stations/) compares five tables against R 4.5.2. Each platform receipt must match a tested binary in the release. The tracker reads the native and WebAssembly results, both Studio viewports before and after deployment, and the exported CSV values. A lost unused level, reordered tied samples or a zero in place of missing data invalidates the comparison. The original 120 criteria remain unchanged.

### Typed file exchange in 0.1.22

The [0.1.22 replay](partial/0.1.22/) adds E03 and repeats 42 earlier workflows. [The independent verifier](../examples/exchange/) writes and reads every ordered pair of CSV with a companion schema, JSON, Arrow IPC and Parquet using Python and PyArrow 19.0.1. For each of four datasets, 16 decoded document hashes must match. Canonical JSON sorts keys and preserves field order in arrays. The test compares values, Unicode, nested null positions and metadata. All five native executables must pass portable conversion, rejection and recovery checks. Local file creation remains excluded from MCP. The in-memory exchange study leaves E04 and E05 open.

### Scientific dataset exchange in 0.1.23

The [0.1.23 replay](partial/0.1.23/) adds E04 and repeats 43 prior workflows. The [dataset study](../examples/datasets/) checks all 45 combinations of nine sources and five binary outputs. Independent readers recover four arrays per result. The ledger checks dimensions, all 2,880 coordinates, source hashes and the tested executable against the release archives. R and Octave also read the conversions from an Octave HDF5 file. Evidence covers finite binary64 arrays in the supported layouts. Application metadata, arbitrary workspace objects and MATLAB execution remain outside this test.

### Streaming queries in 0.1.24

The [0.1.24 replay](partial/0.1.24/) adds E05 and repeats 44 prior workflows. The [streaming study](../examples/streaming/) checks two typed CSVs, five queries, source order and complete row digests against the [earlier SQLite reference](../examples/conformance/development/streaming/). Each Linux x86-64 JMax process runs with a 128 MiB address-space ceiling. Peak RSS includes child startup. The other targets verify the smaller functional cases. The checker rejects incomplete queries, incorrect projections, mismatched digests and invalid memory observations.

### Statistical inference in 0.1.25

The [0.1.25 replay](partial/0.1.25/) adds F04 and repeats 45 prior workflows. The [inference study](../examples/inference/) checks 20 R controls and replays the sampling indices independently. The tracker ties the tests and resampling results to the executable used.

### Receiver models in 0.1.26

The [0.1.26 replay](partial/0.1.26/) adds F05 and repeats 46 prior workflows. The [model study](../examples/models/) covers survival, random intercepts and Bayesian prediction. Check the numerical comparisons alongside the offline report.

### Seasonal forecasting in 0.1.27

The [0.1.27 replay](partial/0.1.27/) adds G02 and repeats 47 prior workflows. The [forecast study](../examples/seasonal/) compares three training windows against R. The evidence includes timestamps, missing observations, prediction intervals, held-out errors and an SVG. Each window has just six held-out readings.

### Neural classification in 0.1.28

The [0.1.28 replay](partial/0.1.28/) adds G05 and repeats 48 prior workflows. The [study](../examples/neural/) checks all five CPU executables against two synthetic controls and compares physical [Vulkan](evidence/0.1.28/neural-vulkan.json) and [Metal](evidence/0.1.28/neural-metal.json) results against Autograd, central differences and CPU execution. Each hardware run reports 1,884 comparisons across both seeds. The [platform record](evidence/0.1.28/neural.log) identifies the binary digests, adapters and rendered report. Forward and reverse passes use the device. Reduction, weight updates, calibration and scoring run on the host. These measurements establish numerical agreement for the tested cases. No throughput or general GPU parity claim follows.

### Precision and symbolic analysis in 0.1.29

The [0.1.29 replay](partial/0.1.29/) adds H04 and repeats 49 prior workflows. The [study](../examples/precision/) compares five native binaries with the [independent controls](../examples/conformance/development/precision/) recorded before implementation. Each binary executes 27 cases at both 40 and 80 significant digits, rejects 27 invalid requests and recovers. The [explorer](https://openie-dev.github.io/jmax/reference/precision.html) puts each result next to its reference. The [record](evidence/0.1.29/precision-results.json) contains the numerical output from one binary and the [platform log](evidence/0.1.29/precision.log) identifies the five replays.

Use the opt-in `jmax eval --digits` path for this study. Default notebook arithmetic is unchanged. The tested grammar and supported transform families are bounded. A verified polynomial root disk certifies its enclosed root count. It does not establish the domain of an arbitrary symbolic expression.

### Terrain and delivery after 0.1.31

[Site planning](../docs/src/reference/site.md) adds Q02 in Studio. The [manifest](site.json) binds the terrain, replay scripts and exported files to the tested revisions. The [validator](site_reference.py) recomputes signal margins, availability and installation constraints, then checks the exported map and service records. Native release coverage is unchanged.

### 3D fields after 0.1.31

[Field exploration](../docs/src/reference/fields.md) adds M03 in Studio. The [manifest](fields.json) records the kernel and web revisions, source digests and browser output. The [validator](field_reference.py) recomputes the projected positions and depths in the clipped slice. The 0.1.31 native score is unchanged.

### Studio line charts after 0.1.31

The [million-sample study](../docs/src/reference/publication.md) adds M05 in Studio. The [manifest](publication.json) pins the original downloads and the [replay scripts](../examples/conformance/development/million/). The ledger checks the sample coordinates of every exported transient vertex and validates the window bounds and extrema against the analytic curve. The browser and rendering checks run separately. The earlier M04 snapshot remains in the history.

### Studio Smith study after 0.1.31

The [linked study](../docs/src/reference/smith.md) adds M04 in Studio. The [manifest](smith.json) identifies the web and Rust revisions, deployed kernel and paired browser exports. [Exact controls](../examples/conformance/development/smith/) cover signed net power and reversible coordinates. The [validator](smith_reference.py) requires matching candidate and live downloads, 192 sampled boundary points at each width, 28 inverse vectors and complete browser runs. This entry leaves the native 0.1.31 results intact.

### Conditional integration in 0.1.31

The [0.1.31 replay](partial/0.1.31/) repeats 51 verified workflows. [H05](../examples/integrals/) has a separate active record and earns zero credit. It checks the two tails, convergence, substitutions, moments and exported JSON on five native builds. [Reference generation](../examples/conformance/development/conditional/) documents the missing Wolfram comparison. A future release must record the real kernel version, the actual symbolic result and the independent comparison before claiming this criterion.

### Real algebra in 0.1.30

The [0.1.30 replay](partial/0.1.30/) adds H03 and repeats 50 earlier workflows. The [independent examples](../examples/conformance/development/domains/) include a solver regression in 0.1.29. The [study](../examples/domains/) checks 13 rational inequalities and equations, 12 assumption and domain examples and five parameterized linear systems. All five native binaries reject 16 unsupported or unsafe requests before a successful linear solve. Review the [platforms](evidence/0.1.30/domains.log), [native JSON](evidence/0.1.30/domains-results.json) and [interactive report](https://openie-dev.github.io/jmax/reference/domains.html).

The original denominator matters even when the simplified expression is zero. For example, x/x − 1 vanishes wherever it is defined. At x = 0 it is undefined. Use the new native command `jmax eval 'reduce_real(x/x-1,x,eq)'` to recover both open intervals. The plain polynomial solver now rejects this input. The study covers bounded univariate real expressions and two affine equations with one real parameter. Nonlinear multivariate systems remain outside the tested methods.

## Recovery in 0.1.32

The [A03 study](../examples/conformance/development/exceptions/) adds one criterion after the four independent Studio studies. `exception_reference.py` checks the pinned [record](evidence/0.1.32/recovery.json), examples, browser kernel, exact native target set, two viewport widths and deployment comparison. Use [the archive hashes](evidence/0.1.32/SHA256SUMS) before unpacking a download. Compare the resulting executable with the matching `sha256` in [the native log](evidence/0.1.32/native-recovery.json) before running the verifier. The extra regression runs are included for context. Earlier workflows retain their original verification versions.

## Formatting in 0.1.33

The [module study](../examples/conformance/development/format/) adds A05. `format_reference.py` validates the [record](evidence/0.1.33/format.json), exact input file set, module hashes, counts of token locations and whitespace edits, five native logs, two viewport widths and published runtime. The CLI verifier compares each input and output hash with the browser log. The browser verifier also checks 257 generated inputs against a direct arithmetic calculation. Only the formatting workflow receives new credit.

## Studio project editing and recovery

The [calibration project](../examples/conformance/development/project-editor/) exercises K02 and U05. The editor uses the Rust lexer and parser and resolves nested paths inside one Studio project. Two browser widths cover navigation, signatures, rename, diagnostics, migration, backup, damage and rollback. The checks enforce fresh results after dependency edits and restore. The native CLI, desktop session recovery and cross-device synchronization are outside this Studio evidence. The [validator](editor_reference.py) checks pinned examples, evidence, kernel and deployed assets.

### Study assistant

The [assistant study](../examples/conformance/development/assistant) pins the WebAssembly kernel, five local datasets, editable scripts, notebook exports, candidate and production browser checks, replay, all site hashes, the native comparison and the full held-out score. Each of J02 through J05 depends on this bundle. The verifier checks per-result source and cell hashes, the original inputs, a fresh CLI run, denial and timeout recovery, and the unchanged benchmark denominator. A verified J05 means the scoring workflow ran. Version 1 answered 28 of 48 valid requests correctly and declined the remaining 20. All eight invalid controls were rejected. Use a fresh held-out set for the next evaluation.

### Keyboard access and offline recovery

The [K05 replay](../examples/conformance/development/studio-access/) checks the Chromium accessibility tree and keyboard workflow, contrast, text sizing, forced colors, zoom, layout and recovery. The test executes a script and a study offline. It crashes its own renderer, verifies unsent edits, repairs a missing engine and removes the saved copy. Candidate, production and separate browser runs share the same checked application package. Real screen reader speech, other engines and independent accessibility review remain open.

### Parallel notebook jobs

The [Rust batch runner](../examples/conformance/development/parallel/) runs on trusted scalar notebooks. The T04 evidence covers 128 seeded jobs on two Linux x86-64 machines. Both machines matched independent Python arithmetic and detected three damaged checkpoints. A separate run moved 32 completed jobs between hosts and finished the remaining 96. The runner ships as companion source. GPU parity and a distributed scheduler remain outside this evidence.

### Certified notebook studies

[L05](../examples/conformance/development/history) uses an owner, editor and reader to reproduce six revisions of a radio budget. A stale owner tab, an uninvited signature and a revoked grant must fail. The signed sample and two independent live histories are checked on Linux and Apple silicon with a pinned Rust WebAssembly runtime. Replay verifies unchanged access decisions after a content restore.

[K03](../examples/conformance/development/debugger) checks a recorded Rust trace in Studio. The candidate, production and standalone browser runs must agree on a conditional stop, caller values and recovery after an invalid duration. The debugger evaluates one file twice and compares the outcomes. Trace limits and value previews are documented with the example.

[I04](../examples/conformance/development/certified) follows the assumptions and units of a synthetic radio power budget through 13 cells and 22 Lean checks. Replay the original notebook with fresh JMax evaluation and Lean 4.36.0. The test enumerates 64 input corners, rejects a false nonnegative reserve claim and checks changed dependencies and tampered evidence. The browser compares sources and displays receipts. Verification runs through the Rust companion. This evidence covers the annotated scalar arithmetic profile and assumes that the declared input intervals, units and physical model are valid.
