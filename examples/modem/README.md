# Can the receiver recover the frame?

Open [modem.jmnb](./modem.jmnb) in [JMax Notebook](https://charlot-lang.dev/notebook/) and select **Run fresh**. Or use [JMax 0.1.16](https://github.com/openIE-dev/jmax/releases/tag/v0.1.16) from this directory.

```sh
jmax notebook modem.jmnb --fresh --json
```

Start with seed 101. Its signal arrives seven symbol periods late. Peak correlation finds the delay even with a phase rotation of −1.3 radians. Six hard decisions are wrong, but a majority vote recovers all 96 data bits. Increase the path loss or change the phase and run the cell again.

| Seed | Loss (dB) | SNR (dB) | Detected lag | Raw errors / 288 | Decoded errors / 96 | RMS EVM |
|---:|---:|---:|---:|---:|---:|---:|
| 411 | 101 | 11 | 2 | 0 | 0 | 26.83% |
| 928 | 106 | 6 | 5 | 0 | 0 | 54.56% |
| 101 | 109 | 3 | 7 | 6 | 0 | 62.45% |
| 770 | 113 | −1 | 0 | 27 | 2 | 169.82% |

The notebook reports rates and error vector magnitude (EVM) as fractions. The table displays error counts and EVM as a percentage. These are four finite realizations. Zero observed errors gives no guarantee of error-free service.

## Inspect the receiver

- **Link budget** — The assumed transmitter delivers 0 dBm. Each end contributes 2 dB of gain. Other losses total 2 dB. Received power is 2 dBm minus the listed path loss. Subtract the assumed −110 dBm receiver noise power to get the sample SNR.
- **Transmitter** — A fixed 13-symbol pilot precedes 96 data bits. BPSK maps 0 to −1 and 1 to +1. Each data symbol repeats three times. The code trades throughput and energy for redundancy. These runs keep symbol power constant.
- **Channel** — Signal power is normalized to one. A complex rotation, an integer delay and additive Gaussian noise affect the samples. Each cell uses fixed uniform draws to form noise in JMax. The seed labels the stored draws. Edit the case list in [generate.py](./generate.py) and regenerate to draw a new realization.
- **Receiver** — The plot shows squared pilot correlation at lags 0 through 7. The strongest lag sets the frame boundary. The pilot estimates the complex channel. Dividing by that estimate equalizes the received samples. RMS EVM compares the complex error to the ideal transmitted symbols. A real-axis sign decision gives the raw error count. A majority vote gives the decoded count.

The simulation assumes known symbol timing within each interval and a constant channel during a frame. It excludes multipath, carrier drift, fractional timing recovery, hardware nonlinearities and radio measurements.

## Reproduce the independent check

```sh
uv run --with numpy==2.5.5 python check.py "$(command -v jmax)"
```

[check.py](./check.py) rebuilds the fixtures, computes a linear power budget in milliwatts and uses NumPy complex correlation, least squares and complex division. It compares the full transmit frame, I/Q channels, pilot scores, channel coefficients, equalized samples, hard decisions, decoded bits, plotted axes and all five reported values. It repeats the checks with fresh and incremental execution, requiring absolute error below 1e-9. Each run also rejects 32 altered results.

The [record](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/0.1.16/modem.log) lists each seed, delay, rotation and loss followed by five JMax readings, five independent readings and the largest absolute error.
