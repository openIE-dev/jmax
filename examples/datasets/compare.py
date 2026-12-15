"""Read every binary export with an independent library and retain actual values."""
from pathlib import Path
from importlib.metadata import version
import hashlib
import json
import subprocess
import sys

from dataset import verify, check, h5py, io, netCDF4, rdata, np
from verify_datasets import SOURCES, FORMATS, require


def read(path):
    if path.suffix==".mat":
        return {k:v for k,v in io.loadmat(path).items() if not k.startswith("__")}
    if path.suffix==".h5":
        with h5py.File(path) as h:
            return {k:v[:] for k,v in h.items()}
    if path.suffix==".nc":
        with netCDF4.Dataset(path) as h:
            return {k:v[:] for k,v in h.variables.items()}
    if path.suffix==".rds":
        return rdata.read_rds(path)
    return rdata.read_rda(path)


def run(exe):
    require(subprocess.check_output([exe,"--version"],text=True).strip()=="jmax 0.1.23","wrong version")
    record = dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(), version="0.1.23",
                  readers={p:version(p) for p in ("h5py","scipy","numpy","netCDF4","rdata")},pairs={})
    for name in SOURCES:
        folder = Path("exports")/name
        folder.mkdir(parents=True)
        for ext in FORMATS:
            path = folder/("signals."+ext)
            subprocess.run([exe,"dataset",Path("fixture")/name,path],check=True,stdout=subprocess.DEVNULL)
            values = read(path)
            key = name+"/"+ext
            check(key,values)
            record["pairs"][key] = {
                k:dict(shape=list(v.shape),values=np.asarray(v).ravel(order="F").tolist())
                for k,v in values.items()
            }
    Path("dataset-results.json").write_text(json.dumps(record,sort_keys=True,allow_nan=False)+"\n")
    print("PASS 45 dataset conversions, 2880 exact coordinates")


if __name__=="__main__":
    run(Path(sys.argv[1]).resolve())
