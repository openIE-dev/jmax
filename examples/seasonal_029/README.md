# JMax 0.1.29 receiver power study

## Seasonal forecasts

How much power will a receiver draw after its logger comes back online? [Download the forecasting study](https://github.com/openIE-dev/jmax/tree/v0.1.29/examples/seasonal_029). Run the native CLI from the example directory.

```sh
jmax forecast window.json --model seasonal --out predictions.json --plot power.svg
```

The example supplies 84 timestamped rows. Eleven readings are missing, including the last two. JMax fits 73 observed values and predicts the six requested future times. Open `power.svg` to see individual observations, predicted means and pointwise prediction intervals. Hover over a point for its timestamp and value. The JSON response goes to standard output. Both file options are optional and require new paths.

Use `jmax.seasonal.v1` in the `schema` field of the request. All fields below are required.

| Field | Meaning |
|---|---|
| `time` and `values` | Strictly increasing integer Unix seconds and matching measurements. Use `null` for a missing reading. Keep one unit throughout. |
| `at` | Increasing Unix seconds after the last input row. Supply times only, so the fit cannot use future measurements. |
| `period_seconds` | Positive integer cycle length. For daily demand use 86400. |
| `harmonics` | Number of sine and cosine pairs, from 1 to 16. Start with one for a single daily peak. Test a second pair when intraday structure repeats. |
| `half_life_seconds` | Positive residual correlation half-life from 1e−6 to 1e12 seconds. At one half-life the residual correlation is 0.5. Choose it from earlier data before evaluating a holdout. |
| `level` | Pointwise prediction level from 0.5 through 0.999999. A value of 0.95 gives a 95% interval for each future observation. |

The coefficients are the intercept, the change per cycle and sine/cosine pairs in order. The phase origin is the first usable timestamp. The fit includes a linear trend and one seasonal period. Correlation decays with elapsed time between actual readings. No missing measurement is filled with zero. Standard errors account for future process variation and uncertainty in the fitted coefficients, conditional on the chosen period and half-life.

The request may contain up to 100,000 rows and 10,000 future times within 4 MiB. The number of observed values must exceed 2 + 2 × `harmonics`. Sample multiple phases of the cycle to distinguish the terms. The model rejects duplicated timestamps, unresolved seasonal terms and regular-grid options such as `--steps`. For an equally spaced file of values, the existing `ar`, `arima` and `hw` models still accept those options.

## Results

The simulated dataset has a daily cycle, irregular readings, missing measurements and two logging outages. Each fit sees only its training window and six future timestamps. R computes forecasts using a dense covariance matrix. JMax processes consecutive observed values with a continuous-time correlation model and solves the resulting regression using QR rotations.

| Training rows | Usable | Harmonics | Half-life | Interval | Mean absolute error | Covered |
|---|---:|---:|---:|---:|---:|---:|
| 50 | 44 | 1 | 2 hours | 90% | 1.187 mW | 5/6 |
| 67 | 59 | 2 | 2 hours | 95% | 0.207 mW | 6/6 |
| 84 | 73 | 2 | 4 hours | 99% | 0.264 mW | 6/6 |

The first window missed one observation. Each window uses a different holdout. The results establish agreement with the reference on this study. The small sample cannot establish long-run calibration or which settings will work best on another receiver.

## Reproduction

Use Python 3.11 or newer. The verifier runs all three held-out comparisons, validates the elapsed-time plots, checks failure recovery and runs AR, ARIMA and Holt-Winters with their default horizons.

```sh
python3 verify_seasonal.py "$(command -v jmax)" --save
```

The script writes `seasonal-results.json` and the last window’s `forecast.svg`. The [independent R study](../conformance/development/seasonal/) explains the generator and dense covariance calculation.
