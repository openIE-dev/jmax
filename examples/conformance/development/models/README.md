# Receiver reliability and power model controls

For the native F05 comparison, see [the model study](../../../models/). This folder holds the independent controls. The measurements are simulated. They do not describe physical equipment.

Run `Rscript --vanilla reference.R` with R 4.5.2, survival 3.8-6 and nlme 3.1-168. The first three lines identify the versions. Each remaining row holds one name, a tab and comma-separated numbers. Keep row order and labels when comparing results.

| Study | What to check |
|---|---|
| Days to first outage | A [Kaplan–Meier fit](https://stat.ethz.ch/R-manual/R-devel/library/survival/html/survfit.formula.html) with censoring. Compare every risk set, failure count, censoring count, survival probability, standard error, 95% log-log limits and median. Two events and one censoring coincide on day 3. |
| Power under load | Fit a [linear mixed model](https://stat.ethz.ch/R-manual/R-devel/library/nlme/html/lme.html) by restricted maximum likelihood. Compare the intercept, slope, standard errors, site and residual variances, six site effects, conditional residuals, restricted log likelihood and intraclass correlation. The sites have unequal numbers of observations. |
| Transmission success | Update three symmetric [beta priors](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/Beta.html) with 36 successes in 40 transmissions. Compare posterior shapes, mean, standard deviation, central 95% interval, probability above 0.9 and the full predictive mass for 0 through 10 successes in ten new trials. |

For each release, reproduce these results on a released build, exercise degenerate and invalid cases, record convergence and uncertainty diagnostics, and check the numbers in a rendered report. A successful reference run alone earns no credit.
