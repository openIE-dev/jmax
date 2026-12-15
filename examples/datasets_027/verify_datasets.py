"""Portable acceptance checks for JMax 0.1.27, using Python 3.11+."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import itertools
import json
import subprocess
import sys

SHAPES = {"gain":[2,3], "power":[3,2,4], "sweep":[2,1,5], "cube":[2,3,1,4]}
SOURCES = ("signals.mat","octave.mat","signals.h5","octave.h5","signals.nc",
           "independent.nc","signals.rds","base.rds","base.RData")
FORMATS = ("mat", "h5", "nc", "rds", "RData")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def expected_arrays():
    arrays = {}
    for key, shape in SHAPES.items():
        positions = itertools.product(*(range(n) for n in reversed(shape)))
        values = [sum(i*10**axis for axis,i in enumerate(reversed(pos))) - 3.25 for pos in positions]
        arrays[key] = dict(shape=shape, values=values)
    return arrays


def replay(exe):
    def run(*args, success=True):
        p = subprocess.run([exe,"dataset",*args],capture_output=True,text=True,timeout=30)
        require(p.returncode==(0 if success else 1), f"{args} returned {p.returncode} {p.stderr}")
        return p.stdout

    require(subprocess.check_output([exe,"--version"],text=True).strip()=="jmax 0.1.27","wrong version")
    request = '{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n'
    reply = json.loads(subprocess.check_output([exe,"mcp"],input=request.encode(),timeout=30))
    names = {tool["name"] for tool in reply["result"]["tools"]}
    require("notebook" in names and "dataset" not in names, "unexpected MCP tool list")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        data = expected_arrays()
        doc = dict(schema="jmax.dataset.v1",order="column-major",arrays=data)
        original = root/"case.json"
        original.write_text(json.dumps(doc))
        path = original
        for fmt in FORMATS:
            out = root/("case."+fmt)
            run(path,out)
            require(json.loads(run(out))==SHAPES,"wrong dimensions in "+fmt)
            decoded = root/(fmt+".json")
            run(out,decoded)
            require(json.loads(decoded.read_bytes())==doc,"wrong coordinates in "+fmt)
            path = out
        script = root/"selected.jm"
        run(path,script,"--array","cube")
        text = script.read_text()
        require("data_gain" not in text and "data_cube" in text,"incorrect selection")
        notebook = root/"selected.jmnb"
        notebook.write_text(json.dumps(dict(schema="jmax.notebook.v1",cells=[dict(type="code",source=text)])))
        report = json.loads(subprocess.check_output([exe,"notebook",notebook,"--fresh","--json"]))
        require(report["result"]["array"]==dict(data["cube"],ndims=4,order="column-major"),"JMax script changed data")
        before = original.read_bytes()
        run(path,original,success=False)
        require(before==original.read_bytes(),"input replaced")
        rejected = root/"rejected.mat"
        run(path,rejected,"--array","absent",success=False)
        for fmt in FORMATS:
            broken = root/("short."+fmt)
            broken.write_bytes((root/("case."+fmt)).read_bytes()[:24])
            run(broken,rejected,success=False)
        for invalid in (dict(doc,order="row-major"),dict(doc,arrays={"1bad":data["cube"]}),
                        dict(doc,arrays={"v":{"shape":[2,3],"values":[1]}}),dict(doc,arrays={})):
            broken = root/"invalid.json"
            broken.write_text(json.dumps(invalid))
            run(broken,rejected,success=False)
        require(not rejected.exists() and json.loads(run(path))==SHAPES,"failed recovery")
    print("PASS 5 dataset formats, JMax script, 11 rejections and MCP isolation",hashlib.sha256(exe.read_bytes()).hexdigest())


if __name__=="__main__":
    replay(Path(sys.argv[1]).resolve())
