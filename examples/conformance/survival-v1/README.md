# Recovery analysis in JMax Notebook

[Open the notebook](https://charlot-lang.dev/notebook/?example=recovery) or download [recovery.jmnb](recovery.jmnb). Select **Run fresh**. In this simulated group of four outages two restorations were observed. The estimated fraction still offline after six seconds is 0.375. The mean time offline through six seconds is 4.25 seconds. The median restoration time is four seconds.

## Working with incomplete observations

Pass equal-length numeric vectors of elapsed times and event flags. Use 1 for an observed restoration and 0 when observation ended before restoration. Each row represents one incident. Time starts at zero. Rows can be unsorted. At a tied time, restorations occur before withdrawals. This model assumes independent censoring and does not support delayed entry, competing risks or sampling weights.

| Call | Return value |
|---|---|
| `km_curve(times,flags)` | One row per distinct time, with time, number at risk, restorations, censored observations and estimated fraction still offline |
| `km_survival(times,flags,t)` | Estimated fraction still offline immediately after time t |
| `km_rmst(times,flags,t)` | Mean time offline restricted to the first t time units |
| `km_quantile(times,flags,p)` | First observed time at which the estimated restored fraction reaches p, with 0 < p ≤ 1 |
| `km_stderr(times,flags,t)` | Greenwood standard error of the survival estimate, undefined at final depletion by events |

A positive final estimate cannot be projected beyond the last observation. Unreached quantiles produce an error. A curve that reaches zero may be integrated beyond its last event. For background see [R survival](https://stat.ethz.ch/R-manual/R-devel/library/survival/doc/survival.pdf) and the [restricted mean worked example](https://stat.ethz.ch/CRAN/web/packages/simtrial/vignettes/rmst.html).

## What was measured on 29 December 2026

The installed Apple silicon 0.1.33 package matched 89 of 115 [fixed inputs](../../../conformance/evidence/inventory-v1/controls.json). It provided no numerical answer for the nine new recovery cases. The [previous research build](../science-v1/) already matched the 115 inputs. This release candidate combines those corrections with the native recovery estimator and an improved normal distribution function. It computes small lower-tail probabilities directly instead of rounding everything below −8 to zero.

[Comparison by input](comparison.csv) · [Observed numbers](observed.json) · [Additional cohort results](cohort-results.json)

JMax 0.1.34-rc.1 on Apple silicon and the WebAssembly notebook module under Node matched all 124 cases against the installed GNU Octave 11.3.0, Julia 1.13.5 and R 4.5.2 environments. The largest absolute difference against those references was 1.12 × 10⁻¹⁶ or less. Row and column vectors are treated as vectors. Matrix shape and entries are checked. A [separate native MATLAB R2026b run](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc15/studies) matched all 124 selected cases against Linux rc.15 and the archived WebAssembly kernel. The comparison covers numeric outputs for selected data. Equivalent source expressions can use multiple operations in the reference language. It does not assess general language compatibility or toolbox coverage.

Separately, the two notebook kernels agreed with R survival on 32 synthetic cohorts, with 5 to 98 observations each. These check survival, restricted mean and standard error. Fifteen R pnorm comparisons from −30 to +8 had maximum relative error below 1.18 × 10⁻¹³. The comparison checks relative error for Gaussian tails so a zero cannot pass for a tiny probability.

## Replay

From this directory, use Python 3.11 or newer. The two verification scripts check recorded outputs. The remaining commands regenerate reference programs and fresh kernel outputs. Use the exact matching JavaScript loader and WebAssembly file, with the loader under an ES module package or saved as .mjs.

```sh
python3 verify.py
python3 report.py > comparison.html
python3 verify_cohorts.py
python3 generate.py /tmp/reference
python3 cohorts.py /tmp/reference
controls=../../../conformance/evidence/inventory-v1/controls.json
python3 replay.py "$(command -v jmax)" "$controls" cases.json > native.json
node replay.mjs "$LOADER" "$WASM" "$controls" cases.json > browser.json
Rscript --vanilla /tmp/reference/study.R > r.txt
julia --startup-file=no /tmp/reference/study.jl > julia.txt
octave-cli -qf --no-history /tmp/reference/study.m > octave.txt
python3 verify.py --native native.json --browser browser.json --R r.txt --Julia julia.txt --Octave octave.txt
matlab -singleCompThread -batch "run('/tmp/reference/matlab_reference.m')" > matlab.txt
python3 verify.py --MATLAB matlab.txt
python3 replay.py "$(command -v jmax)" /tmp/reference/cohorts.json > mac.json
node replay.mjs "$LOADER" "$WASM" /tmp/reference/cohorts.json > web.json
Rscript --vanilla /tmp/reference/cohorts.R > reference.txt
python3 verify_cohorts.py mac.json web.json reference.txt
```

The published browser worker and WebAssembly bytes were retrieved from charlot-lang.dev. Replaying all 124 inputs through the deployed binding returned the same results as the candidate. This contributes evidence to X02. See the [current acceptance count](https://openie-dev.github.io/jmax/reference/completion.html).

The comparison files refer to these SHA-256 fingerprints.

| Artifact | SHA-256 |
|---|---|
| Original Apple silicon binary | `592e46f0a17dc949582e31745781bbd6789ac7c7c63ab05dd4189424acb3dd01` |
| Updated Apple silicon binary | `7adfebbaa9fbba6aecd2b36ef87f083014ee3a9fb59c6dd8e3e16a4fedd2fcb1` |
| WebAssembly before deployment path rewriting | `92740e94a06731ca2e7e929efdbe3e68f6bc17c43096b6d60d24c7b0d99664e0` |
| JavaScript binding before deployment path rewriting | `c274035534ff63a1e546c9b5b136b1eed1868bc67539515e988b1c605a2de0ef` |
