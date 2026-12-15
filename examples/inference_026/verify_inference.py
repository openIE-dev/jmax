"""Compare a released native binary with frozen base R controls."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fields(results):
    for key in ("paired", "welch"):
        t = results[key]
        yield key, [t["statistic"], t["df"], t["p_value"], *t["interval"]]
    w = results["signed_rank"]
    yield "signed_rank", [w["statistic"], w["p_value"]]
    b = results["binomial"]
    yield "binomial", [b["p_value"], *b["interval"]]
    yield "fisher", [results["fisher"]["p_value"]]
    c = results["pearson"]
    yield "pearson", [c["statistic"], c["df"], c["p_value"]]
    for key in ("bonferroni", "holm", "BH", "BY"):
        yield key, results["adjust"][key]
    yield "cohen_dz", [results["paired"]["cohen_dz"]]
    yield "cohen_d", [results["welch"]["cohen_d"]]
    for n in (8, 20, 80):
        for design in ("paired", "two.sample"):
            key = f"power_{design}_{n}"
            yield key, [results[key]["power"]]
    for seed in (20261215, 19):
        b = results[f"percentile_{seed}"]
        check((b["seed"], b["n"], b["resamples"], b["rng"]) == (seed, 12, 4096, "SplitMix64"), "bootstrap metadata")
        yield f"percentile_{seed}", [b["difference"], *b["interval"], *b["means"][:4]]


def verify(results, reference):
    expected = dict(line.split("\t") for line in reference.splitlines()[2:])
    got = dict(fields(results))
    check(len(got) == 20 and got.keys() == expected.keys(), "control names")
    for key, values in got.items():
        for x, y in zip(values, map(float, expected[key].split(",")), strict=True):
            check(type(x) in (float, int) and math.isclose(x, y, rel_tol=1e-10, abs_tol=1e-10), (key, x, y))


def replay(exe, save):
    root = Path(__file__).parent
    reference = (root / ("inference-reference.txt" if (root/"inference-reference.txt").exists() else "reference.txt")).read_text()
    doc = json.loads((root/"paired.json").read_bytes())
    check(subprocess.check_output([exe, "--version"], text=True).strip() == "jmax 0.1.26", "wrong binary")
    req = b'{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n'
    tools = json.loads(subprocess.check_output([exe,"mcp"], input=req))["result"]["tools"]
    check(tools and all(t["name"] != "infer" for t in tools), "infer exposed over MCP")
    binary = digest(exe.read_bytes())
    with TemporaryDirectory() as folder:
        path = Path(folder)/"case.json"

        def run(request, valid=True):
            path.write_text(request if isinstance(request, str) else json.dumps(request))
            r = subprocess.run([exe, "infer", path], capture_output=True, timeout=30)
            if valid:
                check(r.returncode == 0, r.stderr)
                response = json.loads(r.stdout)
                check(response["schema"] == "jmax.inference.result.v1", "schema")
                return response["results"]
            check(r.returncode != 0 and r.stderr and not r.stdout, "partial or accepted invalid batch")

        base = run(doc)
        check(base.keys() == doc["analyses"].keys(), "missing analyses")
        for seed in (20261215,19):
            key = f"percentile_{seed}"
            check("indices" not in base[key] and "means" not in base[key], "trace opt-in")
            doc["analyses"][key]["trace"] = True
        for key, changes in [
            ("paired", {"y":[0,0]}), ("welch", {"level":1}), ("paired", {"x":[2,2],"y":[0,0]}),
            ("signed_rank", {"y":[1]}), ("binomial", {"successes":12}), ("fisher", {"table":[[0,0],[1,2]]}),
            ("pearson", {"probabilities":[0,0.5,0.5]}), ("adjust", {"p":[1.1]}),
            ("power_paired_8", {"n":1}), ("percentile_19", {"resamples":100000}), ("paired", {"typo":1})
        ]:
            run(dict(doc, analyses={**doc["analyses"], key:dict(doc["analyses"][key], **changes)}), False)
        run(json.dumps(doc).replace('"schema":','"schema":"x","schema":'),False)
        results = run(doc)
        verify(results, reference)
        lines, means = [], []
        for seed in (20261215, 19):
            b = results[f"percentile_{seed}"]
            indices = b.pop("indices")
            check(len(indices) == 49152 and len(b["means"]) == 4096, "trace dimensions")
            for j in range(0,len(indices),12):
                lines.append(" ".join(map(str, [seed,*indices[j:j+12]]))+"\n")
            means.extend(b["means"])
            b["means"] = b["means"][:4]
        check(all({k:v for k,v in r.items() if k!="means"} == base[name] for name,r in results.items()), "trace changed estimate")
        index_hash = digest("".join(lines).encode())
        check(index_hash == reference.split()[0], "independent draw digest")
        if save:
            independent = (root/"replicates.txt").read_bytes()
            check(means == list(map(float,independent.splitlines())), "R replicate means")
            receipt = dict(version="0.1.26", binary=binary, indices=index_hash, replicates=digest(independent), results=results)
            Path(save).write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n")
            print("PASS base R 8192 replicate means", receipt["replicates"])
    print("PASS 20 R controls, 98304 draws, 12 rejections and MCP isolation", binary)


if __name__ == "__main__":
    replay(Path(sys.argv[1]).resolve(), sys.argv[2] if len(sys.argv)>2 else None)
