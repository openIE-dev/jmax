# JMax 0.1.29 receiver measurements

## Statistical inference

Does a receiver redesign save power? [Download the study](https://github.com/openIE-dev/jmax/tree/v0.1.29/examples/inference_029) and run it from the example directory with the native CLI.

```sh
jmax infer paired.json
```

The 12 simulated pairs compare the baseline and candidate in milliwatts. The mean saving is 1.25 mW. The paired t interval at 95% runs from −0.237 to 2.737 mW. It includes zero, so this study alone cannot establish a saving. The Welch calculation treats the groups as independent for comparison. Use the paired result when the observations share a measurement condition.

To run just one test, save this as `trial.json` and run `jmax infer trial.json`.

```json
{"schema":"jmax.inference.v1","analyses":{
  "saving":{"method":"paired_t","x":[10,12,11,13],"y":[8,11,14,10],"level":0.95}
}}
```

Results use the same names under `results` in `jmax.inference.result.v1`. Differences use x minus y. The tests are two-sided. Confidence levels default to 0.95 and range from 0.5 through 0.999999.

| Method | Inputs and interpretation |
|---|---|
| `paired_t`, `welch_t` | Supply `x` and `y`. The paired effect divides the mean difference by the sample standard deviation of differences. Welch reports pooled Cohen’s d separately from the unequal-variance test. |
| `wilcoxon` | Paired `x` and `y`. Positive signed rank sum with tied ranks averaged, zero differences dropped and a tie-adjusted normal approximation without continuity correction. |
| `binomial` | `successes`, `trials` and `null` probability. Exact probability ordering with a Clopper–Pearson interval. |
| `fisher` | A 2 × 2 `table` of counts. Exact conditional test with fixed margins and probability ordering. |
| `pearson` | `observed` counts and positive `probabilities` summing to one. Check `small_expected` before relying on the chi-square approximation. |
| `adjust` | A vector `p`. Bonferroni, Holm, Benjamini–Hochberg and Benjamini–Yekutieli adjustments preserve input order. |
| `t_power` | `design` is `paired` or `two_sample`. Use `n` pairs or `n` observations per equal-sized group, standardized `effect` and `alpha` between 0.000001 and 0.5. Power includes both rejection tails. |
| `bootstrap` | Paired `x` and `y`, unsigned 64-bit `seed` and `resamples`. The percentile interval uses linear interpolation (type 7). Set `trace` to true for replicate means and flat one-based indices in draw order. |

One request accepts 1 to 64 named analyses in a regular JSON file up to 4 MiB. Samples, power design sizes and replicate counts range from 2 to 100,000. Exact tests allow up to 100,000 trials or total counts. Pearson accepts 2 to 1,000 categories. A batch may draw up to ten million indices, including at most 200,000 traced indices. Invalid inputs fail the whole batch. This command runs locally outside MCP.

## Reproduce the comparison

Use Python 3.11 or newer. The first command checks the native binary against the recorded R output. The rest regenerate all bootstrap replicates with R 4.5.2 and compare them to the Rust implementation.

```sh
python3 verify_inference.py "$(command -v jmax)"
python3 resample.py >indices.txt
Rscript --vanilla replicates.R
python3 verify_inference.py "$(command -v jmax)" inference-results.json
```

The reference starts with a SHA-256 digest of the one-based indices, then the R version and twenty tab-separated control groups. Python generates paired indices independently using SplitMix64. R reads the same indices, so the comparison isolates sampling from the interval calculation. The two seeds are 20261215 and 19.
