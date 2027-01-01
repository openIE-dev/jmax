# Compare an RF model with an independent reference

Run from this directory. The [one-port fixture](fixture.s1p) is synthetic. The loader handles only this fixed Touchstone case. It checks the impedance against the known series reactance. The JMax notebook kernel evaluates reflection magnitudes at 11 frequencies for a 15 Ω series trim and two ±0.5 Ω tolerance corners. A separate complex calculation checks each magnitude. The Python harness interpolates the two crossings of −10 dB in linear reflection magnitude. The 1 MHz sample spacing limits resolution. A resistive trim dissipates power even when input reflection approaches zero. This example minimizes reflection and does not optimize delivered power.

```sh
python3 -B compare.py --jmax "$JMAX"
python3 -B -m unittest test_compare
```

[Recorded JMax sweep](result.json). [MATLAB RF Toolbox 26.2 results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc15/studies) match the exported response at all three trim values. In licensed MATLAB with RF Toolbox run `rf_reference('reference.csv')`, retain the version sidecar and compare via `python3 compare.py --jmax "$JMAX" --matlab reference.csv`. The comparison allows 0.001 Hz for interpolated crossings and widths and 1e−10 for resistance and reflection magnitude. These are numerical tolerances on identical inputs.

## Calibrated data

Make separate copies of [template.csv](template.csv) for predictions and measurements. Keep private traces outside this repository. Enter frequency in Hz, linear magnitude for s11_abs with rbw_hz set to zero, or power_dbm in dBm with the positive resolution bandwidth in Hz. Use standard uncertainties in the same scale as the values. Give each source a distinct identifier. Measured rows require a calibration record ID. Review the actual calibration, reference impedance, detector, windowing and de-embedding before interpreting results. An identifier alone cannot establish calibration.

```sh
python3 compare.py --traces predictions.csv measurements.csv > residuals.json
```

The comparison requires identical points, reference planes and bandwidths with no duplicates. Residuals are observed minus predicted. The quadrature uncertainty assumes independent errors. Correlated errors need a separate covariance model. There are no measured customer results here.
