"""Optional comparison with separate estimators on the identical validation rows."""
from pathlib import Path
import json
import numpy as np
import sklearn
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.cluster import KMeans

from check import METHODS, partitions

print("scikit-learn", sklearn.__version__, "numpy", np.__version__)
for name in METHODS:
    def read(suffix):
        return json.loads(Path(__file__).with_name(name+suffix+".json").read_text(encoding="utf-8"))
    req, report = read(""), read("-report")
    x = np.array(req["rows"])
    y = np.array(req.get("y", []))
    maximum = 0.
    for valid, seed in list(partitions(req)) + [([], req["seed"])]:
        train = np.setdiff1d(np.arange(len(x)), valid).astype(int)
        test = valid or list(range(9))
        scale = StandardScaler().fit(x[train])
        a, b = scale.transform(x[train]), scale.transform(x[test])
        reference = report if valid else read("-prediction")
        expected = np.array(reference["out_of_fold" if valid else "predictions"])[test]
        if name == "ridge":
            estimate = Ridge(alpha=req["config"]["lambda"], solver="svd").fit(a, y[train]).predict(b)
        elif name == "logistic":
            model = LogisticRegression(C=1/req["config"]["lambda"], solver="newton-cholesky", tol=1e-12)
            estimate = model.fit(a, y[train]).predict_proba(b)[:, 1]
        else:
            model = KMeans(n_clusters=req["config"]["k"], random_state=seed, n_init=10).fit(a)
            # Align cluster IDs by sorted coordinates. Compare distances as well.
            labels = sorted(range(3), key=lambda i: tuple(model.cluster_centers_[i]))
            estimate = np.argsort(labels)[model.predict(b)] + 1
            distances = model.transform(b).min(axis=1)**2
            expected_d = np.array(reference["distances"])[test]
            maximum = max(maximum, np.abs(distances-expected_d).max())
            np.testing.assert_allclose(distances, expected_d, rtol=0, atol=1e-9)
        maximum = max(maximum, np.abs(estimate-expected).max())
        np.testing.assert_allclose(estimate, expected, rtol=0, atol=1e-9)
    print(f"PASS scikit-learn {name} 90 held-out and 9 final predictions, max absolute error {maximum:.5g}")
