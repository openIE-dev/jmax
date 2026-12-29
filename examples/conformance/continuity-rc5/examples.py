"""Replay the example index and the twelve numerical boundary commands from the guide."""
import json
import math
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

base = Path(__file__).resolve().parents[3]
engine = Path(sys.argv[1]).resolve()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def invoke(args, work):
    return subprocess.run([engine, *args], cwd=work, capture_output=True, text=True, timeout=35,
                          env={"HOME": str(work), "TMPDIR": str(work), "PATH": ""})


def examples(work):
    commands = re.findall(r"`jmax ((?:run|notebook) examples/[a-z-]+/[^\s`]+(?: --fresh --json)?)`",
                          (base/"examples/README.md").read_text())
    require(len(commands) == 7, "Review the published example list")
    results = {}
    for command in commands:
        argv = shlex.split(command)
        file = (base/argv[1]).resolve()
        require(file.is_relative_to(base/"examples"), command)
        argv[1] = str(file)
        p = invoke(argv, work)
        require(p.returncode == 0, command)
        text = (p.stdout+p.stderr).strip()
        if argv[0] == "notebook":
            data = [json.loads(line) for line in p.stdout.splitlines()]
            require([row["cell"] for row in data] == [3,5,7,9] and
                    all(len(row["figures"]) == 1 for row in data), command)
            results[command] = [row["result"]["numeric"] for row in data]
        elif "plotting/" in command:
            path = Path(re.search(r"\[plot\] (.+?) \(\d+ bytes\)", text)[1])
            require(path.name.startswith("jmax_plot_") and path.suffix == ".svg"
                    and path.resolve().parent in (work.resolve(), Path("/tmp").resolve()), "SVG location")
            svg = ElementTree.parse(path).getroot()
            line, = svg.findall(".//{*}polyline")
            points = [tuple(map(float, pair.split(","))) for pair in line.attrib["points"].split()]
            samples = [0, .84, .91, .14, -.76, -.96, -.28, .66, .99]
            require(svg.tag.endswith("svg") and len(points) == len(samples), "Sample count")
            dx = (points[-1][0]-points[0][0])/8
            dy = (points[-1][1]-points[0][1])/.99
            require(dx > 0 and dy < 0 and all(
                abs(x-points[0][0]-i*dx) < .02 and abs(y-points[0][1]-samples[i]*dy) < .03
                for i,(x,y) in enumerate(points)), "Plot coordinates")
            labels = [e.text for e in svg.findall(".//{*}text")]
            if "0.1.34-rc.5" in subprocess.check_output([engine, "--version"], text=True):
                require({"signal", "t", "amplitude"}.issubset(labels), "Preview labels")
            results[command] = dict(points=len(points), title=labels[0])
            path.unlink()
        elif "matrix/" in command:
            require("converged: true" in text, command)
            results[command] = "converged"
        else:
            values = json.loads(text)
            expected = {"hello.jm": 5, "solve.jm": [11,1/11,7/11,0],
                        "stats.jm": [0.05,1.99,0.9973053289009771]}[file.name]
            left, right = ([values], [expected]) if file.name == "hello.jm" else (values, expected)
            require(all(math.isclose(a,b,rel_tol=0,abs_tol=1e-10)
                        for a,b in zip(left, right, strict=True)), command)
            results[command] = values
    return results


def numerical(work):
    page = (base/"docs/src/reference/parity.md").read_text()
    commands = re.findall(r"^jmax ((?:quad|root|interp|scalar) .*?--json)$", page, re.M)
    (work/"samples.csv").write_text("x,y\n0,0\n1,1\n2,0\n")
    expected = [2,0.4,0.68,0.7390851332151607,math.sqrt(2),None,0.75,0,None,
                -2*math.sqrt(math.pi),math.erfc(3),None]
    results = {}
    for command, value in zip(commands, expected, strict=True):
        p = invoke(shlex.split(command), work)
        data = json.loads(p.stdout)
        if value is None:
            require(p.returncode == 2 and data["ok"] is False and data["error"], command)
        else:
            require(p.returncode == 0 and data["ok"] is True and
                    math.isclose(data.get("value",data.get("root")),value,rel_tol=1e-10,abs_tol=1e-10), command)
            if "2.01" in command:
                require(data["clamped"] is True, "clamp flag")
        results[command] = data
    return results


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(dict(examples=examples(Path(tmp)), numerical=numerical(Path(tmp))), indent=2))
