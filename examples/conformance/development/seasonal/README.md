# Irregular receiver forecasts

For G02 release results see [the receiver study](../../../seasonal/). These controls establish the expected results independently of JMax. All observations are synthetic. The response is receiver power in milliwatts. The clock uses Unix seconds. Daily cycles, a slow trend, missing readings and two logger outages make the elapsed time between usable readings variable.

Reproduce with R 4.5.2 and nlme 3.1-168 in a working copy of this folder. The simulation is deterministic.

```sh
Rscript --vanilla simulate.R
Rscript --vanilla reference.R
```

The training cut counts CSV data rows before removal of missing values. Each model uses only data up to that cut, including when the last rows are missing. The forecast function receives the six future timestamps without power values. Only after prediction does the script score the six held-out measurements.

| Cut | Daily harmonics | Correlation half-life | Prediction level |
|---|---:|---:|---:|
| 50 | 1 | 2 hours | 90% |
| 67 | 2 | 2 hours | 95% |
| 84 | 2 | 4 hours | 99% |

Fit a linear trend in days and sine/cosine pairs using [generalized least squares](https://stat.ethz.ch/R-manual/R-devel/library/nlme/html/gls.html) with [continuous-time autoregressive errors](https://stat.ethz.ch/R-manual/R-devel/library/nlme/html/corCAR1.html). The study fixes the half-life before fitting. The reference uses dense covariance matrices to condition new observations on the training residuals. Prediction intervals include coefficient uncertainty and future process variation with a Student t multiplier. They are pointwise.

For each cut compare the usable count, coefficients, residual standard deviation, six predicted means, prediction standard errors, lower and upper bounds, mean absolute error, root mean square error and observed interval coverage. Six observations per cut are sufficient for a reproducibility check. Estimating long-run calibration requires more data.
