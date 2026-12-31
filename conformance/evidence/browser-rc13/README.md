# Studio refinement and Linux response times

[Open Studio](https://charlot-lang.dev/studio/) · [Replay drivers](../../../examples/conformance/browser-rc13/) · [Signed record](manifest.json)

## Browser

Studio revision `cd6b4f7bcc53c2b9ece0` evaluates up to eight consecutive sweep points in order. It transfers the scalar results and selected study data needed for ranking. Large responses return a prefix. Reference points and pins are evaluated separately, with a new batch after a grid change. The timeout remains 30 seconds.

The [predeployment](before.log) and [production](live.log) suites cover both 390 and 1350 CSS pixels. On the first Linux host the live margin refinement took 4.867 and 4.900 seconds respectively. The [independent Apple silicon run](mac/studio.log) took 4.336 and 4.330 seconds. These are observations from Chromium at two viewport sizes. The earlier [timeout](../release-rc13/linux2/first.log) came from the second Linux host. The [repeat on that host](linux2/studio.log) passed at both widths in 10.217 and 10.158 seconds respectively.

Every sweep input is screened before evaluation. Five invalid batches and 75 synthetic credential cases across sweep, source, model, learning and site inputs were refused. A subsequent eight-point calculation returned 42 through 49 in order. The four shared compute slots depend on browser lock support. These checks do not prove that every algorithm has a deterministic work bound or that every data flow is isolated.

## Native performance

The published rc.13 executables are unchanged. Use [the preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.13) for the native measurements. Stable remains 0.1.33.

On the first Linux host the full two-engine comparison passed all 16 budgets on [CPU 8](linux/perf8.json) and [CPU 9](linux/perf9.json). Each workload checks cold and warm response, tail time and peak memory. The additional cold-start experiment compares first replies for the harvest calculation. Each placement uses 55 pairs, split into five consecutive groups of 11. The limit remains a median rc.13 to rc.12 ratio of 1.25 per group. The control compares rc.12 against itself. No slow pairs were removed.

| Harvest first replies on CPUs 8 and 9 | Candidate groups passing | Control groups passing |
| --- | ---: | ---: |
| Linux 1 [initial](linux/diagnostic.log) | 10/10 | 10/10 |
| Linux 1 [repeat](linux/repeat.log) | 10/10 | 10/10 |
| Linux 1 [one additional competing process](linux/pressure.log) | 10/10 | 9/10 |
| Linux 2 [under shared load](linux2/diagnostic.log) | 10/10 | 7/10 |

All 40 new candidate groups met the limit. Four control groups exceeded it. That variability in the same binary prevents a claim of consistent scheduling. Keep the [previous misses](../release-rc13/linux2/diagnostic.json) in the record.

The second Linux host passed 16 of 16 on [CPU 8](linux2/perf8.json) and 15 of 16 on [CPU 9](linux2/perf9.json). Delivery tail latency reached 2.654 times the baseline against a 1.30 limit. A [separate 55-pair replay](linux2/tail.json) on CPU 9 passed five candidate groups and four identical-binary control groups. The initial miss still counts.

[Placement by sibling CPU activity](linux2/placement.json) selected CPU 31 before measuring the program. It passed [all 16 limits](linux2/interactive.json). The [optional launcher](../../../examples/conformance/browser-rc13/launch.py) applies this policy to long isolated JSON sessions. It samples for one second before startup, honors the allowed CPU set and changes only the launched process. Both [Linux 1](linux/launcher.log) and [Linux 2](linux2/launcher.log) checked automatic placement, a restricted CPU mask and the result of a calculation. No global scheduler setting changed. The timing comparison excludes placement time. A CPU can become busy after selection.

### Repeated calculations

The [Linux client](../../../examples/conformance/browser-rc13/resident.py) keeps an isolated native process open for one project. Each call replaces the calculation. Do not share a session across users. Use it as a context manager and call it sequentially. It limits input, output, number of calls, heap, depth and elapsed time. A failed exchange retires the worker. The [regression run](linux/client.log) exercised exhaustion, process death, cleanup and separation.

For each task we alternated 55 fresh isolated workers with 55 requests on a retained worker. The fresh measurements include startup through first answer. Retained measurements start after the client opens and include the first request. The ranges below are the lowest and highest workload medians across both CPU placements, in milliseconds. They do not describe worst cases.

| Condition | Fresh isolated | Retained |
| --- | ---: | ---: |
| Linux 1 [CPU 8](linux/resident8.json) and [9](linux/resident9.json) | 17.41–20.07 | 0.49–1.11 |
| Linux 1 competing job on [8](linux/busy-resident8.json) and [9](linux/busy-resident9.json) | 30.23–36.63 | 0.38–0.96 |
| Linux 2 shared load on [8](linux2/resident8.json) and [9](linux2/resident9.json) | 33.02–44.80 | 0.56–3.32 |

These results apply to the client and workloads measured. No cold-start check uses retained requests.

## Workflow inventory

[23 newly checked blocks](mac/sources.log) reduce the [rc.13 review queue](catalog.csv) from 118 to 95 of 438. Each new block matched its recorded digest. The other 343 entries include previously checked examples and data fixtures. They are not 343 complete clean installations.

* Seven historical WebAssembly kernel studies matched across [Linux](linux/guides.json) and [macOS](mac/guides.json). [Julia](mac/julia.log) reproduced the closure reference.
* The [station study](../../../examples/project/) now ships its original pinned runtime. [Linux](linux/station.log) and [Mac](mac/station.log) verified all four cases, conversion in both directions and refusal of a modified loader. Run only the supplied study with this archived kernel.
* Hybrid model checks and generated Rust controllers ran on [Linux](linux/controllers.log) and [Mac](mac/controllers.log). [Hybrid browser exports and three independent profile captures](linux/exports.log) passed. See the [profile summary](linux/profile.json).
* [SciPy 1.18.1 and NumPy 2.5.5](linux/references.log) checked the built-in and explicit convolution in fresh and incremental notebook modes. Each run covered 22 vectors, four plots, four results and 22 deliberately changed references.

## Reproduce

Use a clean checkout. From the repository root run Python 3.11 or newer on `examples/conformance/browser-rc13/verify_sources.py` and `guides.py`. Run `station.sh`, `controllers.sh` and `profile.sh` with sh, then `signals.sh` with the full path to the preview. The last driver uses uv for the pinned scientific libraries. Run the Julia comparison from the closures guide. The capture and independent browser drivers import the site test modules and belong in the site's e2e directory at revision `99606542ade03ce1941a85a4369567540705ce32`.

For the Linux measurements copy the Python timing drivers and the sibling performance directory to a scratch directory. Run `interactive.py OLD NEW performance` with JMAX_BENCH_CPU set to 8 or 9, `diagnostic.py OLD NEW CPU`, `residency.py NEW performance CPU` and `check-client.py NEW`. OLD and NEW are the absolute paths to rc.12 and rc.13. Save output files between runs. The optional `pressure.py OLD NEW CPU performance` starts a competing process for at most 100 seconds. Use an approved test host.

U02, U03, W05 and X03 remain active. Completing them requires broader accounting and permission coverage, full workflow replay and independent reproduction of the remaining release, reference, accessibility and regression matrix.
