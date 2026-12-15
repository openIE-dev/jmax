# Filter a sensor stream

Open [filters.jmnb](./filters.jmnb) in [JMax Notebook](https://charlot-lang.dev/notebook/) and choose **Run fresh**. The four editable experiments also run from this directory with [JMax 0.1.16](https://github.com/openIE-dev/jmax/releases/tag/v0.1.16).

```sh
jmax notebook filters.jmnb --fresh --json
```

## What to inspect

1. Compare an 18-tap Hamming-windowed low-pass with a two-pole Butterworth at 192 Hz. Both use 28.8 Hz as the design parameter. Their gains at that frequency differ. Inspect `mag`, `phase` and `bdelay` in the first cell and `mag`, `phase` and `delay` in the second.
2. The symmetric FIR delays components by 8.5 samples, about 44.3 ms. The IIR has a frequency-dependent delay. Each response is sampled every hertz through 64 Hz. Phase is measured in radians modulo a full turn. Avoid interpreting phase or group delay at response zeros. The checker requires nonsingular bins.
3. Inspect a 64-sample recording containing a DC offset and two tones. Power density uses a symmetric Hann window with no detrending. The one-hertz bin sum should recover the window-weighted mean square in V².
4. Resample from 64 Hz to 96 Hz. The cell inserts two zeros between samples, applies the gain-corrected filter and decimates by two. It preserves the convolution tail. All 104 output samples are compared. A short demonstration filter has no guaranteed alias rejection for a specific sensor.

Each plot uses the full data. Cell results show a subset of readings to fit the preview. Edit the last line of a cell to inspect a different range. The JSON output retains the complete named vectors.

## Reproduce the comparison

From this directory with JMax on PATH and uv installed, run the following command.

```sh
uv run --with scipy==1.18.1 --with numpy==2.5.5 python check.py "$(command -v jmax)"
```

[check.py](./check.py) calls SciPy independently of the JMax code. It compares 22 vectors with 1,443 entries per run, the plotted coordinates, and four cell results. Fresh and incremental runs each use a strict absolute error bound of 1e-8 in the stated units. The checker also modifies every vector in turn and requires rejection. Each VECTOR record in the [raw log](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/filters.log) lists the measured values followed by the reference values.

The last cell uses `convolve(up,interp)`. JMax 0.1.15 rejected this pair of generated vectors. To compare the new result with the older workaround, replace that assignment with the finite sum below. This form includes the same zero padding.

```text
let filtered = [sum(up[i-j]*interp[j] for j in 0..18 if i-j>=0 and i-j<190) for i in 0..207]
```

The notebook checks the built-in against an independently calculated full-rate convolution and the downsampled output. No MATLAB or Octave filter toolbox was used.

For a short FFT example, run `jmax run fft.jm`. Bins 2 and 6 have magnitude 4.
