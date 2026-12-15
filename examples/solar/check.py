"""Reproduce the pvlib gallery and independently audit the controller replay."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pvlib
from pvlib import pvsystem as pv

from generate import generate

if not __debug__:
    raise SystemExit("Verification needs Python assertions.")

# Canadian Solar CS5P-220M, pvlib gallery, in published order.
cases = [(1000,55),(800,55),(600,55),(400,25),(400,40),(400,55)]
published = np.array([187.868473,151.725757,114.355380,89.204377,82.676791,75.977656])
settings = [pv.calcparams_desoto(g,t,0.004539,2.6373,5.114,8.196e-10,381.68,1.065)
            for g,t in cases]
ref = [pv.singlediode(*s,method="lambertw") for s in settings]
clear = [3,4,2,1,0,0,0,1,1,2,4,3]
shaded = [3,4,2,1,0,5,2,5,1,2,4,3]
previous = [shaded[0]]+shaded[:-1]
def current(v,i):
    return pv.i_from_v(v,*settings[i],method="lambertw")
def highest(indices):
    return np.array([ref[i]['p_mp'] for i in indices])
clear_w, shade_w = highest(clear), highest(shaded)
setpoints = np.array([ref[i]['v_mp'] for i in previous])
held_w = np.maximum(0,setpoints*[current(v,i) for v,i in zip(setpoints,shaded)])
delivered = np.clip(held_w,0,150)
balance = np.mean([clear_w,clear_w-shade_w,shade_w-held_w,held_w-delivered,delivered],axis=1)

def compare(rows):
    assert len(rows)==7 and all(r["ok"] and len(r["figures"])==1 for r in rows)
    curve_error, point_error, print_error = [], [], []
    for i,row in enumerate(rows[:6]):
        v,amps = np.array(row["figures"][0]["data"])
        assert len(v)==101 and np.all(np.diff(v)>0) and np.all(np.diff(amps)<0)
        assert abs(v[0])<1e-10 and abs(amps[-1])<1e-10
        curve_error.append(np.max(np.abs(current(v,i)-amps)))
        observed = row["result"]["numeric"]
        expected = [ref[i][key] for key in ("i_sc","v_oc","v_mp","i_mp","p_mp")]
        point_error.append(np.max(np.abs(np.subtract(observed,expected))))
        print_error.append(abs(observed[4]-published[i]))
        assert abs(observed[1]-v[-1])<1e-10 and abs(observed[0]-amps[0])<1e-10
    assert max(curve_error)<1e-8, ("curve",curve_error)
    assert max(point_error)<1e-5, ("operating points",point_error)
    assert max(print_error)<5.1e-7, ("published W",print_error)
    row = rows[-1]
    axis,watts = row["figures"][0]["data"]
    assert axis==list(range(0,60,5))
    wh = row["result"]["numeric"]
    assert min(wh)>0 and abs(wh[0]-sum(wh[1:]))<1e-10, "balance"
    assert abs(sum(watts)/12-wh[4])<1e-10, "delivered"
    energy_error = np.max(np.abs(wh-balance))
    interval_error = np.max(np.abs(watts-delivered))
    assert max(energy_error,interval_error)<1e-5, (energy_error,interval_error)
    return [max(curve_error), max(point_error), max(print_error), interval_error, energy_error]

if __name__=="__main__":
    exe = Path(sys.argv[1]).resolve()
    here = Path(__file__).parent
    book = here/"solar.jmnb"
    assert book.read_bytes()==generate().encode()
    for label,path in [("JMax",exe),("Notebook",book),("Reference",Path(__file__)),("Generator",here/"generate.py")]:
        print(label,"SHA256",sha256(path.read_bytes()).hexdigest())
    print("pvlib",pvlib.__version__,"Lambert W")
    for mode in ("fresh","incremental"):
        cmd = [exe,"notebook",book,"--json"]+(["--fresh"] if mode=="fresh" else [])
        rows = [json.loads(x) for x in subprocess.check_output(cmd,timeout=60).splitlines()]
        print("PASS solar",mode,*map(float,compare(rows)))
        print("Energy Wh",*rows[-1]["result"]["numeric"])
        for which in ("curve","balance"):
            bad = deepcopy(rows)
            if which=="curve":
                bad[0]["figures"][0]["data"][1][30]+=0.0001
            else:
                bad[-1]["result"]["numeric"][2]+=0.1
            try:
                compare(bad)
            except AssertionError as err:
                assert which in str(err),err
            else:
                raise AssertionError("altered sample accepted")
        print("PASS",mode,"606 currents, 6 peaks, 12 intervals and 2 rejected alterations")
