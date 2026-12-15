# JMax 0.1.31 receiver study

## Receiver reliability and power

[Download the model study](https://github.com/openIE-dev/jmax/tree/v0.1.31/examples/models_031). From that directory, run the native CLI twice to produce a JSON file for analysis and a standalone report for review.

```sh
jmax infer deployment.json > results.json
jmax infer deployment.json --html > report.html
```

Open `report.html` in a browser. The report works offline. It includes a survival curve, site effects, observation-level residuals, three predictive distributions and the numerical tables behind them. The data are simulated. Use unique names in `analyses` to compare different scenarios in a single report.

### Time to first outage

Use `kaplan_meier` for independent right-censored observations. Supply a vector of nonnegative `time` values and one `event` flag per observation. A 1 means the outage occurred and a 0 means observation stopped. All times should use the same units.

At day 3, two receivers fail and one leaves the study. All three still belong to the risk set for that day. The median is 10 days. A curve that stays above one half returns `not reached`. For a plateau at one half, the median uses its start and the next event time when available. Greenwood standard errors and pointwise log-log bounds use `level`, default 0.95. The bounds read `undefined` at survival zero or one.

### Power by site

Use `random_intercept` for repeated observations of `y` at values of `x` with a string `group` per row. The fitted model has a common slope and a normally distributed intercept shift per group. Restricted maximum likelihood estimates the group and residual variances. The example has 23 power observations across six sites. Its fitted slope is about 1.278 mW per unit of load.

Check `converged`, the two coefficient standard errors, the restricted log likelihood and the conditional residuals in input order. Group estimates are sorted by label. The intraclass correlation `icc` is the share of modeled variance attributable to the group intercept. A zero group variance sets `boundary`. The fit needs between 2 and 4,096 groups, replication, a varying predictor and estimable within-group noise. It rejects a singular fit or an unresolved variance maximum.

### Transmission probability

Use `beta_binomial` with `successes` out of `trials`, `prior` shapes [a, b], a probability `threshold` and a `future` trial count. The posterior is exact for a beta prior and exchangeable Bernoulli observations conditional on one probability. The central credible interval describes that probability. The predictive mass describes the number of future successes, starting at zero.

For 36 successes out of 40, a uniform prior yields a posterior mean of 0.881. The probability that the true success rate exceeds 0.9 is only 0.392. With prior shapes [5, 5] it falls to 0.052. Inspect all three priors before relying on that threshold decision.

Use up to 100,000 trials, prior shapes between 0.25 and 10,000, and between 1 and 10,000 future trials. Zero trials returns the prior. Confidence and credible levels use the range from 0.5 through 0.999999. HTML output is limited to 16 MiB. Use JSON for larger tables.

## Repeat the comparison

The first command runs the [R reference](../conformance/development/models/) using R 4.5.2, survival 3.8-6 and nlme 3.1-168. Compare its output with `reference.txt`. Use Python 3.11+ for the native comparison. The last step uses Playwright and Chromium with networking disabled for the report page.

```sh
Rscript --vanilla reference.R
python3 verify_models.py "$(command -v jmax)" --save
python3 render.py
```

The verifier compares 172 numerical outputs to R, checks invalid batches in JSON and HTML modes and tests recovery. It writes `report.html` and `models-results.json`. The renderer verifies 198 table cells at 390 and 1280 pixels. To select a local Chromium build, pass its executable path as the first argument to `render.py`.
