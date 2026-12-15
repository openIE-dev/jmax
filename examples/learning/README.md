# Train a solar model and reuse it on a new batch

The three examples use the same **90 simulated rows** of irradiance, cell temperature and bus voltage. They exercise the software. Their scores do not predict performance at a real solar site.

## Try it in Studio

1. Open [Studio](https://charlot-lang.dev/studio/) and select **Machine learning** in the Explorer. Choose an estimator and press **Load example**. You can also open a CSV from the table.
2. Leave **Folds** at 5 and **Seed** at 2048. Use λ = 1 for either supervised model and three centers for clustering. Choose **Train and validate**.
3. Inspect **Predictions**, **Folds** and **Final model**. **Results** downloads each fold's fitted parameters, validation row numbers, statistics and held-out scores. **Request** downloads the data and settings. Treat these files as sensitive for private datasets.
4. Choose **Save model**. Reload Studio, open **Machine learning → Predict → Open model**, load the saved JSON, then open [batch.csv](batch.csv) and select **Predict**. This batch contains the first nine rows in reverse column order with no target. Compare against the prediction file below.

| Estimator | Inputs | Held-out result | Final model | First nine predictions |
|---|---|---|---|---|
| Ridge | [power in W](ridge.csv) | [RMSE 4.44922 W](ridge-report.json) | [weights](ridge-model.json) | [estimated W](ridge-prediction.json) |
| Binary logistic | [curtailment flag](logistic.csv) | [accuracy 67/90](logistic-report.json) | [weights](logistic-model.json) | [probabilities and classes](logistic-prediction.json) |
| K-means | [features only](kmeans.csv) | [mean squared distance 0.13336](kmeans-report.json) | [centers](kmeans-model.json) | [clusters and squared distances](kmeans-prediction.json) |

Each row is validated once. Each fold estimates population means and standard deviations on its training partition, then fits the estimator there. Pooled metrics use all held-out predictions. The saved model is a separate fit on all rows. Scores from this fit can differ from the held-out table. The classification threshold is 0.5. Clusters are numbered from 1 by sorted standardized coordinates within each fit. IDs can change meaning across folds. Random folds, stratified for binary classes, assume exchangeable rows. For forecasting, use time-ordered validation elsewhere.

## Reproduce from this directory

Use Python 3.11+ and Node 22+. The first command works offline on the archived files. The second verifies the shared Studio engine and downloads it if absent. It stops if the published version has changed.

```sh
python3 check.py
node ../project/install.mjs
node check.mjs
node run.mjs ridge.json > report.json
node run.mjs ridge-model.json batch.json > predictions.json
```

A source build with the learning command accepts `jmax learn ridge.json`. The distributed 0.1.16 installers predate this command. The browser and Node examples use the same Rust engine compiled to WebAssembly.

The standard-library Python reference reconstructs the seeded splits and training transformations. It checks the regularized score equations with an unpenalized intercept, nearest-center assignments and cluster means, then recomputes the scores. The Node check compares all fits to native outputs and rejects six malformed requests per method. For an independent refit on the same rows, run the optional comparison with an absolute tolerance of 1e-9.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project --python 3.12 --with scikit-learn==1.6.1 --with numpy==2.2.6 --with scipy==1.15.3 python sklearn_compare.py
```

### Data contract

Use 1–24 unique feature names, 1–4096 numeric rows for prediction and 2–10 folds for training. Training needs at least two validation rows per fold and variation in each input on every training partition. A binary target needs at least one row of each class per fold. Large fits can exceed the computation budget. Missing cells, duplicate names, unknown columns, malformed row widths and incompatible model shapes produce errors. Keep feature units and spelling identical. The format stores names without converting units.
