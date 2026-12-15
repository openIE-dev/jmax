"""Independent checks of the three fixed solar examples. Python 3, no packages."""
import csv
import json
import math
from pathlib import Path
from statistics import fmean, pstdev

METHODS = ("ridge", "logistic", "kmeans")


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def compare(x, y, path="output"):
    if isinstance(y, dict):
        check(isinstance(x, dict) and x.keys() == y.keys(), path + " keys")
        for k in y:
            compare(x[k], y[k], path + "." + k)
    elif isinstance(y, (tuple, list)):
        check(isinstance(x, (list, tuple)) and len(x) == len(y), path + " length")
        for i, (a, b) in enumerate(zip(x, y)):
            compare(a, b, f"{path}[{i}]")
    elif type(y) in (int, float):
        check(type(x) in (int, float) and math.isfinite(x)
              and math.isclose(x, y, rel_tol=1e-10, abs_tol=1e-10), path + " value")
    else:
        check(x == y, path + " value")


def partitions(req):
    """Replay the public split using SplitMix64 and a stratified binary shuffle."""
    mask = 2**64 - 1
    state = req["seed"]

    def draw():
        nonlocal state
        state = (state + 0x9e3779b97f4a7c15) & mask
        a = ((state ^ (state >> 30)) * 0xbf58476d1ce4e5b9) & mask
        b = ((a ^ (a >> 27)) * 0x94d049bb133111eb) & mask
        return b ^ (b >> 31)

    def shuffle(ids):
        for n in range(len(ids), 1, -1):
            x = draw()
            while x >= mask - mask % n:
                x = draw()
            i = x % n
            ids[n-1], ids[i] = ids[i], ids[n-1]
        return ids

    if req["config"]["method"] == "logistic":
        ids = [i for c in (0, 1) for i in shuffle([j for j, y in enumerate(req["y"]) if y == c])]
    else:
        ids = shuffle(list(range(len(req["rows"]))))
    for i in range(req["folds"]):
        yield sorted(ids[i::req["folds"]]), draw() % 2**32


def validate(req, report, prediction):
    rows, cfg = req["rows"], req["config"]
    kind, y = cfg["method"], req.get("y")
    check(kind in METHODS and req["op"] == "train" and req["seed"] == 2048
          and req["folds"] == len(report["folds"]) == 5, "study configuration")
    check(len(rows) == 90 and req["features"] == ["irradiance_W_m2", "cell_°C", "bus_V"]
          and all(len(row) == 3 for row in rows), "study features")
    check(cfg == (dict(method=kind, k=3) if kind == "kmeans" else {"method": kind, "lambda": 1})
          and req.get("target") == {"ridge": "power_W", "logistic": "curtailed"}.get(kind), "estimator")
    check(y is None if kind == "kmeans" else len(y) == 90, "target shape")
    all_ids = list(range(len(rows)))

    def verify_fit(m, train, seed):
        for field, expected in dict(schema="jmax.learn.v1", config=cfg, features=req["features"],
                                    target=req.get("target"), seed=seed, training_rows=len(train)).items():
            check(m[field] == expected, "model " + field)
        check(type(m["iterations"]) is int and m["iterations"] > 0, "iterations")
        cols = list(zip(*(rows[i] for i in train)))
        mu, sd = list(map(fmean, cols)), list(map(pstdev, cols))
        compare(m["mean"], mu, "training mean")
        compare(m["scale"], sd, "training scale")
        z = [[(x-u)/s for x, u, s in zip(row, mu, sd)] for row in rows]
        p = m["parameters"]
        if kind == "kmeans":
            check(len(p) == 3 and p == sorted(p) and all(len(c) == 3 for c in p), "centers")
            assignments = [min((math.dist(x, c)**2, i+1) for i, c in enumerate(p)) for x in z]
            for i, c in enumerate(p, 1):
                members = [z[j] for j in train if assignments[j][1] == i]
                check(members, "empty cluster")
                compare(c, list(map(fmean, zip(*members))), "centroid")
            return [k for d, k in assignments], [d for d, k in assignments]
        check(len(p) == 1 and len(p[0]) == 4, "coefficients")
        design = [[1] + x for x in z]
        scores = [math.sumprod(x, p[0]) if hasattr(math, "sumprod") else
                  math.fsum(v*w for v, w in zip(x, p[0])) for x in design]
        if kind == "logistic":
            scores = [1/(1+math.exp(-t)) for t in scores]
        # With positive L2 these convex problems have a unique stationary point.
        for j, w in enumerate(p[0]):
            gradient = math.fsum(design[i][j]*(scores[i]-y[i]) for i in train)
            check(abs(gradient + (cfg["lambda"]*w if j else 0)) < 1e-7, "fit gradient")
        return scores, []

    def metrics(ids):
        if kind == "kmeans":
            return dict(mean_distance=fmean(math.sqrt(dist[i]) for i in ids),
                        mean_squared_distance=fmean(dist[i] for i in ids))
        err = [out[i]-y[i] for i in ids]
        mse = fmean(v*v for v in err)
        if kind == "ridge":
            return dict(mae=fmean(map(abs, err)), rmse=math.sqrt(mse),
                        r2=1-mse/pstdev(y[i] for i in ids)**2)
        return dict(accuracy=fmean((out[i] >= .5) == bool(y[i]) for i in ids), brier=mse,
                    log_loss=-fmean(math.log(out[i] if y[i] else 1-out[i]) for i in ids))

    out, dist = [None]*90, [None]*90
    for f, (valid, seed) in enumerate(partitions(req)):
        fold = report["folds"][f]
        check(fold["id"] == f+1 and fold["validation_rows"] == [i+1 for i in valid], "validation split")
        scores, ds = verify_fit(fold["fitted"], [i for i in all_ids if i not in valid], seed)
        for i in valid:
            check(out[i] is None, "duplicate validation row")
            out[i] = scores[i]
            if ds:
                dist[i] = ds[i]
        compare(fold["metrics"], metrics(valid))
    check(None not in out, "missing validation row")
    compare(report["out_of_fold"], out)
    compare(report["metrics"], metrics(all_ids))
    scores, ds = verify_fit(report["model"], all_ids, req["seed"])
    expected = dict(predictions=scores[:9])
    if kind == "logistic":
        expected["classes"] = [int(p >= .5) for p in scores[:9]]
    if ds:
        compare(report["distances"], dist)
        expected["distances"] = ds[:9]
    compare(prediction, expected, "reloaded model")


def check_csv(name, req):
    with Path(__file__).with_name(name+".csv").open(encoding="utf-8", newline="") as f:
        header, *body = csv.reader(f, strict=True)
    check(header == req["features"] + ([req["target"]] if "target" in req else []), "CSV header")
    data = [row + ([req["y"][i]] if "y" in req else []) for i, row in enumerate(req["rows"])]
    compare([list(map(float, row)) for row in body], data, "CSV data")


if __name__ == "__main__":
    batch = json.loads(Path(__file__).with_name("batch.json").read_text(encoding="utf-8"))
    check_csv("batch", batch)
    for method in METHODS:
        def load(suffix):
            return json.loads(Path(__file__).with_name(method+suffix+".json").read_text(encoding="utf-8"))
        result = load("-report")
        compare(load("-model"), result["model"])
        request = load("")
        check_csv(method, request)
        compare(batch, dict(features=request["features"][::-1],
                            rows=[r[::-1] for r in request["rows"][:9]]), "batch")
        validate(request, result, load("-prediction"))
        print("PASS independent", method, "5 folds, 90 held-out rows, 9 predictions")
