# Reference tests for statistical inference

For the F04 release comparison, see [the receiver study](../../../inference/). This reference folder supplies independent results from R 4.5.2 and a reproducible bootstrap index stream. It contains no results from a JMax release.

## Reproduction

Use Python 3.11+ and base R in an empty working copy of this directory.

```sh
python3 resample.py > indices.txt
shasum -a 256 indices.txt
Rscript --vanilla reference.R
```

The first line of [reference.txt](reference.txt) records the index digest. The next line identifies R. The remaining rows are tab-separated names and comma-separated numbers. Both vectors in [reference.R](reference.R) represent synthetic measurements in mW. Positive paired differences mean the candidate used less power.

| Row | Expected columns and conventions |
|---|---|
| paired, welch | t statistic, degrees of freedom, two-sided p, lower and upper 95% confidence bounds for the difference |
| signed_rank | Positive rank sum and two-sided normal approximation with average ranks for ties and no continuity correction |
| binomial | Two-sided exact p and Clopper–Pearson bounds |
| fisher | Two-sided exact p for the 2 × 2 table, fixed margins |
| pearson | Chi-squared statistic, degrees of freedom, asymptotic p |
| bonferroni, holm, BH, BY | Adjusted p values in input order, including ties, zero and one |
| cohen_dz, cohen_d | Paired standardized difference and pooled standardized difference for two equal-size samples |
| power_* | Two-sided noncentral t power at 5% significance and standardized shift 0.65, including both rejection tails. Sample size means pairs or observations per group. |
| percentile_* | Mean difference, lower and upper 95% percentile limits using R type 7 and the first four replicate means |

The bootstrap uses 4,096 resamples of 12 complete pairs per seed. The index generator uses SplitMix64 with seeds 20261215 and 19, converts the top 53 bits to a fraction in [0, 1), then chooses a one-based index. A JMax comparison must check the same draws, inputs, numerical conventions, and invalid-input behavior. Equal interval endpoints alone cannot establish a matching random stream.
