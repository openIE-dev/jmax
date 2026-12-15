# JMax 0.1.29 packet delivery study

## Neural classification

How likely is a packet to arrive given signal margin, power reserve and channel load? [Download the study](https://github.com/openIE-dev/jmax/tree/v0.1.29/examples/neural_029) and run these commands from its directory. Each command writes a new file and prints the same JSON. Use a fresh output name for each run.

```sh
jmax network input-719.json --out cpu.json
jmax network input-719.json --backend gpu --out gpu.json
```

[Open the synthetic study’s calibration report](https://openie-dev.github.io/jmax/reference/calibration.html). To produce your own report, run `python3 report.py cpu.json calibration.html` in the example directory. The standalone HTML includes training loss, raw and calibrated reliability, scores and a table of nonempty bins. The report uses only the Python standard library and requires a new output path.

The CPU path is available on all five native targets. The GPU path ships on macOS and Linux x86-64. It requires a discrete or integrated adapter. Check `execution` for the device name, API and batch count. A missing hardware backend causes an error. A GPU can take longer on this small dataset.

1. Put your feature names in `features` and choose `hidden` tanh units. Each row in `train`, `validation` and `test` contains the features in order and a final label of 0 or 1. Assign disjoint splits before fitting. Normalize using training data only. The program cannot infer whether two rows refer to the same observation.
2. Supply `weights` as one input weight per feature followed by a bias for each hidden unit. Append one output weight per unit and one output bias. The result uses the same order. Choose `epochs` full-batch updates and a learning `rate`. A reverse-mode program differentiates binary cross-entropy on logits. GPU execution computes each example’s forward and reverse passes in f32. Both paths accumulate in row order, update weights and score in f64.
3. Choose a grid of positive `temperatures`. JMax divides each validation logit by the candidate temperature and selects the first minimum negative log likelihood. Read `validation_nll` in grid order. The test split stays out of fitting and selection.
4. Compare `raw` and `calibrated` on the test split. Lower Brier score and negative log likelihood indicate better probability estimates on these rows. Each reliability bin contains the number of predictions, sum of predicted probabilities and number of observed successes. Expected calibration error (ECE) averages the absolute gap between confidence and observed rate, weighted by bin count. The probability 1 belongs to the last bin. Accuracy uses a threshold of 0.5.

The `jmax.network.v1` request accepts up to 8 MiB, 1–64 features and hidden units, 256 parameters, 1–10000 epochs, rates in (0, 100], 1–128 temperatures in [10⁻⁶, 10⁶] and 2–100 bins. Scale features and initial weights to magnitude at most 10000. Each nonempty split allows at most 65536 rows and 4194304 output scalars, counting one logit plus one gradient per parameter per row. Training rows × (epochs + 1) × parameter count must fit within 100 million. This command fits a single hidden layer for a binary target.

## Results

Both studies use synthetic packet delivery data. Each takes 32 updates on 128 training examples, selects among seven temperatures on 48 validation examples and scores 64 held-out examples. The independent reference uses Python 3.12, NumPy 2.2.4 and Autograd 1.8.0.

| Seed | First loss | Last loss | Temperature | Held-out log loss | Held-out ECE |
|---|---:|---:|---:|---:|---:|
| 719 | 0.715913 | 0.445320 | 1.25 | 0.565152 | 0.084747 |
| 20261215 | 0.707180 | 0.474486 | 1.00 | 0.489015 | 0.133291 |

The second model keeps its original probabilities. A lower training loss alone cannot establish calibration in the field. These synthetic examples provide no field reliability or throughput guarantee.

The replay checks every initial and final gradient, weight, training loss, temperature score, probability, reliability bin and summary metric. CPU absolute tolerance is 10⁻⁹ against Autograd and 10⁻⁸ against central differences. GPU tolerance is 10⁻⁵ against the reference and CPU. Counts, selected temperatures and accuracy must match exactly. The replay flips validation and test labels separately to detect leakage.

## Reproduction

Use Python 3.11+ for the verifier. The first command checks the CPU. The second compares CPU and GPU on the same inputs. Run `reference.py` in a separate directory with the pinned dependencies to regenerate the fixtures.

```sh
python3 verify_network.py "$(command -v jmax)"
python3 verify_network.py "$(command -v jmax)" --gpu --save comparison.json
```

To verify the rendered charts, save the Vulkan replay as `neural-vulkan.json` and run `python3 render.py /path/to/chromium` with Playwright 1.60.0. The script recreates the example HTML and two screenshots in the working directory.
