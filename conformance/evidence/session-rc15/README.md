# Reference studies and shared Linux sessions

1 January 2027 · [Signed manifest](manifest.json) · [Signature](manifest.json.sig) · [Drivers](../../../examples/conformance/session-rc15) · [Acceptance ledger](https://openie-dev.github.io/jmax/reference/completion.html)

**108 of 120 verified (90%).** Two new criteria passed on fixed studies. No broad claim of MATLAB compatibility follows from these results. Native preview 0.1.34-rc.15 and stable 0.1.33 are unchanged.

## O04 · RF Toolbox

JMax imported the same [synthetic one-port Touchstone file](studies/fixture.s1p) as RF Toolbox 26.2 in MATLAB R2026b Update 4 on Apple silicon. Both used a 50 Ω reference, 11 points from 95 to 105 MHz and linear interpolation of reflection magnitude at the −10 dB threshold. The 15 Ω series trim produced the lowest reflection at the sampled center. This resistive match dissipates power.

| Trim | JMax bandwidth | RF Toolbox bandwidth |
| --- | ---: | ---: |
| 14.5 Ω | 5.545426 MHz | 5.545426 MHz |
| 15 Ω | 5.572996 MHz | 5.572996 MHz |
| 15.5 Ω | 5.599155 MHz | 5.599155 MHz |

The ±0.5 Ω component tolerance gives this three-point range. No probability distribution or confidence level is assumed. Crossing and bandwidth discrepancies were below 0.001 Hz, and reflection differences were below 1e−10. These tolerances compare algorithms on identical samples. Field accuracy requires instrument calibration under O05.

[Native export](studies/jmax-rf.json) · [MATLAB export](studies/rf.csv) · [Tolerance and differences](studies/tolerance.json) · [Collector](studies/rf_reference.m) · [Tool versions](studies/rf-version.txt). The public version extract omits local licensing information.

## R02 · Two-rate feedback

The [Simulink model generator](studies/simulink_reference.m) used two zero-order holds, a 10 ms fixed step and ode4. The analytic comparison passed for all 49 JMax samples and 22 transitions. The independent simulation agreed across the entire 241-point grid, including event values. Maximum absolute error was 4.22e−15 against a 1e−8 limit. Both Linux hosts rechecked the same Apple silicon reference transcript.

[Simulink output](studies/simulink.csv) · [Versions](studies/simulink.csv.txt) · [Samples](studies/sampled.csv) · [Transitions](studies/sampled-events.csv) · [Replay](workflows/study.log)

## Numerical cases and cohorts

Native rc.15 and the pinned recovery WebAssembly kernel matched all 124 selected cases against [MATLAB](studies/matlab.txt), [R](studies/r.txt), [Julia](studies/julia.txt) and [Octave](studies/octave.txt). The installed column in the log preserves an older 89/124 baseline. The additional 32 censored cohorts and 15 Gaussian tails used R as the reference. See the [raw replay](workflows/survival.log) and [cohort outputs](studies/reference.txt). The remaining common workload comparisons are tracked by X02.

## X03 · Sustained contention

Two hosts each ran 132 initial sessions and 132 follow-up sessions across harvest, projection, delivery and variance. Each study rotated launch order across 11 rounds per workload. Two background processes continuously occupied two of four allowed physical cores and moved after every 25 requests. The first study used five windows per session and the second used nine. All 92,400 replies passed numerical checks.

The [standalone shared launcher](https://openie-dev.github.io/jmax/downloads/interactive.py) keeps the incoming CPU set and avoids a second Python startup. The earlier selector pinned a CPU at launch. The ordinary installer is a separate control. Times below are median first answers, including startup, measured in milliseconds in the nine-window study.

| Host and workload | Direct | Pinned | Shared | Shared p95 misses |
| --- | ---: | ---: | ---: | ---: |
| 1 · Harvest | 139.5 | 249.0 | 115.8 | 0/9 |
| 1 · Projection | 132.2 | 264.6 | 130.5 | 3/9 |
| 1 · Delivery | 122.4 | 217.4 | 127.5 | 0/9 |
| 1 · Variance | 132.8 | 261.1 | 129.1 | 0/9 |
| 2 · Harvest | 120.2 | 173.5 | 95.9 | 1/9 |
| 2 · Projection | 121.7 | 199.0 | 113.9 | 2/9 |
| 2 · Delivery | 121.4 | 177.3 | 121.4 | 1/9 |
| 2 · Variance | 123.6 | 185.4 | 108.0 | 0/9 |

Each window drops the first four requests and uses the twentieth smallest time of 21. A miss means the median of the 11 paired shared-to-pinned ratios exceeded 1.30. **Seven of 72 comparisons missed**, five in projection. Direct startup also had variable tails. The budget compares launcher modes on one executable and is separate from earlier cross-version tests. A faster startup does not establish stable sustained latency. The measurements cover repeated requests on busy shared hosts, with no CPU reservations.

[Host 1 data](linux/) · [Host 2 data](linux2/) · [Previous misses](../release-rc15/README.md). Both modes passed the same 100-entry controls, 200 refusals, 10 address limit cases, tamper check and recovery on each host. U02 and U03 still need evidence across the other execution paths.

## W05 · Archived workflows

[434 of 438 blocks](catalog.csv) have evidence. [Current documents](manual.csv) match 432 covered bodies and two separately verified installer edits. New results cover [clean Homebrew installation](workflows/brew.log), [static diagram review](workflows/diagram.log), the recovery statistics block and the Simulink replay. The diagram uses [flowG architecture](https://github.com/openIE-dev/flow-g/blob/f09de6c54d89bfccdbc7311bce592fed1d28dda6/README.md) and the rc.15 manifests. It is a conceptual diagram.

Four blocks remain. The Windows ZIP passed [digest and executable layout checks](workflows/windows.log) and still needs Windows execution. [CPU](workflows/cpu.log) and [Metal](workflows/metal.log) matched saved results exactly. CUDA used the original report, with a fresh device run pending. The [30 symbolic references and synthetic RF controls](workflows/controls.log) passed. A licensed Wolfram export and calibrated trace pairs are still required. Complete workflows on clean systems remain part of W05.
